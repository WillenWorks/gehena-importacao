using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Gehena.Motor;

// Confere o pacote C# contra casos.txt, gerado pelo simulador.
int total = 0, wrong = 0;
foreach (string line in File.ReadLines(Path.Combine(AppContext.BaseDirectory, "casos.txt")))
{
    var p = line.Split(' '); int at = 1;
    string S() => p[at++]; int I() => int.Parse(p[at++], CultureInfo.InvariantCulture); double D() => double.Parse(p[at++], CultureInfo.InvariantCulture);
    int[] Six() => new[] { I(), I(), I(), I(), I(), I() };
    double[] got;
    switch (p[0])
    {
        case "ficha":
            var b = new Build { Class = S(), Level = I(), ClassLevel = I(), Weapon = S() };
            string armor = S(), shield = S();
            b.Armor = armor == "pesada" ? Armor.Heavy : armor == "media" ? Armor.Medium : Armor.Light;
            b.Shield = shield == "pesado" ? Shield.Heavy : shield == "leve" ? Shield.Light : Shield.None;
            b.Refine = I(); b.Attributes = Six();
            var s = Rules.Compute(b);
            got = new[] { s.Health, s.Energy, s.EnergyPerSecond, s.Power, s.MagicPower, s.HealPower, s.Defense, s.Resistance, s.Interval, s.CastFactor, s.Critical }; break;
        case "sugere": int lv = I(); got = Rules.Suggest(Six(), lv).Select(x => (double)x).ToArray(); break;
        case "nivel": int n = I(); got = new[] { Rules.PointsAt(n), Rules.MonsterXp(n), Rules.XpToLevel(n), Rules.KillsToLevel(n), Rules.KillsToClassLevel(1, Math.Min(30, n)), Rules.KillsToClassLevel(2, Math.Min(40, n)), Rules.CostTo(n) }; break;
        case "diferenca": got = new[] { Rules.XpFactor(50 + I(), 50) }; break;
        case "acerto": got = new[] { Rules.HitChance(I(), I(), D(), I()) }; break;
        case "reducao": got = new[] { Rules.Reduction(D(), I()) }; break;
        case "valor": var skill = Catalog.Skills[S()]; got = new[] { skill.Value(S(), I()) }; break;
        default: throw new FormatException(line);
    }
    var want = new List<double>(); while (at < p.Length) want.Add(D());
    total++;
    if (got.Length != want.Count || got.Where((x, i) => Math.Abs(x - want[i]) > 1e-8 * Math.Max(1, Math.Abs(want[i]))).Any()) { if (++wrong < 6) Console.WriteLine("diferente: " + line); }
}
// Toda referência entre classe, arma e habilidade precisa existir.
foreach (var c in Catalog.Classes.Values)
    foreach (string id in c.Skills.Concat(c.Suggested).Concat(c.Paths.SelectMany(x => x.Skills)).Concat(c.Signature == "" ? new string[0] : new[] { c.Signature }))
        if (!Catalog.Skills.ContainsKey(id)) { wrong++; Console.WriteLine($"{c.Id}: falta a habilidade {id}"); }
foreach (var c in Catalog.Classes.Values) foreach (string id in c.Weapons) if (!Catalog.Weapons.ContainsKey(id)) { wrong++; Console.WriteLine($"{c.Id}: falta a arma {id}"); }
// A conta de exemplo do guia: Cavaleiro 60, Golpe Pesado no nível 5 contra um monstro do mesmo nível.
double blow = Rules.Damage(539.5, Catalog.Skills["golpe_pesado"].Value("poder", 5), 0.15, 0, Rules.Monster(60).Defense, 60, false, false);
if (Math.Round(blow) != 1469) { wrong++; Console.WriteLine($"exemplo do guia deu {blow:0}, esperado 1469"); }
Console.WriteLine($"{total} casos, {wrong} diferentes");
return wrong == 0 && total > 0 ? 0 : 1;
