using System;

namespace Gehena.World;

/// <summary>Tempo e memória dos últimos ciclos (5 minutos).</summary>
public sealed class TickStats
{
    private readonly double[] _ms = new double[6000];
    private int _count, _next;
    private long _bytes;
    private readonly object _lock = new();

    public void Add(double ms, long bytes)
    {
        lock (_lock)
        {
            _ms[_next] = ms; _next = (_next + 1) % _ms.Length;
            if (_count < _ms.Length) _count++;
            _bytes += bytes;
        }
    }

    public void Reset() { lock (_lock) { _count = 0; _next = 0; _bytes = 0; } }

    public (int Ticks, double Median, double P99, double Max, double KbPerTick) Read()
    {
        lock (_lock)
        {
            if (_count == 0) return default;
            var copy = _ms[.._count];
            Array.Sort(copy);
            return (_count, copy[_count / 2], copy[Math.Min(_count - 1, (int)(_count * 0.99))], copy[^1], _bytes / 1024.0 / _count);
        }
    }

    public override string ToString()
    {
        var (n, median, p99, max, kb) = Read();
        return $"{n} ciclos, típico {median:0.000} ms, 1% piores {p99:0.000} ms, pior {max:0.000} ms, {kb:0.00} KB por ciclo";
    }
}
