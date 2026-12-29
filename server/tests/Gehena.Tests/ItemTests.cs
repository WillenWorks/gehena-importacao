using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;

namespace Gehena.Tests;

/// <summary>Bolsa, equipar, alcance e velocidade de cada arma, e flechas que acabam.</summary>
public class ItemTests
{
    private static readonly Vec2 Master = new(31.5f, 24.5f), Lamp = new(28.5f, 19.5f);

    private static Progress At(string id, int level = 12) => new(id, level, 0, Attributes.Start, new Dictionary<string, int>(), int.MaxValue);
    private static string Worn(Player p) => string.Join("+", p.Bag.Where(i => i.Worn).OrderBy(i => i.Slot).Select(i => i.What.Id));
    private static Item Of(Player p, string id) => p.Bag.Single(i => i.What.Id == id);

    /// <summary>Um bicho que não anda, não revida e não cai, a uma distância da beirada dele.</summary>
    private static (CombatTests.Arena Arena, Player P, CombatTests.Ear Ear, Monster M) Facing(string id, float edge, Progress? progress = null)
    {
        var a = new CombatTests.Arena(1); var (p, ear) = a.Enter(Lamp, progress: progress ?? At(id)); var m = a.Map.Monsters[0];
        foreach (var o in a.Map.Monsters) if (o != m) { o.Health = 0; o.RespawnTick = long.MaxValue; }
        m.Walker = new Walker(Lamp + new Vec2(edge + m.Radius, 0), 0.001f); m.Home = m.Walker.Position; m.MaxHealth = m.Health = 1_000_000; m.NextWanderTick = long.MaxValue; m.NextAttackTick = long.MaxValue / 2;
        return (a, p, ear, m);
    }

    private static void Put(CombatTests.Arena a, Player p, params string[] ids) { foreach (string id in ids) if (!Of(p, id).Worn) { a.Map.AskEquip(p, Of(p, id).Key, true); a.Map.Tick(); } }

    [Theory]
    [InlineData("aprendiz", "faca")] [InlineData("espadachim", "gladio+escudo")] [InlineData("mago", "cajado")] [InlineData("clerigo", "cetro")] [InlineData("arqueiro", "arco")]
    public void Personagem_de_antes_dos_itens_recebe_o_conjunto_da_classe_uma_vez_so(string id, string worn)
    {
        var a = new CombatTests.Arena(1); var who = Guid.NewGuid();
        var (p, ear) = a.Enter(Lamp, character: who, progress: At(id));
        Assert.Equal(worn, Worn(p));
        Assert.Equal(id == "arqueiro" ? 300 : 0, p.Arrows);
        Assert.Equal(p.Bag.Count, ear.Bag!.Items.Count);
        Assert.Equal(worn, string.Join("+", ear.Bag.Items.Where(i => i.Worn).Select(i => i.Id)));
        Assert.All(ear.Bag.Items, i => Assert.True(i.Name.Length > 0 && i.Text.Length > 0));
        var before = p.Bag.Select(i => (i.Id, i.Slot, i.Worn, i.Quantity)).ToHashSet();
        a.Map.Leave(p); a.Map.Tick();
        var (back, _) = a.Enter(Lamp, character: who);
        Assert.Equal(before, back.Bag.Select(i => (i.Id, i.Slot, i.Worn, i.Quantity)).ToHashSet());
    }

    [Fact]
    public void Trocar_de_arma_guarda_o_que_nao_combina_e_os_outros_veem()
    {
        var (a, p, ear, _) = Facing("espadachim", 5); var other = a.Enter(Lamp + new Vec2(1, 1), name: "Davi").Ear;
        a.Run(0.3); other.Snapshots.Clear();
        Put(a, p, "montante"); a.Run(0.2);
        Assert.Equal("montante", Worn(p));
        var seen = other.Snapshots.SelectMany(s => s.Entered).Last(e => e.Id == p.Id);
        Assert.Equal(p.Record.Look.Pack(), seen.Look);
        Assert.Equal(("montante", null), (seen.Weapon, seen.Arm));
        Assert.DoesNotContain(other.Snapshots.SelectMany(s => s.Left), i => i == p.Id);
        // Escudo não vai com arma de duas mãos, e o jogo diz por quê
        a.Map.AskEquip(p, Of(p, "escudo").Key, true); a.Map.Tick();
        Assert.Equal("montante", Worn(p));
        Assert.Contains(ear.Notices, t => t.Contains("Escudo não combina com Espada de Duas Mãos"));
        Assert.False(ear.Bag!.Items.Single(i => i.Id == "escudo").Fits);
        Put(a, p, "machado", "escudo"); Assert.Equal("machado+escudo", Worn(p));
        Put(a, p, "gladio"); Assert.Equal("gladio+escudo", Worn(p));      // o que combina fica
        Put(a, p, "vembrassa"); Assert.Equal("gladio+vembrassa", Worn(p));
        a.Map.AskEquip(p, Of(p, "vembrassa").Key, false); a.Map.AskEquip(p, Of(p, "gladio").Key, false); a.Map.Tick();
        Assert.Equal("gladio", Worn(p));      // a arma só sai quando entra outra
        a.Map.AskEquip(p, 0, true); a.Map.AskEquip(p, int.MaxValue, true); a.Map.Tick();
        Assert.Equal("gladio", Worn(p));
        // Dois itens nunca ocupam o mesmo lugar, por mais que se troque
        var random = new Random(4);
        for (int i = 0; i < 400; i++)
        {
            a.Map.AskEquip(p, p.Bag[random.Next(p.Bag.Count)].Key, random.Next(3) > 0); a.Map.Tick();
            Assert.Equal(p.Bag.Count, p.Bag.Select(x => (x.Worn, x.Slot)).Distinct().Count());
            Assert.Single(p.Bag, x => x.Worn && x.What.Place == ItemPlace.Weapon);
        }
    }

    [Fact]
    public void Classe_so_veste_o_que_sabe_usar_e_caido_nao_troca()
    {
        var content = RulesTests.Content(); var a = new CombatTests.Arena(1);
        var progress = At("mago") with { Items = new[] { new ItemSave(Guid.NewGuid(), "varinha", true, 0, 1), new ItemSave(Guid.NewGuid(), "montante", false, 0, 1), new ItemSave(Guid.NewGuid(), "adaga", false, 1, 1), new ItemSave(Guid.NewGuid(), "coisa_antiga", false, 2, 7) } };
        var who = Guid.NewGuid(); var (p, ear) = a.Enter(Lamp, character: who, progress: progress);
        a.Map.AskEquip(p, Of(p, "montante").Key, true); a.Map.Tick();
        Assert.Equal("varinha", Worn(p));
        Assert.Contains(ear.Notices, t => t == "Mago não usa Espada de Duas Mãos.");
        p.Health = 0; a.Map.AskEquip(p, Of(p, "adaga").Key, true); a.Map.Tick();
        Assert.Equal("varinha", Worn(p));
        // O que o jogo não conhece mais não aparece, mas continua gravado
        Assert.DoesNotContain(ear.Bag!.Items, i => i.Id == "coisa_antiga");
        Assert.Contains(p.Progress().Items, i => i is { Template: "coisa_antiga", Quantity: 7, Slot: 2 });
        // Vestido com arma de outra classe: volta para a bolsa, e a da classe entra
        var (q, _) = a.Enter(Lamp, progress: At("clerigo") with { Items = new[] { new ItemSave(Guid.NewGuid(), "montante", true, 0, 1) } });
        Assert.Equal("cetro", Worn(q));
        Assert.False(Of(q, "montante").Worn);
    }

    [Theory]
    [InlineData("mago", "cajado", 3, true)] [InlineData("mago", "varinha", 3, true)] [InlineData("mago", "adaga", 1, false)] [InlineData("clerigo", "cetro", 3, true)] [InlineData("clerigo", "martelo", 1, false)]
    [InlineData("arqueiro", "arco", 8, false)] [InlineData("arqueiro", "mateira", 1, false)] [InlineData("espadachim", "montante", 1, false)]
    public void Cada_arma_alcanca_o_combinado_e_so_a_seta_de_luz_nunca_erra(string id, string weapon, float range, bool magic)
    {
        foreach (bool near in new[] { true, false })
        {
            var (a, p, ear, m) = Facing(id, near ? range - 0.05f : range + 0.5f); Put(a, p, weapon);
            Assert.Equal((range, magic), (ear.Sheet!.AttackRange, ear.Sheet.Magic));
            ear.Snapshots.Clear();
            for (int i = 0; i < 20 * 150; i++) { a.Map.Attack(p, m.Id); m.LastReachTick = long.MaxValue / 2; a.Map.Tick(); }
            var hits = ear.Snapshots.SelectMany(s => s.Hits).Where(h => h.From == p.Id).ToList();
            if (!near) { Assert.Empty(hits); continue; }
            Assert.InRange(hits.Count, 150 / p.Stats.AttackInterval * 0.95, 150 / p.Stats.AttackInterval * 1.05 + 1);
            Assert.Equal(magic, hits.All(h => h.Damage > 0));
        }
    }

    [Fact]
    public void Peso_das_armas_segue_as_regras_de_cada_classe()
    {
        float Speed(string id, params string[] ids) { var a = new CombatTests.Arena(1); var (p, _) = a.Enter(Lamp, progress: At(id)); if (Of(p, ids[0]) is { Worn: false }) Put(a, p, ids[0]); if (p.Arm != null) { a.Map.AskEquip(p, p.Bag.Single(i => i.Worn && i.What.Place == ItemPlace.Arm).Key, false); a.Map.Tick(); } Put(a, p, ids); Assert.Equal(string.Join("+", ids), Worn(p)); return 1 / p.Stats.AttackInterval; }
        // Faca e espada curta sozinhas: normal; com escudo, machado e duas mãos: mais devagar
        float sword = Speed("espadachim", "gladio");
        Assert.Equal(sword, Speed("espadachim", "punhal"), 3);
        Assert.Equal(sword, Speed("espadachim", "gladio", "vembrassa"), 3);
        Assert.True(Speed("espadachim", "gladio", "escudo") < sword && Speed("espadachim", "machado") < sword && Speed("espadachim", "montante") < Speed("espadachim", "machado"));
        Assert.Equal(Speed("arqueiro", "mateira"), Speed("arqueiro", "mateira", "vembrassa"), 3);
        Assert.Equal(Speed("aprendiz", "espada"), Speed("aprendiz", "espada", "vembrassa"), 3);
        // Só Mago e Clérigo sentem a vembrassa, e o escudo quase não pesa para o Clérigo
        Assert.True(Speed("mago", "adaga", "vembrassa") < Speed("mago", "adaga") && Speed("clerigo", "cetro", "vembrassa") < Speed("clerigo", "cetro"));
        Assert.InRange(Speed("clerigo", "martelo", "escudo") / Speed("clerigo", "martelo"), 0.95f, 0.99f);
    }

    [Fact]
    public void Flechas_acabam_o_arco_vira_porrete_e_o_mestre_repoe()
    {
        var items = new[] { new ItemSave(Guid.NewGuid(), "arco", true, 0, 1), new ItemSave(Guid.NewGuid(), "flecha", false, 0, 3) };
        var (a, p, ear, m) = Facing("arqueiro", 5, At("arqueiro") with { Items = items });
        var other = a.Enter(Lamp + new Vec2(1, 1), name: "Davi").Ear;
        a.Map.Attack(p, m.Id);
        for (int i = 0; i < 20 * 20; i++) { m.LastReachTick = long.MaxValue / 2; a.Map.Tick(); }
        Assert.Equal(3, ear.Snapshots.SelectMany(s => s.Hits).Count(h => h.From == p.Id));
        Assert.Equal((0, 0, 1f), (p.Arrows, ear.Last.Arrows, ear.Sheet!.AttackRange));
        Assert.DoesNotContain(ear.Bag!.Items, i => i.Id == "flecha");
        Assert.Contains("Suas flechas acabaram.", ear.Notices);
        Assert.True(other.Snapshots.SelectMany(s => s.Entered).Last(e => e.Id == p.Id).Empty);
        // As habilidades de tiro param, com o motivo
        ear.Snapshots.Clear();
        a.Map.UseSkill(p, "flecha_forte", m.Id); a.Run(2);
        Assert.Equal(Stopped.NoArrows, ear.Snapshots.SelectMany(s => s.Acts).Single().Why);
        // Encostado, bate com o arco, mais fraco
        p.Walker = new Walker(m.Walker.Position - new Vec2(m.Radius + 0.9f, 0), WorldRules.WalkSpeed); float weak = p.Stats.Blow; ear.Snapshots.Clear();
        a.Map.Attack(p, m.Id); for (int i = 0; i < 20 * 10; i++) { m.LastReachTick = long.MaxValue / 2; a.Map.Tick(); }
        Assert.True(ear.Snapshots.SelectMany(s => s.Hits).Count(h => h.From == p.Id) >= 7);

        // Longe do mestre não há flechas; perto, completa até o conjunto da classe, e não além
        a.Map.Attack(p, 0); a.Map.AskArrows(p); a.Map.Tick(); Assert.Equal(0, p.Arrows);
        p.Walker = new Walker(Master + new Vec2(1, 0), WorldRules.WalkSpeed); a.Map.AskArrows(p); a.Run(0.3);
        Assert.Equal((300, 300, 8f), (p.Arrows, ear.Last.Arrows, ear.Sheet!.AttackRange));
        Assert.True(p.Stats.Blow > weak);
        Assert.False(other.Snapshots.SelectMany(s => s.Entered).Last(e => e.Id == p.Id).Empty);
        a.Map.AskArrows(p); a.Map.Tick(); Assert.Equal(300, p.Arrows);
    }

    [Fact]
    public void Tiro_duplo_gasta_duas_e_a_faca_nao_solta_flecha()
    {
        var (a, p, ear, m) = Facing("arqueiro", 0.9f);
        a.Map.UseSkill(p, "tiro_duplo", m.Id); a.Map.Tick(); Assert.Equal(298, p.Arrows);
        a.Map.Attack(p, 0); a.Run(2); a.Map.UseSkill(p, "flecha_forte", m.Id); a.Map.Tick(); Assert.Equal(297, p.Arrows);
        a.Map.Attack(p, 0); Put(a, p, "mateira"); a.Run(6); ear.Snapshots.Clear();
        a.Map.UseSkill(p, "flecha_forte", m.Id); a.Run(0.2);
        Assert.Equal(Stopped.NoArrows, ear.Snapshots.SelectMany(s => s.Acts).Single().Why);
        a.Map.Attack(p, m.Id); a.Run(4);
        Assert.True(ear.Snapshots.SelectMany(s => s.Hits).Count(h => h.From == p.Id) >= 2);
        Assert.Equal(297, p.Arrows);
    }

    [Fact]
    public void Trocar_de_arma_na_luta_nao_adianta_o_golpe_nem_acontece_conjurando()
    {
        var (a, p, ear, m) = Facing("espadachim", 0.9f);
        for (int i = 0; i < 20 * 20; i++) { m.LastReachTick = long.MaxValue / 2; a.Map.Attack(p, m.Id); a.Map.AskEquip(p, Of(p, i % 2 == 0 ? "punhal" : "gladio").Key, true); a.Map.Tick(); }
        Assert.Empty(ear.Snapshots.SelectMany(s => s.Hits).Where(h => h.From == p.Id).Skip(1));      // quem só troca não bate
        var (b, q, seen, foe) = Facing("mago", 5);
        b.Map.UseSkill(q, "fogo", foe.Id); b.Run(0.4); Assert.NotNull(q.Cast);
        b.Map.AskEquip(q, Of(q, "varinha").Key, true); b.Map.Tick();
        Assert.Equal("cajado", Worn(q)); Assert.NotNull(q.Cast);
    }

    [Theory]
    [InlineData("espadachim", "gladio+escudo")] [InlineData("arqueiro", "arco")]
    public void Na_troca_de_classe_o_mestre_fica_com_as_armas_de_aprendiz_e_entrega_as_novas(string to, string worn)
    {
        var a = new CombatTests.Arena(1); var (p, ear) = a.Enter(Master + new Vec2(1, 0), progress: At("aprendiz", 10));
        Put(a, p, "vembrassa"); var bracer = Of(p, "vembrassa").Id;
        a.Map.ChooseClass(p, to); a.Run(0.2);
        Assert.Equal(worn, Worn(p));
        Assert.DoesNotContain(p.Bag, i => i.What.Id is "faca" or "espada");
        Assert.Equal(bracer, Of(p, "vembrassa").Id);      // a dele serve: não ganha outra
        Assert.Equal(p.Bag.Count, p.Bag.Select(i => (i.Worn, i.Slot)).Distinct().Count());
        Assert.Contains(ear.Snapshots.SelectMany(s => s.Entered), e => e.Id == p.Id && e.Weapon == p.Weapon!.Id);
    }
}
