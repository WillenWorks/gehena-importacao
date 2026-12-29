using System;
using System.Collections.Concurrent;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Protocol;

namespace Gehena.Client.Net
{
    /// <summary>
    /// Conexão com o servidor do mundo. A rede roda fora da thread da Unity;
    /// o jogo consome <see cref="TryReceive"/> uma vez por quadro.
    /// </summary>
    public sealed class GameConnection : IDisposable
    {
        private readonly ConcurrentQueue<object> _incoming = new ConcurrentQueue<object>();
        private readonly ConcurrentQueue<byte[]> _outgoing = new ConcurrentQueue<byte[]>();
        private readonly SemaphoreSlim _hasOutgoing = new SemaphoreSlim(0);
        private readonly CancellationTokenSource _stop = new CancellationTokenSource();

        /// <summary>Chegou ao fim: motivo legível. Vem pela mesma fila das mensagens.</summary>
        public sealed class Ended { public string Reason; }

        public string TlsVersion { get; private set; }

        /// <param name="fingerprint">SHA-256 do certificado de desenvolvimento. Vazio usa a conferência normal do sistema.</param>
        public void Start(string host, int port, string fingerprint, string ticket) =>
            Task.Run(() => RunAsync(host, port, fingerprint, ticket));

        public bool TryReceive(out object message) => _incoming.TryDequeue(out message);

        public void Send<T>(MessageType type, T message)
        {
            if (_stop.IsCancellationRequested) return;
            _outgoing.Enqueue(Wire.Pack(type, message));
            _hasOutgoing.Release();
        }

        private async Task RunAsync(string host, int port, string fingerprint, string ticket)
        {
            string reason = "O servidor encerrou a conexão.";
            try
            {
                using (var tcp = new TcpClient { NoDelay = true })
                {
                    using (_stop.Token.Register(tcp.Close))
                    {
                        await tcp.ConnectAsync(host, port).ConfigureAwait(false);
                        using (var tls = new SslStream(tcp.GetStream(), false, (_, cert, __, errors) => string.IsNullOrEmpty(fingerprint)
                            ? errors == SslPolicyErrors.None
                            : cert != null && Matches(cert.GetRawCertData(), fingerprint)))
                        {
                            // "None" deixa o sistema escolher a versão mais nova; o servidor só aceita TLS 1.2 e 1.3.
                            await tls.AuthenticateAsClientAsync(host, null, SslProtocols.None, false).ConfigureAwait(false);
                            TlsVersion = tls.SslProtocol.ToString();
                            Send(MessageType.Hello, new Hello { Version = ProtocolInfo.Version, Ticket = ticket });
                            var writing = WriteLoopAsync(tls);
                            try { await ReadLoopAsync(tls).ConfigureAwait(false); }
                            finally { _stop.Cancel(); await writing.ConfigureAwait(false); }
                        }
                    }
                }
            }
            catch (AuthenticationException) { reason = "O certificado do servidor não confere."; }
            catch (SocketException) { reason = "Não foi possível alcançar o servidor."; }
            catch (Exception e) { reason = "Conexão perdida: " + e.Message; }
            _incoming.Enqueue(new Ended { Reason = reason });
        }

        private static bool Matches(byte[] certificate, string fingerprint)
        {
            using (var sha = SHA256.Create())
                return BitConverter.ToString(sha.ComputeHash(certificate)).Replace("-", "").Equals(fingerprint.Trim(), StringComparison.OrdinalIgnoreCase);
        }

        private async Task ReadLoopAsync(SslStream tls)
        {
            var buffer = new byte[Wire.MaxFromServer];
            while (true)
            {
                var next = await Wire.ReadFrameAsync(tls, buffer, Wire.MaxFromServer, _stop.Token).ConfigureAwait(false);
                if (next == null) return;
                var frame = next.Value;
                switch (frame.Type)
                {
                    case MessageType.Welcome: _incoming.Enqueue(Wire.Read<Welcome>(frame.Body)); break;
                    case MessageType.Refused: _incoming.Enqueue(Wire.Read<Refused>(frame.Body)); break;
                    case MessageType.Snapshot: _incoming.Enqueue(Wire.Read<Snapshot>(frame.Body)); break;
                    case MessageType.Said: _incoming.Enqueue(Wire.Read<Said>(frame.Body)); break;
                    case MessageType.Sheet: _incoming.Enqueue(Wire.Read<Sheet>(frame.Body)); break;
                    case MessageType.Bag: _incoming.Enqueue(Wire.Read<Bag>(frame.Body)); break;
                    case MessageType.Invited: _incoming.Enqueue(Wire.Read<Invited>(frame.Body)); break;
                    case MessageType.GroupState: _incoming.Enqueue(Wire.Read<GroupState>(frame.Body)); break;
                    case MessageType.GroupVitals: _incoming.Enqueue(Wire.Read<GroupVitals>(frame.Body)); break;
                    case MessageType.Notice: _incoming.Enqueue(Wire.Read<Notice>(frame.Body)); break;
                    case MessageType.Pong: _incoming.Enqueue(Wire.Read<Pong>(frame.Body)); break;
                    case MessageType.MuteReply: _incoming.Enqueue(Wire.Read<MuteReply>(frame.Body)); break;
                    default: UnityEngine.Debug.LogError($"Mensagem {frame.Type} sem tratamento no client."); break;
                }
            }
        }

        private async Task WriteLoopAsync(SslStream tls)
        {
            try
            {
                while (true)
                {
                    await _hasOutgoing.WaitAsync(_stop.Token).ConfigureAwait(false);
                    if (_outgoing.TryDequeue(out var data)) await tls.WriteAsync(data, 0, data.Length, _stop.Token).ConfigureAwait(false);
                }
            }
            catch (Exception) { /* a leitura percebe a queda e informa o motivo */ }
        }

        public void Dispose() => _stop.Cancel();
    }
}
