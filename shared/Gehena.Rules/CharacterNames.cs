using System.Text;

namespace Gehena.Rules;

/// <summary>
/// Regra dos nomes de personagem. O client usa para avisar na hora; o servidor usa para decidir.
/// Só letras, com a primeira maiúscula e o resto minúsculo: assim ninguém se passa por outra
/// pessoa trocando "l" por "I" ou "o" por "0".
/// </summary>
public static class CharacterNames
{
    public const int MinLength = 3, MaxLength = 16;
    private const string Accented = "áàâãäéèêëíìîïóòôõöúùûüçñ";
    private const string Plain = "aaaaaeeeeiiiiooooouuuucn";

    /// <returns>null se o nome serve; senão, o motivo em texto para o jogador.</returns>
    public static string? Problem(string? raw)
    {
        string name = (raw ?? "").Trim();
        if (name.Length < MinLength || name.Length > MaxLength) return $"O nome precisa ter de {MinLength} a {MaxLength} letras.";
        int run = 0;
        char before = '\0';
        foreach (char c in name)
        {
            char l = char.ToLowerInvariant(c);
            if (!(l >= 'a' && l <= 'z') && Accented.IndexOf(l) < 0) return "Use só letras, sem espaços, números ou símbolos.";
            run = l == before ? run + 1 : 1;
            if (run == 3) return "O nome repete a mesma letra vezes demais.";
            before = l;
        }
        return null;
    }

    /// <summary>Forma final: "mIRIAM" vira "Miriam".</summary>
    public static string Format(string name)
    {
        name = name.Trim().ToLowerInvariant();
        return char.ToUpperInvariant(name[0]) + name.Substring(1);
    }

    /// <summary>Chave de comparação, sem acento nem maiúscula: "João" e "Joao" são o mesmo nome.</summary>
    public static string Key(string name)
    {
        var key = new StringBuilder(name.Length);
        foreach (char c in name.Trim().ToLowerInvariant())
        {
            int i = Accented.IndexOf(c);
            key.Append(i < 0 ? c : Plain[i]);
        }
        return key.ToString();
    }
}
