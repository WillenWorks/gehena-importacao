using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Content;
using Gehena.Protocol;
using Gehena.Rules;
using Attribute = Gehena.Rules.Attribute;

namespace Gehena.World;

/// <summary>Habilidades, níveis, pontos e troca de classe.</summary>
public sealed partial class MapInstance
{
    // O pedido espera um pouco: o personagem ainda pode estar terminando de parar ou de dar o golpe anterior.
    private const float OrderPatience = 1.5f, SkillPause = 0.5f, TalkDistance = 4f;
    private const int FirstNpcId = 2_000_000;

    private readonly List<Npc> _npcs = new();
    private readonly List<(long Tick, Act Act)> _acts = new();

    private double Now => _tick * (double)WorldRules.TickSeconds;

    private void Order(Player p, string id, int target)
    {
        var skill = p.Class.Skills.Find(s => s.Id == id);
        if (skill is null || !p.Alive || p.Cast != null || Aim(p, skill, target) is null || _tick + Ticks(OrderPatience) < p.ReadyAt.GetValueOrDefault(id)) return;
        p.Order = new Player.SkillOrder(skill, target, _tick + Ticks(OrderPatience));
    }

    /// <summary>O alvo, se ele serve para esta habilidade.</summary>
    private Actor? Aim(Player p, SkillStats skill, int target)
    {
        if (skill.Target == SkillTarget.Enemy) return _monsterById.TryGetValue(target, out var m) && m is { Alive: true, InWorld: true, Returning: false } ? m : null;
        if (target == p.Id) return p;
        return skill.Target == SkillTarget.Ally ? _players.Find(o => o.Id == target && o.InWorld && o.Alive) : null;
    }

    private static float RangeOf(Player p, SkillStats s) => s.Range > 0 ? s.Range : p.Gear.Range;

    /// <returns>Verdadeiro se a pessoa está ocupada com uma habilidade neste ciclo.</returns>
    private bool UseSkills(Player p)
    {
        if (p.Cast is { } cast)
        {
            // Mirar exige ver, mas magia começada não se perde: acerta mesmo que o alvo tenha ido para longe, para trás de
            // uma parede ou de volta para casa.
            var target = cast.Skill.Target != SkillTarget.Enemy ? Aim(p, cast.Skill, cast.Target)
                : _monsterById.TryGetValue(cast.Target, out var foe) && foe is { Alive: true, InWorld: true } ? foe : null;
            if (p.Walker.IsMoving || target is null) { p.Cast = null; Cancel(p, cast.Target, cast.Skill, p.Walker.IsMoving ? Stopped.Moved : Stopped.TargetGone); return false; }
            p.Walker.Face(target.Walker.Position);
            if (_tick < cast.EndTick) return true;
            p.Cast = null;
            Resolve(p, cast.Skill, target);
            return true;
        }
        if (p.Order is not { } order) return false;
        var aimed = Aim(p, order.Skill, order.Target);
        bool reaches = aimed != null && (aimed == p || Reaches(p, aimed, RangeOf(p, order.Skill) + aimed.Radius + ReachSlack));
        if (_tick > order.GiveUpTick || aimed is null || p.Resource < order.Skill.Cost || !HasArrowsFor(p, order.Skill))
        {
            p.Order = null;
            Cancel(p, order.Target, order.Skill, aimed is null ? Stopped.TargetGone : !HasArrowsFor(p, order.Skill) ? Stopped.NoArrows : p.Resource < order.Skill.Cost ? Stopped.NoResource : p.Walker.IsMoving ? Stopped.Moved : reaches ? Stopped.None : Stopped.OutOfReach);
            return false;
        }
        if (p.Walker.IsMoving || Now < p.NextAttackAt || !reaches) return false;
        // Falta só o fim da recarga: segura o golpe básico, que atrasaria a habilidade pedida.
        if (_tick < p.ReadyAt.GetValueOrDefault(order.Skill.Id)) return true;
        p.Order = null;
        if (aimed != p) p.Walker.Face(aimed.Walker.Position);
        float seconds = order.Skill.Cast * p.Stats.CastTime;
        if (seconds <= 0) { Resolve(p, order.Skill, aimed); return true; }
        p.Cast = new Player.Casting(order.Skill, order.Target, _tick + Ticks(seconds));
        Show(p, order.Target, order.Skill, ActPhase.Casting, seconds);
        return true;
    }

    private void Resolve(Player p, SkillStats s, Actor target)
    {
        int level = p.Skills[s.Id];
        p.Resource -= s.Cost;
        p.ReadyAt[s.Id] = _tick + Ticks(s.Cooldown);
        p.NextAttackAt = Now + (s.Kind == SkillKind.Strike ? p.Stats.AttackInterval : SkillPause);
        Show(p, target.Id, s, ActPhase.Done, s.Cooldown, (float)(p.NextAttackAt - Now));
        switch (s.Kind)
        {
            case SkillKind.Strike:
            case SkillKind.Magic:
                p.TargetId = target.Id;
                for (int i = 0; i < s.Strikes && target.Alive; i++) Hurt(p, (Monster)target, s.Value(level) * (s.Kind == SkillKind.Magic ? 1f : p.Stats.Blow), s.Kind == SkillKind.Magic, s.Element);
                Spend(p, s.Arrows);
                break;
            case SkillKind.Heal:
                float amount = s.OfMaxHealth ? target.MaxHealth * s.Value(level) : p.Stats.Healing * s.Value(level);
                int whole = (int)MathF.Round(MathF.Min(amount, target.MaxHealth - target.Health));
                target.Health = MathF.Min(target.MaxHealth, target.Health + amount);
                _hits.Add((_tick, new Hit { From = p.Id, To = target.Id, Damage = whole, Heal = true }));
                break;
            case SkillKind.Boost:
                var who = (Player)target;
                who.Boosts[s.Id] = new Player.Boost(s, s.EffectsAt(level), _tick + Ticks(s.Duration));
                who.Recompute();
                break;
        }
    }

    private void Show(Player p, int target, SkillStats s, ActPhase phase, float seconds, float pause = 0) =>
        _acts.Add((_tick, new Act { From = p.Id, To = target, Skill = s.Id, Phase = phase, Seconds = seconds, Pause = pause, Name = s.Name }));

    private void Cancel(Player p, int target, SkillStats s, Stopped why) =>
        _acts.Add((_tick, new Act { From = p.Id, To = target, Skill = s.Id, Phase = ActPhase.Cancelled, Why = why, Name = s.Name }));

    private void ExpireBoosts(Player p)
    {
        if (p.Boosts.Count == 0) return;
        bool any = false;
        foreach (var (id, b) in p.Boosts) if (_tick >= b.EndTick) { p.Boosts.Remove(id); any = true; }
        if (any) p.Recompute();
    }

    // ---------------------------------------------------------------- evolução

    /// <summary>O mesmo tanto conta para o personagem e para a classe. Cada um tem a sua curva e o seu limite.</summary>
    private void Learn(Player p, int xp)
    {
        bool rose = Climb(ref p.Level, ref p.Xp, xp, p.Class.MaxLevel, Progression.ToNext);
        bool classRose = Climb(ref p.ClassLevel, ref p.ClassXp, xp, p.Class.MaxClassLevel, Progression.ToNextClass);
        if (!rose && !classRose) return;
        p.Recompute();
        if (rose) { p.Health = p.MaxHealth; p.Resource = p.Stats.MaxResource; ShowAgain(p); }
        Save(p);
    }

    private static bool Climb(ref int level, ref long xp, int gained, int max, Func<int, int> toNext)
    {
        if (level >= max) return false;
        int before = level;
        xp += gained;
        while (level < max && xp >= toNext(level)) { xp -= toNext(level); level++; }
        if (level >= max) xp = 0;
        return level > before;
    }

    /// <summary>Nível ou classe mudou: quem já via a pessoa recebe os dados dela de novo.</summary>
    private void ShowAgain(Player p)
    {
        Reveal(p);
        if (p.Group != null) p.Group.Changed = true;
    }

    private void Raise(Player p, Attribute a, int times)
    {
        bool any = false;
        for (int i = 0; i < times; i++)
        {
            int now = p.Attributes[a];
            if (now >= Attributes.Maximum || Attributes.CostToRaise(now) > p.Attributes.PointsLeft(p.Level)) break;
            p.Attributes[a] = now + 1; any = true;
        }
        if (any) p.Recompute();
    }

    private void Train(Player p, string id)
    {
        if (!p.Skills.TryGetValue(id, out int level) || level >= SkillStats.MaxLevel || p.SkillPointsLeft == 0) return;
        p.Skills[id] = level + 1; p.SheetChanged = true;
    }

    private void TurnInto(Player p, string id)
    {
        if (!p.CanChooseClass || !p.Alive || id == GameContent.FirstClass || !_content.Classes.TryGetValue(id, out var to)) return;
        if (!NearMaster(p)) return;
        p.Class = to; p.Kind = to.Id; p.Xp = 0; p.ClassLevel = 1; p.ClassXp = 0;
        p.Attributes = Attributes.Start;
        p.Skills = to.Skills.ToDictionary(s => s.Id, _ => 1);
        p.Boosts.Clear(); p.ReadyAt.Clear(); p.Order = null; p.Cast = null; p.TargetId = 0;
        // As armas de aprendiz ficam com o mestre, que entrega as da classe.
        p.Bag.RemoveAll(i => !i.What.Fits(to.Id)); p.Outfit(_content);
        p.Recompute();
        p.Health = p.MaxHealth; p.Resource = p.Stats.MaxResource;
        ShowAgain(p);
        Save(p);
    }

    // ---------------------------------------------------------------- ficha

    private void SendSheet(Player p)
    {
        p.SheetChanged = false;
        var s = p.Stats;
        var sheet = new Sheet
        {
            ClassId = p.Class.Id, ClassName = p.Class.Name, ResourceName = p.Class.ResourceName, Level = p.Level,
            XpToNext = p.Level >= p.Class.MaxLevel ? 0 : Progression.ToNext(p.Level),
            Attributes = Enumerable.Range(0, Attributes.Count).Select(i => p.Attributes[(Attribute)i]).ToArray(),
            ClassLevel = p.ClassLevel, MaxClassLevel = p.Class.MaxClassLevel, ClassXpToNext = p.ClassLevel >= p.Class.MaxClassLevel ? 0 : Progression.ToNextClass(p.ClassLevel),
            Points = p.Attributes.PointsLeft(p.Level), SkillPoints = p.SkillPointsLeft,
            Damage = s.Power * s.Blow, Defense = s.Defense, AttackInterval = s.AttackInterval, Accuracy = s.Accuracy, Dodge = s.Dodge, Grace = s.Grace,
            Healing = s.Healing, WalkSpeed = s.WalkSpeed, AttackRange = p.Gear.Range, Magic = p.Gear.Magic
        };
        foreach (var k in p.Class.Skills)
        {
            int level = p.Skills[k.Id];
            bool fixedLevel = p.Class.Id == GameContent.FirstClass;
            sheet.Skills.Add(new SkillInfo
            {
                Id = k.Id, Name = k.Name, Level = level, MaxLevel = fixedLevel ? 1 : SkillStats.MaxLevel, Target = (byte)k.Target, Range = RangeOf(p, k), Cost = (int)MathF.Ceiling(k.Cost),
                Element = (byte)k.Element, Cast = k.Cast * p.Stats.CastTime, Cooldown = k.Cooldown, Magic = k.Kind != SkillKind.Strike, Text = Describe(p, k, level), NextText = fixedLevel || level >= SkillStats.MaxLevel ? "" : Describe(p, k, level + 1)
            });
        }
        foreach (var b in p.Boosts.Values) sheet.Boosts.Add(new BoostInfo { Skill = b.Skill.Id, Name = b.Skill.Name, Seconds = (b.EndTick - _tick) * WorldRules.TickSeconds });
        if (p.CanChooseClass)
            foreach (var c in _content.Classes.Values)
                if (c.Id != GameContent.FirstClass) sheet.Choices.Add(new ClassChoice { Id = c.Id, Name = c.Name, Text = c.Text });
        Send(p, MessageType.Sheet, sheet);
    }

    internal static string Describe(Player p, SkillStats k, int level)
    {
        static string Percent(float v) => $"{MathF.Abs(v) * 100:0}%";
        var parts = new List<string>();
        switch (k.Kind)
        {
            case SkillKind.Strike: parts.Add(k.Strikes > 1 ? $"{k.Strikes} golpes de {Percent(k.Value(level))} do dano" : $"{Percent(k.Value(level))} do dano"); break;
            case SkillKind.Magic: parts.Add($"{Percent(k.Value(level))} do poder mágico, elemento {Elements.Name(k.Element)}"); break;
            case SkillKind.Heal: parts.Add($"Cura {(k.OfMaxHealth ? p.MaxHealth : p.Stats.Healing) * k.Value(level):0} de vida"); break;
            case SkillKind.Boost:
                var e = k.EffectsAt(level);
                if (e.Damage != 0) parts.Add($"{Percent(e.Damage)} mais dano");
                if (e.Accuracy != 0) parts.Add($"{Percent(e.Accuracy)} mais precisão");
                if (e.Speed != 0) parts.Add($"anda e ataca {Percent(e.Speed)} mais rápido");
                if (e.DamageTaken != 0) parts.Add($"sofre {Percent(e.DamageTaken)} menos dano");
                parts.Add(k.Duration >= 60 ? $"por {k.Duration / 60:0} min" : $"por {k.Duration:0} s");
                break;
        }
        parts.Add(k.Target == SkillTarget.Self ? "em si" : $"até {RangeOf(p, k).ToString("0.#", Portuguese)} m");
        if (k.Arrows > 0) parts.Add(k.Arrows == 1 ? "gasta 1 flecha" : $"gasta {k.Arrows} flechas");
        if (k.Cast > 0) parts.Add($"conjura em {(k.Cast * p.Stats.CastTime).ToString("0.0", Portuguese)} s");
        parts.Add($"recarga {k.Cooldown.ToString("0.#", Portuguese)} s");
        return string.Join(", ", parts) + ".";
    }

    private static readonly System.Globalization.NumberFormatInfo Portuguese = new() { NumberDecimalSeparator = "," };
}
