using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Rules;

namespace Gehena.Persistence;

public sealed record PlayerRecord(Guid AccountId, Guid CharacterId, string Name, string MapId, float X, float Z, int Health, Progress Progress)
{
    public IReadOnlyList<MutedPlayer> Muted { get; init; } = Array.Empty<MutedPlayer>();
    public Look Look { get; init; } = Look.Default;
}

public sealed record MutedPlayer(Guid AccountId, string Name);

public enum MuteChange { Done, NotFound, Yourself, Full }

public sealed record PlayerSave(Guid CharacterId, string MapId, float X, float Z, int Health, Progress Progress);

/// <summary>O que o personagem conquistou. Vida e MP podem vir maiores que o máximo, se as regras mudaram: o mundo ajusta.</summary>
public sealed record Progress(string ClassId, int Level, long Xp, Attributes Attributes, IReadOnlyDictionary<string, int> Skills, int Resource, int ClassLevel = 1, long ClassXp = 0)
{
    public IReadOnlyList<ItemSave> Items { get; init; } = Array.Empty<ItemSave>();

    public static Progress New(string classId) => new(classId, 1, 0, Attributes.Start, new Dictionary<string, int>(), int.MaxValue);
}

/// <param name="Worn">Vestido; senão, está na bolsa.</param>
/// <param name="Slot">Lugar na bolsa ou no corpo. Dois itens nunca ocupam o mesmo.</param>
public sealed record ItemSave(Guid Id, string Template, bool Worn, int Slot, int Quantity);

/// <summary>O que o mundo precisa do banco.</summary>
public interface IWorldStore
{
    /// <summary>Troca um bilhete pelo personagem. Devolve null se não existe, expirou ou já foi usado.</summary>
    Task<PlayerRecord?> RedeemTicketAsync(string ticket, CancellationToken cancel);

    /// <param name="nameKey">Nome do personagem, na forma de CharacterNames.Key.</param>
    Task<MuteChange> SetMuteAsync(Guid account, string nameKey, bool on, CancellationToken cancel);

    Task<IReadOnlyList<MutedPlayer>> ListMutedAsync(Guid account, CancellationToken cancel);

    Task SaveAsync(IReadOnlyCollection<PlayerSave> players, CancellationToken cancel);
}
