using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using Gehena.Rules;
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;
using Attribute = Gehena.Rules.Attribute;

namespace Gehena.Content;

public sealed class MonsterDefinition
{
    public string Id { get; set; } = "";
    public string Nome { get; set; } = "";
    public int Nivel { get; set; }
    public string Familia { get; set; } = "";
    public string Comportamento { get; set; } = "";
    /// <summary>Metade da largura, em metros.</summary>
    public float Corpo { get; set; }
    public string Elemento { get; set; } = "neutro";
    [YamlIgnore] public Element Element { get; internal set; }
    /// <summary>De onde vem a ideia. Obrigatório: separa tradição de invenção nossa.</summary>
    public string Fonte { get; set; } = "";
}

/// <summary>Um grupo de monstros iguais em torno de um ponto do mapa.</summary>
public sealed class SpawnGroup
{
    public string Monstro { get; set; } = "";
    public float X { get; set; }
    public float Z { get; set; }
    public float Raio { get; set; }
    public int Quantos { get; set; }
    /// <summary>Segundos até outro nascer no lugar do que caiu.</summary>
    public float VoltaEm { get; set; }
}

/// <summary>Alguém com quem se conversa.</summary>
public sealed class NpcDefinition
{
    public string Id { get; set; } = "";
    public string Nome { get; set; } = "";
    public float X { get; set; }
    public float Z { get; set; }
    public string Papel { get; set; } = "";
    public string Fala { get; set; } = "";
}

/// <summary>Todo o conteúdo do jogo, lido de content/ e conferido. Imutável depois de carregado.</summary>
public sealed class GameContent
{
    private static readonly Regex IdPattern = new("^[a-z][a-z0-9_]{2,39}$", RegexOptions.CultureInvariant);
    private static readonly string[] Behaviors = { "passivo", "agressivo", "bando" };
    private static readonly string[] Families = { "praga", "fera", "sombra", "barro", "caido" };

    private static readonly Dictionary<string, Attribute> AttributeIds = new()
    {
        ["forca"] = Attribute.Strength, ["agilidade"] = Attribute.Agility, ["destreza"] = Attribute.Dexterity,
        ["vitalidade"] = Attribute.Vitality, ["intelecto"] = Attribute.Intellect, ["fe"] = Attribute.Faith
    };
    private static readonly Dictionary<string, Element> ElementIds = new()
    {
        ["neutro"] = Element.Neutral, ["fogo"] = Element.Fire, ["agua"] = Element.Water, ["gelo"] = Element.Ice, ["raio"] = Element.Lightning,
        ["terra"] = Element.Earth, ["natureza"] = Element.Nature, ["luz"] = Element.Light, ["trevas"] = Element.Dark, ["psiquico"] = Element.Psychic
    };
    private static readonly Dictionary<string, SkillKind> Kinds = new() { ["golpe"] = SkillKind.Strike, ["magia"] = SkillKind.Magic, ["cura"] = SkillKind.Heal, ["reforco"] = SkillKind.Boost };
    private static readonly Dictionary<string, SkillTarget> Targets = new() { ["inimigo"] = SkillTarget.Enemy, ["aliado"] = SkillTarget.Ally, ["proprio"] = SkillTarget.Self };
    private static readonly string[] EffectIds = { "dano", "precisao", "velocidade", "dano_sofrido" };
    private static readonly Dictionary<string, ItemPlace> Places = new() { ["arma"] = ItemPlace.Weapon, ["braco"] = ItemPlace.Arm, ["flecha"] = ItemPlace.Arrow };
    public const string ClassMaster = "troca_de_classe", Arrow = "flecha";

    private static Effects Read(Dictionary<string, float[]> rows, int i)
    {
        float V(string id) => rows.TryGetValue(id, out var v) && v.Length > i ? v[i] : 0;
        return new Effects { Damage = V("dano"), Accuracy = V("precisao"), Speed = V("velocidade"), DamageTaken = V("dano_sofrido") };
    }

    /// <summary>Onde todo personagem começa.</summary>
    public const string FirstMap = "patio_dos_aprendizes";
    /// <summary>Classe de todo personagem novo. As outras vêm por escolha dentro do jogo.</summary>
    public const string FirstClass = "aprendiz";

    public IReadOnlyDictionary<string, MapGrid> Maps { get; }
    public IReadOnlyDictionary<string, ClassStats> Classes { get; }
    public IReadOnlyDictionary<string, MonsterDefinition> Monsters { get; }
    /// <summary>Por mapa. Todo mapa tem uma lista, ainda que vazia.</summary>
    public IReadOnlyDictionary<string, List<SpawnGroup>> Spawns { get; }
    /// <summary>Por mapa, como os monstros.</summary>
    public IReadOnlyDictionary<string, List<NpcDefinition>> Npcs { get; }
    public IReadOnlyDictionary<string, ItemStats> Items { get; }
    /// <summary>O que cada classe recebe. Toda classe tem o seu, com uma arma vestida.</summary>
    public IReadOnlyDictionary<string, StartingSet> Starting { get; }
    public ReservedNames ReservedNames { get; }
    public GroupRules Group { get; }

    private GameContent(Dictionary<string, MapGrid> maps, Dictionary<string, ClassStats> classes, Dictionary<string, MonsterDefinition> monsters, Dictionary<string, List<SpawnGroup>> spawns,
        Dictionary<string, List<NpcDefinition>> npcs, Dictionary<string, ItemStats> items, Dictionary<string, StartingSet> starting, ReservedNames reserved, GroupRules group)
    {
        Items = items; Starting = starting; Maps = maps; Classes = classes; Monsters = monsters; Spawns = spawns; Npcs = npcs; ReservedNames = reserved; Group = group;
    }

    /// <exception cref="ContentException">Traz todos os problemas encontrados, não só o primeiro.</exception>
    public static GameContent Load(string folder)
    {
        var errors = new List<string>();
        var maps = new Dictionary<string, MapGrid>();
        var classes = new Dictionary<string, ClassStats>();
        var monsters = new Dictionary<string, MonsterDefinition>();
        // Campo desconhecido é erro: pega nome de campo digitado errado.
        var yaml = new DeserializerBuilder().WithNamingConvention(UnderscoredNamingConvention.Instance).Build();

        void Each(string sub, string pattern, Action<string, string> read)
        {
            string dir = Path.Combine(folder, sub);
            if (!Directory.Exists(dir)) { errors.Add($"Falta a pasta {sub}."); return; }
            foreach (string file in Directory.GetFiles(dir, pattern).OrderBy(f => f, StringComparer.Ordinal))
            {
                try { read(Path.GetFileNameWithoutExtension(file), File.ReadAllText(file)); }
                catch (Exception e) { errors.Add($"{sub}/{Path.GetFileName(file)}: {e.InnerException?.Message ?? e.Message}"); }
            }
        }

        void Check(bool ok, string where, string problem) { if (!ok) errors.Add($"{where}: {problem}"); }

        Each("mapas", "*.txt", (name, text) =>
        {
            var map = MapGrid.Parse(text);
            Check(map.Id == name, $"mapas/{name}", $"o id é '{map.Id}', diferente do arquivo");
            var finder = new PathFinder(map, int.MaxValue);
            var path = new List<Vec2>();
            foreach (var s in map.Spawns)
                Check(finder.Find(map.Spawns[0], s, path) || s.Equals(map.Spawns[0]), $"mapas/{name}", $"entrada {s} isolada das outras");
            Check(maps.TryAdd(map.Id, map), $"mapas/{name}", "id repetido");
        });

        Each("balanceamento", "classes.yaml", (_, text) =>
        {
            foreach (var row in yaml.Deserialize<List<ClassRow>>(text))
            {
                string at = $"classes/{row.Id}";
                Check(IdPattern.IsMatch(row.Id), at, "id inválido");
                Check(row.Nome.Length > 0 && row.Recurso.Length > 0, at, "falta o nome ou o recurso");
                Check(row is { VidaBase: > 0, VidaPorNivel: > 0, DefesaPorNivel: >= 0, MultiplicadorAtaque: > 0, IntervaloAtaque: >= 0.2f, RecursoBase: > 0, RecursoPorNivel: >= 0, NivelMaximo: >= 1 and <= 60, NivelClasseMaximo: >= 1 and <= 60 }, at, "número fora do intervalo");
                Check(Math.Abs(row.Dano.Values.Sum() - 1) < 0.001, at, "os pesos do dano precisam somar 1");
                var c = new ClassStats
                {
                    Id = row.Id, Name = row.Nome, ResourceName = row.Recurso, Text = row.Descricao, MaxLevel = row.NivelMaximo, MaxClassLevel = row.NivelClasseMaximo,
                    BaseHealth = row.VidaBase, HealthPerLevel = row.VidaPorNivel, DefensePerLevel = row.DefesaPorNivel, AttackMultiplier = row.MultiplicadorAtaque,
                    AttackInterval = row.IntervaloAtaque, BaseResource = row.RecursoBase, ResourcePerLevel = row.RecursoPorNivel
                };
                foreach (var (name, weight) in row.Dano)
                    if (AttributeIds.TryGetValue(name, out var which)) c.DamageWeights[(int)which] = weight; else Check(false, at, $"atributo '{name}' não existe");
                Check(classes.TryAdd(c.Id, c), at, "id repetido");
            }
        });
        foreach (string id in new[] { FirstClass, "espadachim", "mago", "clerigo", "arqueiro" })
            Check(classes.ContainsKey(id), "classes", $"falta '{id}'");

        var items = new Dictionary<string, ItemStats>();
        var starting = new Dictionary<string, StartingSet>();
        Check(File.Exists(Path.Combine(folder, "balanceamento", "armas.yaml")), "balanceamento/armas.yaml", "falta o arquivo");
        Each("balanceamento", "armas.yaml", (_, text) =>
        {
            var file = yaml.Deserialize<ItemFile>(text);
            foreach (var row in file.Itens)
            {
                string at = $"armas/{row.Id}";
                Check(IdPattern.IsMatch(row.Id) && row.Nome.Length > 0, at, "id inválido ou falta o nome");
                Check(Places.ContainsKey(row.Lugar), at, $"lugar '{row.Lugar}' não existe");
                var place = Places.GetValueOrDefault(row.Lugar);
                Check(row.Classes.Count > 0 && row.Classes.All(classes.ContainsKey) && row.VelocidadePorClasse.Keys.All(row.Classes.Contains), at, "classe que não existe ou que não usa isto");
                Check(place == ItemPlace.Weapon ? row.Alcance is > 0 and <= 12 : row is { Alcance: 0, Aceita.Count: 0, UsaFlechas: false, Magico: false }, at, "alcance fora do intervalo, ou campo de arma no que não é arma");
                Check(row is { Dano: >= 0.2f and <= 3, Velocidade: >= 0.4f and <= 2, Precisao: >= -0.5f and <= 0.5f, DanoSofrido: >= -0.5f and <= 0.5f } && row.VelocidadePorClasse.Values.All(v => v is >= 0.4f and <= 2), at, "número fora do intervalo");
                Check(row.UsaFlechas == (row.SemFlechas != null) && row.SemFlechas is null or { Alcance: > 0 and <= 12, Dano: >= 0.2f and <= 3 }, at, "arma que usa flechas precisa dizer como bate sem elas, e só ela");
                var i = new ItemStats
                {
                    Id = row.Id, Name = row.Nome, Place = place, Classes = row.Classes, Accepts = row.Aceita, Magic = row.Magico, Range = row.Alcance, Damage = row.Dano, Speed = row.Velocidade,
                    Accuracy = row.Precisao, DamageTaken = row.DanoSofrido, SpeedByClass = row.VelocidadePorClasse, UsesArrows = row.UsaFlechas
                };
                if (row.SemFlechas is { } empty) { i.EmptyRange = empty.Alcance; i.EmptyDamage = empty.Dano; }
                Check(items.TryAdd(i.Id, i), at, "id repetido");
            }
            foreach (var i in items.Values)
                foreach (string other in i.Accepts) Check(items.TryGetValue(other, out var arm) && arm.Place == ItemPlace.Arm, $"armas/{i.Id}", $"'{other}' não vai no braço esquerdo");
            Check(items.TryGetValue(Arrow, out var arrow) && arrow.Place == ItemPlace.Arrow, "armas", $"falta '{Arrow}'");
            foreach (var (id, row) in file.Iniciais)
            {
                string at = $"armas/iniciais/{id}";
                Check(classes.ContainsKey(id), at, "classe que não existe");
                foreach (string one in row.Veste.Concat(row.Bolsa)) Check(items.TryGetValue(one, out var i) && i.Fits(id) && i.Place != ItemPlace.Arrow, at, $"a classe não usa '{one}'");
                var worn = row.Veste.Where(items.ContainsKey).Select(v => items[v]).ToList();
                var weapon = worn.Find(w => w.Place == ItemPlace.Weapon); var arms = worn.FindAll(w => w.Place == ItemPlace.Arm);
                Check(weapon != null && worn.Count == 1 + arms.Count && arms.Count <= 1 && arms.All(a => weapon.Accepts.Contains(a.Id)), at, "precisa vestir uma arma e, no máximo, algo que combine com ela");
                Check(row.Flechas is >= 0 and <= 5000, at, "flechas fora do intervalo");
                starting[id] = new StartingSet { Worn = row.Veste, Bag = row.Bolsa, Arrows = row.Flechas };
            }
            foreach (string id in classes.Keys) Check(starting.ContainsKey(id), $"armas/iniciais/{id}", "falta o conjunto da classe");
        });

        var group = new GroupRules();
        Check(File.Exists(Path.Combine(folder, "balanceamento", "grupo.yaml")), "balanceamento/grupo.yaml", "falta o arquivo");
        Each("balanceamento", "grupo.yaml", (_, text) =>
        {
            var row = yaml.Deserialize<GroupRow>(text);
            Check(row is { Maximo: >= 2 and <= 12, FaixaDeNivel: >= 0 and <= 60, Distancia: > 0 and <= 100 }, "grupo", "número fora do intervalo");
            Check(row.Bonus.Length == row.Maximo && row.Bonus[0] == 0 && row.Bonus.Zip(row.Bonus.Skip(1)).All(b => b.Second >= b.First) && row.Bonus[^1] <= 10, "grupo", "o bônus precisa de um número por tamanho de grupo, começando em 0 e sem diminuir");
            if (row.Bonus.Length > 0) group = new GroupRules { MaxMembers = row.Maximo, LevelGap = row.FaixaDeNivel, Bonus = row.Bonus, ShareDistance = row.Distancia };
        });

        var skillIds = new HashSet<string>();
        Each("balanceamento", "habilidades.yaml", (_, text) =>
        {
            foreach (var row in yaml.Deserialize<List<SkillRow>>(text))
            {
                string at = $"habilidades/{row.Id}";
                Check(IdPattern.IsMatch(row.Id), at, "id inválido");
                Check(skillIds.Add(row.Id), at, "id repetido");
                Check(row.Nome.Length > 0, at, "falta o nome");
                Check(Kinds.ContainsKey(row.Tipo), at, $"tipo '{row.Tipo}' não existe");
                Check(Targets.ContainsKey(row.Alvo), at, $"alvo '{row.Alvo}' não existe");
                Check(ElementIds.ContainsKey(row.Elemento), at, $"elemento '{row.Elemento}' não existe");
                var kind = Kinds.GetValueOrDefault(row.Tipo); var target = Targets.GetValueOrDefault(row.Alvo);
                Check((kind is SkillKind.Strike or SkillKind.Magic) == (target == SkillTarget.Enemy), at, "golpe e magia são para inimigos; cura e reforço, para aliados");
                Check(row is { Custo: >= 0, Recarga: >= 0.5f, Conjuracao: >= 0 and <= 10, Alcance: >= 0 and <= 12, Golpes: >= 1 and <= 5, Duracao: >= 0, Flechas: >= 0 and <= 10 }, at, "número fora do intervalo");
                Check(kind == SkillKind.Boost ? row.Duracao > 0 && row.Efeitos.Count > 0 : row.Valor.Length == 2 && row.Valor.All(v => v > 0), at, "falta o valor [nível 1, nível 5], ou a duração e os efeitos");
                var s = new SkillStats
                {
                    Id = row.Id, Name = row.Nome, Kind = kind, Target = target, Element = ElementIds.GetValueOrDefault(row.Elemento), Range = row.Alcance,
                    Cost = row.Custo, Cooldown = row.Recarga, Cast = row.Conjuracao, Duration = row.Duracao, Strikes = row.Golpes, Arrows = row.Flechas, OfMaxHealth = row.DaVida,
                    ValueFirst = row.Valor.FirstOrDefault(), ValueLast = row.Valor.LastOrDefault(), EffectsFirst = Read(row.Efeitos, 0), EffectsLast = Read(row.Efeitos, 1)
                };
                foreach (var (name, v) in row.Efeitos) Check(EffectIds.Contains(name) && v.Length == 2, at, $"efeito '{name}' não existe ou não tem dois valores");
                if (classes.TryGetValue(row.Classe, out var owner)) owner.Skills.Add(s); else Check(false, at, $"classe '{row.Classe}' não existe");
            }
        });
        foreach (var c in classes.Values) Check(c.Skills.Count is >= 1 and <= 8, $"classes/{c.Id}", "precisa de 1 a 8 habilidades");

        Each("monstros", "*.yaml", (name, text) =>
        {
            var m = yaml.Deserialize<MonsterDefinition>(text);
            string at = $"monstros/{name}";
            Check(m.Id == name && IdPattern.IsMatch(m.Id), at, "id inválido ou diferente do arquivo");
            Check(m.Nome.Length > 0, at, "falta o nome");
            Check(m.Nivel is >= 1 and <= 60, at, "nível fora de 1 a 60");
            Check(Families.Contains(m.Familia), at, $"família '{m.Familia}' não existe");
            Check(m.Corpo is >= 0.2f and <= 3f, at, "corpo fora de 0,2 a 3 m");
            Check(Behaviors.Contains(m.Comportamento), at, $"comportamento '{m.Comportamento}' não existe");
            Check(ElementIds.ContainsKey(m.Elemento), at, $"elemento '{m.Elemento}' não existe");
            m.Element = ElementIds.GetValueOrDefault(m.Elemento);
            Check(m.Fonte.Length > 0, at, "falta a fonte (use 'invenção nossa' se for o caso)");
            Check(monsters.TryAdd(m.Id, m), at, "id repetido");
        });

        var spawns = maps.Keys.ToDictionary(id => id, _ => new List<SpawnGroup>());
        Each("povoamento", "*.yaml", (name, text) =>
        {
            string at = $"povoamento/{name}";
            if (!maps.TryGetValue(name, out var map)) { Check(false, at, "não existe mapa com este nome"); return; }
            var finder = new PathFinder(map, int.MaxValue);
            var path = new List<Vec2>();
            foreach (var g in yaml.Deserialize<List<SpawnGroup>>(text))
            {
                var center = new Vec2(g.X, g.Z);
                Check(monsters.ContainsKey(g.Monstro), at, $"monstro '{g.Monstro}' não existe");
                Check(g is { Raio: >= 0 and <= 20, Quantos: >= 1 and <= 50, VoltaEm: >= 5 and <= 3600 }, at, $"{g.Monstro}: número fora do intervalo");
                Check(map.IsWalkable(center) && finder.Find(map.Spawns[0], center, path), at, $"{g.Monstro}: não dá para chegar em {center}");
                spawns[name].Add(g);
            }
        });

        var npcs = maps.Keys.ToDictionary(id => id, _ => new List<NpcDefinition>());
        Each("npcs", "*.yaml", (name, text) =>
        {
            string at = $"npcs/{name}";
            if (!maps.TryGetValue(name, out var map)) { Check(false, at, "não existe mapa com este nome"); return; }
            var finder = new PathFinder(map, int.MaxValue);
            foreach (var n in yaml.Deserialize<List<NpcDefinition>>(text))
            {
                var where = new Vec2(n.X, n.Z);
                Check(IdPattern.IsMatch(n.Id) && npcs[name].All(o => o.Id != n.Id), at, $"id '{n.Id}' inválido ou repetido");
                Check(n.Nome.Length > 0 && n.Fala.Length > 0, at, $"{n.Id}: falta o nome ou a fala");
                Check(n.Papel == ClassMaster, at, $"{n.Id}: papel '{n.Papel}' não existe");
                Check(map.IsWalkable(where) && finder.Find(map.Spawns[0], where, new List<Vec2>()), at, $"{n.Id}: não dá para chegar em {where}");
                npcs[name].Add(n);
            }
        });

        Check(maps.ContainsKey(FirstMap), "mapas", $"falta o mapa inicial '{FirstMap}'");

        var reserved = new ReservedNames(Array.Empty<string>());
        Check(File.Exists(Path.Combine(folder, "nomes_reservados.txt")), "nomes_reservados.txt", "falta o arquivo");
        Each("", "nomes_reservados.txt", (_, text) => reserved = new ReservedNames(text.Split('\n')));

        if (errors.Count > 0) throw new ContentException(errors);
        return new GameContent(maps, classes, monsters, spawns, npcs, items, starting, reserved, group);
    }

    private sealed class ItemFile
    {
        public List<ItemRow> Itens { get; set; } = new();
        public Dictionary<string, StartingRow> Iniciais { get; set; } = new();
    }

    private sealed class ItemRow
    {
        public string Id { get; set; } = "";
        public string Nome { get; set; } = "";
        public string Lugar { get; set; } = "";
        public List<string> Classes { get; set; } = new();
        public List<string> Aceita { get; set; } = new();
        public float Alcance { get; set; }
        public bool Magico { get; set; }
        public float Dano { get; set; } = 1;
        public float Velocidade { get; set; } = 1;
        public float Precisao { get; set; }
        public float DanoSofrido { get; set; }
        public Dictionary<string, float> VelocidadePorClasse { get; set; } = new();
        public bool UsaFlechas { get; set; }
        public EmptyRow? SemFlechas { get; set; }
    }

    private sealed class EmptyRow
    {
        public float Alcance { get; set; }
        public float Dano { get; set; } = 1;
    }

    private sealed class StartingRow
    {
        public List<string> Veste { get; set; } = new();
        public List<string> Bolsa { get; set; } = new();
        public int Flechas { get; set; }
    }

    private sealed class GroupRow
    {
        public int Maximo { get; set; }
        public int FaixaDeNivel { get; set; }
        public float[] Bonus { get; set; } = Array.Empty<float>();
        public float Distancia { get; set; }
    }

    private sealed class ClassRow
    {
        public string Id { get; set; } = "";
        public string Nome { get; set; } = "";
        public string Recurso { get; set; } = "";
        public string Descricao { get; set; } = "";
        public int NivelMaximo { get; set; }
        public int NivelClasseMaximo { get; set; }
        public Dictionary<string, float> Dano { get; set; } = new();
        public float VidaBase { get; set; }
        public float VidaPorNivel { get; set; }
        public float DefesaPorNivel { get; set; }
        public float MultiplicadorAtaque { get; set; }
        public float IntervaloAtaque { get; set; }
        public float RecursoBase { get; set; }
        public float RecursoPorNivel { get; set; }
    }

    private sealed class SkillRow
    {
        public string Id { get; set; } = "";
        public string Nome { get; set; } = "";
        public string Classe { get; set; } = "";
        public string Tipo { get; set; } = "";
        public string Alvo { get; set; } = "";
        public string Elemento { get; set; } = "neutro";
        public float Alcance { get; set; }
        public float Custo { get; set; }
        public float Recarga { get; set; }
        public float Conjuracao { get; set; }
        public float Duracao { get; set; }
        public int Golpes { get; set; } = 1;
        public int Flechas { get; set; }
        public bool DaVida { get; set; }
        public float[] Valor { get; set; } = Array.Empty<float>();
        public Dictionary<string, float[]> Efeitos { get; set; } = new();
    }
}

public sealed class ContentException : Exception
{
    public IReadOnlyList<string> Problems { get; }
    public ContentException(IReadOnlyList<string> problems)
        : base("Conteúdo com problemas:\n - " + string.Join("\n - ", problems)) => Problems = problems;
}
