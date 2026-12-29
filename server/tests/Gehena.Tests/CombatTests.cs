using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Content;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;

namespace Gehena.Tests;

/// <summary>Lutas inteiras dentro de um mapa de verdade, sem rede nem relógio, repetíveis pela semente.</summary>
public class CombatTests
{
    internal sealed class Ear : IConnection
    {
        public readonly List<Snapshot> Snapshots = new();
        public void Send(byte[] pooled, int length)
        {
            if ((MessageType)pooled[Wire.HeaderSize - 1] == MessageType.Snapshot) Snapshots.Add(Wire.Read<Snapshot>(pooled.AsMemory(Wire.HeaderSize, length - Wire.HeaderSize)));
            if ((MessageType)pooled[Wire.HeaderSize - 1] == MessageType.Sheet) Sheet = Wire.Read<Sheet>(pooled.AsMemory(Wire.HeaderSize, length - Wire.HeaderSize));
            var body = pooled.AsMemory(Wire.HeaderSize, length - Wire.HeaderSize);
            switch ((MessageType)pooled[Wire.HeaderSize - 1])
            {
                case MessageType.Invited: Invited = Wire.Read<Invited>(body); break;
                case MessageType.GroupState: Group = Wire.Read<GroupState>(body); break;
                case MessageType.GroupVitals: Vitals = Wire.Read<GroupVitals>(body); break;
                case MessageType.Said: Heard.Add(Wire.Read<Said>(body)); break;
                case MessageType.Notice: Notices.Add(Wire.Read<Notice>(body).Text); break;
                case MessageType.Bag: Bag = Wire.Read<Bag>(body); break;
            }
            System.Buffers.ArrayPool<byte>.Shared.Return(pooled);
        }
        public void Close(string reason) { }
        public Sheet? Sheet;
        public Bag? Bag;
        public readonly List<Said> Heard = new();
        public Invited? Invited;
        public GroupState? Group;
        public GroupVitals? Vitals;
        public readonly List<string> Notices = new();
        public Snapshot Last => Snapshots[^1];
    }

    internal sealed class Arena
    {
        // Lido uma vez: ninguém muda o conteúdo depois de carregado, e ler do disco a cada luta custa mais que a luta.
        private static readonly GameContent World = RulesTests.Content();
        private static readonly MapGrid Yard = World.Maps["patio_dos_aprendizes"];
        public readonly SaveQueue Saves = new(new DevStore());
        public readonly MapInstance Map;
        public readonly List<(Player P, Ear Ear)> Everyone = new();

        public Arena(int seed, float xpRate = 1) => Map = new MapInstance(Yard, World, Saves, seed, xpRate);

        public (Player P, Ear Ear) Enter(Vec2 at, int health = int.MaxValue, Guid? character = null, Progress? progress = null, string name = "Ana")
        {
            var ear = new Ear();
            var id = character ?? Guid.NewGuid();
            var p = new Player(Everyone.Count + 1, new PlayerRecord(id, id, name, "patio_dos_aprendizes", at.X, at.Z, health, progress ?? Progress.New("aprendiz")), RulesTests.Content(), ear);
            Map.Join(p); Map.Ready(p); Map.Tick();
            Everyone.Add((p, ear));
            return (p, ear);
        }

        public void Run(double seconds) { for (int i = 0; i < seconds * WorldRules.TicksPerSecond; i++) Map.Tick(); }

        /// <summary>O que o client faz: chega perto, para e ataca.</summary>
        public void Hunt(Player p, Monster m)
        {
            Map.Attack(p, m.Id);
            float gap = (m.Walker.Position - p.Walker.Position).Length;
            if (gap > p.Gear.Range + m.Radius || !Yard.HasClearSight(p.Walker.Position, m.Walker.Position)) Map.Move(p, m.Walker.Position + (p.Walker.Position - m.Walker.Position) * ((0.8f + m.Radius) / gap), 1);
        }

        public Monster Closest(Player p, string kind) => Map.Monsters.Where(m => m.Alive && m.Kind == kind).MinBy(m => (m.Walker.Position - p.Walker.Position).LengthSquared)!;
    }

    private static readonly Vec2 Grove = new(12.5f, 11.5f), East = new(48.5f, 22.5f), South = new(53.5f, 33.5f), Lamp = new(28.5f, 19.5f);

    [Theory]
    [InlineData("coelho", 1.0, 5, 11, 0.45)]
    [InlineData("raposa", 0.9, 7, 16, 0.80)]
    public void Aprendiz_novo_vence_sozinho_e_sente_a_luta(string kind, double wins, double fastest, double slowest, double mostLost)
    {
        int won = 0; double time = 0, lost = 0; const int fights = 150;
        for (int seed = 0; seed < fights; seed++)
        {
            var a = new Arena(seed);
            var (p, _) = a.Enter(kind == "coelho" ? Grove : new Vec2(40.5f, 22.5f));
            var m = a.Closest(p, kind);
            // Um contra um: os outros ficam fora desta conta
            foreach (var other in a.Map.Monsters) if (other != m) { other.Health = 0; other.RespawnTick = long.MaxValue; }
            int ticks = 0, started = -1;
            while (p.Alive && m.Alive && ticks++ < 1200) { a.Hunt(p, m); a.Map.Tick(); if (started < 0 && m.Health < m.MaxHealth) started = ticks; }
            if (m.Alive) continue;
            won++; time += (ticks - started) * WorldRules.TickSeconds; lost += 1 - p.Health / p.MaxHealth;
        }
        time /= won; lost /= won;
        TestContext.Current.TestOutputHelper?.WriteLine($"{kind}: vence {100.0 * won / fights:0}%, {time:0.0} s, perde {lost * 100:0}% da vida");
        Assert.True(won >= fights * wins, $"venceu {won} de {fights}");
        Assert.InRange(time, fastest, slowest);
        Assert.InRange(lost, 0.05, mostLost);
    }

    [Fact]
    public void Bando_derruba_quem_entra_sozinho_e_a_pessoa_se_levanta_na_entrada()
    {
        var a = new Arena(1);
        var (p, ear) = a.Enter(South);
        a.Run(4); // recém-chegado: ainda a salvo
        Assert.Equal(p.MaxHealth, p.Health);
        for (int i = 0; i < 60 * 20 && p.Alive; i++) a.Map.Tick();
        Assert.False(p.Alive);
        Assert.All(a.Map.Monsters.Where(m => m.Kind == "lobo"), m => Assert.True(m.Target == p || m.Returning));
        a.Map.Tick(); a.Map.Tick();
        Assert.Equal((0, (byte)0), (ear.Last.Health, ear.Last.States.Single(s => s.Id == p.Id).Health));

        // Caído, não anda, não bate e não levanta antes da hora
        Vec2 fell = p.Walker.Position;
        a.Map.Move(p, Lamp, 9); a.Map.Attack(p, a.Closest(p, "lobo").Id); a.Map.Rise(p);
        a.Run(1);
        Assert.Equal((fell, false, 0, 9), (p.Walker.Position, p.Alive, p.TargetId, p.Ack));
        a.Run(3); a.Map.Rise(p); a.Map.Tick();
        Assert.Equal(p.MaxHealth, p.Health);
        Assert.Contains(p.Walker.Position, RulesTests.Content().Maps["patio_dos_aprendizes"].Spawns);
        // O bando volta para casa, inteiro
        a.Run(15);
        Assert.All(a.Map.Monsters.Where(m => m.Kind == "lobo"), m => Assert.True(m.Target is null && !m.Returning && m.Health == m.MaxHealth && (m.Walker.Position - m.Home).Length < 5));
    }

    [Fact]
    public void Passivo_so_revida_agressivo_ataca_e_bando_chama_os_outros()
    {
        var a = new Arena(2);
        var (p, _) = a.Enter(Grove);
        a.Run(20);
        Assert.Equal(p.MaxHealth, p.Health);
        var m = a.Closest(p, "coelho");
        for (int i = 0; i < 400 && m.Target is null; i++) { a.Hunt(p, m); a.Map.Tick(); }
        Assert.Same(p, m.Target);
        Assert.Single(a.Map.Monsters, x => x.Target != null);

        var b = new Arena(3);
        var (q, _) = b.Enter(East);
        b.Run(12);
        Assert.True(q.Health < q.MaxHealth);

        var c = new Arena(4);
        var (r, _) = c.Enter(South);
        for (int i = 0; i < 400 && !c.Map.Monsters.Any(x => x.Target != null); i++) c.Map.Tick();
        Assert.True(c.Map.Monsters.Count(x => x.Target == r) >= 2);
    }

    [Fact]
    public void Servidor_nao_aceita_golpe_de_longe_andando_atraves_de_parede_nem_rapido_demais()
    {
        var a = new Arena(5);
        var (p, _) = a.Enter(Lamp);
        var m = a.Map.Monsters[0];
        foreach (var o in a.Map.Monsters) if (o != m) { o.Health = 0; o.RespawnTick = long.MaxValue; }
        void Place(Vec2 player, Vec2 monster) { p.Walker = new Walker(player, WorldRules.WalkSpeed); m.Walker = new Walker(monster, 0); m.Target = null; m.Returning = false; m.Health = m.MaxHealth; m.NextWanderTick = long.MaxValue; p.NextAttackAt = 0; }

        Place(Lamp, Lamp + new Vec2(2.2f, 0));
        a.Map.Attack(p, m.Id); a.Run(3);
        Assert.Equal(m.MaxHealth, m.Health);

        // Dos dois lados da parede do prédio, a menos de um passo
        Vec2 inside = new(12.5f, 27.5f), outside = new(14.5f, 27.5f);
        Assert.False(RulesTests.Content().Maps["patio_dos_aprendizes"].HasClearLine(inside + new Vec2(0.4f, 0), outside - new Vec2(0.4f, 0)));
        Place(inside + new Vec2(0.4f, 0), outside - new Vec2(0.4f, 0));
        a.Map.Attack(p, m.Id); a.Run(3);
        Assert.Equal(m.MaxHealth, m.Health);

        Place(Lamp, Lamp + new Vec2(1, 0));
        a.Map.Attack(p, m.Id); a.Map.Move(p, Lamp + new Vec2(1, 4), 1); a.Map.Tick();
        Assert.Equal(m.MaxHealth, m.Health);

        // Pedir mil vezes por segundo não acelera: em 6 s cabem 5 golpes, ou 6 com o primeiro na hora
        Place(Lamp, Lamp + new Vec2(1, 0)); m.MaxHealth = m.Health = 100_000;
        var ear = a.Everyone[0].Ear; ear.Snapshots.Clear();
        for (int i = 0; i < 6 * 20; i++) { for (int k = 0; k < 50; k++) a.Map.Attack(p, m.Id); a.Map.Tick(); }
        Assert.InRange(ear.Snapshots.Sum(s => s.Hits.Count(h => h.From == p.Id)), 4, 6);
        // Alvos que não existem, inclusive outro jogador
        foreach (int id in new[] { -1, int.MaxValue, p.Id, 0 }) { a.Map.Attack(p, id); a.Map.Tick(); Assert.Equal(0, p.TargetId); }
    }

    [Fact]
    public void Cada_golpe_chega_uma_vez_a_quem_ve_mesmo_com_gente_saindo()
    {
        var a = new Arena(6);
        var watchers = Enumerable.Range(0, 7).Select(_ => a.Enter(Grove)).ToList();
        var (p, ear) = watchers[3];
        var m = a.Closest(p, "coelho");
        m.MaxHealth = m.Health = 5000;
        for (int i = 0; i < 1200; i++)
        {
            a.Hunt(p, m); p.Health = p.MaxHealth;
            // Sair muda a vez de cada um na fila de envio
            if (i % 150 == 149 && i / 150 < 6) { var gone = watchers[i / 150 < 3 ? i / 150 : i / 150 + 1]; a.Map.Leave(gone.P); }
            a.Map.Tick();
        }
        a.Map.Attack(p, 0); m.Target = null; float left = m.Health; a.Run(0.3);
        int seen = ear.Snapshots.SelectMany(s => s.Hits).Where(h => h.To == m.Id).Sum(h => h.Damage);
        Assert.Equal(5000 - left, seen);
        Assert.True(seen > 300);
    }

    [Fact]
    public void Sair_do_jogo_nao_cura_e_paz_cura()
    {
        var a = new Arena(7); var id = Guid.NewGuid();
        var (p, _) = a.Enter(Lamp, 40, id);
        Assert.InRange(p.Health, 40, 41);
        p.LastFightTick = long.MaxValue / 2; p.Health = 30; a.Map.Leave(p); a.Map.Tick();
        var (again, _) = a.Enter(Lamp, int.MaxValue, id);
        Assert.InRange(again.Health, 30, 31);
        a.Map.Sit(again, true); a.Run(25);
        Assert.Equal(again.MaxHealth, again.Health);
        // Quem saiu caído volta caído
        again.Health = 0; a.Map.Leave(again); a.Map.Tick();
        var (fallen, _) = a.Enter(Lamp, int.MaxValue, id);
        Assert.False(fallen.Alive);
        a.Run(3.2); a.Map.Rise(fallen); a.Map.Tick();
        Assert.True(fallen.Alive);
    }

    [Fact]
    public void Andando_nada_volta_em_pe_volta_pouco_e_sentado_volta_bem_mais()
    {
        var a = new Arena(2);
        foreach (var m in a.Map.Monsters) { m.Health = 0; m.RespawnTick = long.MaxValue; }
        var (p, ear) = a.Enter(Lamp);
        a.Run(5);
        (float Life, float Breath) Gain(Action start, double seconds)
        {
            p.Health = p.MaxHealth * 0.2f; p.Resource = 0; start();
            a.Run(seconds);
            return (p.Health / p.MaxHealth - 0.2f, p.Resource / p.Stats.MaxResource);
        }
        var stood = Gain(() => { }, 6);
        a.Map.Move(p, Lamp + new Vec2(12, 0), 1); a.Map.Tick();
        var walked = Gain(() => { }, 2);
        Assert.True(p.Walker.IsMoving);
        a.Run(4);
        a.Map.Sit(p, true); a.Run(1.1);
        Assert.Equal(Stance.Sitting, ear.Last.States.Single(s => s.Id == p.Id).Stance);
        var sat = Gain(() => { }, 6);
        Assert.Equal((0f, 0f), (walked.Life, walked.Breath), new Close());
        Assert.InRange(sat.Life / stood.Life, 2.9, 3.1);
        Assert.InRange(sat.Breath / stood.Breath, 2.9, 3.1);
        Assert.InRange(1 / (sat.Life / 6), 15, 25);      // segundos para encher sentado

        // Andar, atacar e apanhar levantam; no meio da luta, ninguém senta.
        a.Map.Move(p, p.Walker.Position + new Vec2(1, 0), 2); a.Run(0.1);
        Assert.Equal(Stance.Calm, ear.Last.States.Single(s => s.Id == p.Id).Stance);
        a.Map.Sit(p, true); a.Map.Tick();
        Assert.Equal(0, p.SatTick);                      // ainda andando
        a.Run(2); a.Map.Sit(p, true); a.Map.Tick();
        Assert.True(p.SatTick > 0);
        a.Map.Sit(p, false); a.Map.Tick();
        Assert.Equal(0, p.SatTick);
    }

    private sealed class Close : IEqualityComparer<(float, float)>
    {
        public bool Equals((float, float) x, (float, float) y) => MathF.Abs(x.Item1 - y.Item1) < 0.001f && MathF.Abs(x.Item2 - y.Item2) < 0.001f;
        public int GetHashCode((float, float) x) => 0;
    }

    [Fact]
    public void Apanhar_levanta_quem_esta_sentado_e_em_luta_ninguem_senta()
    {
        var a = new Arena(3);
        var (p, ear) = a.Enter(Grove);
        a.Run(5);
        a.Map.Sit(p, true); a.Map.Tick();
        Assert.True(p.SatTick > 0);
        var m = a.Closest(p, "coelho");
        for (int i = 0; i < 600 && m.Alive && p.LastFightTick < 0; i++) { a.Hunt(p, m); a.Map.Tick(); }
        Assert.True(p.LastFightTick > 0);
        Assert.Equal(0, p.SatTick);
        a.Map.Attack(p, 0); a.Run(0.5);
        a.Map.Sit(p, true); a.Run(0.1);
        Assert.Equal(0, p.SatTick);
        // Quem está ao lado vê a arma na mão durante a luta e só a vê guardada depois da paz.
        Assert.Equal(Stance.Ready, ear.Last.States.Single(s => s.Id == p.Id).Stance);
        // Sentado de novo depois da paz, um golpe do bicho faz levantar.
        p.LastFightTick = long.MinValue / 2; m.Target = null; p.Walker.Stop(); a.Map.Tick();
        a.Map.Sit(p, true); a.Map.Tick();
        bool sat = p.SatTick > 0;
        m.Target = p; a.Run(6);
        Assert.True(sat && p.LastFightTick > 0 && p.SatTick == 0);
    }

    [Fact]
    public void Outro_nasce_no_lugar_do_que_caiu()
    {
        var a = new Arena(8);
        var (p, _) = a.Enter(Grove);
        var m = a.Closest(p, "coelho");
        m.Health = 1; int before = a.Map.MonstersAlive;
        for (int i = 0; i < 600 && m.Alive; i++) { a.Hunt(p, m); a.Map.Tick(); }
        Assert.Equal(before - 1, a.Map.MonstersAlive);
        a.Run(3); Assert.False(m.InWorld);
        a.Run(13); Assert.True(m is { Alive: true, InWorld: true });
        Assert.Equal(m.MaxHealth, m.Health);
    }

    [Fact]
    public void Quarenta_pessoas_a_esmo_por_tres_minutos_nao_quebram_nada()
    {
        var a = new Arena(9); var random = new Random(9); var map = RulesTests.Content().Maps["patio_dos_aprendizes"];
        for (int i = 0; i < 40; i++) a.Enter(map.Spawns[i % map.Spawns.Count]);
        int falls = 0, kills = 0; var alive = a.Map.Monsters.Select(m => m.Alive).ToArray();
        for (int t = 0; t < 180 * 20; t++)
        {
            foreach (var (p, ear) in a.Everyone)
            {
                if (random.Next(20) != 0) continue;
                if (!p.Alive) { falls++; a.Map.Rise(p); continue; }
                if (random.Next(3) == 0) a.Map.Move(p, new Vec2(random.NextSingle() * 60, random.NextSingle() * 44), t);
                else if (a.Closest(p, new[] { "coelho", "raposa", "lobo" }[random.Next(3)]) is { } m) a.Hunt(p, m);
                ear.Snapshots.Clear();
            }
            a.Map.Tick();
            for (int i = 0; i < alive.Length; i++)
            {
                var m = a.Map.Monsters[i];
                Assert.True(map.IsWalkable(m.Walker.Position), $"{m.Name} na parede em {m.Walker.Position}");
                Assert.InRange(m.Health, 0, m.MaxHealth);
                if (alive[i] && !m.Alive) kills++;
                alive[i] = m.Alive;
            }
            foreach (var (p, _) in a.Everyone) Assert.InRange(p.Health, 0, p.MaxHealth);
        }
        TestContext.Current.TestOutputHelper?.WriteLine($"{kills} abates, {falls} vezes alguém estava caído");
        Assert.True(kills > 10 && falls > 0);
    }
}
