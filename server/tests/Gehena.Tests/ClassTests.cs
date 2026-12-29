using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;
using Attribute = Gehena.Rules.Attribute;

namespace Gehena.Tests;

/// <summary>Níveis, pontos, troca de classe e as quatorze habilidades, dentro do mapa de verdade.</summary>
public class ClassTests
{
    private static readonly Vec2 Master = new(31.5f, 24.5f), Lamp = new(28.5f, 19.5f);

    private static Progress At(string id, int level, params (Attribute, int)[] raised) => At(id, level, 1, raised);

    private static Progress At(string id, int level, int classLevel, params (Attribute, int)[] raised)
    {
        var a = Attributes.Start;
        foreach (var (which, value) in raised) a[which] = value;
        return new Progress(id, level, 0, a, new Dictionary<string, int>(), int.MaxValue, classLevel);
    }

    private static (CombatTests.Arena Arena, Player P, CombatTests.Ear Ear, Monster M) Duel(string id, int level, int seed = 1, float gap = 1, Element element = Element.Neutral, params (Attribute, int)[] raised)
    {
        var a = new CombatTests.Arena(seed);
        var (p, ear) = a.Enter(Lamp, progress: At(id, level, raised));
        var m = a.Map.Monsters[0];
        foreach (var o in a.Map.Monsters) if (o != m) { o.Health = 0; o.RespawnTick = long.MaxValue; }
        // Um saco de pancada: não anda, não revida e não cai
        m.Walker = new Walker(Lamp + new Vec2(gap, 0), 0.001f); m.Home = m.Walker.Position; m.MaxHealth = m.Health = 1_000_000; m.NextWanderTick = long.MaxValue; m.NextAttackTick = long.MaxValue / 2; m.Element = element;
        return (a, p, ear, m);
    }

    [Fact]
    public void Aprendiz_sobe_ate_dez_e_para()
    {
        var a = new CombatTests.Arena(1, xpRate: 100);
        var (p, ear) = a.Enter(new Vec2(12.5f, 11.5f));
        for (int i = 0; i < 20 * 400 && p.Level < 10; i++) { p.Health = p.MaxHealth; a.Hunt(p, a.Closest(p, "coelho")); a.Map.Tick(); }
        Assert.Equal((10, 0L, 27, 0), (p.Level, p.Xp, p.Attributes.PointsLeft(p.Level), p.SkillPointsLeft));
        a.Run(60);
        Assert.Equal((10, 0L), (p.Level, p.Xp));
        Assert.Equal((10, 0, 4), (ear.Sheet!.Level, ear.Sheet.XpToNext, ear.Sheet.Choices.Count));
        Assert.All(ear.Sheet.Skills, s => Assert.Equal((1, 1, ""), (s.Level, s.MaxLevel, s.NextText)));
    }

    [Fact]
    public void Personagem_e_classe_sobem_separados_e_a_classe_nova_comeca_no_um()
    {
        var a = new CombatTests.Arena(1, xpRate: 400); var id = Guid.NewGuid();
        var (p, ear) = a.Enter(Master + new Vec2(1, -1), character: id, progress: At("aprendiz", 10));
        Assert.Equal((1, 1, 0), (ear.Sheet!.ClassLevel, ear.Sheet.MaxClassLevel, ear.Sheet.ClassXpToNext));
        a.Map.ChooseClass(p, "arqueiro"); a.Map.Tick();
        Assert.Equal((10, 1, 30, Progression.ToNextClass(1)), (ear.Sheet!.Level, ear.Sheet.ClassLevel, ear.Sheet.MaxClassLevel, ear.Sheet.ClassXpToNext));

        void Win() { var m = a.Map.Monsters.First(x => x.Kind == "urso"); if (!m.Alive) { m.Health = m.MaxHealth; m.InWorld = true; m.Returning = false; } p.Health = p.MaxHealth; m.Wounds.Clear(); m.Health = 1; m.Walker = new Walker(p.Walker.Position + new Vec2(1, 0), 4); m.Home = m.Walker.Position; a.Map.Attack(p, m.Id); for (int i = 0; i < 200 && m.Alive; i++) a.Map.Tick(); Assert.False(m.Alive); }
        Win(); a.Map.Tick();
        long gained = p.ClassXp + Enumerable.Range(1, p.ClassLevel - 1).Sum(c => (long)Progression.ToNextClass(c));
        Assert.Equal(gained, p.Xp + Enumerable.Range(10, p.Level - 10).Sum(l => (long)Progression.ToNext(l)));
        Assert.True(p.ClassLevel > 1 && p.ClassLevel - 1 < p.Level - 10, $"classe {p.ClassLevel}, nível {p.Level}");
        Assert.Equal((p.ClassLevel, p.ClassLevel - 1), (ear.Sheet!.ClassLevel, ear.Sheet.SkillPoints));

        // A classe para no 30 e o personagem continua; ao voltar, está tudo como ficou
        p.ClassLevel = 29; p.ClassXp = Progression.ToNextClass(29) - 1; p.Level = 20; p.Xp = 0;
        Win(); a.Map.Tick();
        Assert.Equal((30, 0L, 0), (p.ClassLevel, p.ClassXp, ear.Sheet!.ClassXpToNext));
        Assert.True(p.Xp > 0);
        long xp = p.Xp; a.Map.Leave(p); a.Map.Tick();
        var (back, _) = a.Enter(Lamp, character: id);
        Assert.Equal((20, xp, 30, 0L), (back.Level, back.Xp, back.ClassLevel, back.ClassXp));
    }

    [Fact]
    public void Experiencia_se_divide_pelo_que_cada_um_tirou()
    {
        var a = new CombatTests.Arena(3, xpRate: 1);
        var (p, _) = a.Enter(Lamp); var (q, _) = a.Enter(Lamp);
        var m = a.Map.Monsters[0];
        m.Walker = new Walker(Lamp + new Vec2(1, 0), 0); m.Health = 1;
        m.Wounds[p] = 30; m.Wounds[q] = 90;
        a.Map.Attack(q, m.Id);
        for (int i = 0; i < 200 && m.Alive; i++) a.Map.Tick();
        // 13 de experiência no total; o golpe final de q tirou 1
        Assert.Equal((4L, 10L), (p.Xp, q.Xp));
    }

    [Fact]
    public void Pontos_de_atributo_nao_passam_do_que_o_nivel_deu()
    {
        var (a, p, ear, _) = Duel("aprendiz", 4);
        float before = p.MaxHealth;
        for (int i = 0; i < 5; i++) a.Map.RaiseAttribute(p, (int)Attribute.Vitality, 10);
        a.Map.RaiseAttribute(p, (int)Attribute.Strength, 1);
        a.Map.Tick();
        Assert.Equal((14, 5, 0), (p.Attributes.Vitality, p.Attributes.Strength, ear.Sheet!.Points));
        Assert.True(p.MaxHealth > before);
        // Aprendiz não tem pontos de classe
        a.Map.RaiseSkill(p, "golpe_forte"); a.Map.RaiseSkill(p, "fogo"); a.Map.Tick();
        Assert.Equal(1, p.Skills["golpe_forte"]);
        Assert.False(p.Skills.ContainsKey("fogo"));
    }

    [Theory]
    [InlineData("espadachim")] [InlineData("mago")] [InlineData("clerigo")] [InlineData("arqueiro")]
    public void Troca_de_classe_so_no_dez_e_perto_do_mestre_devolve_os_pontos_e_fica_gravada(string to)
    {
        var a = new CombatTests.Arena(1); var id = Guid.NewGuid();
        var (p, ear) = a.Enter(Master + new Vec2(0, -1), progress: At("aprendiz", 9));
        a.Map.ChooseClass(p, to); a.Map.Tick();
        Assert.Equal("aprendiz", p.Class.Id);

        var (far, _) = a.Enter(new Vec2(12.5f, 11.5f), progress: At("aprendiz", 10));
        a.Map.ChooseClass(far, to); a.Map.Tick();
        Assert.Equal("aprendiz", far.Class.Id);

        var (q, seen) = a.Enter(Master + new Vec2(1, -1), character: id, progress: At("aprendiz", 10, (Attribute.Strength, 32)));
        foreach (string wrong in new[] { "aprendiz", "nada" }) { a.Map.ChooseClass(q, wrong); a.Map.Tick(); Assert.Equal("aprendiz", q.Class.Id); }
        ear.Snapshots.Clear();
        a.Map.ChooseClass(q, to); a.Run(0.3);
        Assert.Equal((to, 10, 27, 3), (q.Class.Id, q.Level, q.Attributes.PointsLeft(10), q.Skills.Count));
        Assert.Equal((to, 0), (seen.Sheet!.ClassId, seen.Sheet.Choices.Count));
        // Quem está por perto fica sabendo sem a pessoa sumir
        Assert.Contains(ear.Snapshots.SelectMany(s => s.Entered), e => e.Id == q.Id && e.Kind == to);
        Assert.DoesNotContain(ear.Snapshots.SelectMany(s => s.Left), i => i == q.Id);
        // Não dá para trocar de novo, e volta igual
        a.Map.ChooseClass(q, "mago"); a.Map.ChooseClass(q, "arqueiro"); a.Map.Tick();
        Assert.Equal(to, q.Class.Id);
        a.Map.Leave(q); a.Map.Tick();
        var (back, _) = a.Enter(Lamp, character: id);
        Assert.Equal((to, 10, 3), (back.Class.Id, back.Level, back.Skills.Count));
    }

    [Theory]
    [InlineData("aprendiz", "golpe_forte", 1.0f)] [InlineData("espadachim", "golpe_violento", 1.0f)] [InlineData("espadachim", "estocada", 3.8f)]
    [InlineData("mago", "fogo", 8.5f)] [InlineData("mago", "agua", 8.5f)] [InlineData("mago", "raio", 8.5f)]
    [InlineData("arqueiro", "flecha_forte", 9.5f)] [InlineData("arqueiro", "tiro_duplo", 7.5f)]
    public void Golpe_de_habilidade_bate_mais_forte_gasta_mp_e_respeita_recarga(string id, string skill, float gap)
    {
        var (a, p, ear, m) = Duel(id, id == "aprendiz" ? 5 : 15, gap: gap);
        var s = p.Class.Skills.Find(k => k.Id == skill)!;
        float before = p.Resource;
        a.Map.UseSkill(p, skill, m.Id);
        for (int i = 0; i < 100 && !ear.Snapshots.Any(x => x.Acts.Any(t => t.Phase == ActPhase.Done)); i++) a.Map.Tick();
        a.Map.Attack(p, 0); a.Run(0.2);
        var hits = ear.Snapshots.SelectMany(x => x.Hits).Where(h => h.From == p.Id).ToList();
        Assert.Equal(s.Strikes, hits.Count);
        Assert.InRange(before - p.Resource, s.Cost - 5, s.Cost);
        Assert.Equal(s.Cast > 0, ear.Snapshots.Any(x => x.Acts.Any(t => t.Phase == ActPhase.Casting)));
        // Insistir não fura a recarga
        ear.Snapshots.Clear(); int uses = 0;
        for (int i = 0; i < 20 * 12; i++) { p.Resource = p.Stats.MaxResource; m.LastReachTick = long.MaxValue / 2; a.Map.UseSkill(p, skill, m.Id); a.Map.Tick(); }
        uses = ear.Snapshots.SelectMany(x => x.Acts).Count(t => t.Phase == ActPhase.Done);
        double each = Math.Max(s.Cooldown, s.Kind == SkillKind.Magic ? 0.5 : p.Stats.AttackInterval) + (s.Cooldown <= 1 ? s.Cast * p.Stats.CastTime : 0);
        Assert.InRange(uses, (int)(12 / each * 0.6), (int)Math.Ceiling(12 / each) + 1);
    }

    [Fact]
    public void Habilidade_nao_sai_sem_mp_de_longe_de_outra_classe_nem_em_alvo_errado()
    {
        var (a, p, ear, m) = Duel("espadachim", 15, gap: 6);
        void Try(string skill, int target) { a.Map.UseSkill(p, skill, target); a.Run(2); }
        Try("golpe_violento", m.Id); Try("estocada", m.Id); Try("fogo", m.Id); Try("nada", m.Id);
        Try("estocada", p.Id); Try("resistir", m.Id); Try("estocada", 2_000_000); Try("estocada", -1);
        p.Walker = new Walker(m.Walker.Position - new Vec2(1, 0), WorldRules.WalkSpeed);
        p.Resource = 0; a.Map.UseSkill(p, "golpe_violento", m.Id); a.Map.Tick();
        Assert.Null(p.Order);
        // Nada saiu, e cada pedido válido voltou com o motivo
        var acts = ear.Snapshots.SelectMany(s => s.Acts).ToList();
        Assert.DoesNotContain(acts, t => t.Phase != ActPhase.Cancelled);
        Assert.Equal((Stopped.OutOfReach, "Golpe Violento"), (acts[0].Why, acts[0].Name));
        Assert.Contains(acts, t => t.Why == Stopped.NoResource);
        Assert.Equal(m.MaxHealth, m.Health);
    }

    [Fact]
    public void Conjuracao_vira_para_o_alvo_mostra_quanto_dura_e_so_parede_impede()
    {
        // O alvo atrás de quem conjura, com o sal, a lâmpada ou nada no meio: sai. Com uma parede: não sai.
        foreach (var (from, to, works) in new[] { (Lamp, Lamp + new Vec2(-4, -3), true), (new Vec2(25.5f, 19.5f), new Vec2(25.5f, 15.5f), true), (new Vec2(12.5f, 27.5f), new Vec2(16.5f, 27.5f), false) })
        {
            var (a, p, ear, m) = Duel("mago", 15, gap: 5);
            p.Walker = new Walker(from, WorldRules.WalkSpeed); p.Walker.Face(from + (from - to)); m.Walker = new Walker(to, 0); m.Home = to; p.NextAttackAt = 0;
            a.Map.UseSkill(p, "fogo", m.Id); a.Map.Tick();
            if (!works) { a.Run(2); Assert.Equal(Stopped.OutOfReach, ear.Snapshots.SelectMany(s => s.Acts).Single().Why); Assert.Equal(m.MaxHealth, m.Health); continue; }
            Assert.NotNull(p.Cast);
            Assert.Equal(MathF.Atan2(to.X - from.X, to.Z - from.Z), p.Walker.Heading, 2);
            int started = (int)a.Map.TickNow;
            while (p.Cast != null) a.Map.Tick();
            float took = (a.Map.TickNow - started) * WorldRules.TickSeconds;
            a.Run(0.2);
            var acts = ear.Snapshots.SelectMany(s => s.Acts).ToList();
            Assert.Equal(new[] { ActPhase.Casting, ActPhase.Done }, acts.Select(t => t.Phase));
            Assert.InRange(took, acts[0].Seconds - 0.06f, acts[0].Seconds + 0.06f); // a barra termina junto com a magia
            Assert.Equal(ear.Sheet!.Skills.Single(s => s.Id == "fogo").Cast, acts[0].Seconds, 3);
            Assert.True(acts[1].Pause > 0 && acts[1].Seconds > acts[1].Pause);
            Assert.True(m.Health < m.MaxHealth);
        }
    }

    [Fact]
    public void Magia_comecada_acerta_quem_fugiu_mas_nao_comeca_sem_ver()
    {
        // Longe, atrás de uma parede, ou desistindo da luta e voltando para casa
        foreach (var (to, home) in new[] { (new Vec2(5.5f, 5.5f), false), (new Vec2(28.5f, 35.5f), false), (Lamp + new Vec2(6, 0), true) })
        {
            var (a, p, ear, m) = Duel("mago", 15, gap: 5);
            var other = a.Enter(Lamp + new Vec2(-1, 0), name: "Davi").Ear;
            a.Map.UseSkill(p, "fogo", m.Id); a.Run(0.3);
            Assert.NotNull(p.Cast);
            Assert.Contains(other.Snapshots.SelectMany(s => s.Acts), t => t is { Phase: ActPhase.Casting, Name: "Fogo", Seconds: > 1 }); // quem está por perto vê a conjuração
            m.Walker = new Walker(to, 0.001f); m.Target = null; if (home) { m.Returning = true; m.Walker.WalkTo(Lamp, new PathFinder(RulesTests.Content().Maps["patio_dos_aprendizes"])); }
            a.Run(2.5);
            Assert.True(m.Health < m.MaxHealth, $"{to}");
            // A próxima não começa: já não se vê o alvo
            float left = m.Health; ear.Snapshots.Clear();
            a.Map.UseSkill(p, "fogo", m.Id); a.Run(2.5);
            Assert.Equal(left, m.Health);
            Assert.DoesNotContain(ear.Snapshots.SelectMany(s => s.Acts), t => t.Phase != ActPhase.Cancelled);
        }
    }

    [Fact]
    public void Flecha_nao_sai_sem_ver_e_sai_quando_o_alvo_aparece()
    {
        var (a, p, _, m) = Duel("arqueiro", 15, gap: 5);
        Vec2 open = m.Walker.Position;
        m.Walker = new Walker(new Vec2(28.5f, 35.5f), 0.001f); p.Walker = new Walker(new Vec2(24.5f, 29.5f), WorldRules.WalkSpeed); // do outro lado da parede do salão, a menos de 8 m
        Assert.True((m.Walker.Position - p.Walker.Position).Length < p.Gear.Range);
        a.Map.Attack(p, m.Id); a.Run(4);
        Assert.Equal(m.MaxHealth, m.Health);
        // Continua com o alvo escolhido: assim que ele aparece, atira
        m.Walker = new Walker(p.Walker.Position + new Vec2(4, 0), 0.001f); a.Run(6);
        Assert.True(m.Health < m.MaxHealth);
    }

    [Fact]
    public void Andar_interrompe_a_conjuracao_sem_gastar_mp()
    {
        var (a, p, ear, m) = Duel("mago", 15, gap: 7);
        a.Map.UseSkill(p, "fogo", m.Id); a.Run(0.4);
        Assert.NotNull(p.Cast);
        float mp = p.Resource;
        a.Map.Move(p, Lamp + new Vec2(0, 2), 1); a.Run(2);
        Assert.Null(p.Cast);
        Assert.Contains(ear.Snapshots.SelectMany(s => s.Acts), t => t.Phase == ActPhase.Cancelled && t.Why == Stopped.Moved);
        Assert.Equal(m.MaxHealth, m.Health);
        Assert.True(p.Resource >= mp);
    }

    [Theory]
    [InlineData(Element.Neutral, 1.0, 0)] [InlineData(Element.Earth, 1.4, 1)] [InlineData(Element.Fire, 1.4, 1)] [InlineData(Element.Water, 0.7, -1)] [InlineData(Element.Lightning, 0.7, -1)] [InlineData(Element.Light, 1.0, 0)]
    public void Elemento_do_alvo_muda_o_dano_da_agua(Element target, double factor, int shown)
    {
        double Average(Element e, out int advantage)
        {
            var (a, p, ear, m) = Duel("mago", 20, gap: 5, element: e);
            for (int i = 0; i < 20 * 120; i++) { p.Resource = p.Stats.MaxResource; m.LastReachTick = long.MaxValue / 2; if (p.Cast is null) a.Map.UseSkill(p, "agua", m.Id); a.Map.Tick(); }
            var hits = ear.Snapshots.SelectMany(s => s.Hits).Where(h => h.Element == (byte)Element.Water && !h.Grace).ToList();
            advantage = hits[0].Advantage;
            Assert.True(hits.Count > 30, $"só {hits.Count} magias");
            return hits.Average(h => h.Damage);
        }
        double found = Average(target, out int sign) / Average(Element.Neutral, out _);
        Assert.InRange(found, factor * 0.97, factor * 1.03);
        Assert.Equal(shown, sign);
    }

    [Fact]
    public void Clerigo_cura_e_fortalece_outra_pessoa_e_o_reforco_acaba()
    {
        var a = new CombatTests.Arena(5);
        var (p, ear) = a.Enter(Lamp, progress: At("clerigo", 15));
        var (q, seen) = a.Enter(Lamp + new Vec2(5, 0), progress: At("arqueiro", 15));
        q.Health = 50; q.LastFightTick = long.MaxValue / 2;
        float mana = p.Resource;
        // Curar leva tempo, e andar no meio perde a cura sem gastar o MP
        a.Map.UseSkill(p, "cura", q.Id); a.Run(0.5);
        Assert.Equal((50f, true), (q.Health, p.Cast != null));
        Assert.Contains(seen.Snapshots.SelectMany(s => s.Acts), x => x.From == p.Id && x.Phase == ActPhase.Casting && x.Seconds > 0.8f);
        a.Map.Move(p, p.Walker.Position + new Vec2(0.5f, 0), 1); a.Run(1.5);
        Assert.Equal((50f, false), (q.Health, p.Cast != null)); Assert.True(p.Resource >= mana);
        a.Map.UseSkill(p, "cura", q.Id); a.Run(1.2);
        Assert.InRange(q.Health, 50 + p.Stats.Healing * 0.79f, 50 + p.Stats.Healing * 0.81f);
        Assert.Contains(seen.Snapshots.SelectMany(s => s.Hits), h => h.Heal && h.To == q.Id);

        var before = q.Stats;
        a.Run(1); a.Map.UseSkill(p, "bencao", q.Id); a.Run(1.5); a.Map.UseSkill(p, "passo_ligeiro", q.Id); a.Run(1);
        Assert.Equal(before.Power * 1.06f, q.Stats.Power, 2);
        Assert.Equal(before.Accuracy + 0.04f, q.Stats.Accuracy, 3);
        Assert.Equal(WorldRules.WalkSpeed * 1.05f, q.Stats.WalkSpeed, 3);
        Assert.Equal(2, seen.Sheet!.Boosts.Count);
        // Repetir renova, não soma
        a.Run(1); a.Map.UseSkill(p, "bencao", q.Id); a.Run(1);
        Assert.Equal(before.Power * 1.06f, q.Stats.Power, 2);

        Vec2 from = q.Walker.Position;
        a.Map.Move(q, from + new Vec2(10, 0), 1); a.Run(1);
        Assert.InRange((q.Walker.Position - from).Length, 4.65f, 4.8f);
        a.Run(185);
        Assert.Equal(before.Power, q.Stats.Power, 3);
        Assert.Empty(seen.Sheet!.Boosts);
        Assert.Equal(p.MaxHealth, p.Health);
    }

    [Fact]
    public void Resistir_corta_o_dano_e_mira_acerta_mais()
    {
        var (a, p, _, _) = Duel("espadachim", 15);
        a.Map.UseSkill(p, "resistir", p.Id); a.Map.Tick(); a.Map.Tick();
        Assert.Equal(0.73f, p.Stats.DamageTaken, 3);      // 15% da habilidade e 12% do escudo
        a.Run(11);
        Assert.Equal(0.88f, p.Stats.DamageTaken, 3);
        var (b, q, _, _) = Duel("arqueiro", 15);
        float before = q.Stats.Accuracy;
        b.Map.UseSkill(q, "mira", q.Id); b.Map.Tick(); b.Map.Tick();
        Assert.Equal(before + 0.06f, q.Stats.Accuracy, 3);
    }

    [Fact]
    public void Ponto_de_classe_melhora_a_habilidade_ate_o_nivel_cinco()
    {
        var (a, p, ear, _) = Duel("mago", 13);
        Assert.Equal((1, 0), (ear.Sheet!.ClassLevel, ear.Sheet.SkillPoints)); // o nível do personagem não dá ponto de habilidade
        p.ClassLevel = 4; p.Recompute(); a.Map.Tick();
        Assert.Equal(3, ear.Sheet!.SkillPoints);
        string before = ear.Sheet.Skills[0].Text;
        for (int i = 0; i < 9; i++) a.Map.RaiseSkill(p, "fogo");
        a.Map.Tick();
        Assert.Equal((4, 0), (p.Skills["fogo"], ear.Sheet!.SkillPoints));
        Assert.NotEqual(before, ear.Sheet.Skills[0].Text);
        p.ClassLevel = 30; for (int i = 0; i < 9; i++) a.Map.RaiseSkill(p, "fogo");
        a.Map.Tick();
        Assert.Equal((5, ""), (p.Skills["fogo"], ear.Sheet!.Skills[0].NextText));
    }

    [Fact]
    public void Quem_cai_perde_os_reforcos_e_a_conjuracao()
    {
        var (a, p, _, m) = Duel("clerigo", 15);
        a.Map.UseSkill(p, "bencao", p.Id); a.Run(0.7);
        Assert.Single(p.Boosts);
        p.Health = 0.5f; m.Target = p; m.NextAttackTick = 0; m.LastReachTick = 0; m.Home = m.Walker.Position;
        for (int i = 0; i < 400 && p.Alive; i++) { m.LastReachTick = long.MaxValue / 2; m.NextAttackTick = Math.Min(m.NextAttackTick, 1000); a.Map.Tick(); }
        Assert.False(p.Alive);
        Assert.Empty(p.Boosts);
        a.Map.UseSkill(p, "cura", p.Id); a.Run(1);
        Assert.False(p.Alive);
    }

    /// <summary>A luta inteira no servidor, com os pontos do nível, tem de ficar perto do que o simulador prevê.</summary>
    [Theory]
    [InlineData("espadachim", new[] { 23, 5, 9, 13, 5, 5 })] [InlineData("mago", new[] { 5, 5, 11, 11, 23, 5 })]
    [InlineData("clerigo", new[] { 17, 5, 5, 9, 5, 19 })] [InlineData("arqueiro", new[] { 5, 11, 23, 11, 5, 5 })]
    public void Toda_classe_vence_sozinha_um_monstro_do_proprio_nivel(string id, int[] attributes)
    {
        const int fights = 60; int won = 0; double time = 0, lost = 0;
        for (int seed = 0; seed < fights; seed++)
        {
            var a = new CombatTests.Arena(seed);
            var progress = At(id, 11, attributes.Select((v, i) => ((Attribute)i, v)).ToArray());
            var (p, _) = a.Enter(new Vec2(29.5f, 28.5f), progress: progress);
            Assert.True(p.Attributes.PointsSpent() <= Attributes.PointsEarned(11));
            var m = a.Map.Monsters.First(x => x.Kind == "salamandra"); m.Element = Element.Neutral;
            foreach (var o in a.Map.Monsters) if (o != m) { o.Health = 0; o.RespawnTick = long.MaxValue; }
            m.Walker = new Walker(new Vec2(29.5f, 33.5f), 4); m.Home = m.Walker.Position;
            int ticks = 0; string[] order = id == "mago" ? new[] { "raio", "fogo", "agua" } : p.Class.Skills.Select(s => s.Id).ToArray();
            while (p.Alive && m.Alive && ticks++ < 1200)
            {
                if (m.Returning) { m.Returning = false; m.Target = p; }
                a.Hunt(p, m);
                if (p.Cast is null && p.Order is null)
                    foreach (string skill in order)
                    {
                        var s = p.Class.Skills.Find(k => k.Id == skill)!;
                        if (p.Resource < s.Cost || p.ReadyAt.GetValueOrDefault(skill) > a.Map.TickNow || (s.Kind == SkillKind.Heal && p.Health > p.MaxHealth * 0.55f) || p.Boosts.ContainsKey(skill)) continue;
                        a.Map.UseSkill(p, skill, s.Target == SkillTarget.Enemy ? m.Id : p.Id);
                        break;
                    }
                a.Map.Tick();
            }
            if (m.Alive) continue;
            won++; time += ticks * WorldRules.TickSeconds; lost += 1 - p.Health / p.MaxHealth;
        }
        TestContext.Current.TestOutputHelper?.WriteLine($"{id}: vence {100.0 * won / fights:0}%, {time / won:0.0} s, perde {lost / won * 100:0}% da vida");
        Assert.True(won >= fights * 0.97, $"venceu {won} de {fights}");
        Assert.InRange(time / won, 4, 14);
    }

    /// <summary>
    /// Só vale para a zona do Aprendiz, que ainda não tem grupo, e para quem aguenta apanhar. Nas outras, ser cercado
    /// parado é para doer: a resposta é mobar andando ou ir em grupo. Aqui a pessoa briga parada e tenta vencer três.
    /// </summary>
    [Theory]
    [InlineData("raposa", "aprendiz", 4, new[] { 11, 5, 5, 8, 5, 5 })] [InlineData("salamandra", "espadachim", 13, new[] { 24, 5, 8, 18, 5, 5 })]
    public void Zona_agressiva_da_para_cacar_sozinho(string kind, string id, int level, int[] attributes)
    {
        const int tries = 40; int survived = 0, kills = 0, crowd = 0;
        for (int seed = 0; seed < tries; seed++)
        {
            var a = new CombatTests.Arena(seed, xpRate: 0);
            var group = a.Map.Monsters.Where(m => m.Kind == kind).ToList();
            var home = group[0].Group;
            // Chega pelo lado do centro do pátio, a doze metros.
            Vec2 middle = new(home.X, home.Z), to = Master - middle;
            var (p, _) = a.Enter(kind == "salamandra" ? new Vec2(29.5f, 29.5f) : middle + to * (12f / to.Length), progress: At(id, level, attributes.Select((v, i) => ((Attribute)i, v)).ToArray()));
            Assert.True(p.Attributes.PointsSpent() <= Attributes.PointsEarned(level), $"{p.Attributes.PointsSpent()} de {Attributes.PointsEarned(level)}");
            a.Run(3);
            int won = 0, most = 0;
            for (int t = 0; t < 20 * 90 && p.Alive && won < 3; t++)
            {
                var foes = group.Where(m => m.Alive && m.InWorld && m.Target == p).ToList();
                most = Math.Max(most, foes.Count);
                var foe = foes.OrderBy(m => m.Health).FirstOrDefault() ?? a.Closest(p, kind);
                if (foe is null) { a.Map.Tick(); continue; }
                bool was = foe.Alive;
                // Entre uma luta e outra descansa, como todo mundo faz.
                if (foes.Count > 0 || p.Health > p.MaxHealth * 0.9f)
                {
                    a.Hunt(p, foe);
                    if (p.Cast is null && p.Order is null)
                        foreach (var s in p.Class.Skills)
                        {
                            if (p.Resource < s.Cost || p.ReadyAt.GetValueOrDefault(s.Id) > a.Map.TickNow || (s.Kind == SkillKind.Heal && p.Health > p.MaxHealth * 0.6f) || p.Boosts.ContainsKey(s.Id)) continue;
                            a.Map.UseSkill(p, s.Id, s.Target == SkillTarget.Enemy ? foe.Id : p.Id);
                            break;
                        }
                }
                a.Map.Tick();
                if (was && !foe.Alive) won++;
            }
            kills += won; crowd += most;
            if (p.Alive) survived++;
        }
        TestContext.Current.TestOutputHelper?.WriteLine($"{kind} x {id} {level}: sobrevive {100.0 * survived / tries:0}%, vence {(double)kills / tries:0.0}, até {(double)crowd / tries:0.0} juntos");
        Assert.True(survived >= tries * 0.8, $"sobreviveu {survived} de {tries}, venceu {(double)kills / tries:0.0}, até {(double)crowd / tries:0.0} juntos");
    }

    /// <summary>Mobar: passar perto dos agressivos, juntar o bando e levá-lo andando até o grupo, sem morrer no caminho.</summary>
    [Theory]
    [InlineData("espadachim", new[] { 20, 5, 5, 17, 5, 5 })] [InlineData("mago", new[] { 5, 5, 6, 12, 22, 5 })]
    public void Da_para_mobar_os_ursos_e_leva_los_ate_o_grupo(string id, int[] attributes)
    {
        const int tries = 40; double pulled = 0, delivered = 0, lost = 0; int alive = 0;
        for (int seed = 0; seed < tries; seed++)
        {
            var a = new CombatTests.Arena(seed, xpRate: 0);
            var (p, _) = a.Enter(new Vec2(24.5f, 14.5f), progress: At(id, 10, attributes.Select((v, i) => ((Attribute)i, v)).ToArray()));
            a.Run(3.5);
            var bears = a.Map.Monsters.Where(m => m.Kind == "urso").ToList();
            int most = 0, seq = 0;
            foreach (var stop in new Vec2[] { new(26.5f, 6.5f), new(38.5f, 5.5f), new(33.5f, 17.5f) })
            {
                a.Map.Move(p, stop, ++seq);
                for (int t = 0; t < 20 * 10 && p.Alive && (t < 2 || p.Walker.IsMoving); t++) { a.Map.Tick(); most = Math.Max(most, bears.Count(m => m.Target == p)); }
            }
            pulled += most; lost += 1 - p.Health / p.MaxHealth;
            if (p.Alive) { alive++; delivered += bears.Count(m => m.Target == p); }
        }
        string text = $"{id}: puxa {pulled / tries:0.0}, entrega {delivered / tries:0.0}, vivo {100.0 * alive / tries:0}%, perde {100 * lost / tries:0}% da vida";
        TestContext.Current.TestOutputHelper?.WriteLine(text);
        Assert.True(alive >= tries * 0.8 && delivered / tries >= 2, text);
    }
}
