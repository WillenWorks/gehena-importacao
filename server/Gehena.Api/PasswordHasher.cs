using System;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using NSec.Cryptography;

namespace Gehena.Api;

/// <summary>
/// Senhas em Argon2id (libsodium), no formato padrão $argon2id$. Acima do mínimo da OWASP (19 MiB, 2 voltas).
/// </summary>
public sealed class PasswordHasher
{
    private const int MemoryKiB = 32 * 1024, Passes = 3, SaltSize = 16, HashSize = 32;

    // Cada conta usa 32 MiB por um instante. Poucas de cada vez: protege a memória e os ciclos do mundo, na mesma máquina.
    private readonly SemaphoreSlim _turn = new(2);
    private readonly string _decoy;

    public PasswordHasher() => _decoy = Compute(Convert.ToHexString(RandomNumberGenerator.GetBytes(16)));

    public Task<string> HashAsync(string password, CancellationToken cancel) => InTurn(() => Compute(password), cancel);

    /// <param name="stored">null quando a conta não existe: gasta o mesmo tempo, para a demora não revelar isso.</param>
    public Task<bool> VerifyAsync(string password, string? stored, CancellationToken cancel) =>
        InTurn(() => Matches(password, stored ?? _decoy) && stored != null, cancel);

    public static bool NeedsUpgrade(string stored) => !stored.StartsWith($"$argon2id$v=19$m={MemoryKiB},t={Passes},p=1$", StringComparison.Ordinal);

    private async Task<T> InTurn<T>(Func<T> work, CancellationToken cancel)
    {
        if (!await _turn.WaitAsync(TimeSpan.FromSeconds(5), cancel)) throw new BusyException();
        try { return await Task.Run(work, CancellationToken.None); }
        finally { _turn.Release(); }
    }

    private static string Compute(string password)
    {
        byte[] salt = RandomNumberGenerator.GetBytes(SaltSize);
        return $"$argon2id$v=19$m={MemoryKiB},t={Passes},p=1${Encode(salt)}${Encode(Derive(password, salt, MemoryKiB, Passes, HashSize))}";
    }

    private static bool Matches(string password, string stored)
    {
        string[] part = stored.Split('$'); // "", argon2id, v=19, m=..,t=..,p=1, sal, hash
        if (part.Length != 6 || part[1] != "argon2id" || part[2] != "v=19") throw new FormatException("Senha guardada em formato desconhecido.");
        string[] cost = part[3].Split(',');
        byte[] salt = Decode(part[4]), hash = Decode(part[5]);
        return CryptographicOperations.FixedTimeEquals(hash, Derive(password, salt, int.Parse(cost[0][2..]), int.Parse(cost[1][2..]), hash.Length));
    }

    private static byte[] Derive(string password, byte[] salt, int memory, int passes, int size) =>
        PasswordBasedKeyDerivationAlgorithm.Argon2id(new Argon2Parameters { DegreeOfParallelism = 1, MemorySize = memory, NumberOfPasses = passes })
            .DeriveBytes(Encoding.UTF8.GetBytes(password), salt, size);

    private static string Encode(byte[] b) => Convert.ToBase64String(b).TrimEnd('=');
    private static byte[] Decode(string s) => Convert.FromBase64String(s.PadRight((s.Length + 3) / 4 * 4, '='));
}

/// <summary>Pedidos demais ao mesmo tempo. Vira resposta 503.</summary>
public sealed class BusyException : Exception;
