using System;
using System.Collections.Generic;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Api;
using Gehena.Bots;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;
using Microsoft.AspNetCore.Builder;

namespace Gehena.Tests;

/// <summary>API de verdade, HTTPS de verdade, com o papel limitado do banco (gehena_api).</summary>
public class ApiTests
{
    private const string Good = "oliveiras no sal";
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { IncludeFields = true };

    private static readonly WorldAddress World = new("mundo.exemplo.test", 7788, MakePrint());
    private static string MakePrint() { string f = System.IO.Path.GetTempFileName(); System.IO.File.WriteAllText(f, "ABC123\n"); return f; }

    private sealed class Api : IAsyncDisposable
    {
        public required TestDb Db;
        public required PostgresAccountStore Store;
        public required WebApplication App;
        public readonly System.Security.Cryptography.X509Certificates.X509Certificate2 Cert = OwnCertificate.Create();
        public required HttpClient Http;

        public static async Task<Api> Start(Func<ApiOptions, ApiOptions>? change = null, bool https = true)
        {
            var db = await TestDb.Create(player: false);
            var store = new PostgresAccountStore(db.As("api"));
            var cert = OwnCertificate.Create();
            var options = new ApiOptions(new IPEndPoint(IPAddress.Loopback, 0), World) { Certificate = https ? cert : null, RequestsPerMinute = 10_000, LoginsPerMinute = 10_000, NewAccountsPerHour = 10_000 };
            var app = ApiServer.Build(change?.Invoke(options) ?? options, store, RulesTests.Content());
            await app.StartAsync();
            string print = OwnCertificate.Fingerprint(cert);
            var http = new HttpClient(new HttpClientHandler { ServerCertificateCustomValidationCallback = (_, c, _, _) => c != null && OwnCertificate.Fingerprint(c) == print })
            { BaseAddress = new Uri(app.Urls.First()), Timeout = TimeSpan.FromSeconds(20) };
            return new Api { Db = db, Store = store, App = app, Http = http };
        }

        public async Task<(int Status, T Body)> Send<T>(HttpMethod method, string path, object? body = null, string? token = null, string? forwarded = null) where T : new()
        {
            using var q = new HttpRequestMessage(method, "/v1" + path);
            if (body != null) q.Content = JsonContent.Create(body, body.GetType(), options: Json);
            if (token != null) q.Headers.Authorization = new AuthenticationHeaderValue("Bearer", token);
            if (forwarded != null) q.Headers.Add("X-Forwarded-For", forwarded);
            using var r = await Http.SendAsync(q);
            string text = await r.Content.ReadAsStringAsync();
            return ((int)r.StatusCode, text.Length == 0 ? new T() : JsonSerializer.Deserialize<T>(text, Json)!);
        }

        public async Task<(int Status, string Message)> Fails(HttpMethod method, string path, object? body = null, string? token = null)
        {
            var (status, error) = await Send<ApiError>(method, path, body, token);
            return (status, error.message);
        }

        public async Task<string> Register(string email = "ana@exemplo.test")
        {
            var (status, s) = await Send<SessionResponse>(HttpMethod.Post, "/accounts", new RegisterRequest { email = email, password = Good, birthDate = "1990-05-01" });
            Assert.Equal(201, status);
            return s.token;
        }

        public async Task<CharacterSummary[]> Characters(string token) => (await Send<CharacterList>(HttpMethod.Get, "/characters", token: token)).Body.characters;

        public async Task<int> Create(string token, string name, Look? look = null)
        {
            var l = look ?? Look.Default;
            var ask = new NewCharacterRequest { name = name, female = l.Female, skin = l.Skin, eyes = l.Eyes, hair = l.Hair, hairColor = l.HairColor };
            return (await Send<ApiError>(HttpMethod.Post, "/characters", ask, token)).Status;
        }

        public async ValueTask DisposeAsync()
        {
            Http.Dispose();
            await App.DisposeAsync();
            await Store.DisposeAsync();
            await Db.DisposeAsync();
        }
    }

    [Fact]
    public async Task Da_conta_nova_ate_andar_sair_e_voltar_no_mesmo_lugar()
    {
        await using var api = await Api.Start();
        await api.Register();
        // Entra de novo com outra grafia do mesmo e-mail
        var (status, session) = await api.Send<SessionResponse>(HttpMethod.Post, "/sessions", new LoginRequest { email = " ANA@Exemplo.test ", password = Good });
        Assert.Equal(200, status);
        Assert.Equal(201, await api.Create(session.token, "mIRIAM"));
        var c = Assert.Single(await api.Characters(session.token));
        Assert.Equal(("Miriam", "Aprendiz", 1, 1, "Pátio dos Aprendizes"), (c.name, c.className, c.level, c.slot, c.mapName));

        await using var store = new PostgresWorldStore(api.Db.As("world"));
        var cert = OwnCertificate.Create();
        var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30)).Token;
        for (int round = 0; round < 2; round++)
        {
            await using var world = new WorldServer(new WorldOptions(new IPEndPoint(IPAddress.Loopback, 0), cert), store, RulesTests.Content());
            world.Start();
            string ticket = (await api.Send<TicketResponse>(HttpMethod.Post, $"/characters/{c.id}/ticket", token: session.token)).Body.ticket;
            await using var b = await BotClient.ConnectAsync("127.0.0.1", world.Address.Port, OwnCertificate.Fingerprint(cert), limit);
            Assert.True(await b.EnterAsync(ticket, limit));
            Assert.Equal("Miriam", b.Welcome!.Name);
            if (round == 1) Assert.Equal((22.5f, 19.5f), (MathF.Round(b.Welcome.X, 2), MathF.Round(b.Welcome.Z, 2)));
            else
            {
                await b.SendAsync(MessageType.MoveTo, new MoveTo { X = 22.5f, Z = 19.5f }, limit);
                await b.ReadUntilAsync(() => b.States.TryGetValue(b.Welcome.YourId, out var s) && s is { Xcm: 2250, Zcm: 1950 }, limit);
            }
            // O mesmo bilhete não serve de novo
            await using var again = await BotClient.ConnectAsync("127.0.0.1", world.Address.Port, OwnCertificate.Fingerprint(cert), limit);
            Assert.False(await again.EnterAsync(ticket, limit));
            Assert.True(await world.StopAsync());
        }
    }

    [Fact]
    public async Task Convite_vale_uma_vez_e_so_e_gasto_se_a_conta_nasce()
    {
        await using var api = await Api.Start(o => o with { InviteOnly = true });
        Assert.True((await api.Send<ApiStatus>(HttpMethod.Get, "/status")).Body.inviteRequired);
        var codes = await Maintenance.CreateInvitesAsync(api.Db.Owner, 2, "teste");
        Task<(int Status, ApiError Body)> Try(string email, string? invite) => api.Send<ApiError>(HttpMethod.Post, "/accounts",
            new RegisterRequest { email = email, password = Good, birthDate = "1990-05-01", invite = invite! });

        foreach (string? wrong in new[] { null, "", "AAAA-BBBB-CCCC", new string('A', 5000) })
            Assert.Equal((403, "convite"), await Try("ana@exemplo.test", wrong) is var (s, b) ? (s, b.code) : default);
        Assert.Equal(201, (await Try("ana@exemplo.test", codes[0].ToLowerInvariant().Replace('-', ' '))).Status);
        Assert.Equal("convite", (await Try("bia@exemplo.test", codes[0])).Body.code);
        // E-mail repetido não gasta o convite; sem convite, nem se descobre que o e-mail existe
        Assert.Equal("email", (await Try("ana@exemplo.test", codes[1])).Body.code);
        Assert.Equal("convite", (await Try("ana@exemplo.test", codes[0])).Body.code);
        // Dez pessoas ao mesmo tempo com o mesmo convite: entra uma
        var rush = await Task.WhenAll(Enumerable.Range(0, 10).Select(i => Try($"p{i}@exemplo.test", codes[1])));
        Assert.Equal(1, rush.Count(r => r.Status == 201));
        Assert.Equal(9, rush.Count(r => r.Body.code == "convite"));
        // A API não consegue fabricar convites
        var denied = await Assert.ThrowsAsync<Npgsql.PostgresException>(() => Maintenance.CreateInvitesAsync(api.Db.As("api"), 1, ""));
        Assert.Equal("42501", denied.SqlState);
    }

    [Fact]
    public async Task Bilhete_diz_onde_fica_o_mundo_e_mundo_fechado_avisa()
    {
        await using var api = await Api.Start();
        string token = await api.Register();
        Assert.Equal(201, await api.Create(token, "Miriam"));
        string path = $"/characters/{(await api.Characters(token))[0].id}/ticket";
        var t = (await api.Send<TicketResponse>(HttpMethod.Post, path, token: token)).Body;
        Assert.Equal(("mundo.exemplo.test", 7788, "ABC123"), (t.worldHost, t.worldPort, t.worldFingerprint));

        await using var closed = await Api.Start(o => o with { World = World with { FingerprintFile = "nao-existe" } });
        token = await closed.Register();
        Assert.Equal(201, await closed.Create(token, "Miriam"));
        path = $"/characters/{(await closed.Characters(token))[0].id}/ticket";
        Assert.Equal((503, "mundo"), await closed.Send<ApiError>(HttpMethod.Post, path, token: token) is var (s, b) ? (s, b.code) : default);
    }

    [Fact]
    public async Task Uma_conta_joga_com_um_personagem_por_vez()
    {
        await using var api = await Api.Start();
        string token = await api.Register();
        Assert.Equal(201, await api.Create(token, "Miriam"));
        Assert.Equal(201, await api.Create(token, "Tamar"));
        var ids = (await api.Characters(token)).Select(c => c.id).ToArray();
        await using var store = new PostgresWorldStore(api.Db.As("world"));
        var cert = OwnCertificate.Create();
        var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30)).Token;
        await using var world = new WorldServer(new WorldOptions(new IPEndPoint(IPAddress.Loopback, 0), cert), store, RulesTests.Content());
        world.Start();
        async Task<BotClient> Enter(string id)
        {
            string ticket = (await api.Send<TicketResponse>(HttpMethod.Post, $"/characters/{id}/ticket", token: token)).Body.ticket;
            var b = await BotClient.ConnectAsync("127.0.0.1", world.Address.Port, OwnCertificate.Fingerprint(cert), limit);
            Assert.True(await b.EnterAsync(ticket, limit));
            return b;
        }
        await using var one = await Enter(ids[0]);
        await using var two = await Enter(ids[1]);
        while (await one.ReadOneAsync(limit)) { }
        Assert.Equal(RefusalReason.Replaced, one.Refusal);
        await two.ReadUntilAsync(() => two.Snapshots > 3, limit);
        Assert.Single(two.People);
    }

    [Fact]
    public async Task Cadastro_recusa_dados_ruins_menor_de_idade_e_email_repetido()
    {
        await using var api = await Api.Start();
        async Task<int> Try(string? email, string? password, string? birth) =>
            (await api.Fails(HttpMethod.Post, "/accounts", new { email, password, birthDate = birth })).Status;
        Assert.Equal(400, await Try("sem-arroba", Good, "1990-05-01"));
        Assert.Equal(400, await Try("a@b.co", "1234567890", "1990-05-01"));
        Assert.Equal(400, await Try(null, null, null));
        foreach (string bad in new[] { "01/05/1990", "1990-02-30", "2999-01-01", "0001-01-01" }) Assert.Equal(400, await Try("a@b.co", Good, bad));
        Assert.Equal(403, await Try("a@b.co", Good, DateTime.UtcNow.AddYears(-18).AddDays(2).ToString("yyyy-MM-dd")));
        await api.Register("a@b.co");
        Assert.Equal(409, await Try("A@B.CO", Good, "1990-05-01"));
        Assert.Equal(1L, await TestDb.One(api.Db.Owner, "SELECT count(*) FROM auth.account"));
        // Só o resumo da senha chega ao banco
        Assert.StartsWith("$argon2id$", (string)(await TestDb.One(api.Db.Owner, "SELECT password_hash FROM auth.account"))!);
    }

    [Fact]
    public async Task Email_ou_senha_errados_dao_a_mesma_resposta_e_travam_depois_de_cinco()
    {
        await using var api = await Api.Start();
        await api.Register();
        var known = await api.Fails(HttpMethod.Post, "/sessions", new LoginRequest { email = "ana@exemplo.test", password = "outra senha qualquer" });
        var unknown = await api.Fails(HttpMethod.Post, "/sessions", new LoginRequest { email = "ninguem@exemplo.test", password = "outra senha qualquer" });
        Assert.Equal(401, known.Status);
        Assert.Equal(known, unknown);
        // Vinte ao mesmo tempo: só as quatro que restam chegam a conferir a senha
        var burst = await Task.WhenAll(Enumerable.Range(0, 20).Select(_ => api.Fails(HttpMethod.Post, "/sessions", new LoginRequest { email = "ana@exemplo.test", password = "chute" })));
        Assert.Equal((4, 16), (burst.Count(b => b.Status == 401), burst.Count(b => b.Status == 429)));
        Assert.Equal(429, (await api.Fails(HttpMethod.Post, "/sessions", new LoginRequest { email = "ana@exemplo.test", password = Good })).Status);
    }

    [Fact]
    public async Task Sair_expirar_ou_bloquear_encerra_a_sessao()
    {
        await using var api = await Api.Start();
        string token = await api.Register();
        Assert.Equal(204, (await api.Fails(HttpMethod.Delete, "/sessions", token: token)).Status);
        foreach (string? t in new[] { null, "", "x", token, new string('a', 5000) })
            Assert.Equal(401, (await api.Fails(HttpMethod.Get, "/characters", token: t)).Status);

        var login = new LoginRequest { email = "ana@exemplo.test", password = Good };
        token = (await api.Send<SessionResponse>(HttpMethod.Post, "/sessions", login)).Body.token;
        await TestDb.Run(api.Db.Owner, "UPDATE auth.session SET expires_at = now()");
        Assert.Equal(401, (await api.Fails(HttpMethod.Get, "/characters", token: token)).Status);

        token = (await api.Send<SessionResponse>(HttpMethod.Post, "/sessions", login)).Body.token;
        await TestDb.Run(api.Db.Owner, "UPDATE auth.account SET status = 'banned'");
        Assert.Equal(401, (await api.Fails(HttpMethod.Get, "/characters", token: token)).Status);
        Assert.Equal(403, (await api.Fails(HttpMethod.Post, "/sessions", login)).Status);
        await TestDb.Run(api.Db.Owner, "UPDATE auth.account SET status = 'active'");
        for (int i = 0; i < 8; i++) await api.Send<SessionResponse>(HttpMethod.Post, "/sessions", login);
        Assert.Equal(5L, await TestDb.One(api.Db.Owner, "SELECT count(*) FROM auth.session"));
    }

    [Fact]
    public async Task Nome_unico_e_limite_de_quatro_mesmo_com_pedidos_juntos()
    {
        await using var api = await Api.Start();
        string ana = await api.Register(), bia = await api.Register("bia@exemplo.test");
        // Duas contas disputam o mesmo nome, com e sem acento
        var race = await Task.WhenAll(Enumerable.Range(0, 10).Select(i => api.Create(i % 2 == 0 ? ana : bia, i % 2 == 0 ? "João" : "JOAO")));
        Assert.Equal((1, 9), (race.Count(s => s == 201), race.Count(s => s == 409)));
        var names = new[] { "Abel", "Caim", "Sete", "Enos", "Lameque", "Tubal", "Jabal", "Naama" };
        await Task.WhenAll(names.Select(n => api.Create(bia, n)));
        var list = await api.Characters(bia);
        Assert.Equal(new[] { 1, 2, 3, 4 }, list.Select(c => c.slot));
        Assert.Equal(409, await api.Create(bia, "Raquel"));
        Assert.Equal(409, await api.Create(ana, "Deus"));
        Assert.Equal(400, await api.Create(ana, "a'; DROP"));
    }

    [Fact]
    public async Task Aparencia_escolhida_na_criacao_chega_ao_mundo_e_a_inventada_e_recusada()
    {
        await using var api = await Api.Start();
        string ana = await api.Register();
        var look = new Look(true, 7, 4, 6, 9);
        Assert.Equal(201, await api.Create(ana, "Raquel", look));
        foreach (var wrong in new[] { new Look(true, 8, 0, 0, 0), new Look(false, 0, 5, 0, 0), new Look(false, 0, 0, 8, 0), new Look(false, 0, 0, 0, 10), new Look(false, -1, 0, 0, 0), new Look(false, 0, 0, 40_000, 0) })
            Assert.Equal(400, await api.Create(ana, "Tamar", wrong));
        var made = Assert.Single(await api.Characters(ana));
        Assert.Equal(look, Look.Unpack(made.look));
        string ticket = (await api.Send<TicketResponse>(HttpMethod.Post, $"/characters/{made.id}/ticket", token: ana)).Body.ticket;
        await using var world = new PostgresWorldStore(api.Db.As("world"));
        Assert.Equal(look, (await world.RedeemTicketAsync(ticket, default))!.Look);
    }

    [Fact]
    public async Task Ninguem_mexe_no_personagem_dos_outros_e_apagar_pede_o_nome()
    {
        await using var api = await Api.Start();
        string ana = await api.Register(), bia = await api.Register("bia@exemplo.test");
        await api.Create(ana, "Raquel");
        string id = (await api.Characters(ana))[0].id;
        var name = new NameRequest { name = "raquel" };
        Assert.Equal(404, (await api.Fails(HttpMethod.Post, $"/characters/{id}/ticket", token: bia)).Status);
        Assert.Equal(409, (await api.Fails(HttpMethod.Post, $"/characters/{id}/delete", name, bia)).Status);
        Assert.Equal(409, (await api.Fails(HttpMethod.Post, $"/characters/{id}/delete", new NameRequest { name = "Lia" }, ana)).Status);
        Assert.Single(await api.Characters(ana));

        string ticket = (await api.Send<TicketResponse>(HttpMethod.Post, $"/characters/{id}/ticket", token: ana)).Body.ticket;
        Assert.Equal(204, (await api.Fails(HttpMethod.Post, $"/characters/{id}/delete", name, ana)).Status);
        Assert.Empty(await api.Characters(ana));
        Assert.Equal(404, (await api.Fails(HttpMethod.Post, $"/characters/{id}/ticket", token: ana)).Status);
        await using var world = new PostgresWorldStore(api.Db.As("world"));
        Assert.Null(await world.RedeemTicketAsync(ticket, default)); // bilhete pedido antes de apagar
        Assert.Equal(201, await api.Create(bia, "Raquel"));
    }

    [Fact]
    public async Task Pedido_quebrado_nunca_vira_erro_do_servidor()
    {
        await using var api = await Api.Start();
        async Task<int> Raw(string path, string body, string type = "application/json") =>
            (int)(await api.Http.PostAsync("/v1" + path, new StringContent(body, Encoding.UTF8, type))).StatusCode;
        foreach (string body in new[] { "", "{", "null", "[]", "{\"email\":1}", "{\"email\":{}}", "{}", new string('[', 3000) })
            Assert.InRange(await Raw("/sessions", body), 400, 401);
        Assert.Equal(404, await Raw("/sessions", "{}", "text/plain")); // só existe para JSON
        Assert.Equal(413, await Raw("/sessions", "{\"email\":\"" + new string('a', 20_000) + "\"}"));
        Assert.Equal(404, (await api.Fails(HttpMethod.Get, "/nada")).Status);
        Assert.Equal(ProtocolInfo.Version, (await api.Send<ApiStatus>(HttpMethod.Get, "/status")).Body.protocolVersion);
    }

    [Fact]
    public async Task Limite_por_endereco_usa_o_proxy_confiavel_e_ignora_endereco_inventado()
    {
        var local = IPNetwork.Parse("127.0.0.0/8");
        await using (var behind = await Api.Start(o => o with { Certificate = null, TrustedProxies = new[] { local }, RequestsPerMinute = 3 }))
        {
            async Task<int> From(string ip) => (await behind.Send<ApiStatus>(HttpMethod.Get, "/status", forwarded: ip)).Status;
            for (int i = 0; i < 3; i++) Assert.Equal(200, await From("203.0.113.7"));
            Assert.Equal(429, await From("203.0.113.7"));
            Assert.Equal(200, await From("203.0.113.8"));
            // Quem tenta inventar um endereço: o proxy acrescenta o verdadeiro no fim, e só ele conta
            Assert.Equal(429, await From("198.51.100.1, 203.0.113.7"));
        }
        await using (var direct = await Api.Start(o => o with { RequestsPerMinute = 3 }))
        {
            var all = new List<int>();
            for (int i = 0; i < 5; i++) all.Add((await direct.Send<ApiStatus>(HttpMethod.Get, "/status", forwarded: $"203.0.113.{i}")).Status);
            Assert.Equal(new[] { 200, 200, 200, 429, 429 }, all);
        }
        await using var stranger = await Api.Start(o => o with { Certificate = null, TrustedProxies = new[] { IPNetwork.Parse("10.9.9.0/24") } });
        Assert.Equal(403, (await stranger.Fails(HttpMethod.Get, "/status")).Status);
        Assert.Throws<InvalidOperationException>(() => ApiServer.Build(new ApiOptions(new IPEndPoint(IPAddress.Any, 0), World), stranger.Store, RulesTests.Content()));
    }

    [Fact]
    public async Task Banco_fora_do_ar_vira_aviso_e_nao_vaza_detalhes()
    {
        await using var store = new PostgresAccountStore("Host=127.0.0.1;Port=1;Username=x;Password=segredo;Timeout=2");
        await using var app = ApiServer.Build(new ApiOptions(new IPEndPoint(IPAddress.Loopback, 0), World) { Certificate = OwnCertificate.Create() }, store, RulesTests.Content());
        await app.StartAsync();
        using var http = new HttpClient(new HttpClientHandler { ServerCertificateCustomValidationCallback = HttpClientHandler.DangerousAcceptAnyServerCertificateValidator });
        using var r = await http.GetAsync(app.Urls.First() + "/v1/status");
        Assert.Equal(HttpStatusCode.ServiceUnavailable, r.StatusCode);
        string body = await r.Content.ReadAsStringAsync();
        Assert.Contains("indisponível", JsonSerializer.Deserialize<ApiError>(body, Json)!.message);
        Assert.DoesNotContain("127.0.0.1", body);
        Assert.Equal("no-store", r.Headers.CacheControl!.ToString());
    }
}
