using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Npgsql;

namespace Gehena.Persistence;

/// <summary>Aplica db/migrations em ordem, cada arquivo numa transação. Pode rodar quantas vezes for.</summary>
public static class Migrator
{
    private const long LockKey = 0x47_45_48_45_4E_41; // "GEHENA"
    private const string Prefix = "migrations/";

    public static async Task<IReadOnlyList<string>> RunAsync(string connectionString, CancellationToken cancel = default)
    {
        await using var db = new NpgsqlConnection(connectionString);
        await db.OpenAsync(cancel);
        // Duas instalações ao mesmo tempo: a segunda espera a primeira.
        await Exec(db, null, $"SELECT pg_advisory_lock({LockKey})", cancel);
        try
        {
            await Exec(db, null, """
                CREATE TABLE IF NOT EXISTS public.schema_migration(
                  name text PRIMARY KEY, sha256 text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())
                """, cancel);
            var done = new Dictionary<string, string>();
            await using (var cmd = new NpgsqlCommand("SELECT name, sha256 FROM public.schema_migration", db))
            await using (var r = await cmd.ExecuteReaderAsync(cancel))
                while (await r.ReadAsync(cancel)) done[r.GetString(0)] = r.GetString(1);

            var applied = new List<string>();
            foreach (var (name, sql) in ReadAll())
            {
                string hash = Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(sql)));
                if (done.TryGetValue(name, out string? old))
                {
                    if (old != hash) throw new InvalidOperationException($"{name} mudou depois de aplicada. Crie uma migração nova.");
                    continue;
                }
                await using var tx = await db.BeginTransactionAsync(cancel);
                await Exec(db, tx, sql, cancel);
                await using (var log = new NpgsqlCommand("INSERT INTO public.schema_migration(name, sha256) VALUES ($1, $2)", db, tx))
                {
                    log.Parameters.Add(new() { Value = name });
                    log.Parameters.Add(new() { Value = hash });
                    await log.ExecuteNonQueryAsync(cancel);
                }
                await tx.CommitAsync(cancel);
                applied.Add(name);
            }
            return applied;
        }
        finally { await Exec(db, null, $"SELECT pg_advisory_unlock({LockKey})", CancellationToken.None); }
    }

    private static IEnumerable<(string Name, string Sql)> ReadAll()
    {
        Assembly here = typeof(Migrator).Assembly;
        foreach (string res in here.GetManifestResourceNames().Where(n => n.StartsWith(Prefix)).OrderBy(n => n, StringComparer.Ordinal))
        {
            using var reader = new StreamReader(here.GetManifestResourceStream(res)!, Encoding.UTF8);
            // O Git pode trocar o fim de linha no Windows; o hash não pode mudar por isso.
            yield return (res[Prefix.Length..], reader.ReadToEnd().Replace("\r\n", "\n"));
        }
    }

    private static async Task Exec(NpgsqlConnection db, NpgsqlTransaction? tx, string sql, CancellationToken cancel)
    {
        await using var cmd = new NpgsqlCommand(sql, db, tx);
        await cmd.ExecuteNonQueryAsync(cancel);
    }
}
