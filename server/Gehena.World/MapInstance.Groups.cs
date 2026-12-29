using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.World;

/// <summary>
/// Grupos: convite, saída, experiência em partes iguais. Vivem na memória do mapa: quem cai ou sai do jogo
/// guarda o lugar até ser retirado, mas o servidor reiniciar desfaz tudo.
/// </summary>
public sealed partial class MapInstance
{
    private const float InviteSeconds = 20f, RefusedSeconds = 30f, LeaderAwaySeconds = 60f, EmptySeconds = 1800f;
    private const int VitalsEvery = WorldRules.TicksPerSecond / 2;

    internal sealed class Group
    {
        /// <summary>O primeiro lidera.</summary>
        internal readonly List<Member> Members = new();
        internal bool Changed = true, WantsShare = true, Shares;
        internal int NextKey = 1;
    }

    internal sealed class Member
    {
        internal int Key;
        internal Guid Character;
        internal string Name = "", ClassName = "";
        internal int Level;
        /// <summary>null enquanto está fora do jogo.</summary>
        internal Player? Player;
        internal long LeftTick;
    }

    internal sealed record Invitation(Player From, long EndTick);

    private readonly List<Group> _groups = new();

    private Group? GroupOf(Guid character) => _groups.Find(g => g.Members.Exists(m => m.Character == character));

    private void Tell(Player? p, string text) { if (p != null) Send(p, MessageType.Notice, new Notice { Text = text }); }
    private void TellAll(Group g, string text) { foreach (var m in g.Members) Tell(m.Player, text); }

    private void Invite(Player p, string name)
    {
        if (_tick < p.NextInviteTick) return;
        p.NextInviteTick = _tick + WorldRules.TicksPerSecond;
        var to = PlayerNamed(name);
        if (to is null) { Tell(p, $"Não há ninguém com o nome {name} por aqui."); return; }
        if (to == p) return;
        if (p.Group is { } own)
        {
            if (own.Members[0].Player != p) { Tell(p, "Só quem lidera o grupo pode convidar."); return; }
            if (own.Members.Count >= _content.Group.MaxMembers) { Tell(p, $"O grupo já tem {_content.Group.MaxMembers} pessoas."); return; }
        }
        if (to.Group != null) { Tell(p, $"{to.Name} já está em um grupo."); return; }
        // A mesma resposta para tudo: ninguém descobre por aqui que foi silenciado.
        if (to.Muted.Contains(p.Record.AccountId) || to.Invitation is { } waiting && _tick < waiting.EndTick || _tick < to.RefusedUntil.GetValueOrDefault(p.Record.AccountId))
        {
            Tell(p, $"{to.Name} não pode responder a um convite agora.");
            return;
        }
        to.Invitation = new Invitation(p, _tick + Ticks(InviteSeconds));
        Send(to, MessageType.Invited, new Invited { Name = p.Name, ClassName = p.Class.Name, Level = p.Level, Seconds = InviteSeconds });
        Tell(p, $"Convite enviado para {to.Name}.");
    }

    private void Answer(Player p, bool accepted)
    {
        if (p.Invitation is not { } invitation) return;
        p.Invitation = null;
        var from = invitation.From;
        if (!accepted)
        {
            p.RefusedUntil[from.Record.AccountId] = _tick + Ticks(RefusedSeconds);
            if (from.InWorld) Tell(from, $"{p.Name} recusou o convite.");
            return;
        }
        if (_tick >= invitation.EndTick || !from.InWorld || p.Group != null || from.Group is { } g && (g.Members[0].Player != from || g.Members.Count >= _content.Group.MaxMembers))
        {
            Tell(p, "Esse convite não vale mais.");
            return;
        }
        if (from.Group is not { } group) { _groups.Add(group = new Group()); Add(group, from); }
        TellAll(group, $"{p.Name} entrou no grupo.");
        Add(group, p);
        Tell(p, $"Você entrou no grupo de {from.Name}.");

        static void Add(Group g, Player p)
        {
            g.Members.Add(new Member { Key = g.NextKey++, Character = p.Record.CharacterId, Name = p.Name, Player = p });
            p.Group = g; g.Changed = true;
        }
    }

    private void LeaveGroup(Player p)
    {
        if (p.Group is not { } g) return;
        Drop(g, g.Members.Find(m => m.Player == p)!, $"{p.Name} saiu do grupo.");
        Tell(p, "Você saiu do grupo.");
    }

    private void RemoveMember(Player p, int key)
    {
        if (p.Group is not { } g || g.Members[0].Player != p || g.Members.Find(m => m.Key == key) is not { } gone || gone.Player == p) return;
        var player = gone.Player;
        Drop(g, gone, $"{gone.Name} foi retirado do grupo.");
        Tell(player, "Você foi retirado do grupo.");
    }

    private void Configure(Player p, bool share)
    {
        if (p.Group is not { } g || g.Members[0].Player != p || g.WantsShare == share || _tick < p.NextInviteTick) return;
        p.NextInviteTick = _tick + WorldRules.TicksPerSecond;
        g.WantsShare = share; g.Changed = true;
        TellAll(g, share ? "Experiência dividida por igual, com bônus." : "Experiência pelo próprio dano, sem bônus.");
    }

    private void HandLead(Player p, int key)
    {
        if (p.Group is not { } g || g.Members[0].Player != p || g.Members.Find(m => m.Key == key) is not { Player: not null } next || next.Player == p) return;
        MakeLead(g, next);
    }

    private void Drop(Group g, Member gone, string text)
    {
        bool led = g.Members[0] == gone;
        g.Members.Remove(gone);
        Forget(gone);
        g.Changed = true;
        TellAll(g, text);
        if (g.Members.Count <= 1)
        {
            TellAll(g, "O grupo se desfez.");
            foreach (var m in g.Members) Forget(m);
            _groups.Remove(g);
        }
        else if (led) PassLead(g);

        void Forget(Member m)
        {
            if (m.Player is not { } p) return;
            p.Group = null;
            Send(p, MessageType.GroupState, new GroupState());
        }
    }

    /// <summary>Quem está no jogo há mais tempo no grupo passa a liderar.</summary>
    private void PassLead(Group g)
    {
        int next = g.Members.FindIndex(m => m.Player != null);
        if (next >= 0) MakeLead(g, g.Members[next]);
    }

    private void MakeLead(Group g, Member lead)
    {
        g.Members.Remove(lead); g.Members.Insert(0, lead);
        g.Changed = true;
        TellAll(g, $"{lead.Name} agora lidera o grupo.");
    }

    private void Reunite(Player p)
    {
        p.Group = GroupOf(p.Record.CharacterId);
        if (p.Group is not { } g) return;
        var me = g.Members.Find(m => m.Character == p.Record.CharacterId)!;
        // Se só trocou de conexão, ninguém precisa saber.
        if (me.LeftTick != _tick) TellAll(g, $"{p.Name} voltou ao grupo.");
        me.Player = p;
        g.Changed = true;
    }

    private void StepAway(Player p, bool replaced)
    {
        if (p.Group is not { } g) return;
        var m = g.Members.Find(m => m.Player == p)!;
        m.Player = null; m.LeftTick = _tick; g.Changed = true;
        if (!replaced) TellAll(g, $"{p.Name} saiu do jogo. O lugar no grupo fica guardado.");
        p.Group = null;
    }

    private void RunGroups()
    {
        if (_groups.Count == 0) return;
        if (_tick % WorldRules.TicksPerSecond == 0)
            for (int i = _groups.Count - 1; i >= 0; i--)
            {
                var g = _groups[i];
                if (g.Members[0] is { Player: null } lead && _tick - lead.LeftTick > Ticks(LeaderAwaySeconds)) PassLead(g);
                // Só se desfaz sozinho quando faz tempo que não há ninguém: enquanto houver alguém, o lugar dos outros espera.
                if (g.Members.TrueForAll(m => m.Player is null && _tick - m.LeftTick > Ticks(EmptySeconds))) _groups.RemoveAt(i);
            }
        foreach (var g in _groups)
        {
            if (g.Changed) SendGroup(g);
            if (_tick % VitalsEvery == 0) SendVitals(g);
        }
    }

    private void SendGroup(Group g)
    {
        // Quem ainda está carregando o mapa recebe quando chegar.
        g.Changed = false;
        int low = int.MaxValue, high = 0;
        foreach (var m in g.Members)
        {
            if (m.Player is not { } p) continue;
            m.Level = p.Level; m.ClassName = p.Class.Name;
            low = Math.Min(low, p.Level); high = Math.Max(high, p.Level);
        }
        g.Shares = g.WantsShare && high - low <= _content.Group.LevelGap;
        var state = new GroupState
        {
            Shares = g.Shares, LevelGap = _content.Group.LevelGap, MaxMembers = _content.Group.MaxMembers, Bonus = _content.Group.Bonus, WantsShare = g.WantsShare, ShareDistance = _content.Group.ShareDistance,
            Members = g.Members.Select(m => new GroupMember { Key = m.Key, Id = m.Player?.Id ?? 0, Name = m.Name, ClassName = m.ClassName, Level = m.Level }).ToList()
        };
        foreach (var m in g.Members) if (m.Player is { InWorld: true } p) Send(p, MessageType.GroupState, state);
    }

    private void SendVitals(Group g)
    {
        var vitals = new GroupVitals();
        foreach (var m in g.Members)
            if (m.Player is { InWorld: true } p)
                vitals.Members.Add(new MemberVitals
                {
                    Key = m.Key, Health = (byte)MathF.Ceiling(100f * p.Health / p.MaxHealth), Resource = (byte)(100f * p.Resource / p.Stats.MaxResource),
                    Xcm = Quantize.ToCm(p.Walker.Position.X), Zcm = Quantize.ToCm(p.Walker.Position.Z)
                });
        foreach (var m in g.Members) if (m.Player is { InWorld: true } p) Send(p, MessageType.GroupVitals, vitals);
    }

    /// <summary>
    /// Cada grupo, e cada pessoa sem grupo, leva a parte do monstro que derrubou. Dentro do grupo a parte é igual
    /// para quem está de pé e perto, mesmo sem ter batido: quem segura, cura e puxa também trabalhou.
    /// </summary>
    private void Reward(Monster m)
    {
        float total = 0;
        foreach (float w in m.Wounds.Values) total += w;
        Dictionary<Group, float>? byGroup = null;
        foreach (var (p, wound) in m.Wounds)
        {
            if (p.Group is { Shares: true } g) { byGroup ??= new(); byGroup[g] = byGroup.GetValueOrDefault(g) + wound; }
            else if (p.InWorld && p.Alive) Learn(p, (int)MathF.Ceiling(Progression.FromMonster(m.Level, p.Level) * _xpRate * wound / total));
        }
        m.Wounds.Clear();
        if (byGroup is null) return;
        foreach (var (g, wound) in byGroup)
        {
            var near = g.Members.Where(o => o.Player is { InWorld: true, Alive: true } p && (p.Walker.Position - m.Walker.Position).Length <= _content.Group.ShareDistance).Select(o => o.Player!).ToList();
            if (near.Count == 0) continue;
            int xp = (int)MathF.Ceiling(_content.Group.Share(m.Level, near.Max(p => p.Level), near.Count) * _xpRate * wound / total);
            foreach (var p in near) Learn(p, xp);
        }
    }
}
