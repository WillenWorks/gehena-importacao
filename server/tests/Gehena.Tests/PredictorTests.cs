using System;
using System.Collections.Generic;
using System.Net;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Bots;
using Gehena.Hosting;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;

namespace Gehena.Tests;

/// <summary>O client anda antes da resposta; estes testes provam que ele termina sempre onde o servidor diz.</summary>
public class PredictorTests
{
    private static readonly MapGrid Map = RulesTests.Content().Maps["patio_dos_aprendizes"];

    /// <summary>Fila com atraso e oscilação que, como o TCP, nunca troca a ordem.</summary>
    private sealed class Line<T>(Random random, double delay, double jitter)
    {
        private readonly Queue<(double At, T Item)> _items = new();
        private double _last;
        public void Send(double now, T item) { _last = Math.Max(_last, now + delay + random.NextDouble() * jitter); _items.Enqueue((_last, item)); }
        public bool Receive(double now, out T item)
        {
            item = default!;
            if (_items.Count == 0 || _items.Peek().At > now) return false;
            item = _items.Dequeue().Item;
            return true;
        }
    }

    private sealed record Result(MovePredictor Client, Walker Server, float WorstJump, int LateStarts);

    /// <summary>Meio minuto de cliques e mudanças de direção; depois, tempo de sobra para chegar.</summary>
    private static Result Simulate(int seed, double delay, double jitter, bool keys, Action<Walker, double>? meddle = null, bool boosts = false)
    {
        // Um reforço de velocidade que vai e volta, como o Passo Ligeiro.
        float Speed(double now) => boosts && (int)(now / 3) % 2 == 1 ? WorldRules.WalkSpeed * 1.11f : WorldRules.WalkSpeed;
        var random = new Random(seed);
        var up = new Line<(Vec2 Target, int Seq)>(random, delay, jitter);
        var down = new Line<(int Seq, int Ticks, Vec2 At, bool Moving, float Speed, float Next)>(random, delay, jitter);
        Vec2 start = Map.Spawns[0];
        var server = new Walker(start, WorldRules.WalkSpeed); var serverFinder = new PathFinder(Map);
        var client = new MovePredictor(new PathFinder(Map), start, WorldRules.WalkSpeed);
        const double frame = 1 / 160.0, active = 30, end = 50;
        double nextTick = random.NextDouble() * 0.05, nextOrder = 0.2, direction = 0;
        int tick = 0, ack = 0, ackTick = 0; (Vec2 Target, int Seq)? wanted = null;
        float worst = 0; int late = 0; Vec2? stoppedAt = null;
        Vec2 shown = start;
        for (double now = 0; now < end; now += frame)
        {
            while (nextTick <= now)
            {
                tick++;
                while (up.Receive(nextTick, out var order)) wanted = order;
                if (wanted is { } w) { wanted = null; server.Speed = Speed(nextTick); ack = w.Seq; ackTick = tick; server.WalkTo(w.Target, serverFinder); }
                server.Advance(WorldRules.TickSeconds);
                meddle?.Invoke(server, nextTick);
                if (tick % 2 == 0) down.Send(nextTick, (ack, tick - ackTick + 1, new Vec2(Quantize.FromCm(Quantize.ToCm(server.Position.X)), Quantize.FromCm(Quantize.ToCm(server.Position.Z))), server.IsMoving, server.Speed, Speed(nextTick)));
                nextTick += WorldRules.TickSeconds;
            }
            if (stoppedAt is { } from)
            {
                client.Advance(now);
                if (client.IsMoving && (client.Position - from).Length < 0.02f) late++;
                stoppedAt = null;
            }
            while (down.Receive(now, out var s)) { client.Correct(s.Seq, s.Ticks, s.At, s.Moving, now, s.Speed); client.Speed = s.Next; }
            if (now < active && now >= nextOrder)
            {
                bool still = !client.IsMoving; Vec2 here = client.Position;
                Vec2 target;
                if (keys)
                {
                    if (random.Next(5) == 0) direction = random.NextDouble() * Math.PI * 2;
                    target = Map.Step(client.Position, new Vec2((float)Math.Sin(direction), (float)Math.Cos(direction)), 1.6f);
                    nextOrder = now + 0.12;
                }
                else { target = new Vec2(random.NextSingle() * Map.WorldWidth, random.NextSingle() * Map.WorldHeight); nextOrder = now + 0.1 + random.NextDouble() * 4; }
                up.Send(now, (target, client.WalkTo(target, now)));
                if (still && (target - here).Length > 0.05f) stoppedAt = client.Position;
            }
            client.Advance(now);
            Assert.True(Map.IsWalkable(client.Position), $"previu dentro da parede em {client.Position}");
            worst = Math.Max(worst, (client.Shown - shown).Length);
            shown = client.Shown;
        }
        return new Result(client, server, worst, late);
    }

    [Theory]
    [InlineData(0.000, 0.000, true)] [InlineData(0.015, 0.005, true)] [InlineData(0.080, 0.040, true)] [InlineData(0.250, 0.150, true)]
    [InlineData(0.000, 0.000, false)] [InlineData(0.015, 0.005, false)] [InlineData(0.080, 0.040, false)] [InlineData(0.250, 0.150, false)]
    public void Termina_sempre_onde_o_servidor_diz_sem_tranco(double delay, double jitter, bool keys)
    {
        for (int seed = 0; seed < 20; seed++)
        {
            var r = Simulate(seed, delay, jitter, keys);
            Assert.False(r.Server.IsMoving);
            Assert.True((r.Client.Shown - r.Server.Position).Length < 0.04f, $"semente {seed}: client em {r.Client.Shown}, servidor em {r.Server.Position}");
            Assert.Equal(0, r.LateStarts); // anda já no quadro seguinte ao pedido, seja qual for o atraso
            // Uma correção nunca aparece como salto: no pior quadro, a velocidade normal mais a da correção.
            const float limit = (WorldRules.WalkSpeed + MovePredictor.MaxBlendSpeed) / 160f + 0.005f;
            Assert.True(r.WorstJump <= limit, $"semente {seed}: saltou {r.WorstJump * 100:0} cm num quadro, limite {limit * 100:0}");
            // Com pouco atraso a correção é rara, mesmo mudando de direção a cada meio segundo.
            if (delay <= 0.015) Assert.True(r.Client.Corrections <= (keys ? 12 : 3), $"semente {seed}: {r.Client.Corrections} correções, maior {r.Client.LargestError:0.00} m");
        }
    }

    [Theory]
    [InlineData(0.015, 0.005, true)] [InlineData(0.080, 0.040, true)] [InlineData(0.080, 0.040, false)] [InlineData(0.250, 0.150, true)]
    public void Reforco_de_velocidade_nao_atrapalha_a_previsao(double delay, double jitter, bool keys)
    {
        for (int seed = 0; seed < 20; seed++)
        {
            var r = Simulate(seed, delay, jitter, keys, boosts: true);
            Assert.True((r.Client.Shown - r.Server.Position).Length < 0.04f, $"semente {seed}: client em {r.Client.Shown}, servidor em {r.Server.Position}");
            const float limit = (WorldRules.WalkSpeed * 1.11f + MovePredictor.MaxBlendSpeed) / 160f + 0.005f;
            Assert.True(r.WorstJump <= limit, $"semente {seed}: saltou {r.WorstJump * 100:0} cm num quadro");
        }
    }

    /// <summary>Quem para usa a posição de agora. Com a do quadro anterior, cada parada andava 2 cm para trás e pedia outra, até o servidor cortar por excesso.</summary>
    [Theory]
    [InlineData(60)]
    [InlineData(160)]
    [InlineData(500)]
    public void Parar_para_de_verdade_em_qualquer_taxa_de_quadros(int fps)
    {
        var random = new Random(fps);
        int stops = 0;
        while (stops < 300)
        {
            Vec2 from = new((float)random.NextDouble() * Map.WorldWidth, (float)random.NextDouble() * Map.WorldHeight), to = from + new Vec2((float)random.NextDouble() * 4 - 2, (float)random.NextDouble() * 4 - 2);
            if (!Map.IsWalkable(from) || !Map.IsWalkable(to)) continue;
            stops++;
            var client = new MovePredictor(new PathFinder(Map), from, WorldRules.WalkSpeed);
            double now = 1; client.Advance(now); client.WalkTo(to, now);
            for (int i = random.Next(2, 20) * fps / 60; i > 0; i--) client.Advance(now += 1.0 / fps);
            // Como no jogo: o pedido sai no meio do quadro, e a posição é atualizada logo em seguida.
            int sent = 0;
            for (int i = 0; i < fps; i++) { now += 1.0 / fps; if (client.IsMoving) { client.Stop(now - 0.0001); sent++; } client.Advance(now); }
            Assert.False(client.IsMoving);
            Assert.InRange(sent, 0, 25 + fps / 20);
        }
    }

    [Fact]
    public void Servidor_que_discorda_sempre_vence()
    {
        // O servidor empurra o personagem dois metros para o lado no meio do caminho, como faria uma habilidade.
        for (int seed = 0; seed < 20; seed++)
        {
            bool done = false;
            var push = typeof(Walker).GetProperty(nameof(Walker.Position))!;
            var r = Simulate(seed, 0.05, 0.02, false, (w, now) =>
            {
                Vec2 to = w.Position + new Vec2(2, 0);
                if (done || now < 29.5 || !Map.HasClearLine(w.Position, to)) return;
                done = true; w.Stop(); push.SetValue(w, to);
            });
            Assert.True((r.Client.Shown - r.Server.Position).Length < 0.04f, $"semente {seed}: {r.Client.Shown} e {r.Server.Position}");
        }
    }

    [Fact]
    public async Task Servidor_de_verdade_confirma_o_pedido_no_ponto_certo_do_caminho()
    {
        var limit = new CancellationTokenSource(TimeSpan.FromSeconds(20)).Token;
        var cert = OwnCertificate.Create();
        await using var server = new WorldServer(new WorldOptions(new IPEndPoint(IPAddress.Loopback, 0), cert), new DevStore(), RulesTests.Content());
        server.Start();
        await using var b = await BotClient.ConnectAsync("127.0.0.1", server.Address.Port, OwnCertificate.Fingerprint(cert), limit);
        Assert.True(await b.EnterAsync("dev:Ana", limit));
        await b.ReadUntilAsync(() => b.Last != null, limit);
        Assert.Equal(0, b.Last!.Ack);
        var p = new MovePredictor(new PathFinder(Map), new Vec2(b.Welcome!.X, b.Welcome.Z), WorldRules.WalkSpeed);
        double now = 0;
        foreach (var target in new[] { new Vec2(26.5f, 33.5f), new Vec2(12.5f, 8.5f), new Vec2(28.5f, 19.5f) })
        {
            int seq = p.WalkTo(target, now);
            await b.SendAsync(MessageType.MoveTo, new MoveTo { X = target.X, Z = target.Z, Seq = seq }, limit);
            int seen = 0;
            do
            {
                int before = b.Snapshots;
                await b.ReadUntilAsync(() => b.Snapshots > before, limit);
                if (b.Last!.Ack != seq) continue;
                seen++;
                var s = b.States[b.Welcome.YourId];
                now += WorldRules.TickSeconds * WorldRules.TicksPerSnapshot;
                p.Correct(b.Last.Ack, b.Last.AckTicks, new Vec2(Quantize.FromCm(s.Xcm), Quantize.FromCm(s.Zcm)), s.Moving, now);
            } while (seen < 12);
        }
        // Só o começo de cada trecho difere, porque aqui o pedido seguinte sai com o anterior no meio.
        Assert.True(p.LargestError < 0.6f, $"maior diferença {p.LargestError:0.00} m");
    }
}
