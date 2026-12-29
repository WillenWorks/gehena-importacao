using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Threading.Tasks;
using Npgsql;

namespace Gehena.Persistence;

/// <summary>Tarefas de quem administra o servidor. Usam a conexão do dono do banco, que a API e o mundo não têm.</summary>
public static class Maintenance
{
    // Sem 0, O, 1, I e L, que se confundem ao ditar.
    private const string Letters = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

    /// <summary>Cria o usuário do banco com a senha dada, ou troca a senha se ele já existe.</summary>
    /// <param name="role">Papel com as permissões, criado pelas migrações: gehena_api ou gehena_world.</param>
    public static async Task EnsureLoginAsync(string connection, string role, string password)
    {
        await using var db = new NpgsqlConnection(connection);
        await db.OpenAsync();
        // CREATE ROLE não aceita parâmetros; format() do próprio Postgres protege o nome e a senha.
        await using var write = new NpgsqlCommand("""
            SELECT format(CASE WHEN EXISTS (SELECT 1 FROM pg_roles WHERE rolname = $1 || '_login')
              THEN 'ALTER ROLE %1$I LOGIN PASSWORD %2$L' ELSE 'CREATE ROLE %1$I LOGIN PASSWORD %2$L IN ROLE %3$I' END, $1 || '_login', $2, $1)
            """, db) { Parameters = { new() { Value = role }, new() { Value = password } } };
        string sql = (string)(await write.ExecuteScalarAsync())!;
        await using var run = new NpgsqlCommand(sql, db);
        await run.ExecuteNonQueryAsync();
    }

    /// <returns>Os códigos, que só aparecem aqui: o banco guarda o hash.</returns>
    public static async Task<IReadOnlyList<string>> CreateInvitesAsync(string connection, int count, string note)
    {
        await using var db = new NpgsqlConnection(connection);
        await db.OpenAsync();
        var codes = new List<string>();
        for (int i = 0; i < count; i++)
        {
            string raw = RandomNumberGenerator.GetString(Letters, 12);
            await using var cmd = new NpgsqlCommand("INSERT INTO auth.invite(code_hash, note) VALUES ($1, $2)", db)
            { Parameters = { new() { Value = Secrets.HashInvite(raw) }, new() { Value = note } } };
            await cmd.ExecuteNonQueryAsync();
            codes.Add($"{raw[..4]}-{raw[4..8]}-{raw[8..]}");
        }
        return codes;
    }
}
