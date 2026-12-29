using System;
using System.Collections.Generic;
using System.Globalization;

namespace Gehena.Rules;

/// <summary>
/// Grade de colisão de um mapa. O client desenha a partir dela e o servidor decide com ela:
/// os dois lados leem o mesmo arquivo e usam o mesmo código.
/// </summary>
public sealed class MapGrid
{
    // Limites para um arquivo defeituoso não derrubar o servidor.
    public const int MaxSide = 1024;

    private readonly char[] _tiles;
    private readonly bool[] _walkable;

    public string Id { get; }
    public string Name { get; }
    public int Width { get; }
    public int Height { get; }
    public float CellSize { get; }
    public IReadOnlyList<Vec2> Spawns { get; }

    public float WorldWidth => Width * CellSize;
    public float WorldHeight => Height * CellSize;

    private MapGrid(string id, string name, int width, int height, float cell, char[] tiles)
    {
        Id = id; Name = name; Width = width; Height = height; CellSize = cell; _tiles = tiles;
        _walkable = new bool[tiles.Length];
        var spawns = new List<Vec2>();
        for (int z = 0; z < height; z++)
            for (int x = 0; x < width; x++)
            {
                char t = tiles[z * width + x];
                _walkable[z * width + x] = t == '.' || t == 'S';
                if (t == 'S') spawns.Add(CenterOf(x, z));
            }
        Spawns = spawns;
    }

    /// <summary>
    /// Legenda: # parede, . chão, ~ sal (não se anda), L lâmpada, O oliveira, S entrada.
    /// A primeira linha do desenho é o norte.
    /// </summary>
    public static MapGrid Parse(string text)
    {
        string id = "", name = "";
        float cell = 1f;
        var rows = new List<string>();
        bool inGrid = false;
        foreach (string raw in text.Replace("\r", "").Split('\n'))
        {
            string line = raw.TrimEnd();
            if (inGrid) { if (line.Length > 0) rows.Add(line); continue; }
            if (line == "---") { inGrid = true; continue; }
            if (line.Length == 0 || line[0] == '#') continue;
            int sep = line.IndexOf(':');
            if (sep < 0) throw new FormatException($"Cabeçalho de mapa inválido: {line}");
            string key = line.Substring(0, sep).Trim(), value = line.Substring(sep + 1).Trim();
            switch (key)
            {
                case "id": id = value; break;
                case "nome": name = value; break;
                case "celula": cell = float.Parse(value, NumberStyles.Float, CultureInfo.InvariantCulture); break;
                default: throw new FormatException($"Campo de mapa desconhecido: {key}");
            }
        }
        if (id.Length == 0) throw new FormatException("Mapa sem id.");
        if (!(cell > 0.1f && cell <= 10f)) throw new FormatException($"Mapa {id}: célula fora do intervalo.");
        if (rows.Count == 0 || rows.Count > MaxSide || rows[0].Length > MaxSide)
            throw new FormatException($"Mapa {id}: tamanho inválido.");

        int width = rows[0].Length, height = rows.Count;
        var tiles = new char[width * height];
        for (int r = 0; r < height; r++)
        {
            if (rows[r].Length != width)
                throw new FormatException($"Mapa {id}: linha {r + 1} tem {rows[r].Length} colunas, esperado {width}.");
            for (int x = 0; x < width; x++)
            {
                char t = rows[r][x];
                if ("#.~LOS".IndexOf(t) < 0) throw new FormatException($"Mapa {id}: símbolo '{t}' desconhecido.");
                tiles[(height - 1 - r) * width + x] = t;
            }
        }
        var map = new MapGrid(id, name.Length == 0 ? id : name, width, height, cell, tiles);
        if (map.Spawns.Count == 0) throw new FormatException($"Mapa {id}: falta um ponto de entrada (S).");
        return map;
    }

    public bool InBounds(int x, int z) => (uint)x < (uint)Width && (uint)z < (uint)Height;
    public bool IsWalkable(int x, int z) => InBounds(x, z) && _walkable[z * Width + x];
    public char TileAt(int x, int z) => InBounds(x, z) ? _tiles[z * Width + x] : '#';
    public Vec2 CenterOf(int x, int z) => new Vec2((x + 0.5f) * CellSize, (z + 0.5f) * CellSize);

    public bool Contains(Vec2 p) => p.IsFinite && p.X >= 0 && p.Z >= 0 && p.X < WorldWidth && p.Z < WorldHeight;
    public bool IsWalkable(Vec2 p) => Contains(p) && IsWalkable((int)(p.X / CellSize), (int)(p.Z / CellSize));
    public (int X, int Z) CellOf(Vec2 p) => ((int)MathF.Floor(p.X / CellSize), (int)MathF.Floor(p.Z / CellSize));

    /// <summary>
    /// Diz se dá para andar em linha reta. Percorre todas as células tocadas; se a linha passa
    /// exatamente numa quina, exige as duas vizinhas livres, para ninguém cortar canto de parede.
    /// </summary>
    public bool HasClearLine(Vec2 from, Vec2 to) => Trace(from, to, false);

    /// <summary>Diz se um golpe, uma flecha ou uma magia passa. Só parede impede: sal, lâmpada e tronco não.</summary>
    public bool HasClearSight(Vec2 from, Vec2 to) => Trace(from, to, true);

    /// <summary>Se quem está num ponto vê quem está no outro: perto o bastante e sem parede no meio.</summary>
    public bool Sees(Vec2 from, Vec2 to) => (to - from).LengthSquared <= WorldRules.TargetDistance * WorldRules.TargetDistance && HasClearSight(from, to);

    /// <summary>
    /// Como <see cref="HasClearLine"/>, mas com a largura do corpo, para ninguém raspar em quina. A largura cresce no primeiro
    /// meio metro: quem já está andando pode ter uma quina bem ao lado, e exigir folga ali mudaria a rota a cada novo pedido.
    /// </summary>
    public bool HasClearPath(Vec2 from, Vec2 to)
    {
        if (!HasClearLine(from, to)) return false;
        Vec2 along = to - from;
        float length = along.Length;
        if (length < 1e-4f) return true;
        // Um dedo menor que o corpo: quem anda rente à parede não pode ficar preso por arredondamento.
        var side = new Vec2(along.Z, -along.X) * ((WorldRules.BodyRadius - 0.02f) / length);
        Vec2 wide = from + along * MathF.Min(1f, 0.5f / length);
        return HasClearLine(from, wide + side) && HasClearLine(wide + side, to + side)
            && HasClearLine(from, wide - side) && HasClearLine(wide - side, to - side);
    }

    /// <summary>
    /// Onde chega quem anda pelo teclado numa direção, sem nunca dar a volta: até a parede e, encostado nela, deslizando de lado.
    /// Um destino do outro lado de uma parede fina faria a busca de caminho contornar o prédio inteiro.
    /// </summary>
    public Vec2 Step(Vec2 from, Vec2 direction, float distance)
    {
        float length = direction.Length;
        if (length < 1e-4f) return from;
        Vec2 d = direction * (distance / length), x = new Vec2(d.X, 0), z = new Vec2(0, d.Z);
        Vec2 straight = Farthest(from, d);
        float gone = (straight - from).Length;
        if (gone > distance * 0.6f) return straight;
        bool wide = MathF.Abs(d.X) > MathF.Abs(d.Z);
        Vec2 along = Farthest(from, wide ? x : z);
        if ((along - from).Length < 0.1f) along = Farthest(from, wide ? z : x);
        return (along - from).Length > gone ? along : straight;
    }

    private Vec2 Farthest(Vec2 from, Vec2 delta)
    {
        // De frente para a parede quase não há lado para onde ir: melhor parar do que rastejar.
        if (delta.Length < 0.25f) return from;
        for (int i = 8; i > 0; i--)
        {
            Vec2 to = from + delta * (i / 8f);
            if (!IsWalkable(to)) continue;
            to = KeepClear(to);
            // Afastar-se da parede não pode virar andar para trás.
            if ((to - from).X * delta.X + (to - from).Z * delta.Z > 0 && HasClearPath(from, to)) return to;
        }
        return from;
    }

    /// <summary>O ponto mais próximo deste, na mesma célula, em que o corpo não entra na parede.</summary>
    public Vec2 KeepClear(Vec2 p)
    {
        if (!IsWalkable(p)) return p;
        var (x, z) = CellOf(p);
        float r = MathF.Min(WorldRules.BodyRadius, CellSize * 0.4f), left = x * CellSize, down = z * CellSize;
        float px = p.X, pz = p.Z;
        if (!IsWalkable(x - 1, z)) px = MathF.Max(px, left + r);
        if (!IsWalkable(x + 1, z)) px = MathF.Min(px, left + CellSize - r);
        if (!IsWalkable(x, z - 1)) pz = MathF.Max(pz, down + r);
        if (!IsWalkable(x, z + 1)) pz = MathF.Min(pz, down + CellSize - r);
        for (int sx = 0; sx < 2; sx++)
            for (int sz = 0; sz < 2; sz++)
            {
                if (IsWalkable(x + sx * 2 - 1, z + sz * 2 - 1)) continue;
                float cx = left + sx * CellSize, cz = down + sz * CellSize, dx = px - cx, dz = pz - cz, d = MathF.Sqrt(dx * dx + dz * dz);
                if (d >= r) continue;
                if (d < 1e-4f) { dx = 1 - sx * 2; dz = 1 - sz * 2; d = MathF.Sqrt(2); }
                px = cx + dx * r / d; pz = cz + dz * r / d;
            }
        return new Vec2(px, pz);
    }

    private bool Trace(Vec2 from, Vec2 to, bool sight)
    {
        bool Open(int cx, int cz) => sight ? TileAt(cx, cz) != '#' : IsWalkable(cx, cz);
        if (!Contains(from) || !Contains(to)) return false;
        var (x, z) = CellOf(from);
        var (ex, ez) = CellOf(to);
        if (!Open(x, z) || !Open(ex, ez)) return false;

        double dx = to.X - (double)from.X, dz = to.Z - (double)from.Z;
        int sx = Math.Sign(dx), sz = Math.Sign(dz);
        double stepX = sx == 0 ? double.PositiveInfinity : CellSize / Math.Abs(dx);
        double stepZ = sz == 0 ? double.PositiveInfinity : CellSize / Math.Abs(dz);
        double nextX = sx == 0 ? double.PositiveInfinity : ((sx > 0 ? (x + 1) * (double)CellSize : x * (double)CellSize) - from.X) / dx;
        double nextZ = sz == 0 ? double.PositiveInfinity : ((sz > 0 ? (z + 1) * (double)CellSize : z * (double)CellSize) - from.Z) / dz;

        int guard = 2 * (Width + Height) + 4;
        while ((x != ex || z != ez) && guard-- > 0)
        {
            if (Math.Abs(nextX - nextZ) < 1e-6)
            {
                if (!Open(x + sx, z) || !Open(x, z + sz)) return false;
                x += sx; z += sz; nextX += stepX; nextZ += stepZ;
            }
            else if (nextX < nextZ) { x += sx; nextX += stepX; }
            else { z += sz; nextZ += stepZ; }
            if (!Open(x, z)) return false;
        }
        return x == ex && z == ez;
    }
}
