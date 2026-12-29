using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Bots;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;

namespace Gehena.Tests;

/// <summary>Servidor de verdade, TLS de verdade, numa porta livre deste computador.</summary>
public class WorldTests
{
    private sealed class Room : IAsyncDisposable
    {
        public readonly WorldServer Server;
        private readonly string _print;
        public readonly CancellationToken Limit = new CancellationTokenSource(TimeSpan.FromSeconds(30)).Token;

        public Room(IWorldStore? store = null, int perAddress = 50)
        {
            var cert = OwnCertificate.Create();
            _print = OwnCertificate.Fingerprint(cert);
            Server = new WorldServer(new WorldOptions(new IPEndPoint(IPAddress.Loopback, 0), cert) { MaxPerAddress = perAddress },
                store ?? new DevStore(), RulesTests.Content());
            Server.Start();
        }

        public Task<BotClient> Connect(string? print = null) => BotClient.ConnectAsync("127.0.0.1", Server.Address.Port, print ?? _print, Limit);

        public async Task<BotClient> Enter(string name)
        {
            var b = await Connect();
            Assert.True(await b.EnterAsync(name.Contains(':') ? name : "dev:" + name, Limit), $"recusado: {b.Refusal}");
            await b.ReadUntilAsync(() => b.States.ContainsKey(b.Welcome!.YourId), Limit);
            return b;
        }

        public ValueTask DisposeAsync() => Server.DisposeAsync();
    }

    private static Vec2 At(BotClient b, int id) => new(Quantize.FromCm(b.States[id].Xcm), Quantize.FromCm(b.States[id].Zcm));

    [Fact]
    public async Task Dois_jogadores_se_veem_andam_e_conversam()
    {
        await using var room = new Room();
        await using var ana = await room.Enter("Ana");
        await using var davi = await room.Enter("Davi");
        int id = ana.Welcome!.YourId;
        await davi.ReadUntilAsync(() => davi.Known.ContainsKey(id), room.Limit);
        Assert.Equal("Ana", davi.Known[id].Name);

        var target = new Vec2(30.5f, 24.5f);
        await ana.SendAsync(MessageType.MoveTo, new MoveTo { X = target.X, Z = target.Z }, room.Limit);
        await davi.ReadUntilAsync(() => (At(davi, id) - target).Length < 0.02f && !davi.States[id].Moving, room.Limit);

        await ana.SendAsync(MessageType.Say, new Say { Text = " paz\u202E\n " }, room.Limit);
        await davi.ReadUntilAsync(() => davi.Heard.Count > 0, room.Limit);
        Assert.Equal(("Ana", "paz"), (davi.Heard[0].Name, davi.Heard[0].Text));
    }

    [Fact]
    public async Task Grupo_pela_rede_do_convite_a_saida()
    {
        await using var room = new Room();
        await using var ana = await room.Enter("Ana");
        await using var davi = await room.Enter("Davi");
        await ana.SendAsync(MessageType.Invite, new Invite { Name = "davi" }, room.Limit);
        await davi.ReadUntilAsync(() => davi.Invited != null, room.Limit);
        await davi.SendAsync(MessageType.AnswerInvite, new AnswerInvite { Accepted = true }, room.Limit);
        await davi.ReadUntilAsync(() => davi.Vitals?.Members.Count == 2, room.Limit);
        await ana.ReadUntilAsync(() => ana.Group?.Members.Count == 2, room.Limit);
        Assert.Equal(new[] { "Ana", "Davi" }, davi.Group!.Members.Select(m => m.Name));

        await Task.Delay(1100, room.Limit); // um pedido destes por segundo
        await ana.SendAsync(MessageType.ConfigureGroup, new ConfigureGroup { Share = false }, room.Limit);
        await davi.ReadUntilAsync(() => !davi.Group!.WantsShare, room.Limit);
        await ana.SendAsync(MessageType.PassLead, new PassLead { Key = davi.Group!.Members[1].Key }, room.Limit);
        await davi.ReadUntilAsync(() => davi.Group!.Members[0].Name == "Davi", room.Limit);
        await davi.SendAsync(MessageType.RemoveMember, new RemoveMember { Key = davi.Group!.Members[1].Key }, room.Limit);
        await ana.ReadUntilAsync(() => ana.Group!.Members.Count == 0, room.Limit);
        await davi.ReadUntilAsync(() => davi.Group!.Members.Count == 0, room.Limit);
    }

    [Fact]
    public async Task Quem_sai_some_e_ao_voltar_esta_no_mesmo_lugar()
    {
        await using var room = new Room();
        await using var davi = await room.Enter("Davi");
        var ana = await room.Enter("Ana");
        int id = ana.Welcome!.YourId;
        var target = new Vec2(20.5f, 20.5f);
        await ana.SendAsync(MessageType.MoveTo, new MoveTo { X = target.X, Z = target.Z }, room.Limit);
        await ana.ReadUntilAsync(() => (At(ana, id) - target).Length < 0.02f, room.Limit);
        await ana.DisposeAsync();
        await davi.ReadUntilAsync(() => !davi.Known.ContainsKey(id), room.Limit);
        await using var back = await room.Enter("Ana");
        Assert.True((new Vec2(back.Welcome!.X, back.Welcome.Z) - target).Length < 0.02f);
    }

    [Fact]
    public async Task Segunda_entrada_derruba_a_primeira_sem_duplicar()
    {
        await using var room = new Room();
        await using var one = await room.Enter("Ana");
        await using var two = await room.Enter("ANA");
        while (await one.ReadOneAsync(room.Limit)) { }
        Assert.Equal(RefusalReason.Replaced, one.Refusal);
        int seen = two.Snapshots;
        await two.ReadUntilAsync(() => two.Snapshots > seen + 5, room.Limit);
        Assert.Single(two.People);
        Assert.Equal(1, room.Server.Maps["patio_dos_aprendizes"].PlayerCount);
    }

    [Fact]
    public async Task Antes_de_carregar_o_personagem_nao_existe_para_ninguem()
    {
        await using var room = new Room();
        await using var davi = await room.Enter("Davi");
        await using var slow = await room.Connect();
        await slow.SendAsync(MessageType.Hello, new Hello { Version = ProtocolInfo.Version, Ticket = "dev:Lento" }, room.Limit);
        await slow.ReadUntilAsync(() => slow.Welcome != null, room.Limit);
        int seen = davi.Snapshots;
        await davi.ReadUntilAsync(() => davi.Snapshots > seen + 5, room.Limit);
        Assert.Single(davi.People);
        await slow.SendAsync(MessageType.Ready, new Ready(), room.Limit);
        await davi.ReadUntilAsync(() => davi.People.Count() == 2, room.Limit);
    }

    [Fact]
    public async Task Client_nao_consegue_correr_mais_nem_atravessar_parede()
    {
        await using var room = new Room();
        var map = RulesTests.Content().Maps["patio_dos_aprendizes"];
        await using var b = await room.Enter("Apressado");
        int id = b.Welcome!.YourId;
        var random = new Random(1);
        Vec2 last = At(b, id); int lastSeen = b.Snapshots;
        var stop = DateTime.UtcNow.AddSeconds(3);
        while (DateTime.UtcNow < stop)
        {
            await b.SendAsync(MessageType.MoveTo, new MoveTo { X = random.NextSingle() * 60, Z = random.NextSingle() * 44 }, room.Limit);
            await b.ReadUntilAsync(() => b.Snapshots > lastSeen, room.Limit);
            var now = At(b, id);
            float most = WorldRules.WalkSpeed * WorldRules.TickSeconds * WorldRules.TicksPerSnapshot * (b.Snapshots - lastSeen);
            Assert.True((now - last).Length <= most + 0.02f, $"andou {(now - last).Length} m, máximo {most}");
            Assert.True(map.IsWalkable(now), $"dentro de parede em {now}");
            last = now; lastSeen = b.Snapshots;
        }
        foreach (float bad in new[] { float.NaN, float.PositiveInfinity, -1e30f, 1e30f })
            await b.SendAsync(MessageType.MoveTo, new MoveTo { X = bad, Z = bad }, room.Limit);
        await b.ReadUntilAsync(() => b.Snapshots > lastSeen + 5, room.Limit);
        Assert.True(map.IsWalkable(At(b, id)));
    }

    [Theory]
    [InlineData("errado", ProtocolInfo.Version, RefusalReason.Ticket)]
    [InlineData("dev:x", ProtocolInfo.Version, RefusalReason.Ticket)]
    [InlineData("dev:Ana", ProtocolInfo.Version + 1, RefusalReason.Version)]
    public async Task Entrada_invalida_e_recusada_com_motivo(string ticket, int version, RefusalReason reason)
    {
        await using var room = new Room();
        await using var b = await room.Connect();
        Assert.False(await b.EnterAsync(ticket, room.Limit, version));
        Assert.Equal(reason, b.Refusal);
    }

    [Fact]
    public async Task Certificado_diferente_do_esperado_impede_a_conexao()
    {
        await using var room = new Room();
        await Assert.ThrowsAsync<System.Security.Authentication.AuthenticationException>(() => room.Connect(new string('0', 64)));
    }

    [Fact]
    public async Task Mensagem_quebrada_e_enxurrada_derrubam_so_quem_mandou()
    {
        await using var room = new Room();
        await using var calm = await room.Enter("Calmo");
        await using var broken = await room.Enter("Quebrado");
        await using var flood = await room.Enter("Enxurrada");
        await broken.SendRawAsync(new byte[] { 3, 0, (byte)MessageType.MoveTo, 0xc1, 0xc1 }, room.Limit);
        while (await broken.ReadOneAsync(room.Limit)) { }
        try { for (int i = 0; i < 500; i++) await flood.SendAsync(MessageType.Ping, new Ping(), room.Limit); } catch (IOException) { }
        while (await flood.ReadOneAsync(room.Limit)) { }
        await calm.ReadUntilAsync(() => calm.People.Count() == 1, room.Limit);
    }

    [Fact]
    public async Task Limite_de_conexoes_por_endereco()
    {
        await using var room = new Room(perAddress: 2);
        await using var a = await room.Enter("Ana");
        await using var b = await room.Enter("Bia");
        await Assert.ThrowsAnyAsync<IOException>(() => room.Connect());
        await a.DisposeAsync();
        for (int i = 0; ; i++)
            try { await using var c = await room.Enter("Caio"); break; }
            catch (IOException) when (i < 20) { await Task.Delay(50); }
    }

    private static async Task<MuteReply> SetMute(BotClient b, string name, bool on, CancellationToken limit)
    {
        int seen = b.Mutes.Count;
        await b.SendAsync(MessageType.Mute, new Mute { Name = name, On = on }, limit);
        await b.ReadUntilAsync(() => b.Mutes.Count > seen, limit);
        return b.Mutes[^1];
    }

    [Fact]
    public async Task Silenciado_nao_e_ouvido_nem_depois_de_voltar_e_so_por_quem_silenciou()
    {
        await using var room = new Room();
        await using var ana = await room.Enter("Ana");
        await using var davi = await room.Enter("Davi");
        await using var chato = await room.Enter("Chato");
        var r = await SetMute(ana, "CHATO", true, room.Limit);
        Assert.Equal(MuteOutcome.Muted, r.Outcome);
        Assert.Single(r.Names);

        async Task Speak(string text)
        {
            await chato.SendAsync(MessageType.Say, new Say { Text = text }, room.Limit);
            await davi.ReadUntilAsync(() => davi.Heard.Exists(h => h.Text == text), room.Limit);
        }
        await Speak("um");
        await using var again = await room.Enter("Ana"); // entra de novo: a lista vem do banco
        Assert.Single(again.Mutes[0].Names);
        await Task.Delay(1100); // uma fala por segundo
        await Speak("dois");
        // Davi fala depois de Chato: quando Ana ouve Davi, a fala de Chato já teria chegado
        await davi.SendAsync(MessageType.Say, new Say { Text = "paz" }, room.Limit);
        await again.ReadUntilAsync(() => again.Heard.Count > 0, room.Limit);
        Assert.Equal("Davi", Assert.Single(again.Heard).Name);
        Assert.Empty(ana.Heard);

        Assert.Empty((await SetMute(again, "Chato", false, room.Limit)).Names);
        await Task.Delay(1100);
        await Speak("tres");
        await again.ReadUntilAsync(() => again.Heard.Exists(h => h.Text == "tres"), room.Limit);
        Assert.Equal(MuteOutcome.Yourself, (await SetMute(again, "Ana", true, room.Limit)).Outcome);
    }

    [Fact]
    public async Task Silenciar_com_o_banco_fora_do_ar_avisa_e_nao_derruba()
    {
        var store = new FlakyStore { Failures = 1 };
        await using var room = new Room(store);
        await using var ana = await room.Enter("Ana");
        Assert.Equal(MuteOutcome.Failed, (await SetMute(ana, "Chato", true, room.Limit)).Outcome);
        store.Failures = 0;
        Assert.Equal(MuteOutcome.Muted, (await SetMute(ana, "Chato", true, room.Limit)).Outcome);
    }

    private sealed class FlakyStore : IWorldStore
    {
        private readonly DevStore _inner = new();
        public int Failures = 2;
        public readonly List<PlayerSave> Saved = new();
        public Task<PlayerRecord?> RedeemTicketAsync(string t, CancellationToken c) => _inner.RedeemTicketAsync(t, c);
        public Task<MuteChange> SetMuteAsync(Guid a, string n, bool on, CancellationToken c) =>
            Failures > 0 ? throw new IOException("banco fora do ar (simulado)") : _inner.SetMuteAsync(a, n, on, c);
        public Task<IReadOnlyList<MutedPlayer>> ListMutedAsync(Guid a, CancellationToken c) => _inner.ListMutedAsync(a, c);
        public Task SaveAsync(IReadOnlyCollection<PlayerSave> p, CancellationToken c)
        {
            if (Failures-- > 0) throw new IOException("banco fora do ar (simulado)");
            Saved.AddRange(p);
            return Task.CompletedTask;
        }
    }

    [Fact]
    public async Task Encerrar_avisa_e_salva_mesmo_se_o_banco_falhar_antes()
    {
        var store = new FlakyStore();
        var room = new Room(store);
        await using var ana = await room.Enter("Ana");
        Assert.True(await room.Server.StopAsync());
        while (await ana.ReadOneAsync(room.Limit)) { }
        Assert.Equal(RefusalReason.ShuttingDown, ana.Refusal);
        Assert.Contains(store.Saved, s => s.MapId == "patio_dos_aprendizes" && s.X > 0);
    }
}
