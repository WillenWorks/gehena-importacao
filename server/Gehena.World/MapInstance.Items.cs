using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Gehena.Content;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.World;

/// <summary>Bolsa, armas e flechas.</summary>
public sealed partial class MapInstance
{
    // A pausa impede trocar de arma no meio da luta para bater duas vezes; a outra dá tempo de a última flecha sair do arco.
    private const float EquipPause = 0.8f, EmptyBowPause = 0.8f;

    private void Equip(Player p, int key, bool on)
    {
        var item = p.Bag.Find(i => i.Key == key);
        if (item is null || !p.Alive || p.Cast != null || item.Worn == on || item.What.Place == ItemPlace.Arrow) return;
        if (!on)
        {
            // Ninguém luta de mãos vazias: a arma só sai quando entra outra.
            if (item.What.Place != ItemPlace.Arm) return;
            p.PutAway(item);
        }
        else
        {
            if (!item.What.Fits(p.Class.Id)) { Tell(p, $"{p.Class.Name} não usa {item.What.Name}."); return; }
            if (item.What.Place == ItemPlace.Arm && !p.Weapon!.Accepts.Contains(item.What.Id)) { Tell(p, $"{item.What.Name} não combina com {p.Weapon.Name}."); return; }
            p.Wear(item);
        }
        p.Order = null; p.NextAttackAt = Math.Max(p.NextAttackAt, Now + EquipPause);
        p.Recompute(); p.BagChanged = true;
        Reveal(p);
    }

    /// <summary>Quem já via a pessoa recebe de novo o que se vê nela.</summary>
    private void Reveal(Player p)
    {
        p.RevealTick = 0;
        foreach (var viewer in _players) viewer.Known.Remove(p.Id);
    }

    /// <summary>Gasta as flechas do tiro. Com a última, o arco vira porrete.</summary>
    private void Spend(Player p, int arrows)
    {
        if (arrows <= 0 || !p.Weapon!.UsesArrows || p.Arrows == 0) return;
        for (int i = p.Bag.Count - 1; i >= 0 && arrows > 0; i--)
        {
            var stack = p.Bag[i];
            if (stack.What.Place != ItemPlace.Arrow) continue;
            int used = Math.Min(arrows, stack.Quantity);
            stack.Quantity -= used; arrows -= used; p.Arrows -= used;
            if (stack.Quantity == 0) { p.Bag.RemoveAt(i); p.BagChanged = true; }
        }
        if (p.Arrows > 0) return;
        p.Recompute();
        p.RevealTick = _tick + Ticks(EmptyBowPause);
        Tell(p, "Suas flechas acabaram.");
    }

    private bool HasArrowsFor(Player p, SkillStats s) => s.Arrows == 0 || p.Weapon!.UsesArrows && p.Arrows >= s.Arrows;

    /// <summary>Até existirem lojas, quem ensina completa as flechas de quem usa arco.</summary>
    private void GiveArrows(Player p)
    {
        int full = _content.Starting[p.Class.Id].Arrows;
        if (full == 0 || !p.Alive || !NearMaster(p)) return;
        if (p.Arrows >= full) { Tell(p, "Você já tem flechas suficientes."); return; }
        bool empty = p.Arrows == 0;
        p.Give(_content, GameContent.Arrow, full - p.Arrows);
        p.Recompute(); p.BagChanged = true;
        if (empty) Reveal(p);
        Tell(p, $"Você recebeu flechas: agora são {p.Arrows}.");
        Save(p);
    }

    private bool NearMaster(Player p) => _npcs.Exists(n => n.Definition.Papel == GameContent.ClassMaster && (n.Walker.Position - p.Walker.Position).Length <= TalkDistance);

    private void SendBag(Player p)
    {
        p.BagChanged = false;
        var bag = new Bag();
        foreach (var i in p.Bag.OrderBy(i => !i.Worn).ThenBy(i => i.What.Place).ThenBy(i => i.Slot))
            bag.Items.Add(new ItemInfo
            {
                Key = i.Key, Id = i.What.Id, Name = i.What.Name, Text = Describe(i.What, p.Class.Id), Place = (byte)i.What.Place, Quantity = i.Quantity, Worn = i.Worn,
                Fits = i.What.Fits(p.Class.Id) && (i.What.Place != ItemPlace.Arm || p.Weapon!.Accepts.Contains(i.What.Id))
            });
        Send(p, MessageType.Bag, bag);
    }

    internal static string Describe(ItemStats i, string classId)
    {
        string Metres(float v) => v.ToString("0.#", Portuguese) + " m";
        var parts = new List<string>();
        void Change(float by, string more, string less) { if (MathF.Abs(by) > 0.001f) parts.Add(Math.Abs(by * 100).ToString("0", CultureInfo.InvariantCulture) + "% " + (by > 0 ? more : less)); }
        if (i.Place == ItemPlace.Arrow) return "O arco gasta uma por tiro.";
        if (i.Place == ItemPlace.Weapon)
        {
            parts.Add((i.Magic ? "Seta de luz, até " : i.UsesArrows ? "Atira até " : "Alcance ") + Metres(i.Range));
            if (i.Magic) parts.Add("não erra");
        }
        Change(i.Damage - 1, "mais dano", "menos dano");
        Change(i.Speed * i.SpeedByClass.GetValueOrDefault(classId, 1) - 1, "mais rápida", "mais devagar");
        Change(i.Accuracy, "mais precisão", "menos precisão");
        Change(i.DamageTaken, "mais dano sofrido", "menos dano sofrido");
        if (i.UsesArrows) parts.Add("sem flechas, bate de perto com menos força");
        return string.Join(", ", parts) + ".";
    }
}
