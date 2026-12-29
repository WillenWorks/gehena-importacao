using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Rules;
using Npgsql;

namespace Gehena.Persistence;

public sealed record AccountRecord(Guid Id, string PasswordHash, string Status);
public sealed record CharacterRecord(Guid Id, short Slot, string Name, string ClassId, short Level, string MapId, Look Look);
public sealed record NewCharacter(string Name, string NameKey, string ClassId, int Health, int Resource, string MapId, float X, float Z, Look Look);
public enum CreateAccountResult { Created, EmailTaken, InvalidInvite }
public enum CreateCharacterResult { Created, NameTaken, NoFreeSlot }

/// <summary>O que a API precisa do banco. Usa o papel gehena_api, que não altera ouro, nível nem posição.</summary>
public sealed class PostgresAccountStore : IAsyncDisposable
{
    private const int SessionsPerAccount = 5;
    private readonly NpgsqlDataSource _db;

    public PostgresAccountStore(string connectionString) => _db = NpgsqlDataSource.Create(connectionString);

    public async Task PingAsync(CancellationToken cancel) => await Run("SELECT 1", cancel);

    public async Task<bool> IsInviteOpenAsync(string invite, CancellationToken cancel)
    {
        await using var cmd = Command("SELECT 1 FROM auth.invite WHERE code_hash = $1 AND used_at IS NULL", Secrets.HashInvite(invite));
        return await cmd.ExecuteScalarAsync(cancel) != null;
    }

    /// <param name="invite">null quando o servidor não pede convite. Só é gasto se a conta for criada.</param>
    public async Task<(CreateAccountResult Result, Guid Id)> CreateAccountAsync(string email, string passwordHash, string ageBand, string? invite, CancellationToken cancel)
    {
        await using var db = await _db.OpenConnectionAsync(cancel);
        await using var tx = await db.BeginTransactionAsync(cancel);
        byte[] code = invite is null ? Array.Empty<byte>() : Secrets.HashInvite(invite);
        if (invite != null)
        {
            // Dois cadastros com o mesmo convite: o segundo espera aqui e já o encontra usado.
            await using var take = new NpgsqlCommand("SELECT 1 FROM auth.invite WHERE code_hash = $1 AND used_at IS NULL FOR UPDATE", db, tx) { Parameters = { new() { Value = code } } };
            if (await take.ExecuteScalarAsync(cancel) is null) return (CreateAccountResult.InvalidInvite, default);
        }
        await using var insert = new NpgsqlCommand("""
            INSERT INTO auth.account(email, password_hash, age_band) VALUES ($1, $2, $3)
            ON CONFLICT (lower(email)) DO NOTHING RETURNING id
            """, db, tx) { Parameters = { new() { Value = email }, new() { Value = passwordHash }, new() { Value = ageBand } } };
        if (await insert.ExecuteScalarAsync(cancel) is not Guid id) return (CreateAccountResult.EmailTaken, default);
        if (invite != null)
        {
            await using var use = new NpgsqlCommand("UPDATE auth.invite SET used_at = now(), used_by = $2 WHERE code_hash = $1", db, tx) { Parameters = { new() { Value = code }, new() { Value = id } } };
            await use.ExecuteNonQueryAsync(cancel);
        }
        await tx.CommitAsync(cancel);
        return (CreateAccountResult.Created, id);
    }

    public async Task<AccountRecord?> FindAccountAsync(string email, CancellationToken cancel)
    {
        await using var cmd = Command("SELECT id, password_hash, status FROM auth.account WHERE lower(email) = $1 AND status <> 'deleted'", email);
        await using var r = await cmd.ExecuteReaderAsync(cancel);
        return await r.ReadAsync(cancel) ? new AccountRecord(r.GetGuid(0), r.GetString(1), r.GetString(2)) : null;
    }

    public Task UpdatePasswordHashAsync(Guid account, string hash, CancellationToken cancel) =>
        Run("UPDATE auth.account SET password_hash = $2 WHERE id = $1", cancel, account, hash);

    public async Task<string> OpenSessionAsync(Guid account, TimeSpan life, CancellationToken cancel)
    {
        string token = Secrets.Create();
        await Run("INSERT INTO auth.session(account_id, token_hash, expires_at) VALUES ($1, $2, now() + $3)", cancel, account, Secrets.Hash(token), life);
        // Fica só com as mais recentes: a tabela não cresce e sessão esquecida some.
        await Run($"""
            DELETE FROM auth.session WHERE account_id = $1 AND (expires_at <= now() OR id NOT IN (
              SELECT id FROM auth.session WHERE account_id = $1 ORDER BY created_at DESC, id DESC LIMIT {SessionsPerAccount}))
            """, cancel, account);
        return token;
    }

    /// <summary>Dono da sessão. Conta bloqueada perde o acesso na mesma hora.</summary>
    public async Task<Guid?> FindSessionAsync(string token, CancellationToken cancel)
    {
        await using var cmd = Command("""
            SELECT a.id FROM auth.session s JOIN auth.account a ON a.id = s.account_id
            WHERE s.token_hash = $1 AND s.expires_at > now() AND a.status = 'active'
            """, Secrets.Hash(token));
        return (Guid?)await cmd.ExecuteScalarAsync(cancel);
    }

    public Task CloseSessionAsync(string token, CancellationToken cancel) =>
        Run("DELETE FROM auth.session WHERE token_hash = $1", cancel, Secrets.Hash(token));

    public async Task<List<CharacterRecord>> ListCharactersAsync(Guid account, CancellationToken cancel)
    {
        await using var cmd = Command("""
            SELECT id, slot, name, class_id, level, map_id, female, skin, eyes, hair, hair_color FROM game.character
            WHERE account_id = $1 AND deleted_at IS NULL ORDER BY slot
            """, account);
        await using var r = await cmd.ExecuteReaderAsync(cancel);
        var list = new List<CharacterRecord>();
        while (await r.ReadAsync(cancel)) list.Add(new(r.GetGuid(0), r.GetInt16(1), r.GetString(2), r.GetString(3), r.GetInt16(4), r.GetString(5),
            new Look(r.GetBoolean(6), r.GetInt16(7), r.GetInt16(8), r.GetInt16(9), r.GetInt16(10))));
        return list;
    }

    public async Task<CreateCharacterResult> CreateCharacterAsync(Guid account, NewCharacter c, int limit, CancellationToken cancel)
    {
        await using var db = await _db.OpenConnectionAsync(cancel);
        await using var tx = await db.BeginTransactionAsync(cancel);
        // Dois pedidos juntos da mesma conta: o segundo espera e enxerga o que o primeiro criou.
        await using (var turn = new NpgsqlCommand("SELECT 1 FROM auth.account WHERE id = $1 FOR UPDATE", db, tx) { Parameters = { new() { Value = account } } })
            await turn.ExecuteScalarAsync(cancel);

        await using var free = new NpgsqlCommand("""
            SELECT s::smallint FROM generate_series(1, $2) s WHERE NOT EXISTS (
              SELECT 1 FROM game.character WHERE account_id = $1 AND slot = s AND deleted_at IS NULL) ORDER BY s LIMIT 1
            """, db, tx) { Parameters = { new() { Value = account }, new() { Value = limit } } };
        if (await free.ExecuteScalarAsync(cancel) is not short slot) return CreateCharacterResult.NoFreeSlot;

        await using var insert = new NpgsqlCommand("""
            INSERT INTO game.character(account_id, slot, name, name_key, class_id, hp, resource, map_id, pos_x, pos_z, female, skin, eyes, hair, hair_color)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15)
            ON CONFLICT (name_key) WHERE deleted_at IS NULL DO NOTHING
            """, db, tx);
        foreach (object v in new object[] { account, slot, c.Name, c.NameKey, c.ClassId, c.Health, c.Resource, c.MapId, c.X, c.Z, c.Look.Female, (short)c.Look.Skin, (short)c.Look.Eyes, (short)c.Look.Hair, (short)c.Look.HairColor }) insert.Parameters.Add(new() { Value = v });
        if (await insert.ExecuteNonQueryAsync(cancel) == 0) return CreateCharacterResult.NameTaken;
        await tx.CommitAsync(cancel);
        return CreateCharacterResult.Created;
    }

    /// <summary>Marca como apagado. Exige o nome, para um clique errado não custar um personagem.</summary>
    public async Task<bool> DeleteCharacterAsync(Guid account, Guid character, string nameKey, CancellationToken cancel) => await Run(
        "UPDATE game.character SET deleted_at = now() WHERE id = $2 AND account_id = $1 AND name_key = $3 AND deleted_at IS NULL",
        cancel, account, character, nameKey) == 1;

    /// <returns>null se o personagem não existe ou é de outra conta.</returns>
    public async Task<string?> CreateTicketAsync(Guid account, Guid character, TimeSpan life, CancellationToken cancel)
    {
        string ticket = Secrets.Create();
        // Só um bilhete aberto por conta: pedir outro cancela o anterior.
        await Run("DELETE FROM auth.game_ticket WHERE account_id = $1", cancel, account);
        int made = await Run("""
            INSERT INTO auth.game_ticket(ticket_hash, account_id, character_id, expires_at)
            SELECT $3, account_id, id, now() + $4 FROM game.character WHERE id = $2 AND account_id = $1 AND deleted_at IS NULL
            """, cancel, account, character, Secrets.Hash(ticket), life);
        return made == 1 ? ticket : null;
    }

    private NpgsqlCommand Command(string sql, params object[] values)
    {
        var cmd = _db.CreateCommand(sql);
        foreach (object v in values) cmd.Parameters.Add(new() { Value = v });
        return cmd;
    }

    private async Task<int> Run(string sql, CancellationToken cancel, params object[] values)
    {
        await using var cmd = Command(sql, values);
        return await cmd.ExecuteNonQueryAsync(cancel);
    }

    public ValueTask DisposeAsync() => _db.DisposeAsync();
}
