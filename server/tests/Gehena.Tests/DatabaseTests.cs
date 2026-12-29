using System;
using Gehena.Rules;
using System.Collections.Generic;
using System.Linq;
using System.Net;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Bots;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.World;
using Npgsql;

namespace Gehena.Tests;

public class DatabaseTests
{
    private static async Task Denied(string code, string connection, string sql) =>
        Assert.Equal(code, (await Assert.ThrowsAsync<PostgresException>(() => TestDb.Run(connection, sql))).SqlState);

    [Fact]
    public async Task Migracao_roda_duas_vezes_e_ao_mesmo_tempo()
    {
        await using var db = await TestDb.Create();
        await TestDb.Run(db.Owner, "DROP SCHEMA auth, game, econ, audit CASCADE; DROP TABLE public.schema_migration");
        var runs = await Task.WhenAll(Migrator.RunAsync(db.Owner), Migrator.RunAsync(db.Owner));
        Assert.Equal(7, runs.Sum(r => r.Count));
        await TestDb.Run(db.Owner, "UPDATE public.schema_migration SET sha256 = 'outro'");
        await Assert.ThrowsAsync<InvalidOperationException>(() => Migrator.RunAsync(db.Owner));
    }

    [Fact]
    public async Task Bilhete_vale_uma_vez_mesmo_com_vinte_tentativas_juntas()
    {
        await using var db = await TestDb.Create();
        await db.Ticket("abc");
        await db.Ticket("velho", "-1 seconds");
        await using var store = new PostgresWorldStore(db.As("world"));
        var all = await Task.WhenAll(Enumerable.Range(0, 20).Select(_ => store.RedeemTicketAsync("abc", default)));
        Assert.Equal("Miriam", Assert.Single(all, r => r != null)!.Name);
        Assert.Null(await store.RedeemTicketAsync("velho", default));
        Assert.Null(await store.RedeemTicketAsync("nunca existiu", default));
    }

    [Fact]
    public async Task Silenciar_vale_para_a_conta_toda_sem_revelar_os_outros_personagens()
    {
        await using var db = await TestDb.Create();
        var other = Guid.NewGuid();
        foreach (var (slot, name) in new[] { (1, "Chato"), (2, "Disfarce") })
            await TestDb.Run(db.Owner, $"INSERT INTO game.character(account_id, slot, name, name_key, class_id, hp, resource, map_id, pos_x, pos_z) VALUES ('{other}', {slot}, '{name}', '{name.ToLowerInvariant()}', 'aprendiz', 1, 0, 'x', 0, 0)");
        await using var store = new PostgresWorldStore(db.As("world"));
        Assert.Equal(MuteChange.Yourself, await store.SetMuteAsync(db.Account, "miriam", true, default));
        Assert.Equal(MuteChange.NotFound, await store.SetMuteAsync(db.Account, "ninguem", true, default));
        for (int i = 0; i < 2; i++) Assert.Equal(MuteChange.Done, await store.SetMuteAsync(db.Account, "chato", true, default));
        Assert.Equal(new MutedPlayer(other, "Chato"), Assert.Single(await store.ListMutedAsync(db.Account, default)));

        // O personagem some, mas a pessoa continua silenciada
        await TestDb.Run(db.Owner, "UPDATE game.character SET deleted_at = now() WHERE name = 'Chato'");
        await db.Ticket("abc");
        Assert.Equal(other, Assert.Single((await store.RedeemTicketAsync("abc", default))!.Muted).AccountId);
        // Silenciar o segundo responde igual a qualquer outro nome, e desfazer um não desfaz o outro
        Assert.Equal(MuteChange.Done, await store.SetMuteAsync(db.Account, "disfarce", true, default));
        Assert.Equal(MuteChange.Done, await store.SetMuteAsync(db.Account, "chato", false, default));
        Assert.Equal("Disfarce", Assert.Single(await store.ListMutedAsync(db.Account, default)).Name);

        await TestDb.Run(db.Owner, $"INSERT INTO game.mute SELECT '{db.Account}', gen_random_uuid(), 'n' || i, 'N' FROM generate_series(1, 199) i");
        await TestDb.Run(db.Owner, $"INSERT INTO game.character(account_id, slot, name, name_key, class_id, hp, resource, map_id, pos_x, pos_z) VALUES (gen_random_uuid(), 1, 'Outro', 'outro', 'aprendiz', 1, 0, 'x', 0, 0)");
        Assert.Equal(MuteChange.Full, await store.SetMuteAsync(db.Account, "outro", true, default));
    }

    [Fact]
    public async Task Progresso_vai_e_volta_do_banco_e_a_classe_nova_troca_as_habilidades()
    {
        await using var db = await TestDb.Create();
        await db.Ticket("abc"); await db.Ticket("def"); await db.Ticket("ghi");
        await using var store = new PostgresWorldStore(db.As("world"));
        var p = (await store.RedeemTicketAsync("abc", default))!;
        Assert.Equal(("aprendiz", 1, 0L, 100, 50, 0), (p.Progress.ClassId, p.Progress.Level, p.Progress.Xp, p.Health, p.Progress.Resource, p.Progress.Skills.Count));

        var a = new Attributes { Strength = 6, Agility = 7, Dexterity = 8, Vitality = 9, Intellect = 10, Faith = 11 };
        var first = new Progress("aprendiz", 10, 123, a, new Dictionary<string, int> { ["golpe_forte"] = 1, ["primeiros_socorros"] = 1 }, 12);
        // Alguém que não existe no mesmo lote não pode impedir os outros de serem salvos.
        await store.SaveAsync(new[] { new PlayerSave(p.CharacterId, p.MapId, 1, 2, 0, first), new PlayerSave(Guid.NewGuid(), "x", 0, 0, 1, first) }, default);
        var back = (await store.RedeemTicketAsync("def", default))!;
        Assert.Equal((0, 1f, 2f), (back.Health, back.X, back.Z));
        Assert.Equal(first with { Skills = back.Progress.Skills, Items = back.Progress.Items }, back.Progress);
        Assert.Equal(first.Skills.OrderBy(s => s.Key), back.Progress.Skills.OrderBy(s => s.Key));

        var second = first with { ClassId = "mago", Skills = new Dictionary<string, int> { ["fogo"] = 3, ["agua"] = 1, ["raio"] = 5 }, ClassLevel = 7, ClassXp = 4321 };
        await store.SaveAsync(new[] { new PlayerSave(p.CharacterId, p.MapId, 1, 2, 50, second) }, default);
        await store.SaveAsync(new[] { new PlayerSave(p.CharacterId, p.MapId, 1, 2, 50, second) }, default);
        var mage = (await store.RedeemTicketAsync("ghi", default))!;
        Assert.Equal(("mago", 7, 4321L), (mage.Progress.ClassId, mage.Progress.ClassLevel, mage.Progress.ClassXp));
        Assert.Equal(second.Skills.OrderBy(s => s.Key), mage.Progress.Skills.OrderBy(s => s.Key));
    }

    [Fact]
    public async Task Itens_trocam_de_lugar_somem_e_voltam_iguais_do_banco()
    {
        await using var db = await TestDb.Create();
        await using var store = new PostgresWorldStore(db.As("world"));
        int n = 0;
        async Task<IReadOnlyList<ItemSave>> Back(params ItemSave[] items)
        {
            var progress = Progress.New("arqueiro") with { Items = items, Resource = 1 };
            await store.SaveAsync(new[] { new PlayerSave(db.Character, "x", 1, 2, 50, progress), new PlayerSave(Guid.NewGuid(), "x", 0, 0, 1, progress with { Items = new[] { new ItemSave(Guid.NewGuid(), "arco", true, 0, 1) } }) }, default);
            await db.Ticket("t" + ++n);
            return (await store.RedeemTicketAsync("t" + n, default))!.Progress.Items;
        }
        ItemSave bow = new(Guid.CreateVersion7(), "arco", true, 0, 1), knife = new(Guid.CreateVersion7(), "mateira", false, 0, 1), arrows = new(Guid.CreateVersion7(), "flecha", false, 1, 300);
        Assert.Equal(new[] { knife, arrows, bow }, await Back(bow, knife, arrows));
        // A troca passa os dois pelos mesmos lugares, no mesmo comando
        ItemSave off = bow with { Worn = false }, on = knife with { Worn = true }, fewer = arrows with { Quantity = 12 };
        Assert.Equal(new[] { off, fewer, on }, await Back(off, on, fewer));
        ItemSave first = fewer with { Slot = 0 }, second = off with { Slot = 1 };
        Assert.Equal(new[] { first, second, on }, await Back(on, first, second));
        // Refino e o que está no depósito não são tocados; o que acabou some
        await TestDb.Run(db.Owner, $"UPDATE game.item_instance SET refine = 3 WHERE id = '{knife.Id}'; INSERT INTO game.item_instance(template_id, owner_id, container, slot, quantity) VALUES ('cetro', '{db.Character}', 'stash', 0, 1)");
        Assert.Equal(new[] { second, on }, await Back(on, second));
        Assert.Equal("3 2", await TestDb.One(db.Owner, $"SELECT max(refine) || ' ' || count(*) FILTER (WHERE template_id <> 'arco') FROM game.item_instance"));
        // Ninguém pega o item de outro só por saber o número dele
        var other = (Guid)(await TestDb.One(db.Owner, "INSERT INTO game.character(account_id, slot, name, name_key, class_id, hp, resource, map_id, pos_x, pos_z) VALUES (gen_random_uuid(), 1, 'Outro', 'outro', 'aprendiz', 1, 0, 'x', 0, 0) RETURNING id"))!;
        await store.SaveAsync(new[] { new PlayerSave(other, "x", 0, 0, 1, Progress.New("arqueiro") with { Items = new[] { on with { Quantity = 9 } }, Resource = 1 }) }, default);
        Assert.Equal(new[] { second, on }, await Back(on, second));
    }

    [Fact]
    public async Task Cada_papel_so_faz_o_que_precisa()
    {
        await using var db = await TestDb.Create();
        const string denied = "42501";
        await Denied(denied, db.As("world"), "SELECT password_hash FROM auth.account");
        await Denied(denied, db.As("world"), "DELETE FROM econ.entry");
        await Denied(denied, db.As("world"), "UPDATE econ.entry SET gold_delta = 0");
        await Denied(denied, db.As("api"), "UPDATE game.character SET gold = 999999");
        await Denied(denied, db.As("api"), "UPDATE game.character SET pos_x = 1");
        await Denied(denied, db.As("api"), "DELETE FROM game.character");
        await Denied(denied, db.As("api"), "SELECT * FROM econ.entry");
        await Denied("23514", db.As("world"), "UPDATE game.character SET gold = -1");
    }

    [Fact]
    public async Task Entrar_andar_sair_e_reabrir_o_servidor_mantem_o_lugar()
    {
        await using var db = await TestDb.Create();
        var cert = OwnCertificate.Create();
        var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30)).Token;
        float x = 0;
        for (int round = 0; round < 2; round++)
        {
            await using var store = new PostgresWorldStore(db.As("world"));
            await using var server = new WorldServer(new WorldOptions(new IPEndPoint(IPAddress.Loopback, 0), cert), store, RulesTests.Content());
            server.Start();
            await db.Ticket("volta" + round);
            await using var b = await BotClient.ConnectAsync("127.0.0.1", server.Address.Port, OwnCertificate.Fingerprint(cert), limit);
            Assert.True(await b.EnterAsync("volta" + round, limit));
            if (round == 1) { Assert.Equal(22.5f, b.Welcome!.X, 2); x = b.Welcome.X; }
            else
            {
                Assert.Equal(28.5f, b.Welcome!.X, 2);
                await b.SendAsync(Gehena.Protocol.MessageType.MoveTo, new Gehena.Protocol.MoveTo { X = 22.5f, Z = 19.5f }, limit);
                await b.ReadUntilAsync(() => b.States.TryGetValue(b.Welcome.YourId, out var s) && s.Xcm == 2250, limit);
            }
            Assert.True(await server.StopAsync());
        }
        Assert.Equal(22.5f, x, 2);
    }
}
