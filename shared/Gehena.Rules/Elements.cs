using System;

namespace Gehena.Rules;

public enum Element : byte { Neutral, Fire, Water, Ice, Lightning, Earth, Nature, Light, Dark, Psychic }

/// <summary>
/// Cada elemento natural vence dois e perde para dois. Luz vence Trevas, Trevas vence Psíquico, Psíquico vence Luz.
/// Nenhum trio tem vantagem contra os seis naturais.
/// </summary>
public static class Elements
{
    public const float Strong = 1.4f, Weak = 0.7f;
    private static readonly string[] Names = { "Neutro", "Fogo", "Água", "Gelo", "Raio", "Terra", "Natureza", "Luz", "Trevas", "Psíquico" };

    public static string Name(Element e) => Names[(int)e];

    public static bool Beats(Element a, Element b) => a switch
    {
        Element.Fire => b is Element.Ice or Element.Nature,
        Element.Water => b is Element.Fire or Element.Earth,
        Element.Ice => b is Element.Water or Element.Nature,
        Element.Lightning => b is Element.Water or Element.Ice,
        Element.Earth => b is Element.Fire or Element.Lightning,
        Element.Nature => b is Element.Lightning or Element.Earth,
        Element.Light => b == Element.Dark,
        Element.Dark => b == Element.Psychic,
        Element.Psychic => b == Element.Light,
        _ => false
    };

    /// <summary>1 é vantagem, -1 é desvantagem, 0 é normal.</summary>
    public static int Advantage(Element attack, Element target)
    {
        if (attack == Element.Neutral || target == Element.Neutral) return 0;
        return Beats(attack, target) ? 1 : attack == target || Beats(target, attack) ? -1 : 0;
    }

    public static float Factor(Element attack, Element target) => Advantage(attack, target) switch { 1 => Strong, -1 => Weak, _ => 1f };
}
