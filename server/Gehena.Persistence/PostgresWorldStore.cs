using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Rules;
using Npgsql;

namespace Gehena.Persistence;

public sealed class PostgresWorldStore : IWorldStore, IAsyncDisposable
{
    private const int MaxMuted = 200;
    private readonly NpgsqlDataSource _db;

    public PostgresWorldStore(string connectionString) => _db = NpgsqlDataSource.Create(connectionString);

    public async Task<PlayerRecord?> RedeemTicketAsync(string ticket, CancellationToken cancel)
    {
        // Um comando só: duas conexões com o mesmo bilhete nunca passam juntas.
        await using var cmd = _db.CreateCommand("""
            WITH used AS (
              UPDATE auth.game_ticket SET used_at = now()
              WHERE ticket_hash = $1 AND used_at IS NULL AND expires_at > now()
              RETURNING account_id, character_id)
            SELECT c.account_id, c.id, c.name, c.map_id, c.pos_x, c.pos_z, c.hp, c.class_id, c.level, c.xp, c.resource,
              c.strength, c.agility, c.dexterity, c.vitality, c.intellect, c.faith,
              ARRAY(SELECT s.skill_id FROM game.character_skill s WHERE s.character_id = c.id ORDER BY s.skill_id),
              ARRAY(SELECT s.level FROM game.character_skill s WHERE s.character_id = c.id ORDER BY s.skill_id),
              c.class_level, c.class_xp, c.female, c.skin, c.eyes, c.hair, c.hair_color
            FROM used JOIN game.character c ON c.id = used.character_id AND c.account_id = used.account_id
            WHERE c.deleted_at IS NULL
            """);
        cmd.Parameters.Add(new() { Value = Secrets.Hash(ticket) });
        PlayerRecord player;
        await using (var r = await cmd.ExecuteReaderAsync(cancel))
        {
            if (!await r.ReadAsync(cancel)) return null;
            var attributes = new Attributes { Strength = r.GetInt16(11), Agility = r.GetInt16(12), Dexterity = r.GetInt16(13), Vitality = r.GetInt16(14), Intellect = r.GetInt16(15), Faith = r.GetInt16(16) };
            var skills = r.GetFieldValue<string[]>(17).Zip(r.GetFieldValue<short[]>(18)).ToDictionary(s => s.First, s => (int)s.Second);
            player = new PlayerRecord(r.GetGuid(0), r.GetGuid(1), r.GetString(2), r.GetString(3), r.GetFloat(4), r.GetFloat(5), r.GetInt32(6),
                new Progress(r.GetString(7), r.GetInt16(8), r.GetInt64(9), attributes, skills, r.GetInt32(10), r.GetInt16(19), r.GetInt64(20)))
                { Look = new Look(r.GetBoolean(21), r.GetInt16(22), r.GetInt16(23), r.GetInt16(24), r.GetInt16(25)) };
        }
        return player with { Muted = await ListMutedAsync(player.AccountId, cancel), Progress = player.Progress with { Items = await ListItemsAsync(player.CharacterId, cancel) } };
    }

    private async Task<IReadOnlyList<ItemSave>> ListItemsAsync(Guid character, CancellationToken cancel)
    {
        await using var cmd = _db.CreateCommand("SELECT id, template_id, container = 'equip', slot, quantity FROM game.item_instance WHERE owner_id = $1 AND container IN ('bag', 'equip') ORDER BY container, slot");
        cmd.Parameters.Add(new() { Value = character });
        await using var r = await cmd.ExecuteReaderAsync(cancel);
        var list = new List<ItemSave>();
        while (await r.ReadAsync(cancel)) list.Add(new ItemSave(r.GetGuid(0), r.GetString(1), r.GetBoolean(2), r.GetInt16(3), r.GetInt32(4)));
        return list;
    }

    public async Task<IReadOnlyList<MutedPlayer>> ListMutedAsync(Guid account, CancellationToken cancel)
    {
        await using var cmd = _db.CreateCommand("SELECT muted_account_id, muted_name FROM game.mute WHERE account_id = $1 ORDER BY muted_name_key");
        cmd.Parameters.Add(new() { Value = account });
        await using var r = await cmd.ExecuteReaderAsync(cancel);
        var list = new List<MutedPlayer>();
        while (await r.ReadAsync(cancel)) list.Add(new MutedPlayer(r.GetGuid(0), r.GetString(1)));
        return list;
    }

    public async Task<MuteChange> SetMuteAsync(Guid account, string nameKey, bool on, CancellationToken cancel)
    {
        if (!on)
        {
            await using var delete = _db.CreateCommand("DELETE FROM game.mute WHERE account_id = $1 AND muted_name_key = $2");
            delete.Parameters.Add(new() { Value = account });
            delete.Parameters.Add(new() { Value = nameKey });
            return await delete.ExecuteNonQueryAsync(cancel) > 0 ? MuteChange.Done : MuteChange.NotFound;
        }
        await using var cmd = _db.CreateCommand($"""
            WITH who AS (SELECT account_id, name_key, name FROM game.character WHERE name_key = $2 AND deleted_at IS NULL),
            used AS (SELECT count(*) AS n FROM game.mute WHERE account_id = $1),
            made AS (
              INSERT INTO game.mute(account_id, muted_account_id, muted_name_key, muted_name)
              SELECT $1, who.account_id, who.name_key, who.name FROM who, used WHERE who.account_id <> $1 AND used.n < {MaxMuted}
              ON CONFLICT DO NOTHING)
            SELECT who.account_id = $1, used.n >= {MaxMuted} FROM who, used
            """);
        cmd.Parameters.Add(new() { Value = account });
        cmd.Parameters.Add(new() { Value = nameKey });
        await using var r = await cmd.ExecuteReaderAsync(cancel);
        if (!await r.ReadAsync(cancel)) return MuteChange.NotFound;
        return r.GetBoolean(0) ? MuteChange.Yourself : r.GetBoolean(1) ? MuteChange.Full : MuteChange.Done;
    }

    public async Task SaveAsync(IReadOnlyCollection<PlayerSave> players, CancellationToken cancel)
    {
        if (players.Count == 0) return;
        T[] All<T>(Func<PlayerSave, T> pick) => players.Select(pick).ToArray();
        short[] Attribute(Func<Attributes, int> pick) => players.Select(p => (short)pick(p.Progress.Attributes)).ToArray();
        var skills = players.SelectMany(p => p.Progress.Skills.Select(s => (p.CharacterId, s.Key, Level: (short)s.Value))).ToArray();

        // Os comandos de um lote valem todos ou nenhum: nunca fica a classe nova com as habilidades da antiga.
        await using var batch = _db.CreateBatch();
        void Add(string sql, params object[] values)
        {
            var c = new NpgsqlBatchCommand(sql);
            foreach (object v in values) c.Parameters.Add(new() { Value = v });
            batch.BatchCommands.Add(c);
        }
        Add("""
            UPDATE game.character c
            SET map_id = v.map_id, pos_x = v.x, pos_z = v.z, hp = v.hp, class_id = v.class_id, level = v.level, xp = v.xp, resource = v.resource,
              strength = v.strength, agility = v.agility, dexterity = v.dexterity, vitality = v.vitality, intellect = v.intellect, faith = v.faith,
              class_level = v.class_level, class_xp = v.class_xp,
              version = c.version + 1, saved_at = now()
            FROM unnest($1::uuid[], $2::text[], $3::real[], $4::real[], $5::int[], $6::text[], $7::smallint[], $8::bigint[], $9::int[],
              $10::smallint[], $11::smallint[], $12::smallint[], $13::smallint[], $14::smallint[], $15::smallint[],
              $16::smallint[], $17::bigint[])
              v(id, map_id, x, z, hp, class_id, level, xp, resource, strength, agility, dexterity, vitality, intellect, faith, class_level, class_xp)
            WHERE c.id = v.id
            """,
            All(p => p.CharacterId), All(p => p.MapId), All(p => p.X), All(p => p.Z), All(p => p.Health), All(p => p.Progress.ClassId), All(p => (short)p.Progress.Level),
            All(p => p.Progress.Xp), All(p => p.Progress.Resource), Attribute(a => a.Strength), Attribute(a => a.Agility), Attribute(a => a.Dexterity), Attribute(a => a.Vitality),
            Attribute(a => a.Intellect), Attribute(a => a.Faith),
            All(p => (short)p.Progress.ClassLevel), All(p => p.Progress.ClassXp));
        Guid[] owners = skills.Select(s => s.CharacterId).ToArray(); string[] ids = skills.Select(s => s.Key).ToArray();
        Add("""
            DELETE FROM game.character_skill s WHERE s.character_id = ANY($1)
              AND NOT EXISTS (SELECT FROM unnest($2::uuid[], $3::text[]) v(id, skill) WHERE v.id = s.character_id AND v.skill = s.skill_id)
            """, All(p => p.CharacterId), owners, ids);
        Add("""
            INSERT INTO game.character_skill AS s (character_id, skill_id, level)
            SELECT v.id, v.skill, v.level FROM unnest($1::uuid[], $2::text[], $3::smallint[]) v(id, skill, level) JOIN game.character c ON c.id = v.id
            ON CONFLICT (character_id, skill_id) DO UPDATE SET level = excluded.level WHERE s.level <> excluded.level
            """, owners, ids, skills.Select(s => s.Level).ToArray());
        var items = players.SelectMany(p => p.Progress.Items.Select(i => (p.CharacterId, Item: i))).ToArray();
        // O que está no correio, no depósito ou à venda não é do mundo mexer.
        Add("DELETE FROM game.item_instance WHERE owner_id = ANY($1) AND container IN ('bag', 'equip') AND id <> ALL($2)", All(p => p.CharacterId), items.Select(i => i.Item.Id).ToArray());
        // Num comando só: a troca de dois itens de lugar é conferida no fim, e não no meio.
        Add("""
            INSERT INTO game.item_instance AS i (id, owner_id, template_id, container, slot, quantity)
            SELECT v.id, v.owner, v.template, CASE WHEN v.worn THEN 'equip' ELSE 'bag' END, v.slot, v.quantity
            FROM unnest($1::uuid[], $2::uuid[], $3::text[], $4::boolean[], $5::smallint[], $6::int[]) v(id, owner, template, worn, slot, quantity) JOIN game.character c ON c.id = v.owner
            ON CONFLICT (id) DO UPDATE SET container = excluded.container, slot = excluded.slot, quantity = excluded.quantity
            WHERE i.owner_id = excluded.owner_id AND (i.container, i.slot, i.quantity) IS DISTINCT FROM (excluded.container, excluded.slot, excluded.quantity)
            """, items.Select(i => i.Item.Id).ToArray(), items.Select(i => i.CharacterId).ToArray(), items.Select(i => i.Item.Template).ToArray(),
            items.Select(i => i.Item.Worn).ToArray(), items.Select(i => (short)i.Item.Slot).ToArray(), items.Select(i => i.Item.Quantity).ToArray());
        await batch.ExecuteNonQueryAsync(cancel);
    }

    public ValueTask DisposeAsync() => _db.DisposeAsync();
}
