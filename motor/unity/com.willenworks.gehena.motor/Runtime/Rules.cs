using System;

namespace Gehena.Motor
{
    public enum Armor { Light, Medium, Heavy }
    public enum Shield { None, Light, Heavy }

    /// <summary>O que define uma pessoa. Os atributos vêm na ordem de <see cref="Attr"/>, sem o bônus de classe.</summary>
    public sealed class Build
    {
        public string Class = "aprendiz", Weapon = "faca";
        public int Level = 1, ClassLevel = 1, Refine;
        public Armor Armor = Armor.Light;
        public Shield Shield = Shield.None;
        public int[] Attributes = { 5, 5, 5, 5, 5, 5 };
    }

    /// <summary>Resultado da conta. Porcentagens são frações: 0,1 é 10%.</summary>
    public sealed class Sheet
    {
        public int[] Total = new int[6];
        public double Health, Energy, EnergyPerSecond, Power, MagicPower, HealPower, Defense, Resistance, Interval, CastFactor, Critical;
        /// <summary>Vida dividida pela parte do dano que passa da defesa.</summary>
        public double EffectiveHealth(int attackerLevel) => Health / (1 - Rules.Reduction(Defense, attackerLevel));
    }

    /// <summary>As fórmulas do guia de RPG. Nada aqui guarda estado nem sorteia: quem chama passa o sorteio.</summary>
    public static class Rules
    {
        public const int StartAttribute = 5, MaxAttribute = 99, PointsPerLevel = 5, MaxLevel = 99, FirstClassLevel = 10, SecondClassLevel = 40, FirstClassMax = 30, SecondClassMax = 40;

        // ---- pontos
        public static int CostToRaise(int from) => 1 + from / 20;
        public static int PointsAt(int level) => PointsPerLevel * (level - 1);
        public static int CostTo(int value) { int sum = 0; for (int i = StartAttribute; i < value; i++) sum += CostToRaise(i); return sum; }

        /// <summary>Distribui os pontos do nível na direção de uma meta; 0 quer dizer "não subir". Serve para sugerir atributos a quem começa.</summary>
        public static int[] Suggest(int[] goal, int level)
        {
            var a = new int[6];
            for (int i = 0; i < 6; i++) a[i] = StartAttribute;
            int points = PointsAt(level);
            // Empate: ganha a meta maior e, depois, a ordem alfabética das siglas AGI, DES, FOR, GRA, INT, VIT.
            var order = new[] { 1, 2, 0, 5, 4, 3 };
            while (true)
            {
                int best = -1; double done = 0;
                foreach (int i in order)
                {
                    if (goal[i] <= StartAttribute || a[i] >= Math.Min(MaxAttribute, goal[i]) || CostToRaise(a[i]) > points) continue;
                    double d = (a[i] - StartAttribute) / (double)(goal[i] - StartAttribute);
                    if (best < 0 || d < done || (d == done && goal[i] > goal[best])) { best = i; done = d; }
                }
                if (best < 0) return a;
                points -= CostToRaise(a[best]); a[best]++;
            }
        }

        // ---- experiência
        public static int MonsterXp(int level) => 5 * level + 10;
        /// <summary>Monstros do próprio nível para subir.</summary>
        public static double KillsToLevel(int level) => 5 + 1.6 * Math.Pow(level, 1.5);
        public static int XpToLevel(int level) => (int)Math.Round(MonsterXp(level) * KillsToLevel(level), MidpointRounding.ToEven);
        public static double KillsToClassLevel(int stage, int classLevel) => (stage == 1 ? 3.3 : 13.9) * Math.Pow(classLevel, 1.5);
        /// <summary>Quanto da experiência vale, pela diferença entre o nível do monstro e o da pessoa.</summary>
        public static double XpFactor(int monsterLevel, int level)
        {
            int d = monsterLevel - level;
            return d > 10 ? 0.6 : d > 0 ? 1 + 0.04 * Math.Min(d, 5) : d >= -5 ? 1 : d >= -10 ? 0.8 : d >= -20 ? 0.4 : d >= -30 ? 0.15 : 0.05;
        }
        /// <summary>Parte de cada um num grupo que divide por igual. O bônus por pessoa extra para na quinta.</summary>
        public static double GroupShare(int members, double bonusPerExtra = 0.15) => (1 + bonusPerExtra * (Math.Min(members, 5) - 1)) / members;

        // ---- ficha
        public static int Tier(int level) => Math.Max(1, level / 10 * 10);

        public static Sheet Compute(Build b)
        {
            var c = Catalog.Classes[b.Class]; var w = Catalog.Weapons[b.Weapon]; var s = new Sheet(); var t = s.Total;
            Array.Copy(b.Attributes, t, 6);
            if (c.Stage == 2) AddBonus(t, Catalog.Classes[c.Base], FirstClassMax);
            if (c.Stage >= 1) AddBonus(t, c, b.ClassLevel);
            int n = b.Level, tier = Tier(n), high = Math.Max(t[4], t[5]), low = Math.Min(t[4], t[5]);
            double refine = 1 + 0.02 * b.Refine, raw = 10 + 2 * tier;
            s.Power = (Math.Round(raw * w.Factor * refine, MidpointRounding.ToEven) + n) * (1 + (t[(int)w.Main] + t[(int)w.Support] / 2.0) / 100);
            s.MagicPower = w.Magic ? s.Power : (raw * refine + n) * (1 + (high + low / 2.0) / 100);
            s.HealPower = (raw * (w.Id == "cetro" ? 1.2 : 1) * refine + n) * (1 + (t[5] + t[4] / 2.0) / 100);
            double armor = b.Armor == Armor.Heavy ? 7 : b.Armor == Armor.Medium ? 4 : 2.5, ward = b.Armor == Armor.Heavy ? 2 : b.Armor == Armor.Medium ? 3 : 4;
            double shield = b.Shield == Shield.Heavy ? 10 + 2 * tier : b.Shield == Shield.Light ? 5 + tier : 0, slow = b.Shield == Shield.Heavy ? 1.06 : b.Shield == Shield.Light ? 1.03 : 1;
            s.Defense = (10 + armor * tier) * refine + 2 * t[3] + shield;
            s.Resistance = (10 + ward * tier) * refine + t[4] + t[5];
            s.Health = (80 + c.HealthPerLevel * n) * (1 + t[3] / 100.0);
            s.Energy = (50 + 3 * n) * (1 + t[4] / 100.0);
            s.EnergyPerSecond = 0.015 * s.Energy * (1 + t[5] / 100.0);
            s.Interval = w.Interval * slow / (1 + t[1] / 150.0);
            s.CastFactor = 1 / (1 + t[2] / 150.0);
            s.Critical = 0.02 + t[5] / 400.0 + t[2] / 800.0;
            return s;
        }

        private static void AddBonus(int[] total, ClassInfo c, int classLevel)
        { for (int i = 0; i < classLevel / 2 && i < c.Bonus.Count; i++) total[c.Bonus[i]]++; }

        // ---- luta
        public static double Reduction(double defense, int attackerLevel) => defense / (defense + 100 + 8 * attackerLevel);
        public static double HitChance(int dexterity, int level, double targetAgility, int targetLevel) => Math.Max(0.4, Math.Min(1, 0.92 + (dexterity - targetAgility) / 300 + (level - targetLevel) * 0.01));

        /// <param name="skill">1 é o golpe comum; 2,8 é uma habilidade de 280%.</param>
        /// <param name="bonus">Soma dos reforços de dano, como fração.</param>
        /// <param name="exposed">Quanto a mais o alvo sofre, como fração.</param>
        /// <param name="roll">Sorteio de 0 a 1 para a variação de 5%.</param>
        public static double Damage(double power, double skill, double bonus, double exposed, double targetDefense, int attackerLevel, bool magic, bool critical, double roll = 0.5)
            => power * skill * (1 + bonus) * (1 + exposed) * (critical ? 1.5 : 1) * (1 - Reduction(targetDefense * (magic ? 0.8 : 1), attackerLevel)) * (0.95 + 0.1 * roll);

        public static double Heal(double healPower, double skill, double bonus) => healPower * skill * (1 + bonus);
        /// <summary>Segundos que a habilidade ocupa. Golpe de arma segue o ritmo da arma; magia, a conjuração.</summary>
        public static double SkillTime(Sheet s, SkillInfo skill, int level, bool magicWeapon, double haste = 0)
        {
            double cast = skill.Value("conjuracao", level);
            if (cast > 0) return cast * s.CastFactor / (1 + haste) + 0.3;
            return magicWeapon || skill.Magic ? 0.9 / (1 + haste / 2) : Math.Max(0.6, 0.9 * s.Interval / (1 + haste));
        }

        // ---- monstro comum, usado nos testes de equilíbrio
        public static (double Health, double Attack, double Defense, double Agility, double Dexterity) Monster(int n) => (30 + 12 * n + 0.7 * n * n, 7 + 2.3 * n + 0.012 * n * n, 10 + 1.6 * n, 5 + 0.35 * n, 5 + 0.45 * n);
    }
}
