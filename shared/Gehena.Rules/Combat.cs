using System;
using System.Collections.Generic;

namespace Gehena.Rules;

public enum Attribute : byte { Strength, Agility, Dexterity, Vitality, Intellect, Faith }

/// <summary>Os seis atributos: Força, Agilidade, Destreza, Vitalidade, Intelecto e Fé.</summary>
public struct Attributes
{
    public const int Count = 6, Minimum = 5, Maximum = 99, PointsPerLevel = 3;

    public int Strength, Agility, Dexterity, Vitality, Intellect, Faith;

    public static Attributes Start => new Attributes
    {
        Strength = Minimum, Agility = Minimum, Dexterity = Minimum, Vitality = Minimum, Intellect = Minimum, Faith = Minimum
    };

    public int this[Attribute a]
    {
        readonly get => a switch
        {
            Attribute.Strength => Strength,
            Attribute.Agility => Agility,
            Attribute.Dexterity => Dexterity,
            Attribute.Vitality => Vitality,
            Attribute.Intellect => Intellect,
            Attribute.Faith => Faith,
            _ => throw new ArgumentOutOfRangeException(nameof(a))
        };
        set
        {
            switch (a)
            {
                case Attribute.Strength: Strength = value; break;
                case Attribute.Agility: Agility = value; break;
                case Attribute.Dexterity: Dexterity = value; break;
                case Attribute.Vitality: Vitality = value; break;
                case Attribute.Intellect: Intellect = value; break;
                case Attribute.Faith: Faith = value; break;
                default: throw new ArgumentOutOfRangeException(nameof(a));
            }
        }
    }

    /// <summary>Pontos para subir de <paramref name="current"/> para o valor seguinte.</summary>
    public static int CostToRaise(int current) => current < 30 ? 1 : current < 50 ? 2 : current < 70 ? 3 : 4;

    public static int PointsEarned(int level) => PointsPerLevel * (level - 1);

    public readonly int PointsSpent()
    {
        int total = 0;
        for (int i = 0; i < Count; i++)
            for (int v = Minimum; v < this[(Attribute)i]; v++) total += CostToRaise(v);
        return total;
    }

    /// <summary>Não é gravado: sai do nível e do que já foi gasto, então nunca se contradiz.</summary>
    public readonly int PointsLeft(int level) => Math.Max(0, PointsEarned(level) - PointsSpent());
}

/// <summary>Números de uma classe. Vêm de content/balanceamento/classes.yaml.</summary>
public sealed class ClassStats
{
    public string Id = "", Name = "", ResourceName = "", Text = "";
    public int MaxLevel;
    /// <summary>1 quando a classe não tem nível próprio, como o Aprendiz.</summary>
    public int MaxClassLevel;
    /// <summary>Peso de cada atributo no dano, na ordem de <see cref="Attribute"/>.</summary>
    public float[] DamageWeights = new float[Attributes.Count];
    public float BaseHealth, HealthPerLevel, DefensePerLevel, AttackMultiplier, AttackInterval, BaseResource, ResourcePerLevel;
    /// <summary>Na ordem em que aparecem na barra.</summary>
    public List<SkillStats> Skills = new List<SkillStats>();
}

/// <summary>Mudanças passageiras, em fração: 0,10 é 10% a mais.</summary>
public struct Effects
{
    public float Damage, Accuracy, Speed, DamageTaken;

    public static Effects operator +(Effects a, Effects b) => new Effects
    {
        Damage = a.Damage + b.Damage, Accuracy = a.Accuracy + b.Accuracy, Speed = a.Speed + b.Speed, DamageTaken = a.DamageTaken + b.DamageTaken
    };
}

/// <summary>A ficha pronta para lutar: classe, nível, atributos e efeitos já somados.</summary>
public struct FightStats
{
    public float MaxHealth, Defense, Power, AttackInterval, Accuracy, CastTime, Grace, Dodge, MaxResource, ResourcePerSecond, RecoveryPerSecond, Healing, WalkSpeed, DamageTaken;
    /// <summary>Quanto do poder vai num golpe comum: a classe vezes a arma. Magia de habilidade não passa por aqui.</summary>
    public float Blow;
}

/// <summary>Fórmulas de combate. Mudou aqui, muda em tools/balanceamento/classes.py; um teste compara os dois.</summary>
public static class Combat
{
    public const float GraceDamage = 1.5f;
    public const float MonsterInterval = 1.5f, MonsterHitChance = 0.92f;
    /// <summary>Segundos sem bater nem apanhar até a vida começar a voltar, e até poder sentar.</summary>
    public const float PeaceSeconds = 4f;
    /// <summary>
    /// Andando nada volta. Em pé e parado, o MP volta no ritmo de sempre e a vida, só em paz, a um terço do ritmo de quem está sentado.
    /// Sentado, a vida volta inteira em cerca de 22 segundos, e o MP três vezes mais rápido que em pé.
    /// </summary>
    public const float StandingHealth = 1f / 3f, SittingResource = 3f;
    /// <summary>Tempo de se acomodar: o descanso só rende depois dele.</summary>
    public const float SettleSeconds = 1f;
    /// <summary>Espera caído antes de poder se levantar, e tempo a salvo depois disso.</summary>
    public const float RiseSeconds = 3f, SafeSeconds = 5f;

    public static FightStats Compute(ClassStats c, int level, in Attributes a, in Gear g, in Effects e = default)
    {
        float weighted = 0;
        for (int i = 0; i < Attributes.Count; i++) weighted += a[(Attribute)i] * c.DamageWeights[i];
        float resource = (c.BaseResource + c.ResourcePerLevel * (level - 1)) * (1f + a.Intellect / 130f);
        return new FightStats
        {
            MaxHealth = (c.BaseHealth + c.HealthPerLevel * (level - 1)) * (1f + a.Vitality / 135f),
            Defense = 10f + c.DefensePerLevel * level + 0.5f * a.Vitality,
            Power = (10f + 2.2f * level) * (1f + weighted / 125f) * (1f + e.Damage),
            AttackInterval = c.AttackInterval / g.Speed / (1f + a.Agility / 330f) / (1f + e.Speed),
            Accuracy = g.Magic ? 1f : MathF.Min(0.98f, 0.86f + 0.0022f * a.Dexterity + e.Accuracy + g.Accuracy),
            CastTime = 1f / (1f + a.Dexterity / 170f + a.Agility / 510f),
            Grace = MathF.Min(1f, 0.05f + 0.0022f * a.Faith),
            Dodge = 0.42f * a.Agility / (a.Agility + 130f),
            MaxResource = resource,
            ResourcePerSecond = resource * 0.018f * (1f + a.Faith / 75f),
            RecoveryPerSecond = (1f + a.Faith / 90f) / 22f,
            Healing = (12f + 2.6f * level) * (1f + (0.8f * a.Faith + 0.2f * a.Intellect) / 125f),
            WalkSpeed = WorldRules.WalkSpeed * (1f + e.Speed),
            DamageTaken = MathF.Max(0.2f, 1f + e.DamageTaken + g.DamageTaken),
            Blow = c.AttackMultiplier * g.Damage
        };
    }

    /// <summary>Fração do dano que passa pela defesa. Nunca é 0 nem 1.</summary>
    public static float DamageTaken(float defense, int attackerLevel)
    {
        float k = 50f + 10f * attackerLevel;
        return k / (k + MathF.Max(0f, defense));
    }

    public static float MonsterHealth(int level) => 50f + 11.5f * level + 0.20f * level * level;
    public static float MonsterDamage(int level) => 5.5f + 1.12f * level + 0.006f * level * level;
    public static float MonsterDefense(int level) => 6f + 1.6f * level;
}
