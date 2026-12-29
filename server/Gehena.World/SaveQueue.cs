using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Hosting;
using Gehena.Persistence;

namespace Gehena.World;

/// <summary>
/// Grava posições em lote, fora da thread do mapa. Lembra por um tempo do que já gravou:
/// quem sai e volta na hora recebe a posição certa mesmo que o banco ainda não a tenha.
/// </summary>
public sealed class SaveQueue
{
    private static readonly TimeSpan Remember = TimeSpan.FromMinutes(2);

    private sealed record Entry(PlayerSave Save, DateTime At) { public volatile bool Written; }

    private readonly ConcurrentDictionary<Guid, Entry> _entries = new();
    private readonly IWorldStore _store;
    private readonly SemaphoreSlim _signal = new(0, 1);

    public SaveQueue(IWorldStore store) => _store = store;

    public void Enqueue(PlayerSave save)
    {
        _entries[save.CharacterId] = new Entry(save, DateTime.UtcNow);
        try { _signal.Release(); } catch (SemaphoreFullException) { }
    }

    public PlayerSave? Latest(Guid character) => _entries.TryGetValue(character, out var e) ? e.Save : null;

    public async Task RunAsync(CancellationToken stop)
    {
        while (!stop.IsCancellationRequested)
        {
            try { await _signal.WaitAsync(TimeSpan.FromSeconds(30), stop); } catch (OperationCanceledException) { break; }
            if (!await FlushAsync())
                try { await Task.Delay(1000, stop); _signal.Release(); } catch (Exception e) when (e is OperationCanceledException or SemaphoreFullException) { }
        }
    }

    /// <summary>Grava tudo o que falta. Em caso de falha nada se perde: fica para a próxima.</summary>
    public async Task<bool> FlushAsync()
    {
        var pending = _entries.Values.Where(e => !e.Written).ToList();
        if (pending.Count > 0)
        {
            try
            {
                using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(10));
                await _store.SaveAsync(pending.ConvertAll(e => e.Save), limit.Token);
            }
            catch (Exception e) { Log.Error($"ao salvar {pending.Count} personagens", e); return false; }
            foreach (var e in pending) e.Written = true;
        }
        DateTime old = DateTime.UtcNow - Remember;
        foreach (var pair in _entries)
            if (pair.Value.Written && pair.Value.At < old) ((ICollection<KeyValuePair<Guid, Entry>>)_entries).Remove(pair);
        return true;
    }
}
