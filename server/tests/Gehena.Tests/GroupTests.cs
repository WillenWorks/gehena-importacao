using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Gehena.World;

namespace Gehena.Tests;

/// <summary>Convite, saída, queda de conexão e experiência em partes iguais, dentro do mapa de verdade.</summary>
public class GroupTests
{
    private static readonly Vec2 Lamp = new(28.5f, 19.5f);
    private static GroupRules Rules => RulesTests.Content().Group;

    private sealed class Party
    {
        public readonly CombatTests.Arena Arena;
        public readonly List<Player> P = new();
        public readonly List<CombatTests.Ear> E = new();
        public MapInstance Map => Arena.Map;

        public Party(params (string Class, int Level)[] who) : this(1, who) { }
        public Party(float xpRate, params (string Class, int Level)[] who)
        {
            Arena = new CombatTests.Arena(1, xpRate);
            foreach (var m in Map.Monsters) { m.Health = 0; m.RespawnTick = long.MaxValue; }
            foreach (var (id, level) in who) Add(id, level);
        }

        public void Add(string id, int level)
        {
            var (p, ear) = Arena.Enter(Lamp, progress: new Progress(id, level, 0, Attributes.Start, new Dictionary<string, int>(), int.MaxValue), name: "Pessoa" + (char)('a' + P.Count));
            P.Add(p); E.Add(ear);
        }

        public void Join(int from, int to)
        {
            Map.AskInvite(P[from], P[to].Name); Map.Tick();
            Map.AnswerInvite(P[to], true); Arena.Run(1.1);
        }

        public string[] Names(int i) => E[i].Group?.Members.Select(m => m.Name).ToArray() ?? Array.Empty<string>();

        /// <summary>Um monstro cai ao lado de alguém, com o dano dividido como se pede.</summary>
        public Monster Fell(string kind, Vec2 at, params (int Who, float Wound)[] wounds)
        {
            var m = Map.Monsters.First(x => x.Kind == kind);
            m.InWorld = true; m.Returning = false; m.Target = null; m.Health = 1; m.Walker = new Walker(at, 4); m.Home = at; m.NextAttackTick = long.MaxValue / 2;
            m.Wounds.Clear();
            var killer = P[wounds[^1].Who];
            foreach (var (who, wound) in wounds) m.Wounds[P[who]] = wound;
            m.Wounds[killer] -= 1; // o golpe final tira o que falta
            killer.Walker = new Walker(at + new Vec2(-1, 0), WorldRules.WalkSpeed);
            Map.Attack(killer, m.Id);
            for (int i = 0; i < 300 && m.Alive; i++) Map.Tick();
            Assert.False(m.Alive);
            Map.Attack(killer, 0); Map.Tick();
            return m;
        }
    }

    [Fact]
    public void Convite_aceito_forma_o_grupo_e_recusado_nao()
    {
        var g = new Party(("mago", 12), ("clerigo", 14), ("arqueiro", 13));
        g.Map.AskInvite(g.P[0], "pessoaB"); g.Map.Tick(); // maiúscula não importa
        Assert.Equal(("Pessoaa", "Mago", 12), (g.E[1].Invited!.Name, g.E[1].Invited!.ClassName, g.E[1].Invited!.Level));
        Assert.Null(g.P[1].Group);
        g.Map.AnswerInvite(g.P[1], true); g.Arena.Run(1.1);
        Assert.Equal(new[] { "Pessoaa", "Pessoab" }, g.Names(0));
        Assert.Equal(g.Names(0), g.Names(1));
        Assert.True(g.E[0].Group!.Shares);
        Assert.Equal(g.P[1].Id, g.E[0].Group!.Members[1].Id);
        // A vida dos outros chega mesmo sem mudança no grupo
        g.P[1].Health = g.P[1].MaxHealth / 2; g.P[1].LastFightTick = long.MaxValue / 2; g.Arena.Run(1);
        Assert.Equal(50, g.E[0].Vitals!.Members[1].Health);

        g.Map.AskInvite(g.P[1], g.P[2].Name); g.Map.Tick();
        Assert.Null(g.E[2].Invited); // só quem lidera
        g.Map.AskInvite(g.P[0], g.P[2].Name); g.Map.Tick(); g.Map.AnswerInvite(g.P[2], false); g.Arena.Run(1.1);
        Assert.Equal(2, g.Names(0).Length);
        // Quem recusou não é incomodado de novo logo em seguida
        g.E[2].Invited = null; g.Map.AskInvite(g.P[0], g.P[2].Name); g.Arena.Run(1.1);
        Assert.Null(g.E[2].Invited);
        g.Arena.Run(30); g.Map.AskInvite(g.P[0], g.P[2].Name); g.Map.Tick();
        Assert.NotNull(g.E[2].Invited);
        // E convite esquecido vence
        g.Arena.Run(21); g.Map.AnswerInvite(g.P[2], true); g.Map.Tick();
        Assert.Null(g.P[2].Group);
    }

    [Fact]
    public void Convite_que_nao_vale_nao_forma_grupo()
    {
        var g = new Party(Enumerable.Repeat(("mago", 12), Rules.MaxMembers + 2).ToArray());
        g.Map.AskInvite(g.P[0], g.P[0].Name); g.Arena.Run(1.1);
        g.Map.AskInvite(g.P[0], "Ninguem"); g.Arena.Run(1.1);
        g.Map.AnswerInvite(g.P[1], true); g.Map.AskLeaveGroup(g.P[1]); g.Map.AskRemoveMember(g.P[1], 1); g.Arena.Run(1.1);
        Assert.All(g.P, p => Assert.Null(p.Group));

        // Silenciado recebe a mesma resposta de quem está ocupado
        g.Map.Mute(g.P[1], new HashSet<Guid> { g.P[0].Record.AccountId });
        g.Map.AskInvite(g.P[0], g.P[1].Name); g.Arena.Run(1.1);
        Assert.Null(g.E[1].Invited);
        Assert.Contains("não pode responder", g.E[0].Notices[^1]);

        for (int i = 2; i <= Rules.MaxMembers; i++) g.Join(0, i);
        Assert.Equal(Rules.MaxMembers, g.Names(0).Length);
        g.Join(0, Rules.MaxMembers + 1);
        Assert.Null(g.P[^1].Group);
        // Quem já está num grupo não entra em outro
        g.Map.AskInvite(g.P[^1], g.P[2].Name); g.Arena.Run(1.1);
        Assert.Null(g.E[2].Invited is { Name: var from } && from == g.P[^1].Name ? from : null);
    }

    [Fact]
    public void Dois_convites_ao_mesmo_tempo_nao_passam_do_limite_nem_somem_com_ninguem()
    {
        var g = new Party(("mago", 12), ("mago", 12), ("mago", 12), ("mago", 12));
        // a convida b e c convida a, tudo no ar: a já lidera quando responde
        g.Map.AskInvite(g.P[0], g.P[1].Name); g.Map.AskInvite(g.P[2], g.P[0].Name); g.Map.Tick();
        g.Map.AnswerInvite(g.P[1], true); g.Map.AnswerInvite(g.P[0], true); g.Map.Tick();
        Assert.Same(g.P[0].Group, g.P[1].Group);
        Assert.Null(g.P[2].Group);
        // d foi convidada por quem deixou de liderar
        g.Arena.Run(1.1); g.Map.AskInvite(g.P[0], g.P[3].Name); g.Map.Tick(); g.Map.AskLeaveGroup(g.P[0]); g.Map.Tick();
        g.Map.AnswerInvite(g.P[3], true); g.Map.Tick();
        Assert.Same(g.P[0].Group, g.P[3].Group);
        Assert.Null(g.P[1].Group);
    }

    [Fact]
    public void Experiencia_vai_igual_para_todos_nos_dois_niveis_mesmo_sem_bater()
    {
        var g = new Party(("espadachim", 12), ("clerigo", 12), ("mago", 12), ("arqueiro", 12));
        for (int i = 1; i < 4; i++) g.Join(0, i);
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (2, 100));
        long each = (long)MathF.Ceiling(Progression.FromMonster(13, 12) * (1 + Rules.BonusFor(4)) / 4);
        Assert.All(g.P, p => Assert.Equal((each, each), (p.Xp, p.ClassXp)));
    }

    [Fact]
    public void Quem_esta_longe_caido_ou_fora_do_grupo_nao_entra_na_divisao()
    {
        var g = new Party(("espadachim", 12), ("clerigo", 12), ("mago", 12), ("arqueiro", 12), ("espadachim", 12));
        for (int i = 1; i < 4; i++) g.Join(0, i);
        g.P[1].Walker = new Walker(new Vec2(1.5f, 1.5f), 4.5f); g.P[3].Health = 0; g.P[3].DeadTick = long.MaxValue / 2;
        // Metade do dano foi de quem não é do grupo
        g.Fell("carneiro_de_pedra", new Vec2(45.5f, 25.5f), (4, 50), (2, 50));
        g.P[0].Walker = new Walker(new Vec2(40.5f, 25.5f), 4.5f);
        int full = Progression.FromMonster(13, 12);
        Assert.Equal((0L, 0L), (g.P[1].Xp, g.P[3].Xp));
        Assert.Equal((long)MathF.Ceiling(full / 2f), g.P[4].Xp);
        Assert.Equal((long)MathF.Ceiling(full * (1 + Rules.BonusFor(2)) / 2 / 2), g.P[2].Xp);
        Assert.Equal(g.P[2].Xp, g.P[0].Xp);
    }

    [Fact]
    public void Niveis_distantes_nao_dividem_e_voltam_a_dividir_quando_se_aproximam()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12 + Rules.LevelGap + 1));
        g.Join(0, 1);
        Assert.False(g.E[0].Group!.Shares);
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 25), (1, 75));
        Assert.Equal((long)MathF.Ceiling(Progression.FromMonster(13, 12) * 0.25f), g.P[0].Xp);
        Assert.Equal((long)MathF.Ceiling(Progression.FromMonster(13, g.P[1].Level) * 0.75f), g.P[1].Xp);

        g.P[0].Xp = Progression.ToNext(12) - 1; long before = g.P[1].Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100)); g.Map.Tick();
        Assert.Equal(13, g.P[0].Level);
        Assert.Equal((true, 13), (g.E[1].Group!.Shares, g.E[1].Group!.Members[0].Level));
        Assert.Equal(before, g.P[1].Xp);
        // Conta pelo maior nível: um lugar fraco não vira atalho
        long low = g.P[0].Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal((long)MathF.Ceiling(Rules.Share(13, g.P[1].Level, 2)), g.P[0].Xp - low);
        Assert.Equal(g.P[0].Xp - low, g.P[1].Xp - before);
    }

    [Fact]
    public void Quem_cai_da_conexao_volta_ao_grupo_e_a_lideranca_passa_se_demorar()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12), ("clerigo", 12));
        g.Join(0, 1); g.Join(0, 2);
        var id = g.P[0].Record.CharacterId;
        g.Map.Leave(g.P[0]); g.Map.Tick(); g.Map.Tick();
        Assert.Equal((0, "Pessoaa"), (g.E[1].Group!.Members[0].Id, g.E[1].Group!.Members[0].Name));
        var (back, ear) = g.Arena.Enter(Lamp, character: id, name: "Pessoaa"); g.Map.Tick();
        Assert.Equal(new[] { "Pessoaa", "Pessoab", "Pessoac" }, ear.Group!.Members.Select(m => m.Name));
        Assert.Equal(back.Id, g.E[1].Group!.Members[0].Id);

        g.Map.Leave(back); g.Arena.Run(62);
        Assert.Equal(new[] { "Pessoab", "Pessoaa", "Pessoac" }, g.Names(1));
        // O lugar espera o tempo que for, enquanto houver alguém; voltar não devolve a liderança
        g.Arena.Run(900);
        var (again, _) = g.Arena.Enter(Lamp, character: id, name: "Pessoaa"); g.Map.Tick();
        Assert.Equal(new[] { "Pessoab", "Pessoaa", "Pessoac" }, g.Names(1));
        Assert.Same(g.P[1].Group, again.Group);
        // Quem foi retirado enquanto estava fora volta sem grupo
        g.Map.Leave(again); g.Map.Tick();
        g.Map.AskRemoveMember(g.P[1], g.E[1].Group!.Members[1].Key); g.Map.Tick();
        var (expelled, _) = g.Arena.Enter(Lamp, character: id, name: "Pessoaa"); g.Map.Tick();
        Assert.Null(expelled.Group);
        // Todos fora: o grupo espera meia hora e some
        g.Map.Leave(g.P[1]); g.Map.Leave(g.P[2]); g.Arena.Run(1700);
        var (last, _) = g.Arena.Enter(Lamp, character: g.P[1].Record.CharacterId, name: "Pessoab"); g.Map.Tick();
        Assert.NotNull(last.Group);
        g.Map.Leave(last); g.Arena.Run(1802);
        Assert.Null(g.Arena.Enter(Lamp, character: g.P[2].Record.CharacterId, name: "Pessoac").P.Group);
    }

    [Fact]
    public void Quem_cai_e_volta_refaz_a_faixa_de_nivel_e_o_bonus()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12), ("clerigo", 12 + Rules.LevelGap + 5));
        g.Join(0, 1); g.Join(0, 2);
        Assert.False(g.E[0].Group!.Shares);
        long Each(int near, int level) => (long)MathF.Ceiling(Rules.Share(13, level, near));

        // Sem a pessoa distante, os outros dois voltam a dividir na mesma hora
        var far = g.P[2].Record.CharacterId;
        g.Map.Leave(g.P[2]); g.Map.Tick();
        Assert.True(g.E[0].Group!.Shares);
        Assert.Contains("guardado", g.E[0].Notices[^1]);
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal((Each(2, 12), Each(2, 12)), (g.P[0].Xp, g.P[1].Xp));

        // Ela volta e a divisão para; muda de ideia, volta no nível certo, e o bônus conta três
        var (back, ear) = g.Arena.Enter(Lamp, character: far, progress: new Progress("clerigo", 12 + Rules.LevelGap + 5, 0, Attributes.Start, new Dictionary<string, int>(), int.MaxValue), name: "Pessoac"); g.Map.Tick();
        Assert.False(g.E[0].Group!.Shares);
        Assert.Contains("voltou", g.E[0].Notices[^1]);
        long before = g.P[1].Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal((before, 0L), (g.P[1].Xp, back.Xp));
        back.Level = 14; back.Recompute(); back.Group!.Changed = true; g.Map.Tick();
        Assert.True(ear.Group!.Shares);
        before = g.P[1].Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal((Each(3, 14), Each(3, 14)), (g.P[1].Xp - before, back.Xp));

        // Caído no chão também sai da conta, e volta a entrar de pé
        g.P[1].Health = 0; g.P[1].DeadTick = long.MaxValue / 2; before = back.Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal(Each(2, 14), back.Xp - before);
        g.P[1].Health = 50; before = back.Xp;
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal(Each(3, 14), back.Xp - before);
    }

    [Fact]
    public void Conversa_do_grupo_e_mensagem_privada_so_chegam_a_quem_devem()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12), ("clerigo", 12), ("espadachim", 12));
        g.Join(0, 1); g.Join(0, 2);
        g.P[2].Walker = new Walker(new Vec2(1.5f, 1.5f), 4.5f); // longe demais para ouvir de perto
        void Say(int who, string text, Channel channel, string? to = null) { g.Map.Say(g.P[who], text, channel, to); g.Arena.Run(1.1); }
        int[] Heard(string text) => Enumerable.Range(0, 4).Where(i => g.E[i].Heard.Exists(s => s.Text == text)).ToArray();

        Say(0, "perto", Channel.Near); Assert.Equal(new[] { 0, 1, 3 }, Heard("perto"));
        Say(0, "grupo", Channel.Group); Assert.Equal(new[] { 0, 1, 2 }, Heard("grupo"));
        Assert.Equal(Channel.Group, g.E[2].Heard[^1].Channel);
        Say(3, "sem grupo", Channel.Group); Assert.Empty(Heard("sem grupo"));
        Assert.Contains("não está em um grupo", g.E[3].Notices[^1]);

        Say(3, "segredo", Channel.Private, "PESSOAC"); Assert.Equal(new[] { 2, 3 }, Heard("segredo"));
        Assert.Equal(("Pessoad", "", "Pessoac"), (g.E[2].Heard[^1].Name, g.E[2].Heard[^1].To, g.E[3].Heard[^1].To));
        Say(3, "ninguém", Channel.Private, "Fulano"); Assert.Empty(Heard("ninguém"));
        Assert.Contains("Fulano não está no jogo", g.E[3].Notices[^1]);

        // Silenciado: não chega, em canal nenhum, e quem mandou não fica sabendo
        g.Map.Mute(g.P[2], new HashSet<Guid> { g.P[0].Record.AccountId, g.P[3].Record.AccountId });
        int told = g.E[3].Notices.Count;
        Say(3, "insisto", Channel.Private, "Pessoac"); Assert.Equal(new[] { 3 }, Heard("insisto"));
        Assert.Equal(told, g.E[3].Notices.Count);
        Say(0, "grupo dois", Channel.Group); Assert.Equal(new[] { 0, 1 }, Heard("grupo dois"));
        // Rápido demais: avisa em vez de sumir com a mensagem
        g.Map.Say(g.P[1], "um", Channel.Group); g.Map.Say(g.P[1], "dois", Channel.Group); g.Map.Tick();
        Assert.Empty(Heard("dois"));
        Assert.Contains("não foi enviada", g.E[1].Notices[^1]);
    }

    [Fact]
    public void Sair_e_retirar()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12), ("clerigo", 12), ("espadachim", 12));
        for (int i = 1; i < 4; i++) g.Join(0, i);
        int Key(int who) => g.E[0].Group!.Members.First(m => m.Name == g.P[who].Name).Key;
        g.Map.AskRemoveMember(g.P[1], Key(2)); g.Map.AskRemoveMember(g.P[0], Key(0)); g.Map.AskRemoveMember(g.P[0], 99); g.Map.Tick();
        Assert.Equal(4, g.Names(0).Length);
        g.Map.AskRemoveMember(g.P[0], Key(3)); g.Map.Tick();
        Assert.Empty(g.Names(3));
        Assert.Null(g.P[3].Group);
        g.Map.AskLeaveGroup(g.P[0]); g.Map.Tick();
        Assert.Empty(g.Names(0));
        Assert.Equal(new[] { "Pessoab", "Pessoac" }, g.Names(1));
        g.Map.AskLeaveGroup(g.P[2]); g.Map.Tick();
        Assert.Null(g.P[1].Group);
        Assert.Empty(g.Names(1));
    }

    [Fact]
    public void Quem_lidera_escolhe_a_divisao_e_pode_passar_a_lideranca()
    {
        var g = new Party(("mago", 12), ("arqueiro", 12), ("clerigo", 12));
        g.Join(0, 1); g.Join(0, 2);
        int second = g.E[0].Group!.Members[1].Key;
        g.Map.ConfigureGroup(g.P[1], false); g.Map.AskPassLead(g.P[1], second); g.Arena.Run(1.1);
        Assert.Equal((true, "Pessoaa"), (g.E[0].Group!.Shares, g.Names(0)[0])); // só quem lidera

        g.Map.ConfigureGroup(g.P[0], false); g.Arena.Run(1.1);
        Assert.Equal((false, false), (g.E[2].Group!.Shares, g.E[2].Group!.WantsShare));
        Assert.Contains("próprio dano", g.E[2].Notices[^1]);
        g.Fell("carneiro_de_pedra", Lamp + new Vec2(1, 0), (0, 100));
        Assert.Equal((Progression.FromMonster(13, 12), 0L, 0L), (g.P[0].Xp, g.P[1].Xp, g.P[2].Xp));

        g.Map.AskPassLead(g.P[0], second); g.Map.Tick();
        Assert.Equal(new[] { "Pessoab", "Pessoaa", "Pessoac" }, g.Names(2));
        g.Map.ConfigureGroup(g.P[1], true); g.Map.Tick();
        Assert.True(g.E[0].Group!.Shares);
    }

    [Fact]
    public void Cada_pessoa_a_mais_aumenta_o_bonus_mais_que_a_anterior()
    {
        Assert.Equal(8, Rules.MaxMembers);
        for (int n = 2; n < Rules.MaxMembers; n++)
            Assert.True(Rules.BonusFor(n + 1) - Rules.BonusFor(n) >= Rules.BonusFor(n) - Rules.BonusFor(n - 1), $"{n}");
    }

    /// <summary>
    /// Os números do bônus: com monstros de sobra e cada um no lugar que mais lhe rende, quem anda em grupo tem de evoluir
    /// mais rápido do que quem caça sozinho, mas não tanto que caçar só vire perda de tempo.
    /// </summary>
    [Fact]
    public void Em_grupo_rende_mais_do_que_sozinho_sem_exagero()
    {
        var builds = new Dictionary<string, int[]>
        {
            ["espadachim"] = new[] { 20, 5, 5, 17, 5, 5 }, ["mago"] = new[] { 5, 5, 6, 12, 22, 5 }, ["clerigo"] = new[] { 15, 5, 5, 9, 5, 16 }, ["arqueiro"] = new[] { 5, 6, 22, 11, 5, 5 }
        };
        (double PerMinute, double Falls) Hunt(int seed, string kind, bool endless, string[] who)
        {
            var a = new CombatTests.Arena(seed);
            var bears = a.Map.Monsters.Where(m => m.Kind == kind).ToList();
            foreach (var m in a.Map.Monsters) if (m.Kind != kind) { m.Health = 0; m.RespawnTick = long.MaxValue; }
            var team = who.Select((id, i) =>
            {
                var attributes = new Attributes(); for (int k = 0; k < Attributes.Count; k++) attributes[(Gehena.Rules.Attribute)k] = builds[id][k];
                return a.Enter(new Vec2(28.5f + i, 14.5f), progress: new Progress(id, 10, 0, attributes, new Dictionary<string, int>(), int.MaxValue), name: "Pessoa" + (char)('a' + i)).P;
            }).ToList();
            foreach (var p in team.Skip(1)) { a.Map.AskInvite(team[0], p.Name); a.Map.Tick(); a.Map.AnswerInvite(p, true); a.Run(1.1); }
            const int minutes = 4; int falls = 0;
            // Como no simulador de equilíbrio: senta com menos de 40% da vida e só volta a caçar com 90%.
            var tired = new HashSet<Player>();
            for (int t = 0; t < 20 * 60 * minutes; t++)
            {
                if (endless) foreach (var m in bears) if (!m.Alive) m.RespawnTick = Math.Min(m.RespawnTick, a.Map.TickNow + 60);
                var angry = bears.Where(m => m.Alive && m.InWorld && m.Target != null).ToList();
                foreach (var p in team) if (!p.Alive || p.Health > p.MaxHealth * 0.9f) tired.Remove(p); else if (p.Health < p.MaxHealth * 0.4f) tired.Add(p);
                bool rested = tired.Count == 0;
                // Quem segura abre a luta; os outros batem no que ele já segura.
                foreach (var p in team)
                {
                    if (!p.Alive) { if (p.DeadTick == a.Map.TickNow) falls++; a.Map.Rise(p); continue; }
                    var foe = angry.Where(m => p != team[0] || m.Target == p).OrderBy(m => m.Health).FirstOrDefault() ?? angry.OrderBy(m => m.Health).FirstOrDefault();
                    if (foe is null && rested && p == team[0]) foe = a.Map.Monsters.Any(m => m.Alive && m.InWorld && m.Kind == kind) ? a.Closest(p, kind) : null;
                    var hurt = team.Where(o => o.Alive).MinBy(o => o.Health / o.MaxHealth)!;
                    if (foe is null) { if (p != team[0] && (p.Walker.Position - team[0].Walker.Position).Length > 5 && !p.Walker.IsMoving) a.Map.Move(p, team[0].Walker.Position, 1); else if (!rested) a.Map.Sit(p, true); }
                    else a.Hunt(p, foe);
                    if (p.Cast is null && p.Order is null)
                        foreach (var s in p.Class.Skills)
                        {
                            if (p.Resource < s.Cost || p.ReadyAt.GetValueOrDefault(s.Id) > a.Map.TickNow) continue;
                            if (s.Kind == SkillKind.Heal) { if (hurt.Health < hurt.MaxHealth * 0.65f) { a.Map.UseSkill(p, s.Id, hurt.Id); break; } continue; }
                            if (s.Kind == SkillKind.Boost) { var to = s.Target == SkillTarget.Self ? p : team.Find(o => o.Alive && !o.Boosts.ContainsKey(s.Id)); if (to != null && !to.Boosts.ContainsKey(s.Id) && (foe != null || s.Duration > 60)) { a.Map.UseSkill(p, s.Id, to.Id); break; } continue; }
                            if (foe != null) { a.Map.UseSkill(p, s.Id, foe.Id); break; }
                        }
                }
                a.Map.Tick();
            }
            double Total(Player p) => p.Xp + Enumerable.Range(10, p.Level - 10).Sum(l => (double)Progression.ToNext(l));
            return (team.Average(Total) / minutes, (double)falls / team.Count);
        }
        string[] kinds = { "javali", "urso", "carneiro_de_pedra" };
        var lines = new List<string>();
        // O melhor lugar para cada um: ninguém é obrigado a caçar sozinho no meio dos ursos.
        double Best(bool endless, params string[] who)
        {
            var runs = kinds.SelectMany(k => Enumerable.Range(0, 5).Select(s => (Kind: k, Seed: s))).AsParallel().Select(x => (x.Kind, Result: Hunt(x.Seed, x.Kind, endless, who))).ToList();
            var places = runs.GroupBy(x => x.Kind).Select(g => (g.Key, Xp: g.Average(x => x.Result.PerMinute), Falls: g.Average(x => x.Result.Falls))).OrderByDescending(x => x.Xp).ToList();
            lines.Add($"{(endless ? "sem fila" : "mapa real")} {string.Join("+", who)}: " + string.Join(", ", places.Select(x => $"{x.Key} {x.Xp:0} ({x.Falls:0.0} quedas)")));
            return places[0].Xp;
        }

        double alone = builds.Keys.Average(id => Best(true, id));
        double Try(params string[] team) { double times = Best(true, team) / alone; lines.Add($"   = {times:0.00}x de quem caça só ({alone:0})"); return times; }
        double healed = Try("espadachim", "clerigo"), held = Try("espadachim", "arqueiro"), shooters = Try("mago", "arqueiro"), four = Try("espadachim", "clerigo", "mago", "arqueiro"),
            eight = Try("espadachim", "clerigo", "mago", "arqueiro", "espadachim", "clerigo", "mago", "arqueiro");
        foreach (string l in lines) TestContext.Current.TestOutputHelper?.WriteLine("grupo> " + l);
        Assert.InRange(four, 1.6, 2.7);
        Assert.InRange(eight, 1.6, 3.5);
        Assert.InRange(Math.Min(healed, Math.Min(held, shooters)), 1.0, 2.0);
    }
}
