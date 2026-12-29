using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography.X509Certificates;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Content;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.World;

public sealed record WorldOptions(IPEndPoint Listen, X509Certificate2 Certificate)
{
    public int MaxConnections { get; init; } = 400;
    public int MaxPerAddress { get; init; } = 8;
    /// <summary>Multiplica a experiência. Só para testar neste computador.</summary>
    public float XpRate { get; init; } = 1;
}

/// <summary>Aceita conexões, confere o bilhete e liga cada jogador ao seu mapa.</summary>
public sealed class WorldServer : IAsyncDisposable
{
    private static readonly TimeSpan HandshakeLimit = TimeSpan.FromSeconds(10);
    private static readonly TimeSpan IdleLimit = TimeSpan.FromSeconds(30);
    // Uma pessoa clicando sem parar fica longe disto.
    private const int MessagesPerSecond = 30, MessageBurst = 60, MuteCost = 9;

    private readonly WorldOptions _options;
    private readonly IWorldStore _store;
    private readonly SaveQueue _saves;
    private readonly Dictionary<string, MapInstance> _maps = new();
    private readonly GameContent _content;
    private readonly string _firstMap;
    private readonly TcpListener _listener;
    private readonly CancellationTokenSource _stop = new(), _stopAccepting = new();
    private readonly ConcurrentDictionary<Task, byte> _sessions = new();
    private readonly Dictionary<IPAddress, int> _perAddress = new();
    private int _connections, _nextId;
    private Task _accepting = Task.CompletedTask, _saving = Task.CompletedTask;

    public IPEndPoint Address => (IPEndPoint)_listener.LocalEndpoint;
    public IReadOnlyDictionary<string, MapInstance> Maps => _maps;

    public WorldServer(WorldOptions options, IWorldStore store, GameContent content)
    {
        _options = options; _store = store; _content = content; _firstMap = GameContent.FirstMap;
        _saves = new SaveQueue(store);
        foreach (var m in content.Maps.Values) _maps.Add(m.Id, new MapInstance(m, content, _saves, xpRate: options.XpRate));
        _listener = new TcpListener(options.Listen);
    }

    public void Start()
    {
        _listener.Start(128);
        foreach (var m in _maps.Values) m.Start();
        _saving = _saves.RunAsync(_stop.Token);
        _accepting = AcceptLoopAsync();
    }

    private async Task AcceptLoopAsync()
    {
        while (true)
        {
            Socket socket;
            try { socket = await _listener.AcceptSocketAsync(_stopAccepting.Token); }
            catch (Exception e) when (e is OperationCanceledException or ObjectDisposedException) { return; }
            catch (SocketException e) { Log.Error("ao aceitar conexão", e); await Task.Delay(50); continue; }

            var address = ((IPEndPoint)socket.RemoteEndPoint!).Address;
            if (!Reserve(address)) { socket.Dispose(); continue; }
            var session = Task.Run(async () =>
            {
                try { await SessionAsync(socket); }
                catch (Exception e) { Log.Error("numa conexão", e); }
                finally { socket.Dispose(); Release(address); }
            });
            _sessions[session] = 0;
            _ = session.ContinueWith(t => _sessions.TryRemove(t, out _), TaskScheduler.Default);
        }
    }

    private bool Reserve(IPAddress address)
    {
        lock (_perAddress)
        {
            int here = _perAddress.GetValueOrDefault(address);
            if (_connections >= _options.MaxConnections || here >= _options.MaxPerAddress) return false;
            _connections++; _perAddress[address] = here + 1;
            return true;
        }
    }

    private void Release(IPAddress address)
    {
        lock (_perAddress)
        {
            _connections--;
            if (--_perAddress[address] == 0) _perAddress.Remove(address);
        }
    }

    private async Task SessionAsync(Socket socket)
    {
        socket.NoDelay = true;
        await using var tls = new SslStream(new NetworkStream(socket, ownsSocket: false));
        using var timer = CancellationTokenSource.CreateLinkedTokenSource(_stop.Token);
        timer.CancelAfter(HandshakeLimit);
        byte[] buffer = new byte[Wire.MaxFromClient];
        Hello hello;
        PlayerRecord? record = null;
        RefusalReason refusal = default;
        try
        {
            await tls.AuthenticateAsServerAsync(new SslServerAuthenticationOptions
            {
                ServerCertificate = _options.Certificate,
                EnabledSslProtocols = SslProtocols.Tls12 | SslProtocols.Tls13,
            }, timer.Token);
            if (await Wire.ReadFrameAsync(tls, buffer, Wire.MaxFromClient, timer.Token) is not { Type: MessageType.Hello } first) return;
            hello = Wire.Read<Hello>(first.Body);
            if (hello.Version != ProtocolInfo.Version) refusal = RefusalReason.Version;
            else if (hello.Ticket is not { Length: > 0 and <= 200 }) refusal = RefusalReason.Ticket;
            else if ((record = await _store.RedeemTicketAsync(hello.Ticket, timer.Token)) is null) refusal = RefusalReason.Ticket;
            if (record is null)
            {
                await tls.WriteAsync(Wire.Pack(MessageType.Refused, new Refused { Reason = refusal }), timer.Token);
                await tls.ShutdownAsync();
                return;
            }
        }
        catch (Exception e) when (e is IOException or AuthenticationException or OperationCanceledException or ProtocolException) { return; }

        var connection = new TlsConnection(tls);
        var player = new Player(Interlocked.Increment(ref _nextId), record, _content, connection);
        var map = _maps.TryGetValue(record.MapId, out var m) ? m : _maps[_firstMap];
        var writing = connection.WriteLoopAsync();
        map.Join(player);
        try { await ReadLoopAsync(tls, buffer, connection, player, map); }
        catch (ProtocolException e) { connection.Close(e.Message); }
        catch (OperationCanceledException) { connection.Close(_stop.IsCancellationRequested ? "servidor parando" : "sem resposta"); }
        catch (IOException) { connection.Close("conexão caiu"); }
        finally
        {
            connection.Close("saiu");
            map.Leave(player);
            await writing;
        }
    }

    private async Task ReadLoopAsync(Stream stream, byte[] buffer, TlsConnection connection, Player player, MapInstance map)
    {
        using var idle = CancellationTokenSource.CreateLinkedTokenSource(connection.Closed);
        double allowance = MessageBurst;
        long last = Environment.TickCount64;
        while (true)
        {
            idle.CancelAfter(IdleLimit);
            if (await Wire.ReadFrameAsync(stream, buffer, Wire.MaxFromClient, idle.Token) is not { } frame) return;

            long now = Environment.TickCount64;
            allowance = Math.Min(MessageBurst, allowance + (now - last) * MessagesPerSecond / 1000.0) - 1;
            last = now;
            if (allowance < 0) throw new ProtocolException("Mensagens demais.");

            switch (frame.Type)
            {
                case MessageType.Ready: Wire.Read<Ready>(frame.Body); map.Ready(player); break;
                case MessageType.MoveTo:
                    var move = Wire.Read<MoveTo>(frame.Body);
                    map.Move(player, new Vec2(move.X, move.Z), move.Seq);
                    break;
                case MessageType.Attack: map.Attack(player, Wire.Read<Attack>(frame.Body).Target); break;
                case MessageType.UseSkill:
                    var use = Wire.Read<UseSkill>(frame.Body);
                    map.UseSkill(player, Id(use.Skill), use.Target);
                    break;
                case MessageType.RaiseAttribute:
                    var raise = Wire.Read<RaiseAttribute>(frame.Body);
                    if (raise.Attribute >= Attributes.Count || raise.Times is 0 or > 10) throw new ProtocolException("Atributo inválido.");
                    map.RaiseAttribute(player, raise.Attribute, raise.Times);
                    break;
                case MessageType.RaiseSkill: map.RaiseSkill(player, Id(Wire.Read<RaiseSkill>(frame.Body).Skill)); break;
                case MessageType.ChooseClass: map.ChooseClass(player, Id(Wire.Read<ChooseClass>(frame.Body).Class)); break;
                case MessageType.Invite: map.AskInvite(player, Name(Wire.Read<Invite>(frame.Body).Name)); break;
                case MessageType.AnswerInvite: map.AnswerInvite(player, Wire.Read<AnswerInvite>(frame.Body).Accepted); break;
                case MessageType.LeaveGroup: Wire.Read<LeaveGroup>(frame.Body); map.AskLeaveGroup(player); break;
                case MessageType.RemoveMember: map.AskRemoveMember(player, Wire.Read<RemoveMember>(frame.Body).Key); break;
                case MessageType.ConfigureGroup: map.ConfigureGroup(player, Wire.Read<ConfigureGroup>(frame.Body).Share); break;
                case MessageType.PassLead: map.AskPassLead(player, Wire.Read<PassLead>(frame.Body).Key); break;
                case MessageType.Sit: map.Sit(player, Wire.Read<Sit>(frame.Body).Down); break;
                case MessageType.Equip: var wear = Wire.Read<Equip>(frame.Body); map.AskEquip(player, wear.Item, wear.On); break;
                case MessageType.AskArrows: Wire.Read<AskArrows>(frame.Body); map.AskArrows(player); break;
                case MessageType.Rise: Wire.Read<Rise>(frame.Body); map.Rise(player); break;
                case MessageType.Say:
                    var say = Wire.Read<Say>(frame.Body);
                    if (say.Channel > Channel.Private) throw new ProtocolException("Canal inválido.");
                    if (say.Text is { Length: > 0 } text) map.Say(player, text, say.Channel, say.Channel == Channel.Private ? Name(say.To) : null);
                    break;
                case MessageType.Ping:
                    Reply(connection, MessageType.Pong, new Pong { ClientTime = Wire.Read<Ping>(frame.Body).ClientTime });
                    break;
                case MessageType.Mute:
                    allowance -= MuteCost; // vai ao banco: custa mais que andar ou falar
                    var mute = Wire.Read<Mute>(frame.Body);
                    Name(mute.Name);
                    await MuteAsync(connection, player, map, mute, idle.Token);
                    break;
                default: throw new ProtocolException($"Mensagem inesperada: {(byte)frame.Type}.");
            }
        }
    }

    private static string Name(string? name) => name is { Length: > 0 and <= 20 } ? name : throw new ProtocolException("Nome inválido.");
    private static string Id(string? id) => id is { Length: > 0 and <= 40 } ? id : throw new ProtocolException("Id inválido.");

    private async Task MuteAsync(TlsConnection connection, Player player, MapInstance map, Mute request, CancellationToken cancel)
    {
        var reply = new MuteReply { Outcome = MuteOutcome.Failed };
        Guid account = player.Record.AccountId;
        try
        {
            var change = await _store.SetMuteAsync(account, CharacterNames.Key(request.Name), request.On, cancel);
            var all = await _store.ListMutedAsync(account, cancel);
            map.Mute(player, new HashSet<Guid>(all.Select(m => m.AccountId)));
            reply.Names = all.Select(m => m.Name).Distinct().ToList();
            reply.Outcome = change switch
            {
                MuteChange.Done => request.On ? MuteOutcome.Muted : MuteOutcome.Unmuted,
                MuteChange.Yourself => MuteOutcome.Yourself,
                MuteChange.Full => MuteOutcome.Full,
                _ => MuteOutcome.NotFound
            };
        }
        catch (Exception e) when (e is not OperationCanceledException) { Log.Error("ao silenciar", e); }
        Reply(connection, MessageType.MuteReply, reply);
    }

    private static void Reply<T>(TlsConnection connection, MessageType type, T message)
    {
        byte[] data = Wire.Pack(type, message);
        byte[] pooled = System.Buffers.ArrayPool<byte>.Shared.Rent(data.Length);
        data.CopyTo(pooled, 0);
        connection.Send(pooled, data.Length);
    }

    /// <summary>Encerra em ordem: não aceita mais ninguém, avisa, salva e só então termina.</summary>
    /// <returns>false se algum personagem não pôde ser salvo.</returns>
    public async Task<bool> StopAsync()
    {
        if (_stopAccepting.IsCancellationRequested) return true;
        _stopAccepting.Cancel();
        await _accepting;
        _listener.Stop();
        foreach (var m in _maps.Values) m.Stop();
        _stop.Cancel();
        await _saving;
        bool saved = await _saves.FlushAsync();
        for (int i = 0; i < 3 && !saved; i++) { await Task.Delay(1000); saved = await _saves.FlushAsync(); }
        await Task.WhenAny(Task.WhenAll(_sessions.Keys), Task.Delay(5000));
        return saved;
    }

    public async ValueTask DisposeAsync() => await StopAsync();
}
