using System;
using System.Collections.Generic;
using Gehena.Content;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.World;

public sealed partial class MapInstance
{
    private const int FirstMonsterId = 1_000_000;
    // Em ciclos. Meio segundo de folga nas buscas de alvo e de caminho não se percebe e poupa o servidor.
    private const int LookEvery = 5, RepathEvery = 6;
    private const float SightDistance = 6f, CallDistance = 8f, LeashDistance = 16f, MonsterSpeed = 4f;
    // O personagem que o jogador vê e o do servidor podem estar um pouco distantes durante a perseguição.
    private const float ReachSlack = 0.35f;

    private readonly List<Monster> _monsters = new();
    private readonly Dictionary<int, Monster> _monsterById = new();
    private readonly List<(long Tick, Hit Hit)> _hits = new();
    private readonly Random _random;

    private static int Ticks(float seconds) => (int)MathF.Round(seconds * WorldRules.TicksPerSecond);
    private float Spread(float amount) => 1f + (_random.NextSingle() * 2f - 1f) * amount;

    internal long TickNow => _tick;
    internal IReadOnlyList<Monster> Monsters => _monsters;
    public int MonstersAlive { get { int n = 0; foreach (var m in _monsters) if (m.Alive) n++; return n; } }

    private void Populate(GameContent content)
    {
        foreach (var group in content.Spawns[_map.Id])
            for (int i = 0; i < group.Quantos; i++)
            {
                var m = new Monster(FirstMonsterId + _monsters.Count, content.Monsters[group.Monstro], group);
                _monsters.Add(m); _monsterById.Add(m.Id, m);
                Spawn(m);
            }
        foreach (var n in content.Npcs[_map.Id]) _npcs.Add(new Npc(FirstNpcId + _npcs.Count, n));
    }

    private void Spawn(Monster m)
    {
        m.Home = AnyPointNear(new Vec2(m.Group.X, m.Group.Z), m.Group.Raio);
        m.Walker = new Walker(m.Home, MonsterSpeed);
        m.Health = m.MaxHealth; m.InWorld = true; m.Returning = false; m.Target = null; m.Wounds.Clear();
        m.NextWanderTick = _tick + _random.Next(Ticks(1), Ticks(8));
    }

    private Vec2 AnyPointNear(Vec2 center, float radius)
    {
        for (int i = 0; i < 20; i++)
        {
            float angle = _random.NextSingle() * MathF.PI * 2, r = MathF.Sqrt(_random.NextSingle()) * radius;
            var p = center + new Vec2(MathF.Sin(angle), MathF.Cos(angle)) * r;
            // A linha livre garante que ninguém nasce do outro lado de uma parede.
            if (_map.IsWalkable(p) && _map.HasClearLine(center, p)) return p;
        }
        return center;
    }

    // ---------------------------------------------------------------- jogadores

    private void Fight(Player p)
    {
        ExpireBoosts(p);
        if (!p.Alive) return;
        Recover(p);

        if (UseSkills(p) || p.TargetId == 0) return;
        if (!_monsterById.TryGetValue(p.TargetId, out var m) || !m.Alive || !m.InWorld) { p.TargetId = 0; return; }
        // Quem anda não bate: escolher onde parar faz parte da luta.
        if (p.Walker.IsMoving || Now < p.NextAttackAt || m.Returning || !Reaches(p, m, p.Gear.Range + m.Radius + ReachSlack)) return;

        // Se atacou assim que pôde, a conta segue da hora exata, e não do ciclo.
        double from = Now - p.NextAttackAt < WorldRules.TickSeconds ? p.NextAttackAt : Now;
        p.NextAttackAt = from + p.Stats.AttackInterval;
        p.Walker.Face(m.Walker.Position);
        Hurt(p, m, p.Stats.Blow, p.Gear.Magic, Element.Neutral);
        Spend(p, 1);
    }

    private bool AtPeace(Player p) => _tick - p.LastFightTick > Ticks(Combat.PeaceSeconds);

    /// <summary>Em guarda desde que escolhe em quem bater até passar o tempo de paz.</summary>
    private Stance StanceOf(Player p) => p.SatTick > 0 ? Stance.Sitting : p.Alive && (p.TargetId != 0 || p.Cast != null || p.Order != null || !AtPeace(p)) ? Stance.Ready : Stance.Calm;

    /// <summary>Andando nada volta; parado, devagar; sentado, bem mais.</summary>
    private void Recover(Player p)
    {
        if (p.Walker.IsMoving) return;
        bool rested = p.SatTick > 0 && _tick - p.SatTick >= Ticks(Combat.SettleSeconds);
        if (AtPeace(p)) p.Health = MathF.Min(p.MaxHealth, p.Health + p.MaxHealth * p.Stats.RecoveryPerSecond * (rested ? 1f : Combat.StandingHealth) * WorldRules.TickSeconds);
        p.Resource = MathF.Min(p.Stats.MaxResource, p.Resource + p.Stats.ResourcePerSecond * (rested ? Combat.SittingResource : 1f) * WorldRules.TickSeconds);
    }

    private void SitDown(Player p, bool down)
    {
        if (!down) { p.SatTick = 0; return; }
        if (p.SatTick > 0 || !p.Alive || p.Walker.IsMoving || p.WantedTarget != null || p.Cast != null || p.Order != null || !AtPeace(p)) return;
        p.SatTick = _tick; p.TargetId = 0;
    }

    private void Hurt(Player p, Monster m, float multiplier, bool magic, Element element)
    {
        p.SafeUntilTick = 0; p.LastFightTick = _tick;
        bool lands = magic || _random.NextSingle() < p.Stats.Accuracy, grace = lands && _random.NextSingle() < p.Stats.Grace;
        float damage = !lands ? 0 : p.Stats.Power * multiplier * Spread(0.05f) * Combat.DamageTaken(m.Defense, p.Level)
            * Elements.Factor(element, m.Element) * (grace ? Combat.GraceDamage : 1f);
        float before = m.Health;
        Strike(p, m, damage, grace, element);
        m.Wounds[p] = m.Wounds.GetValueOrDefault(p) + (before - m.Health);
        if (m.Alive) Provoke(m, p); else Reward(m);
    }

    private bool Reaches(Actor from, Actor to, float range) =>
        (to.Walker.Position - from.Walker.Position).LengthSquared <= range * range && _map.HasClearSight(from.Walker.Position, to.Walker.Position);

    /// <param name="damage">0 é erro.</param>
    private void Strike(Actor from, Actor to, float damage, bool grace, Element element = Element.Neutral)
    {
        int whole = damage <= 0 ? 0 : Math.Max(1, (int)MathF.Round(damage));
        if (to is Player struck) struck.SatTick = 0;      // até o golpe que errou faz levantar
        to.Health = MathF.Max(0, to.Health - whole);
        _hits.Add((_tick, new Hit { From = from.Id, To = to.Id, Damage = whole, Grace = grace, Element = (byte)element, Advantage = (sbyte)(whole > 0 ? Elements.Advantage(element, to.Element) : 0) }));
        if (to.Alive) return;
        to.Walker.Stop();
        if (to is Monster m) { m.Target = null; m.DeadTick = _tick; m.RespawnTick = _tick + Ticks(m.Group.VoltaEm); }
        else if (to is Player p) { p.DeadTick = _tick; p.TargetId = 0; p.WantedTarget = null; p.Order = null; p.Cast = null; p.Boosts.Clear(); p.Recompute(); Save(p); }
    }

    private void StandUp(Player p)
    {
        // A espera impede levantar no meio da mesma pancadaria.
        if (p.Alive || _tick - p.DeadTick < Ticks(Combat.RiseSeconds)) return;
        p.Health = p.MaxHealth; p.Resource = MathF.Max(p.Resource, p.Stats.MaxResource * 0.5f);
        p.Walker = new Walker(_map.Spawns[_random.Next(_map.Spawns.Count)], WorldRules.WalkSpeed);
        p.SafeUntilTick = _tick + Ticks(Combat.SafeSeconds);
        Save(p);
    }

    // ---------------------------------------------------------------- monstros

    private void Think(Monster m)
    {
        if (!m.Alive)
        {
            if (m.InWorld && _tick - m.DeadTick > Ticks(2)) m.InWorld = false;
            if (_tick >= m.RespawnTick) Spawn(m);
            return;
        }
        // Sem ninguém no mapa, os monstros ficam onde estão.
        if (_players.Count == 0 && m.Target is null && !m.Returning) return;

        if (m.Returning)
        {
            m.Walker.Advance(WorldRules.TickSeconds);
            if (!m.Walker.IsMoving) { m.Returning = false; m.Health = m.MaxHealth; m.Wounds.Clear(); m.NextWanderTick = _tick + Ticks(3); }
            return;
        }
        if (m.Target is null && m.Definition.Comportamento != "passivo" && (_tick + m.Id) % LookEvery == 0 && Nearest(m) is { } seen) Provoke(m, seen);
        if (m.Target is { } target) Chase(m, target); else Wander(m);
        m.Walker.Advance(WorldRules.TickSeconds);
    }

    private Player? Nearest(Monster m)
    {
        Player? best = null; float closest = SightDistance * SightDistance;
        foreach (var p in _players)
        {
            if (!CanBeHunted(p) || _tick < p.SafeUntilTick) continue;
            float d = (p.Walker.Position - m.Walker.Position).LengthSquared;
            if (d < closest && _map.HasClearSight(m.Walker.Position, p.Walker.Position)) { closest = d; best = p; }
        }
        return best;
    }

    private static bool CanBeHunted(Player p) => p.InWorld && p.Alive;

    private void Provoke(Monster m, Player by)
    {
        if (m.Target != null || m.Returning || !m.Alive) return;
        Hunt(m, by);
        if (m.Definition.Comportamento != "bando") return;
        foreach (var ally in _monsters)
            if (ally != m && ally.Alive && ally.Target is null && !ally.Returning && ally.Definition == m.Definition
                && (ally.Walker.Position - m.Walker.Position).LengthSquared <= CallDistance * CallDistance) Hunt(ally, by);
    }

    private void Hunt(Monster m, Player p)
    {
        m.Target = p; m.NextPathTick = 0; m.LastReachTick = _tick;
        // Meio golpe de espera: dá para ver o ataque começando.
        m.NextAttackTick = Math.Max(m.NextAttackTick, _tick + Ticks(Combat.MonsterInterval / 2));
    }

    private void Chase(Monster m, Player target)
    {
        // Bicho grande alcança e é alcançado de mais longe.
        float reach = WorldRules.MeleeReach + m.Radius;
        bool tooFar = (m.Walker.Position - m.Home).LengthSquared > LeashDistance * LeashDistance;
        if (!CanBeHunted(target) || tooFar || _tick - m.LastReachTick > Ticks(8))
        {
            m.Target = null; m.Returning = true; m.Wounds.Clear();
            m.Walker.WalkTo(m.Home, _finder);
            return;
        }
        if (Reaches(m, target, reach))
        {
            m.LastReachTick = _tick;
            m.Walker.Stop(); m.Walker.Face(target.Walker.Position);
            if (_tick < m.NextAttackTick) return;
            m.NextAttackTick = _tick + Ticks(Combat.MonsterInterval);
            bool lands = _random.NextSingle() < Combat.MonsterHitChance - target.Stats.Dodge;
            Strike(m, target, lands ? Combat.MonsterDamage(m.Level) * Spread(0.1f) * Combat.DamageTaken(target.Defense, m.Level) * target.Stats.DamageTaken * Elements.Factor(m.Element, target.Element) : 0, false, m.Element);
            target.LastFightTick = _tick;
            return;
        }
        if (_tick < m.NextPathTick || (m.Walker.IsMoving && (m.ChasedTo - target.Walker.Position).LengthSquared < 0.25f)) return;
        m.NextPathTick = _tick + RepathEvery + m.Id % 3;
        m.ChasedTo = target.Walker.Position;
        // Cada um para num ponto do seu lado do alvo, para o bando cercar em vez de empilhar.
        Vec2 away = m.Walker.Position - target.Walker.Position;
        float angle = MathF.Atan2(away.X, away.Z) + (m.Id % 5 - 2) * 0.35f;
        Vec2 side = target.Walker.Position + new Vec2(MathF.Sin(angle), MathF.Cos(angle)) * (reach * 0.8f);
        m.Walker.WalkTo(_map.HasClearLine(target.Walker.Position, side) ? side : target.Walker.Position, _finder);
    }

    private void Wander(Monster m)
    {
        if (_tick < m.NextWanderTick) return;
        m.NextWanderTick = _tick + _random.Next(Ticks(4), Ticks(12));
        Vec2 to = AnyPointNear(m.Home, 3f);
        if (_map.HasClearLine(m.Walker.Position, to)) m.Walker.WalkTo(to, _finder);
    }
}
