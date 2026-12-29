using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Persistence;

namespace Gehena.World;

/// <summary>
/// Só para desenvolvimento: aceita o bilhete "dev:Nome" e guarda tudo na memória.
/// O programa só usa isto com --dev, que também prende o servidor a este computador.
/// </summary>
public sealed class DevStore : IWorldStore
{
    private readonly ConcurrentDictionary<Guid, PlayerSave> _saved = new();
    private readonly ConcurrentDictionary<(Guid Account, string Name), byte> _muted = new();

    private static Guid IdOf(string name) => new(SHA256.HashData(Encoding.UTF8.GetBytes(name.ToLowerInvariant())).AsSpan(0, 16));

    public Task<PlayerRecord?> RedeemTicketAsync(string ticket, CancellationToken cancel)
    {
        if (!ticket.StartsWith("dev:", StringComparison.Ordinal)) return Task.FromResult<PlayerRecord?>(null);
        string name = ticket[4..];
        if (name.Length is < 3 or > 20 || !name.All(char.IsLetterOrDigit)) return Task.FromResult<PlayerRecord?>(null);
        var id = IdOf(name);
        var s = _saved.GetValueOrDefault(id) ?? new PlayerSave(id, "", -1, -1, int.MaxValue, Progress.New(Content.GameContent.FirstClass));
        return Task.FromResult<PlayerRecord?>(new PlayerRecord(id, id, name, s.MapId, s.X, s.Z, s.Health, s.Progress) { Muted = List(id) });
    }

    private List<MutedPlayer> List(Guid account) => _muted.Keys.Where(m => m.Account == account).Select(m => new MutedPlayer(IdOf(m.Name), m.Name)).ToList();

    public Task<IReadOnlyList<MutedPlayer>> ListMutedAsync(Guid account, CancellationToken cancel) => Task.FromResult<IReadOnlyList<MutedPlayer>>(List(account));

    public Task<MuteChange> SetMuteAsync(Guid account, string nameKey, bool on, CancellationToken cancel)
    {
        if (IdOf(nameKey) == account) return Task.FromResult(MuteChange.Yourself);
        if (on) _muted[(account, nameKey)] = 0; else _muted.TryRemove((account, nameKey), out _);
        return Task.FromResult(MuteChange.Done);
    }

    public Task SaveAsync(IReadOnlyCollection<PlayerSave> players, CancellationToken cancel)
    {
        foreach (var p in players) _saved[p.CharacterId] = p;
        return Task.CompletedTask;
    }
}
