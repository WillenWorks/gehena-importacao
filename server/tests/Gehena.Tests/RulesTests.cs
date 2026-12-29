using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Gehena.Content;
using Gehena.Rules;

namespace Gehena.Tests;

public class RulesTests
{
    internal static string Root()
    {
        for (var d = new DirectoryInfo(AppContext.BaseDirectory); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, "Gehena.slnx"))) return d.FullName;
        throw new DirectoryNotFoundException("Raiz do repositório não encontrada.");
    }

    internal static GameContent Content() => GameContent.Load(Path.Combine(Root(), "content"));
    private static MapGrid Map(params string[] rows) => MapGrid.Parse("id: teste\n---\n" + string.Join("\n", rows));

    [Fact]
    public void Primeira_linha_do_mapa_e_o_norte()
    {
        var m = Map("S#", "..");
        Assert.True(m.IsWalkable(0, 1));
        Assert.False(m.IsWalkable(1, 1));
        Assert.Equal(new Vec2(0.5f, 1.5f), m.Spawns[0]);
    }

    [Theory]
    [InlineData("S.", "...")]
    [InlineData("S?", "..")]
    [InlineData("..", "..")]
    public void Mapa_defeituoso_e_recusado(params string[] rows) => Assert.Throws<FormatException>(() => Map(rows));

    [Fact]
    public void Toda_aparencia_da_criacao_vai_e_volta_num_numero_so()
    {
        var seen = new HashSet<int>();
        foreach (bool female in new[] { false, true })
            for (int s = 0; s < Look.Skins.Length; s++)
                for (int e = 0; e < Look.EyeColors.Length; e++)
                    for (int h = 0; h < Look.Hairs; h++)
                        for (int c = 0; c < Look.HairColors.Length; c++)
                        {
                            var look = new Look(female, s, e, h, c);
                            Assert.True(look.Valid && seen.Add(look.Pack()) && Look.Unpack(look.Pack()).Equals(look));
                        }
        foreach (int strange in new[] { 0, -1, int.MaxValue, 1 | 9 << 2, 1 | 9 << 12 }) Assert.Equal(Look.Default, Look.Unpack(strange));
    }

    [Fact]
    public void Ninguem_corta_quina_de_parede()
    {
        var m = Map("#.", "S#");
        Assert.False(m.HasClearLine(m.CenterOf(0, 0), m.CenterOf(1, 1)));
        Assert.False(new PathFinder(m).Find(m.CenterOf(0, 0), m.CenterOf(1, 1), new List<Vec2>()));
    }

    [Fact]
    public void Caminho_contorna_parede()
    {
        // Este é o defeito do projeto anterior: parar diante do obstáculo.
        var m = Map(".....", ".###.", ".#S#.", ".#.#.", ".....");
        var w = new Walker(m.CenterOf(2, 2), 4.5f);
        Assert.True(w.WalkTo(m.CenterOf(2, 4), new PathFinder(m)));
        for (int i = 0; i < 200 && w.IsMoving; i++) { w.Advance(0.05f); Assert.True(m.IsWalkable(w.Position), $"dentro da parede em {w.Position}"); }
        Assert.Equal(m.CenterOf(2, 4), w.Position);
    }

    [Fact]
    public void Destino_bloqueado_leva_ao_ponto_mais_proximo()
    {
        var m = Map("S....", ".....", "...##", "...#.");
        var path = new List<Vec2>();
        Assert.True(new PathFinder(m).Find(m.CenterOf(0, 3), m.CenterOf(4, 0), path));
        Assert.True((path[^1] - m.CenterOf(4, 0)).Length <= 2.3f);
    }

    [Fact]
    public void Dez_mil_caminhos_no_mapa_real_nunca_atravessam_parede()
    {
        var m = Content().Maps["patio_dos_aprendizes"];
        var finder = new PathFinder(m); var again = new PathFinder(m);
        var random = new Random(7); var path = new List<Vec2>(); var same = new List<Vec2>();
        Vec2 Any() => new(random.NextSingle() * m.WorldWidth, random.NextSingle() * m.WorldHeight);
        int found = 0;
        for (int i = 0; i < 10_000; i++)
        {
            Vec2 from = Any(), to = Any();
            if (!m.IsWalkable(from) || !finder.Find(from, to, path)) continue;
            found++;
            Vec2 at = from;
            foreach (var p in path) { Assert.True(m.HasClearLine(at, p), $"{from} -> {to}: trecho {at} -> {p}"); at = p; }
            if (m.IsWalkable(to)) Assert.Equal(m.KeepClear(to), at);
            // Mesma pergunta, mesma resposta: é o que permite ao client prever.
            again.Find(from, to, same); Assert.Equal(path, same);
        }
        Assert.True(found > 5000, $"só {found} caminhos");
    }

    [Fact]
    public void Corpo_nao_entra_na_parede_e_pedir_de_novo_no_caminho_nao_atrasa()
    {
        var m = Content().Maps["patio_dos_aprendizes"];
        var finder = new PathFinder(m); var random = new Random(3);
        Vec2 Any() { while (true) { var p = new Vec2(random.NextSingle() * m.WorldWidth, random.NextSingle() * m.WorldHeight); if (m.IsWalkable(p)) return m.KeepClear(p); } }
        bool Fits(Vec2 p, float r) => Enumerable.Range(0, 16).All(k => m.IsWalkable(p + new Vec2(MathF.Sin(k * MathF.PI / 8), MathF.Cos(k * MathF.PI / 8)) * r));
        int walks = 0, steps = 0, tight = 0;
        for (int i = 0; i < 1500; i++)
        {
            Vec2 from = Any(), to = Any();
            Assert.True(Fits(from, WorldRules.BodyRadius - 0.01f), $"{from}");
            var once = new Walker(from, WorldRules.WalkSpeed); var nagging = new Walker(from, WorldRules.WalkSpeed);
            if (!once.WalkTo(to, finder) || (once.Path[^1] - to).Length > 0.01f) continue;
            walks++;
            int Time(Walker w, int every)
            {
                w.WalkTo(to, finder); int n = 0;
                for (; w.IsMoving && n < 2000; n++) { if (every > 0 && n % every == 0) w.WalkTo(to, finder); w.Advance(WorldRules.TickSeconds); steps++; if (!Fits(w.Position, 0.15f)) tight++; }
                return n;
            }
            int plain = Time(once, 0), often = Time(nagging, 1 + i % 3);
            Assert.True(often <= plain * 1.05 + 3, $"{from} -> {to}: {plain} ciclos, e {often} pedindo de novo");
        }
        Assert.True(walks > 1000, $"só {walks}");
        Assert.True(tight < steps * 0.002, $"{tight} de {steps} passos com o corpo na parede");
    }

    [Fact]
    public void Tecla_contra_a_parede_para_ou_desliza_mas_nunca_da_a_volta()
    {
        var m = Map(".......", ".......", "S.###..", ".......", ".......");
        Vec2 at = new(3.5f, 1.7f); // encostado por baixo de uma parede de um metro
        Assert.Equal(at, m.Step(at, new Vec2(0, 1), 1.6f));
        Vec2 slid = m.Step(at, new Vec2(1, 1), 1.6f);
        Assert.True(slid.X > 4 && slid.Z < 2, $"{slid}");
        Assert.Equal(new Vec2(3.5f, 0.3f), m.Step(at, new Vec2(0, -1), 1.6f));

        // No mapa real, de qualquer lugar e em qualquer direção: anda em linha reta, sem recuar, e chega aonde disse
        var yard = Content().Maps["patio_dos_aprendizes"]; var finder = new PathFinder(yard); var random = new Random(5); var path = new List<Vec2>(); int stuck = 0;
        for (int i = 0; i < 20_000; i++)
        {
            Vec2 from = yard.KeepClear(new Vec2(random.NextSingle() * 59.9f, random.NextSingle() * 43.9f));
            if (!yard.IsWalkable(from)) continue;
            double angle = random.NextDouble() * Math.PI * 2; Vec2 d = new((float)Math.Sin(angle), (float)Math.Cos(angle));
            Vec2 to = yard.Step(from, d, 1.6f);
            if (to.Equals(from)) { stuck++; continue; }
            Assert.True((to - from).Length < 2f && (to - from).X * d.X + (to - from).Z * d.Z > 0, $"{from} {d} -> {to}");
            Assert.True(finder.Find(from, to, path) && path.Count == 1 && (path[0] - to).Length < 0.01f, $"{from} -> {to}: {path.Count} trechos");
        }
        Assert.InRange(stuck, 1, 600);
    }

    [Fact]
    public void So_parede_para_a_flecha_mas_sal_e_lampada_param_o_passo()
    {
        var m = Map("S~.", ".L.", ".#.", ".O.");
        for (int row = 0; row < 4; row++)
        {
            Vec2 a = m.CenterOf(0, row), b = m.CenterOf(2, row);
            Assert.False(m.HasClearLine(a, b));
            Assert.Equal(m.TileAt(1, row) != '#', m.HasClearSight(a, b));
        }
    }

    [Fact]
    public void Velocidade_nao_depende_do_tamanho_do_passo()
    {
        var m = Map("S.........");
        var w = new Walker(m.CenterOf(0, 0), 4.5f);
        w.WalkTo(m.CenterOf(9, 0), new PathFinder(m));
        for (int i = 0; i < 20; i++) w.Advance(0.05f);
        Assert.Equal(0.5f + 4.5f, w.Position.X, 3);
    }

    [Theory]
    [InlineData(5, 1)] [InlineData(29, 1)] [InlineData(30, 2)] [InlineData(49, 2)] [InlineData(50, 3)] [InlineData(69, 3)] [InlineData(70, 4)]
    public void Custo_do_atributo_sobe_nas_faixas(int current, int cost) => Assert.Equal(cost, Attributes.CostToRaise(current));

    [Fact]
    public void Ficha_soma_o_que_gastou()
    {
        var a = Attributes.Start;
        Assert.Equal(0, a.PointsSpent());
        a.Strength = 31; a.Faith = 6;
        Assert.Equal(25 + 2 + 1, a.PointsSpent());
        Assert.Equal(87, Attributes.PointsEarned(30));
    }

    // Valores produzidos por tools/balanceamento/classes.py --csv. Se um lado mudar sozinho, isto quebra.
    [Theory]
    [MemberData(nameof(SimulatorValues))]
    public void Formulas_batem_com_o_simulador(string id, int level, int[] attributes, double[] expected)
    {
        var a = new Attributes();
        for (int i = 0; i < Attributes.Count; i++) a[(Gehena.Rules.Attribute)i] = attributes[i];
        Assert.True(a.PointsSpent() <= Attributes.PointsEarned(level));
        var content = Content(); var worn = content.Starting[id].Worn.Select(i => content.Items[i]).ToList();
        var s = Combat.Compute(content.Classes[id], level, a, Gear.Of(id, worn.Find(i => i.Place == ItemPlace.Weapon), worn.Find(i => i.Place == ItemPlace.Arm), true));
        double[] found = { s.MaxHealth, s.Power, s.Defense, s.Grace, s.AttackInterval, s.Accuracy, s.CastTime, s.Dodge, s.MaxResource, s.ResourcePerSecond, s.RecoveryPerSecond, s.Healing, s.Blow, s.DamageTaken };
        for (int i = 0; i < found.Length; i++) Assert.True(Math.Abs(found[i] - expected[i]) <= 1e-4 * Math.Max(1, expected[i]), $"{id}, coluna {i}: {found[i]} e {expected[i]}");
    }

    public static IEnumerable<object[]> SimulatorValues()
    {
        foreach (string line in File.ReadAllLines(Path.Combine(Root(), "server", "tests", "Gehena.Tests", "simulador.csv")))
        {
            if (line.StartsWith('#') || line.Length == 0) continue;
            string[] v = line.Split(',');
            yield return new object[] { v[0], int.Parse(v[1]), v[2..8].Select(int.Parse).ToArray(), v[8..].Select(n => double.Parse(n, System.Globalization.CultureInfo.InvariantCulture)).ToArray() };
        }
    }

    [Fact]
    public void Cada_elemento_natural_vence_dois_e_perde_para_dois_e_nenhum_trio_cobre_tudo()
    {
        var natural = new[] { Element.Fire, Element.Water, Element.Ice, Element.Lightning, Element.Earth, Element.Nature };
        foreach (var e in natural)
        {
            Assert.Equal(2, natural.Count(o => Elements.Advantage(e, o) == 1));
            Assert.Equal(2, natural.Count(o => Elements.Advantage(o, e) == 1));
            Assert.Equal(-1, Elements.Advantage(e, e));
            Assert.Equal(0, Elements.Advantage(Element.Neutral, e));
            foreach (var o in natural) if (Elements.Beats(e, o)) Assert.Equal(-1, Elements.Advantage(o, e));
        }
        foreach (var a in natural) foreach (var b in natural) foreach (var c in natural)
            Assert.Contains(natural, target => !Elements.Beats(a, target) && !Elements.Beats(b, target) && !Elements.Beats(c, target));
        Assert.Equal(new[] { Element.Lightning }, natural.Where(t => !new[] { Element.Fire, Element.Water, Element.Lightning }.Any(m => Elements.Beats(m, t))));
    }

    [Fact]
    public void Ritmo_dos_niveis_segue_as_metas()
    {
        double Hours(int to) => Enumerable.Range(1, to - 1).Sum(l => Progression.ToNext(l) / (4.5 * Progression.FromMonster(l, l))) / 60;
        Assert.InRange(Hours(10), 0.8, 1.2);
        Assert.InRange(Hours(20), 5, 7);
        Assert.InRange(Hours(30), 13, 17);
        for (int l = 1; l < 60; l++) Assert.True(Progression.ToNext(l + 1) > Progression.ToNext(l));
        Assert.True(Progression.FromMonster(1, 20) < Progression.FromMonster(20, 20) / 10);
        Assert.Equal((0, 12), (Progression.SkillPointsEarned(1), Progression.SkillPointsEarned(13)));

        // Quem caça monstros do próprio nível, da troca de classe em diante
        int classLevel = 1; double left = 0; var at = new Dictionary<int, int>();
        for (int l = Progression.ClassChangeLevel; l < 60; l++)
        {
            left += Progression.ToNext(l);
            while (classLevel < 30 && left >= Progression.ToNextClass(classLevel)) { left -= Progression.ToNextClass(classLevel++); at[classLevel] = l; }
        }
        // A classe é mais lenta em qualquer altura, e não só na média
        for (int c = 2; c <= 30; c++) Assert.True(at[c] - Progression.ClassChangeLevel >= c - 1, $"classe {c} já no nível {at[c]}");
        for (int c = 1; c < 30; c++) Assert.True(Progression.ToNextClass(c) > 1.6 * Progression.ToNext(Progression.ClassChangeLevel + c - 1), $"classe {c}");
        Assert.InRange(at[13], 29, 32);
        Assert.InRange(at[30], 57, 60);
        for (int c = 1; c < 30; c++) Assert.True(Progression.ToNextClass(c + 1) > Progression.ToNextClass(c));
    }

    [Fact]
    public void Defesa_nunca_zera_o_dano()
    {
        Assert.Equal(1f, Combat.DamageTaken(0, 10));
        Assert.InRange(Combat.DamageTaken(1e6f, 1), 1e-6f, 0.01f);
    }

    [Fact]
    public void Conteudo_do_repositorio_e_valido() => Assert.NotEmpty(Content().Maps);

    [Fact]
    public void Validador_mostra_todos_os_problemas()
    {
        string dir = Directory.CreateTempSubdirectory("gehena").FullName;
        try
        {
            foreach (string s in new[] { "mapas", "balanceamento", "monstros", "povoamento", "npcs" }) Directory.CreateDirectory(Path.Combine(dir, s));
            File.WriteAllText(Path.Combine(dir, "mapas", "a.txt"), "id: outro\n---\nS#S\n");
            File.WriteAllText(Path.Combine(dir, "monstros", "bicho.yaml"), "id: bicho\nnome: Bicho\nnivel: 99\nfamilia: praga\ncomportamento: bando\n");
            File.WriteAllText(Path.Combine(dir, "monstros", "erro.yaml"), "id: erro\nnivelx: 1\n");
            var e = Assert.Throws<ContentException>(() => GameContent.Load(dir));
            string all = string.Join("\n", e.Problems);
            foreach (string expected in new[] { "diferente do arquivo", "isolada", "nível fora", "falta a fonte", "erro.yaml", "falta 'mago'" }) Assert.Contains(expected, all);
        }
        finally { Directory.Delete(dir, true); }
    }
}
