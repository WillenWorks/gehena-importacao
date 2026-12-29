namespace Gehena.Rules;

public enum SkillKind : byte { Strike, Magic, Heal, Boost }
public enum SkillTarget : byte { Enemy, Ally, Self }

/// <summary>Números de uma habilidade. Vêm de content/balanceamento/habilidades.yaml.</summary>
public sealed class SkillStats
{
    public const int MaxLevel = 5;

    public string Id = "", Name = "";
    public SkillKind Kind;
    public SkillTarget Target;
    public Element Element;
    /// <summary>0 é o alcance da arma.</summary>
    public float Range;
    public float Cost, Cooldown, Cast, Duration;
    public int Strikes = 1;
    /// <summary>Flechas gastas. Acima de zero, a habilidade só sai do arco.</summary>
    public int Arrows;
    public float ValueFirst, ValueLast;
    public bool OfMaxHealth;
    public Effects EffectsFirst, EffectsLast;

    private static float Between(float first, float last, int level) => first + (last - first) * (level - 1) / (MaxLevel - 1);

    public float Value(int level) => Between(ValueFirst, ValueLast, level);

    public Effects EffectsAt(int level) => new Effects
    {
        Damage = Between(EffectsFirst.Damage, EffectsLast.Damage, level), Accuracy = Between(EffectsFirst.Accuracy, EffectsLast.Accuracy, level),
        Speed = Between(EffectsFirst.Speed, EffectsLast.Speed, level), DamageTaken = Between(EffectsFirst.DamageTaken, EffectsLast.DamageTaken, level)
    };
}
