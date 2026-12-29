using System;
using System.Collections.Generic;

namespace Gehena.Rules;

/// <summary>Regras de e-mail, senha e idade, iguais no client e no servidor.</summary>
public static class AccountRules
{
    public const int MinPassword = 10, MaxPassword = 128, MaxEmail = 254;
    public const int CharactersPerAccount = 4;
    /// <summary>
    /// Enquanto não houver controle dos pais e conversa restrita para menores, os testes são só para adultos.
    /// </summary>
    public const int MinimumAge = 18;

    // As mais usadas que passariam pelas outras regras.
    private static readonly HashSet<string> Common = new HashSet<string>(StringComparer.Ordinal)
    {
        "1234567890", "0123456789", "0987654321", "12345678910", "123456789a", "a123456789", "1234567891", "qwertyuiop", "qwerty12345", "qwerty123456",
        "1q2w3e4r5t", "1qaz2wsx3edc", "abcdefghij", "password12", "password123", "password1234", "iloveyou123", "senha12345", "senha123456", "senha1234567",
        "minhasenha", "minhasenha123", "brasil12345", "brasil123456", "flamengo123", "corinthians", "corinthians1", "palmeiras123", "asdfghjkl1", "ragnarok123",
        "gehena12345", "gehena123456"
    };

    public static string NormalizeEmail(string? email) => (email ?? "").Trim().ToLowerInvariant();

    public static string? EmailProblem(string? raw)
    {
        const string bad = "Confira o e-mail.";
        string email = NormalizeEmail(raw);
        int at = email.IndexOf('@');
        if (email.Length > MaxEmail || at < 1 || at > 64 || at != email.LastIndexOf('@')) return bad;
        foreach (char c in email) if (c <= ' ' || c > '~' || "\"(),:;<>[\\]".IndexOf(c) >= 0) return bad;
        string domain = email.Substring(at + 1);
        int dot = domain.LastIndexOf('.');
        return dot < 1 || domain.Length - dot < 3 || domain[0] == '.' || domain.Contains("..") || email.Contains("..") ? bad : null;
    }

    public static string? PasswordProblem(string? password, string? email)
    {
        password ??= "";
        if (password.Length < MinPassword) return $"A senha precisa ter pelo menos {MinPassword} caracteres.";
        if (password.Length > MaxPassword) return $"A senha pode ter no máximo {MaxPassword} caracteres.";
        string low = password.ToLowerInvariant();
        string user = NormalizeEmail(email).Split('@')[0];
        if (Common.Contains(low) || new HashSet<char>(low).Count < 5) return "Essa senha é fácil de adivinhar. Tente uma frase curta.";
        if (user.Length >= 4 && low.Contains(user)) return "A senha não pode conter o seu e-mail.";
        return null;
    }

    public static int AgeOn(DateTime birth, DateTime today)
    {
        int age = today.Year - birth.Year;
        return birth.Date > today.Date.AddYears(-age) ? age - 1 : age;
    }

    /// <summary>A data de nascimento não é guardada: só a faixa.</summary>
    public static string AgeBand(int age) => age >= 18 ? "adult" : age >= 16 ? "16_17" : "under_16";
}
