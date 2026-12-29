using System;

namespace Gehena.Rules;

/// <summary>Números do grupo, vindos de content/balanceamento/grupo.yaml.</summary>
public sealed class GroupRules
{
    public int MaxMembers = 8, LevelGap = 10;
    public float ShareDistance = 30f;
    /// <summary>Experiência a mais do monstro por quantas pessoas estão perto; a primeira posição é uma pessoa só.</summary>
    public float[] Bonus = { 0f };

    public float BonusFor(int near) => Bonus[Math.Min(Math.Max(near, 1), Bonus.Length) - 1];

    /// <summary>
    /// Parte de cada um. Todos recebem o mesmo tanto, contado pelo maior nível: assim levar um amigo mais novo
    /// a um lugar fraco não rende mais do que caçar ali sozinho.
    /// </summary>
    public float Share(int monsterLevel, int highestLevel, int near) =>
        Progression.FromMonster(monsterLevel, highestLevel) * (1f + BonusFor(near)) / Math.Max(1, near);
}
