using System;

namespace Gehena.Rules;

/// <summary>Uma cor da criação de personagem: o nome que aparece e a cor, em 0xRRGGBB.</summary>
public readonly struct Shade
{
    public readonly string Name;
    public readonly int Rgb;
    public Shade(string name, int rgb) { Name = name; Rgb = rgb; }
}

/// <summary>
/// A aparência escolhida na criação. São só posições nas listas abaixo: acrescentar é no fim, e nunca se muda a ordem,
/// porque os personagens guardam o número.
/// </summary>
public readonly struct Look : IEquatable<Look>
{
    /// <summary>Penteados de cada sexo.</summary>
    public const int Hairs = 8;

    /// <summary>Da mais clara para a mais escura.</summary>
    public static readonly Shade[] Skins =
    {
        new("Branca muito clara", 0xF2D3BC), new("Branca", 0xEBC3A2), new("Branca rosada", 0xE3AE90), new("Morena clara", 0xD6A67C),
        new("Parda", 0xBE8F64), new("Morena", 0xA06E4A), new("Negra", 0x7C5138), new("Negra escura", 0x57382A)
    };
    public static readonly Shade[] HairColors =
    {
        new("Preto", 0x2C292B), new("Cinza", 0x85827F), new("Marrom", 0x674836), new("Laranja", 0xB5673A), new("Vermelho", 0x8F342E),
        new("Azul escuro", 0x33425F), new("Loiro", 0xCDAC72), new("Verde", 0x53704D), new("Branco", 0xD9D3C8), new("Rosa", 0xC4868F)
    };
    public static readonly Shade[] EyeColors =
    {
        new("Azul", 0x4B7EA8), new("Verde", 0x5C8A52), new("Castanho", 0x80522E), new("Preto", 0x322A29), new("Roxo claro", 0x9C84BE)
    };

    /// <summary>De quem nunca escolheu: os personagens de antes da criação e quem ensina no pátio.</summary>
    public static readonly Look Default = new(false, 1, 2, 0, 2);

    public readonly bool Female;
    public readonly int Skin, Eyes, Hair, HairColor;

    public Look(bool female, int skin, int eyes, int hair, int hairColor) { Female = female; Skin = skin; Eyes = eyes; Hair = hair; HairColor = hairColor; }

    public bool Valid => In(Skin, Skins.Length) && In(Eyes, EyeColors.Length) && In(Hair, Hairs) && In(HairColor, HairColors.Length);
    private static bool In(int i, int count) => i >= 0 && i < count;

    /// <summary>Tudo num número só, para a rede. O zero é de quem não tem aparência, como os monstros.</summary>
    public int Pack() => 1 | (Female ? 2 : 0) | Skin << 2 | Eyes << 7 | Hair << 12 | HairColor << 17;

    /// <summary>Um número desconhecido vira a aparência comum: um jogo mais velho nunca para por causa de uma cor nova.</summary>
    public static Look Unpack(int packed)
    {
        var look = new Look((packed & 2) != 0, packed >> 2 & 31, packed >> 7 & 31, packed >> 12 & 31, packed >> 17 & 31);
        return (packed & 1) == 1 && look.Valid ? look : Default;
    }

    public bool Equals(Look o) => Pack() == o.Pack();
    public override bool Equals(object? o) => o is Look l && Equals(l);
    public override int GetHashCode() => Pack();
}
