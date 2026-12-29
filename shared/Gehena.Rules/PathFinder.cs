using System;
using System.Collections.Generic;

namespace Gehena.Rules;

/// <summary>
/// Busca de caminho A* em oito direções. Reaproveita a própria memória entre buscas,
/// então cada mapa (ou cada thread) deve ter a sua instância.
/// </summary>
public sealed class PathFinder
{
    private const int Straight = 10, Diagonal = 14;
    private static readonly int[] DX = { 1, -1, 0, 0, 1, 1, -1, -1 };
    private static readonly int[] DZ = { 0, 0, 1, -1, 1, -1, 1, -1 };

    private readonly MapGrid _map;
    private readonly int _maxVisited;
    private readonly int[] _cost, _parent, _stamp;
    private readonly bool[] _closed;
    private readonly List<(int Priority, int Heuristic, int Node)> _heap = new List<(int, int, int)>();
    private readonly List<Vec2> _raw = new List<Vec2>();
    private int _run;

    /// <param name="maxVisited">Teto de células visitadas; limita o custo de um clique impossível.</param>
    public PathFinder(MapGrid map, int maxVisited = 4096)
    {
        _map = map; _maxVisited = maxVisited;
        int n = map.Width * map.Height;
        _cost = new int[n]; _parent = new int[n]; _stamp = new int[n]; _closed = new bool[n];
    }

    /// <summary>
    /// Preenche <paramref name="path"/> com os pontos até o destino, sem o ponto de partida.
    /// Se o destino é inalcançável, leva até a célula alcançável mais próxima dele.
    /// Devolve false quando não há para onde andar.
    /// </summary>
    public bool Find(Vec2 from, Vec2 to, List<Vec2> path)
    {
        path.Clear();
        if (!_map.IsWalkable(from) || !_map.Contains(to)) return false;
        to = _map.KeepClear(to);
        if (_map.HasClearPath(from, to)) { path.Add(to); return true; }

        var (sx, sz) = _map.CellOf(from);
        var (gx, gz) = _map.CellOf(to);
        int start = sz * _map.Width + sx, goal = gz * _map.Width + gx;

        if (_run == int.MaxValue) { Array.Clear(_stamp, 0, _stamp.Length); _run = 0; }
        _run++;
        _heap.Clear();
        Touch(start); _cost[start] = 0;
        int best = start, bestH = H(sx, sz, gx, gz);
        Push((bestH, bestH, start));

        int visited = 0;
        while (_heap.Count > 0 && visited < _maxVisited)
        {
            var (_, h, node) = Pop();
            if (_closed[node]) continue;
            _closed[node] = true; visited++;
            if (h < bestH) { bestH = h; best = node; }
            if (node == goal) { best = goal; break; }

            int cx = node % _map.Width, cz = node / _map.Width;
            for (int i = 0; i < 8; i++)
            {
                int nx = cx + DX[i], nz = cz + DZ[i];
                if (!_map.IsWalkable(nx, nz)) continue;
                bool diagonal = i >= 4;
                if (diagonal && (!_map.IsWalkable(nx, cz) || !_map.IsWalkable(cx, nz))) continue;
                int next = nz * _map.Width + nx;
                Touch(next);
                int cost = _cost[node] + (diagonal ? Diagonal : Straight);
                if (_closed[next] || cost >= _cost[next]) continue;
                _cost[next] = cost; _parent[next] = node;
                int nh = H(nx, nz, gx, gz);
                Push((cost + nh, nh, next));
            }
        }
        if (best == start) return false;

        _raw.Clear();
        for (int n = best; n != start; n = _parent[n]) _raw.Add(_map.CenterOf(n % _map.Width, n / _map.Width));
        _raw.Reverse();
        if (best == goal) _raw[_raw.Count - 1] = to;
        Smooth(from, path);
        return true;
    }

    /// <summary>Remove os pontos que uma linha reta livre torna desnecessários.</summary>
    private void Smooth(Vec2 from, List<Vec2> path)
    {
        Vec2 anchor = from;
        int i = 0;
        while (i < _raw.Count)
        {
            int far = i;
            while (far + 1 < _raw.Count && _map.HasClearPath(anchor, _raw[far + 1])) far++;
            path.Add(_raw[far]);
            anchor = _raw[far];
            i = far + 1;
        }
    }

    private static int H(int x, int z, int gx, int gz)
    {
        int dx = Math.Abs(x - gx), dz = Math.Abs(z - gz);
        return dx > dz ? Diagonal * dz + Straight * (dx - dz) : Diagonal * dx + Straight * (dz - dx);
    }

    private void Touch(int n)
    {
        if (_stamp[n] == _run) return;
        _stamp[n] = _run; _cost[n] = int.MaxValue; _closed[n] = false; _parent[n] = -1;
    }

    private void Push((int Priority, int Heuristic, int Node) item)
    {
        _heap.Add(item);
        int i = _heap.Count - 1;
        while (i > 0)
        {
            int p = (i - 1) >> 1;
            if (Less(_heap[p], _heap[i])) break;
            (_heap[p], _heap[i]) = (_heap[i], _heap[p]);
            i = p;
        }
    }

    private (int Priority, int Heuristic, int Node) Pop()
    {
        var top = _heap[0];
        int last = _heap.Count - 1;
        _heap[0] = _heap[last]; _heap.RemoveAt(last);
        int i = 0;
        while (true)
        {
            int l = 2 * i + 1, r = l + 1, m = i;
            if (l < _heap.Count && !Less(_heap[m], _heap[l])) m = l;
            if (r < _heap.Count && !Less(_heap[m], _heap[r])) m = r;
            if (m == i) return top;
            (_heap[m], _heap[i]) = (_heap[i], _heap[m]);
            i = m;
        }
    }

    // Desempate fixo, para client e servidor escolherem sempre o mesmo caminho.
    private static bool Less((int Priority, int Heuristic, int Node) a, (int Priority, int Heuristic, int Node) b)
    {
        if (a.Priority != b.Priority) return a.Priority < b.Priority;
        if (a.Heuristic != b.Heuristic) return a.Heuristic < b.Heuristic;
        return a.Node <= b.Node;
    }
}
