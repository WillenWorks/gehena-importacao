using System.Collections.Generic;

namespace Gehena.Rules;

/// <summary>Onde o item vai. Flecha fica na bolsa: o arco usa as que houver.</summary>
public enum ItemPlace : byte { Weapon = 0, Arm = 1, Arrow = 2 }

/// <summary>Um item. Vem de content/balanceamento/armas.yaml.</summary>
public sealed class ItemStats
{
    public string Id = "", Name = "";
    public ItemPlace Place;
    public List<string> Classes = new List<string>();
    /// <summary>O que pode ir no braço esquerdo junto com esta arma.</summary>
    public List<string> Accepts = new List<string>();
    /// <summary>O golpe comum é magia: não erra.</summary>
    public bool Magic;
    public float Range, Damage = 1, Speed = 1, Accuracy, DamageTaken;
    /// <summary>Quanto pesa para cada classe. Quem não está aqui não perde velocidade.</summary>
    public Dictionary<string, float> SpeedByClass = new Dictionary<string, float>();
    public bool UsesArrows;
    /// <summary>Sem flechas, bate-se com o próprio arco.</summary>
    public float EmptyRange, EmptyDamage = 1;

    public bool Fits(string classId) => Classes.Contains(classId);
}

/// <summary>O que uma classe recebe ao começar.</summary>
public sealed class StartingSet
{
    public List<string> Worn = new List<string>(), Bag = new List<string>();
    public int Arrows;
}

/// <summary>O que a arma e o braço esquerdo fazem juntos.</summary>
public struct Gear
{
    public float Range, Damage, Speed, Accuracy, DamageTaken;
    public bool Magic;

    public static Gear Bare => new Gear { Range = WorldRules.MeleeReach, Damage = 1, Speed = 1 };

    /// <param name="loaded">Há flechas para o arco.</param>
    public static Gear Of(string classId, ItemStats? weapon, ItemStats? arm, bool loaded)
    {
        var g = Bare;
        if (weapon != null)
        {
            bool empty = weapon.UsesArrows && !loaded;
            g.Range = empty ? weapon.EmptyRange : weapon.Range; g.Damage = empty ? weapon.EmptyDamage : weapon.Damage;
            g.Magic = weapon.Magic; g.Speed = weapon.Speed; g.Accuracy = weapon.Accuracy; g.DamageTaken = weapon.DamageTaken;
        }
        if (arm == null) return g;
        g.Damage *= arm.Damage; g.Speed *= arm.Speed * (arm.SpeedByClass.TryGetValue(classId, out float own) ? own : 1);
        g.Accuracy += arm.Accuracy; g.DamageTaken += arm.DamageTaken;
        return g;
    }
}
