using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Content;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.World;

/// <summary>Quem existe no mapa. Só a thread do mapa mexe aqui.</summary>
public abstract class Actor
{
    internal readonly int Id;
    internal readonly string Name;
    internal readonly EntityType Type;
    internal string Kind;
    internal int Level;
    internal Element Element;
    internal Walker Walker = null!;
    internal bool InWorld;
    internal float Health = 1, MaxHealth = 1, Defense, Radius = WorldRules.BodyRadius;
    internal bool Alive => Health > 0;

    protected Actor(int id, string name, EntityType type, string kind, int level) { Id = id; Name = name; Type = type; Kind = kind; Level = level; }
}

/// <summary>Um jogador dentro de um mapa.</summary>
public sealed class Player : Actor
{
    internal readonly IConnection Connection;
    internal readonly PlayerRecord Record;
    internal readonly string NameKey;
    internal long JoinedTick;
    internal long NextSpeechTick;
    internal Vec2? WantedTarget;
    internal int WantedSeq, Ack;
    internal long AckTick;
    internal HashSet<Guid> Muted;
    internal readonly HashSet<int> Known = new();

    internal ClassStats Class = null!;
    internal long Xp, ClassXp;
    internal int ClassLevel;
    internal Attributes Attributes;
    internal Dictionary<string, int> Skills = new();
    internal FightStats Stats;
    internal float Resource;
    /// <summary>Reforços em vigor, um por habilidade.</summary>
    internal readonly Dictionary<string, Boost> Boosts = new();
    internal readonly Dictionary<string, long> ReadyAt = new();
    internal SkillOrder? Order;
    internal Casting? Cast;
    internal MapInstance.Group? Group;
    internal MapInstance.Invitation? Invitation;
    internal long NextInviteTick;
    /// <summary>Contas cujo convite foi recusado há pouco.</summary>
    internal readonly Dictionary<Guid, long> RefusedUntil = new();
    /// <summary>A ficha mudou e ainda não foi enviada.</summary>
    internal bool SheetChanged = true;

    internal readonly List<Item> Bag = new();
    /// <summary>Itens que o jogo não conhece mais: ficam gravados, sem aparecer.</summary>
    private readonly List<ItemSave> _strays = new();
    /// <summary>O que está vestido. Todos têm uma arma.</summary>
    internal ItemStats? Weapon, Arm;
    internal Gear Gear = Gear.Bare;
    internal int Arrows;
    internal bool BagChanged = true;
    /// <summary>Ciclo em que os outros devem ver a mudança; 0 é nenhuma.</summary>
    internal long RevealTick;

    /// <summary>Quem está atacando; 0 é ninguém.</summary>
    internal int TargetId;
    /// <summary>Em segundos, com a fração: arredondar para ciclos inteiros apagaria os ganhos pequenos de Agilidade.</summary>
    internal double NextAttackAt;
    /// <summary>Último ciclo em que bateu ou apanhou. A vida só volta depois de um tempo em paz.</summary>
    internal long LastFightTick = long.MinValue / 2;
    /// <summary>Ciclo em que sentou; 0 é em pé.</summary>
    internal long SatTick;
    internal long DeadTick;
    /// <summary>Até aqui, monstro nenhum o escolhe. Vale ao entrar e ao se levantar.</summary>
    internal long SafeUntilTick;
    internal long HitsSeenTick;

    internal sealed record Boost(SkillStats Skill, Effects Effects, long EndTick);
    internal sealed record SkillOrder(SkillStats Skill, int Target, long GiveUpTick);
    internal sealed record Casting(SkillStats Skill, int Target, long EndTick);

    internal Player(int id, PlayerRecord record, GameContent content, IConnection connection) : base(id, record.Name, EntityType.Player, record.Progress.ClassId, record.Progress.Level)
    {
        Record = record; NameKey = CharacterNames.Key(record.Name); Connection = connection;
        Muted = new HashSet<Guid>(record.Muted.Select(m => m.AccountId));
        Load(content, record.Progress, record.Health);
    }

    internal void Load(GameContent content, Progress p, int health)
    {
        Class = content.Classes.TryGetValue(p.ClassId, out var c) ? c : content.Classes[GameContent.FirstClass];
        Kind = Class.Id; Level = Math.Clamp(p.Level, 1, Class.MaxLevel); Xp = p.Xp; Attributes = p.Attributes;
        ClassLevel = Math.Clamp(p.ClassLevel, 1, Class.MaxClassLevel); ClassXp = p.ClassXp;
        // Vale o que a classe tem hoje: habilidade retirada do jogo some, habilidade nova começa no nível 1.
        Skills = Class.Skills.ToDictionary(s => s.Id, s => Math.Clamp(p.Skills.GetValueOrDefault(s.Id, 1), 1, SkillStats.MaxLevel));
        LoadBag(content, p.Items);
        Recompute();
        Health = Math.Clamp(health, 0, MaxHealth); Resource = Math.Clamp(p.Resource, 0, Stats.MaxResource);
    }

    internal Progress Progress() => new(Class.Id, Level, Xp, Attributes, new Dictionary<string, int>(Skills), (int)Resource, ClassLevel, ClassXp) { Items = Bag.ConvertAll(i => i.Save()).Concat(_strays).ToArray() };

    private void LoadBag(GameContent content, IReadOnlyList<ItemSave> saved)
    {
        Bag.Clear(); _strays.Clear();
        foreach (var s in saved)
            if (content.Items.TryGetValue(s.Template, out var what)) Bag.Add(new Item(s.Id, what, s.Quantity) { Worn = s.Worn, Slot = s.Slot }); else _strays.Add(s with { Worn = false });
        // Estranho que estava vestido perde o lugar no corpo.
        for (int i = 0; i < _strays.Count; i++) if (saved.Any(s => s.Id == _strays[i].Id && s.Worn)) { _strays[i] = _strays[i] with { Slot = -1 }; _strays[i] = _strays[i] with { Slot = FreeSlot() }; }
        var weapon = Bag.Find(i => i.Worn && i.What.Place == ItemPlace.Weapon);
        // Personagem de antes de existirem itens, ou cuja arma deixou de servir.
        if (weapon is null || !weapon.What.Fits(Class.Id)) Outfit(content);
        else if (Bag.Find(i => i.Worn && i.What.Place == ItemPlace.Arm) is { } arm && (!arm.What.Fits(Class.Id) || !weapon.What.Accepts.Contains(arm.What.Id))) PutAway(arm);
    }

    /// <summary>Veste o conjunto da classe e completa a bolsa com o que falta dele.</summary>
    internal void Outfit(GameContent content)
    {
        var set = content.Starting[Class.Id];
        foreach (string id in set.Worn.Concat(set.Bag)) if (!Bag.Exists(i => i.What.Id == id)) Give(content, id, 1);
        int arrows = Bag.Where(i => i.What.Place == ItemPlace.Arrow).Sum(i => i.Quantity);
        if (arrows < set.Arrows) Give(content, GameContent.Arrow, set.Arrows - arrows);
        foreach (var i in Bag.Where(i => i.Worn).ToList()) PutAway(i);
        foreach (string id in set.Worn) Wear(Bag.Find(i => i.What.Id == id)!);
        BagChanged = true;
    }

    internal void Give(GameContent content, string id, int quantity)
    {
        var what = content.Items[id];
        if (what.Place == ItemPlace.Arrow && Bag.Find(i => i.What == what) is { } stack) { stack.Quantity += quantity; return; }
        int slot = FreeSlot();
        Bag.Add(new Item(Guid.CreateVersion7(), what, quantity) { Slot = slot });
    }

    private int FreeSlot()
    {
        int slot = 0;
        while (Bag.Exists(i => !i.Worn && i.Slot == slot) || _strays.Exists(s => s.Slot == slot)) slot++;
        return slot;
    }

    internal void PutAway(Item item) { int slot = FreeSlot(); item.Worn = false; item.Slot = slot; }

    /// <summary>Veste, guardando o que estava no lugar e o que não combina com a arma nova.</summary>
    internal void Wear(Item item)
    {
        item.Worn = true; item.Slot = (int)item.What.Place;
        foreach (var other in Bag)
            if (other != item && other.Worn && (other.What.Place == item.What.Place || item.What.Place == ItemPlace.Weapon && !item.What.Accepts.Contains(other.What.Id))) PutAway(other);
    }

    internal int SkillPointsLeft => Math.Max(0, Progression.SkillPointsEarned(ClassLevel) - Skills.Values.Sum(l => l - 1));
    internal bool CanChooseClass => Class.Id == GameContent.FirstClass && Level >= Progression.ClassChangeLevel;

    internal void Recompute()
    {
        Effects sum = default;
        foreach (var b in Boosts.Values) sum += b.Effects;
        Weapon = Bag.Find(i => i.Worn && i.What.Place == ItemPlace.Weapon)?.What; Arm = Bag.Find(i => i.Worn && i.What.Place == ItemPlace.Arm)?.What;
        Arrows = 0; foreach (var i in Bag) if (i.What.Place == ItemPlace.Arrow) Arrows += i.Quantity;
        Gear = Gear.Of(Class.Id, Weapon, Arm, Arrows > 0);
        Stats = Combat.Compute(Class, Level, Attributes, Gear, sum);
        Stats.MaxHealth = MathF.Round(Stats.MaxHealth); Stats.MaxResource = MathF.Round(Stats.MaxResource);
        MaxHealth = Stats.MaxHealth; Defense = Stats.Defense;
        Health = MathF.Min(Health, MaxHealth); Resource = MathF.Min(Resource, Stats.MaxResource);
        SheetChanged = true;
    }
}

public sealed class Monster : Actor
{
    internal readonly MonsterDefinition Definition;
    internal readonly SpawnGroup Group;
    /// <summary>Quanto cada um tirou: a experiência se divide por isto.</summary>
    internal readonly Dictionary<Player, float> Wounds = new();
    internal Vec2 Home;
    internal Player? Target;
    internal Vec2 ChasedTo;
    /// <summary>Desistiu e está voltando: não ataca, não apanha, e chega em casa com a vida cheia.</summary>
    internal bool Returning;
    internal long NextAttackTick, NextPathTick, NextWanderTick, LastReachTick, DeadTick, RespawnTick;

    internal Monster(int id, MonsterDefinition d, SpawnGroup group) : base(id, d.Nome, EntityType.Monster, d.Id, d.Nivel)
    {
        Definition = d; Group = group; Radius = d.Corpo; Element = d.Element;
        MaxHealth = MathF.Round(Combat.MonsterHealth(Level));
        Defense = Combat.MonsterDefense(Level);
    }
}

public sealed class Npc : Actor
{
    internal readonly NpcDefinition Definition;

    internal Npc(int id, NpcDefinition d) : base(id, d.Nome, EntityType.Npc, d.Id, 0)
    {
        Definition = d; InWorld = true;
        Walker = new Walker(new Vec2(d.X, d.Z), 0);
        Walker.Face(new Vec2(d.X, d.Z - 1));
    }
}
