using System;
using System.Buffers;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Protocol;

namespace Gehena.Bots;

/// <summary>Um jogador sem tela. Fala o mesmo protocolo do client, pela rede de verdade.</summary>
public sealed class BotClient : IAsyncDisposable
{
    private readonly TcpClient _tcp;
    private readonly SslStream _tls;
    private readonly byte[] _buffer = new byte[Wire.MaxFromServer];
    private readonly SemaphoreSlim _sending = new(1, 1);

    public Welcome? Welcome { get; private set; }
    public RefusalReason? Refusal { get; private set; }
    public Dictionary<int, EntityInfo> Known { get; } = new();
    /// <summary>Só gente, sem os monstros.</summary>
    public IEnumerable<EntityInfo> People => Known.Values.Where(e => e.Type == EntityType.Player);
    public Dictionary<int, EntityState> States { get; } = new();
    public List<Said> Heard { get; } = new();
    public List<MuteReply> Mutes { get; } = new();
    public Sheet? Sheet { get; private set; }
    public Invited? Invited { get; private set; }
    public GroupState? Group { get; private set; }
    public GroupVitals? Vitals { get; private set; }
    public List<string> Notices { get; } = new();
    public Snapshot? Last { get; private set; }
    public List<double> RoundTrips { get; } = new();
    public int Snapshots { get; private set; }
    public long BytesIn { get; private set; }

    private BotClient(TcpClient tcp, SslStream tls) { _tcp = tcp; _tls = tls; }

    /// <param name="fingerprint">SHA-256 do certificado esperado, ou null para a conferência normal do sistema.</param>
    public static async Task<BotClient> ConnectAsync(string host, int port, string? fingerprint, CancellationToken cancel)
    {
        var tcp = new TcpClient { NoDelay = true };
        try
        {
            await tcp.ConnectAsync(host, port, cancel);
            var tls = new SslStream(tcp.GetStream());
            await tls.AuthenticateAsClientAsync(new SslClientAuthenticationOptions
            {
                TargetHost = host,
                EnabledSslProtocols = SslProtocols.Tls12 | SslProtocols.Tls13,
                RemoteCertificateValidationCallback = (_, cert, _, errors) => fingerprint is null
                    ? errors == SslPolicyErrors.None
                    : cert is not null && Convert.ToHexString(SHA256.HashData(cert.GetRawCertData())).Equals(fingerprint.Trim(), StringComparison.OrdinalIgnoreCase)
            }, cancel);
            return new BotClient(tcp, tls);
        }
        catch { tcp.Dispose(); throw; }
    }

    public async Task SendAsync<T>(MessageType type, T message, CancellationToken cancel) => await SendRawAsync(Wire.Pack(type, message), cancel);

    public async Task SendRawAsync(byte[] data, CancellationToken cancel)
    {
        await _sending.WaitAsync(cancel);
        try { await _tls.WriteAsync(data, cancel); } finally { _sending.Release(); }
    }

    /// <summary>Apresenta-se, espera a resposta e avisa que carregou. Devolve false se foi recusado.</summary>
    public async Task<bool> EnterAsync(string ticket, CancellationToken cancel, int version = ProtocolInfo.Version)
    {
        await SendAsync(MessageType.Hello, new Hello { Version = version, Ticket = ticket }, cancel);
        while (Welcome is null && Refusal is null) if (!await ReadOneAsync(cancel)) return false;
        if (Welcome is null) return false;
        await SendAsync(MessageType.Ready, new Ready(), cancel);
        return true;
    }

    /// <summary>Lê e aplica uma mensagem. Devolve false quando o servidor encerrou.</summary>
    public async Task<bool> ReadOneAsync(CancellationToken cancel)
    {
        Frame? next;
        try { next = await Wire.ReadFrameAsync(_tls, _buffer, Wire.MaxFromServer, cancel); }
        catch (Exception e) when (e is IOException or ProtocolException) { return false; }
        if (next is not { } frame) return false;
        BytesIn += frame.Body.Length + Wire.HeaderSize;
        switch (frame.Type)
        {
            case MessageType.Welcome: Welcome = Wire.Read<Welcome>(frame.Body); break;
            case MessageType.Refused: Refusal = Wire.Read<Refused>(frame.Body).Reason; break;
            case MessageType.Said: Heard.Add(Wire.Read<Said>(frame.Body)); break;
            case MessageType.MuteReply: Mutes.Add(Wire.Read<MuteReply>(frame.Body)); break;
            case MessageType.Sheet: Sheet = Wire.Read<Sheet>(frame.Body); break;
            case MessageType.Invited: Invited = Wire.Read<Invited>(frame.Body); break;
            case MessageType.GroupState: Group = Wire.Read<GroupState>(frame.Body); break;
            case MessageType.GroupVitals: Vitals = Wire.Read<GroupVitals>(frame.Body); break;
            case MessageType.Notice: Notices.Add(Wire.Read<Notice>(frame.Body).Text); break;
            case MessageType.Pong:
                RoundTrips.Add(Stopwatch.GetElapsedTime(Wire.Read<Pong>(frame.Body).ClientTime).TotalMilliseconds);
                break;
            case MessageType.Snapshot:
                var s = Wire.Read<Snapshot>(frame.Body);
                foreach (int id in s.Left) { Known.Remove(id); States.Remove(id); }
                foreach (var e in s.Entered) Known[e.Id] = e;
                foreach (var e in s.States) States[e.Id] = e;
                Snapshots++; Last = s;
                break;
        }
        return true;
    }

    public async Task ReadUntilAsync(Func<bool> done, CancellationToken cancel)
    {
        while (!done()) if (!await ReadOneAsync(cancel)) throw new IOException($"Servidor encerrou (recusa: {Refusal}).");
    }

    public async ValueTask DisposeAsync()
    {
        try { await _tls.DisposeAsync(); } catch (IOException) { }
        _tcp.Dispose();
    }
}
