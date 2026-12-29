using System;
using System.Collections.Generic;

namespace Gehena.Motor
{
    public enum Attr { Strength, Agility, Dexterity, Vitality, Intellect, Grace }

    public sealed class WeaponInfo
    {
        public readonly string Id, Name;
        public readonly double Factor, Interval, Range;
        public readonly Attr Main, Support;
        public readonly bool Magic;
        internal WeaponInfo(string id, string name, double factor, double interval, int main, int support, double range, bool magic)
        { Id = id; Name = name; Factor = factor; Interval = interval; Main = (Attr)main; Support = (Attr)support; Range = range; Magic = magic; }
    }

    public readonly struct SkillValue
    {
        public readonly string Key;
        public readonly double First, Last;
        internal SkillValue(string key, double first, double last) { Key = key; First = first; Last = last; }
    }

    public sealed class SkillInfo
    {
        public const int MaxLevel = 5;
        public readonly string Id, Name, Text, Kind;
        /// <summary>Vazio quando o elemento é o da arma.</summary>
        public readonly string Element;
        /// <summary>Usa o poder mágico mesmo com arma comum na mão.</summary>
        public readonly bool Magic;
        public readonly IReadOnlyList<SkillValue> Values;
        internal SkillInfo(string id, string name, string text, string kind, string element, bool magic, params SkillValue[] values)
        { Id = id; Name = name; Text = text; Kind = kind; Element = element; Magic = magic; Values = values; }

        public bool Has(string key) { foreach (var v in Values) if (v.Key == key) return true; return false; }

        /// <summary>Valor no nível pedido, de 1 a 5, em linha reta entre o primeiro e o último. 0 se a habilidade não tem esse valor.</summary>
        public double Value(string key, int level)
        {
            if (level < 1 || level > MaxLevel) throw new ArgumentOutOfRangeException(nameof(level));
            foreach (var v in Values) if (v.Key == key) return v.First + (v.Last - v.First) * (level - 1) / (MaxLevel - 1);
            return 0;
        }
    }

    /// <summary>Um jeito de lutar dentro da classe, preso a um tipo de arma.</summary>
    public sealed class PathInfo
    {
        public readonly string Weapon, Style;
        public readonly IReadOnlyList<string> Skills;
        internal PathInfo(string weapon, string style, string[] skills) { Weapon = weapon; Style = style; Skills = skills; }
    }

    public sealed class ClassInfo
    {
        public readonly string Id, Name, Base, Concept, Signature;
        /// <summary>0 Aprendiz, 1 classe de base, 2 segunda classe.</summary>
        public readonly int Stage;
        public readonly double HealthPerLevel;
        public readonly IReadOnlyList<string> Weapons, Skills, Suggested;
        public readonly IReadOnlyList<int> Bonus;
        public readonly IReadOnlyList<PathInfo> Paths;
        internal ClassInfo(string id, string name, int stage, string from, string concept, double health, string signature, string[] weapons, int[] bonus, string[] skills, string[] suggested, params PathInfo[] paths)
        { Id = id; Name = name; Stage = stage; Base = from; Concept = concept; HealthPerLevel = health; Signature = signature; Weapons = weapons; Bonus = bonus; Skills = skills; Suggested = suggested; Paths = paths; }
    }

    /// <summary>Armas, classes e habilidades. Só leitura; pode ser usado por várias threads.</summary>
    public static partial class Catalog
    {
        private static SkillValue V(string key, double first, double last) => new SkillValue(key, first, last);
        public static readonly IReadOnlyDictionary<string, WeaponInfo> Weapons = Index(BuildWeapons(), w => w.Id);
        public static readonly IReadOnlyDictionary<string, SkillInfo> Skills = Index(BuildSkills(), s => s.Id);
        public static readonly IReadOnlyDictionary<string, ClassInfo> Classes = Index(BuildClasses(), c => c.Id);

        private static IReadOnlyDictionary<string, T> Index<T>(T[] all, Func<T, string> id)
        {
            var map = new Dictionary<string, T>(all.Length, StringComparer.Ordinal);
            foreach (var one in all) map.Add(id(one), one);
            return map;
        }
    }
}
