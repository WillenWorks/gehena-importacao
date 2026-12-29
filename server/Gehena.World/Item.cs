using System;
using Gehena.Persistence;
using Gehena.Rules;

namespace Gehena.World;

/// <summary>Um item de alguém.</summary>
internal sealed class Item
{
    private static int _next;
    /// <summary>Como o client o chama. Muda a cada entrada; o que fica gravado é o Id.</summary>
    public readonly int Key = System.Threading.Interlocked.Increment(ref _next);
    public readonly Guid Id;
    public readonly ItemStats What;
    public int Quantity, Slot;
    public bool Worn;

    public Item(Guid id, ItemStats what, int quantity) { Id = id; What = what; Quantity = quantity; }

    public ItemSave Save() => new(Id, What.Id, Worn, Slot, Quantity);
}
