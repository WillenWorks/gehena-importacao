using System;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace Gehena.Persistence;

/// <summary>Códigos aleatórios de sessão e de bilhete. O banco guarda só o hash: quem ler a tabela não consegue usá-los.</summary>
public static class Secrets
{
    public static string Create() => Convert.ToHexStringLower(RandomNumberGenerator.GetBytes(32));

    // São 256 bits aleatórios, impossíveis de adivinhar; por isso basta SHA-256, e não o Argon2id das senhas.
    public static byte[] Hash(string secret) => SHA256.HashData(Encoding.UTF8.GetBytes(secret));

    /// <summary>Convite digitado à mão: traços, espaços e maiúsculas não importam.</summary>
    public static byte[] HashInvite(string typed) => Hash("convite:" + new string(typed.Where(char.IsAsciiLetterOrDigit).Select(char.ToUpperInvariant).ToArray()));
}
