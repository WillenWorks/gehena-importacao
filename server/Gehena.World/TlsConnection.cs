using System;
using System.Buffers;
using System.IO;
using System.Threading;
using System.Threading.Channels;
using System.Threading.Tasks;

namespace Gehena.World;

internal sealed class TlsConnection : IConnection
{
    // Cerca de 6 segundos de atraso na fila. Quem passa disso está desconectado na prática.
    private const int MaxQueued = 64;
    private static readonly TimeSpan DrainTime = TimeSpan.FromSeconds(3);

    private readonly Stream _stream;
    private readonly CancellationTokenSource _closed = new();
    private readonly Channel<(byte[] Data, int Length)> _out = Channel.CreateBounded<(byte[], int)>(
        new BoundedChannelOptions(MaxQueued) { SingleReader = true, FullMode = BoundedChannelFullMode.Wait });
    private int _closing;

    public string CloseReason { get; private set; } = "";
    /// <summary>Dispara quando a leitura deve parar.</summary>
    public CancellationToken Closed => _closed.Token;

    public TlsConnection(Stream stream) => _stream = stream;

    public void Send(byte[] pooled, int length)
    {
        if (_out.Writer.TryWrite((pooled, length))) return;
        ArrayPool<byte>.Shared.Return(pooled);
        Close("fila de envio cheia");
    }

    public void Close(string reason)
    {
        if (Interlocked.Exchange(ref _closing, 1) != 0) return;
        CloseReason = reason;
        _out.Writer.TryComplete();
        _closed.Cancel();
    }

    public async Task WriteLoopAsync()
    {
        using var limit = new CancellationTokenSource();
        using var _ = _closed.Token.Register(() => { try { limit.CancelAfter(DrainTime); } catch (ObjectDisposedException) { } });
        try
        {
            await foreach (var (data, length) in _out.Reader.ReadAllAsync(limit.Token))
            {
                try { await _stream.WriteAsync(data.AsMemory(0, length), limit.Token); }
                finally { ArrayPool<byte>.Shared.Return(data); }
            }
        }
        catch (Exception e) when (e is IOException or OperationCanceledException or ObjectDisposedException)
        {
            Close("falha no envio");
        }
        finally
        {
            _out.Writer.TryComplete();
            while (_out.Reader.TryRead(out var rest)) ArrayPool<byte>.Shared.Return(rest.Data);
        }
    }
}
