"""Rosto esculpido: pele com aberturas para os olhos e a boca, globo e iris por dentro, palpebras, cilios, sobrancelhas, dentes e lingua.
Cada expressao e uma posicao de todas essas pecas, entao o rosto passa de uma para outra em movimento. Rodado por corpo.py."""
import sys
sys.path.insert(0, HERE); import rosto_medidas as M
from mathutils.geometry import delaunay_2d_cdt
MOODS = [f for f in M.FACES if f != "neutro"]
class FacePart(Part):
    """Peca do rosto: cada ponto e uma funcao da expressao."""
    def __init__(self, name, front=True): super().__init__("Cabeca", (0, 0, 1, 1), "Rosto"); self.group, self.piece, self.front, self.morph, self.ink = "Rosto", name, front, {m: [] for m in MOODS}, []
    def point(self, f):
        p = {m: Vector(f(m)) for m in ["neutro"] + MOODS}; self.v.append(p["neutro"]); self.w.append(H); self.c.append(Vector((0, 0, 850)))
        for m in MOODS: self.morph[m].append(p[m])
        return len(self.v) - 1
    def strip(self, rows, uv):
        """Fitas de pontos lado a lado."""
        ids = [[self.point(f) for f in row] for row in rows]
        for a, b in zip(ids, ids[1:]):
            for i in range(len(a) - 1): self.f.append(([a[i], a[i + 1], b[i + 1], b[i]], [uv] * 4))
        return ids
def fade(points, v): return curve_of(points, v)
def curve_of(points, x):
    if x <= points[0][0]: return points[0][1]
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b: t = (x - a) / (b - a); return p + (q - p) * t * t * (3 - 2 * t)
    return points[-1][1]

# ------------------------------------------------------------ contornos dos olhos e da boca, e aneis de pele em volta que acompanham
T_EYE = [i / 12 for i in range(13)]; U_MOUTH = [math.sin(math.pi / 2 * (i / 6 - 1)) for i in range(13)]
def eye_loop(face, side):
    r = side < 0; return [(side * x, z) for x, z in [M.lids(face, r, t)[0] for t in T_EYE] + [M.lids(face, r, t)[1] for t in T_EYE[-2:0:-1]]]
def mouth_loop(face): return [M.lips(face, u)[0] for u in U_MOUTH] + [M.lips(face, u)[1] for u in U_MOUTH[-2:0:-1]]
RINGS_EYE, RINGS_MOUTH = [(2.6, .93), (6.5, .62), (12, .20)], [(4, .94), (8.5, .68), (13, .36), (18.5, .10)]
def grown(loop, d):
    """O contorno afastado d para fora."""
    n = len(loop); area = sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n)); s = 1 if area > 0 else -1; out = []
    for i in range(n):
        (ax, az), (bx, bz) = loop[i - 1], loop[(i + 1) % n]; tx, tz = bx - ax, bz - az; k = math.hypot(tx, tz) or 1; out.append((loop[i][0] + s * tz / k * d, loop[i][1] - s * tx / k * d))
    return out
def rounded(loop, d):
    """Em volta da boca: afasta em leque, para o canto virar um arco e nao uma quina."""
    n = len(loop); return [(x + d * math.cos(math.pi - 2 * math.pi * i / n), z + d * math.sin(math.pi - 2 * math.pi * i / n)) for i, (x, z) in enumerate(loop)]
def chin(face, x, z, share=1.0): j = M.FACES[face].get("jaw", 0); return z - j * curve_of([(738, 1), (800, 0)], z) * share
holes = [({m: eye_loop(m, s) for m in M.FACES}, RINGS_EYE) for s in (1, -1)] + [({m: mouth_loop(m) for m in M.FACES}, RINGS_MOUTH)]
thin = {}; places, edges, moves = [], [], []                                 # lugar na volta da cabeca, arestas obrigatorias, e para onde vai em cada expressao
def add(t, z, move): places.append((t, z)); moves.append(move); return len(places) - 1
borders = []
for loops, rings in holes:
    base = loops["neutro"]
    if loops is holes[2][0]: base = [(x, M.MOUTH + (z - M.MOUTH)) for x, z in base]
    for d, k in [(0, 1.0)] + rings:
        ids = []
        for i, (x, z) in enumerate(base if not d else rounded(base, d) if loops is holes[2][0] else grown(base, d)):
            go = {m: ((loops[m][i][0] - base[i][0]) * k, (loops[m][i][1] - base[i][1]) * k) for m in MOODS}
            ids.append(add(M.turn_of(x, z), z, (x, z, go, 1 - k if loops is holes[2][0] else 1))); thin[ids[-1]] = 0.0 if loops is holes[2][0] else 0.0 if d < 10 else .4
        edges += [(ids[i], ids[(i + 1) % len(ids)]) for i in range(len(ids))]
        if d == 0: borders.append(ids)
    limit = [(M.flat_x(*places[i]), places[i][1]) for i in ids]; holes[holes.index((loops, rings))] = (loops, rings, limit)
def inside(poly, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: odd = not odd
    return odd
def free(x, z, t):
    s = M.flat_x(t, z); return not any(inside(h[2], s, z) or min(math.hypot(s - a, z - b) for a, b in h[2]) < 3 for h in holes)
COLS = 48; turns = [2 * math.pi * i / COLS - math.pi for i in range(COLS + 1)]; turns = [t - 0.42 * math.sin(t) for t in turns]
HEIGHTS = [999, 996, 992, 988, 983.5, 978.5, 972, 964, 955, 945, 934, 922, 910, 900, 889, 880, 871, 862, 851, 840, 829, 818, 808, 798, 788, 778, 768, 759.5, 752.5, 746.8, 742.2, 738.6, 736.4, 735.2]
SPARSE = lambda r: M.level(HEIGHTS[r])[0] < 34                             # em cima e no queixo a volta e curta: metade das colunas, senao sobram triangulos finos
grid = {}
for r, z in enumerate(HEIGHTS):
    for i, t in enumerate(turns):
        edge = r in (0, len(HEIGHTS) - 1) or i in (0, COLS)
        if SPARSE(r) and i % 2: continue
        if not edge and (not free(None, z, t) or (786 < z < 884 and abs(t) < 0.2)): continue
        grid[r, i] = add(t, z, None)
for z in (883, 874, 865, 856, 847, 839, 831, 824, 818, 813, 809, 805, 801, 797, 793, 789):          # nariz: pontos mais juntos
    for x in (-13, -8.5, -4.5, 0, 4.5, 8.5, 13):
        t = M.turn_of(x, z)
        if free(x, z, t): add(t, z, None)
flat2 = [Vector((M.flat_x(t, z), z)) for t, z in places]
_, _, tris, *_ = delaunay_2d_cdt(flat2, edges, [], 0, 1e-4)
assert len(_[0]) == len(places) if _ else True
polys = [[tuple(flat2[i]) for i in b] for b in borders]
head = FacePart("pele", False); merge = {}
def skin_at(m, k):
    t, z = places[k]; move = moves[k]
    if move is None:
        x = M.surf(t, z)[0]; p = Vector(M.skin(t, z)); p.z -= (z - chin(m, x, z)) * min(max(math.cos(t) * 4, 0), 1); return p
    x, z, go, loose = move; dx, dz = go[m] if m != "neutro" else (0, 0); p = Vector(M.at(x + dx, z + dz)); p.z -= z - chin(m, x, z, loose if loose < 1 or z < 800 else 1); return p
def facing(t, z): a, b, c, d = (Vector(M.skin(*q)) for q in ((t - .03, z), (t + .03, z), (t, max(z - 1.5, 735)), (t, z + 1.5))); n = (b - a).cross(d - c).normalized(); return n if n.dot(Vector((math.sin(t), -math.cos(t), 0))) > 0 else -n
def below(t, z):
    """Quanto a pele ali NAO esta virada para baixo: debaixo do maxilar o contorno some, senao risca o rosto."""
    if z > 806 or z < 737: return 1.0
    n = facing(t, z); k = min(max((abs(t) - 1.25) / .5, 0), 1); return 1 - k * (1 - min(max((n.z + .53) / .14, 0), 1))
for k, (t, z) in enumerate(places):
    if abs(t - math.pi) < 1e-6: merge[k] = next(j for (r, i), j in grid.items() if i == 0 and abs(places[j][1] - z) < 1e-6); merge[k] = merge[merge[k]]; continue
    merge[k] = head.point(lambda m, k=k: skin_at(m, k)); head.ink.append(thin.get(k, min(max((facing(t, z).y + .62) / .25, 0), 1) if z < 764 and math.cos(t) > .3 else 0.0 if z < 812 and math.cos(t) < -.35 else 0.0 if math.cos(t) > 0 and abs(M.surf(t, z)[0]) < .68 * M.level(z)[0] and 752 < z < (803 if abs(M.surf(t, z)[0]) < 4 else 880) else below(t, z)))
for tri in tris:
    cx, cz = sum(flat2[i][0] for i in tri) / 3, sum(places[i][1] for i in tri) / 3
    if any(inside(p, cx, cz) for p in polys): continue
    head.f.append(([merge[i] for i in tri], [M.uv_of(*places[i], abs(cx) < 100) for i in tri]))
for r in (0, len(HEIGHTS) - 1):
    z = HEIGHTS[r]; y = sum(M.surf(t, z)[1] for t in turns[:-1]) / COLS; m = head.point(lambda f, z=z, y=y: (0, y, (z + 2.2 if z > 900 else chin(f, 0, z)) + min(max((800 - z) / 60, 0), 1) * 0))
    for i in range(0, COLS, 2): head.f.append(([merge[grid[r, i]], merge[grid[r, i + 2]], m], [M.uv_of(places[grid[r, i]][0], z)] * 3))

# ------------------------------------------------------------ pecas dos olhos
face_parts = []
def piece(name): p = FacePart(name); face_parts.append(p); return p
def put(x, z, out): return M.at(x, z, out * (1 + 1.3 * min(abs(x) / 68, 1.2) ** 3) if out > 0 else out)      # do lado a pele vira: sai mais
lash, line_, white, shade_, iris, shine, brow, extra = (piece(n) for n in ("cilios", "linhas", "globo", "sombra do olho", "iris", "brilho", "sobrancelha", "marcas"))
WING = [(2.0, .3), (3.6, 1.2)]                                   # ponta de fora dos cilios
def lash_edge(face, side, t):
    """Beirada de cima, com a direcao para fora do olho."""
    r = side < 0; e = 0.02; a, b = M.lids(face, r, max(t - e, 0))[0], M.lids(face, r, min(t + e, 1))[0]; x, z = M.lids(face, r, t)[0]
    tx, tz = b[0] - a[0], b[1] - a[1]; k = math.hypot(tx, tz) or 1; return x, z, -tz / k, tx / k
for s in (1, -1):
    r = s < 0; N = 14; ts = [i / N for i in range(N + 1)]
    thick = lambda t: curve_of([(0, .9), (.16, 2.4), (.5, 3.7), (.84, 4.6), (1, 3.2)], t)
    def upper(t, k, out):
        def f(m):
            x, z, nx, nz = lash_edge(m, s, t); shut = "shut" in M.FACES[m]; w = thick(t) * (.66 if shut else 1); q = -.5 if shut and k < 0 else k; return put(s * (x + nx * w * q), z + nz * w * q, out)
        return f
    def wing(i, k):
        def f(m):
            x, z, nx, nz = lash_edge(m, s, 1); dx, dz = WING[i]; w = (4, .3)[i]; down = -.7 if "shut" in M.FACES[m] and M.FACES[m]["shut"][0] < 3 else 1; return put(s * (x + dx), z + dz * down + w * (k - .3), 2.6)
        return f
    lash.strip([[upper(t, k, out) for t in ts] + [wing(0, k), wing(1, k)] for k, out in ((-.22, .6), (.35, 3), (1, 2.2))], M.swatch("linha"))
    low = [.40 + .60 * i / 8 for i in range(9)]
    def lower(t, k):
        def f(m): x, z = M.lids(m, r, t)[1]; w = curve_of([(.4, .3), (.8, 1.3), (1, 1.0)], t) * (.2 if "shut" in M.FACES[m] else 1); return put(s * x, z + .5 - w * k, 1.2)
        return f
    line_.strip([[lower(t, 0) for t in low], [lower(t, 1) for t in low]], M.swatch("linha"))
    mid = [.10 + .78 * i / 9 for i in range(10)]
    def crease(t, k):
        def f(m):
            x, z = M.lids(m, r, t)[0]; lift = curve_of([(.1, 4.4), (.5, 5.8), (.88, 6.2)], t); shut = "shut" in M.FACES[m]; w = .8 * math.sin(math.pi * (t - .06) / .86) * (.7 if shut else 0 if M.FACES[m].get("eye", (1,))[0] > 1.1 else 1)
            return put(s * x, z + (lift if not shut else 13) + w * k, .7 if w or t in (mid[0], mid[-1]) and M.FACES[m].get("eye", (1,))[0] <= 1.1 else -9)
        return f
    line_.strip([[crease(t, 0) for t in mid], [crease(t, 1) for t in mid]], M.swatch("nariz"))
    # beirada da palpebra: a pele vira para dentro ate o globo
    loops = holes[0 if s > 0 else 1][0]
    rim = [[(lambda m, i=i, o=o: put(*loops[m][i], o)) for i in list(range(24)) + [0]] for o in (0, -4.6)]; shade_.strip(rim, M.swatch("sombra"))
    xs, zs = [16 + 63 * i / 8 for i in range(9)], [883 - 54 * i / 6 for i in range(7)]
    white.strip([[(lambda m, x=x, z=z: put(s * x, z, -5.2)) for x in xs] for z in zs], M.swatch("branco"))
    def under(t, k):
        def f(m): x, z = M.lids(m, r, t)[0]; return put(s * x, z + 1 - k * curve_of([(0, 1), (.4, 6.5), (1, 3)], t), -4.4)
        return f
    shade_.strip([[under(t, 0) for t in ts], [under(t, 1) for t in ts]], M.swatch("branco_s"))
    # iris: um disco que acompanha a curva do globo; o olhar move o disco
    def look(m): e = M.FACES[m]; dx, dz = e.get("look", (0, 0)); return M.GAZE * s + dx, 853.8 + dz, 11.0 * e.get("iris", 1), 12.4 * e.get("iris", 1)
    def spot(a, k, out, ox=0, oz=0, size=1):
        def f(m): x, z, rx, rz = look(m); return put(x + ox * rx + rx * size * k * math.cos(a), z + oz * rz + rz * size * k * math.sin(a), out)
        return f
    ucenter = (M.IRIS[0] / 4096, 1 - M.IRIS[1] / 2048); ur = (M.IRIS[2] / 4096, M.IRIS[2] / 2048); n = 20; c = iris.point(spot(0, 0, -3.4)); rows_ = [[iris.point(spot(2 * math.pi * i / n, k, -3.4)) for i in range(n)] for k in (.55, 1)]
    uvp = lambda i, k: (ucenter[0] + ur[0] * k * math.cos(2 * math.pi * i / n), ucenter[1] + ur[1] * k * math.sin(2 * math.pi * i / n))
    for i in range(n):
        j = (i + 1) % n; iris.f.append(([c, rows_[0][i], rows_[0][j]], [uvp(0, 0), uvp(i, .55), uvp(i + 1, .55)])); iris.f.append(([rows_[0][i], rows_[1][i], rows_[1][j], rows_[0][j]], [uvp(i, .55), uvp(i, 1), uvp(i + 1, 1), uvp(i + 1, .55)]))
    c = shine.point(spot(0, 0, -2.6, -.34, .40, .17)); ids = [shine.point(spot(2 * math.pi * i / 12, 1, -2.6, -.34, .40, .17)) for i in range(12)]
    for i in range(12): shine.f.append(([c, ids[i], ids[(i + 1) % 12]], [M.swatch("branco")] * 3))
    # sobrancelha: grossa e angulosa, quebra perto da ponta de fora
    def hair_line(m, t):
        e = M.FACES[m]; a, b, c_, k = e["brow"]; up = e.get("lift", 0) if s > 0 else 0; x = 17.5 + 57.5 * t
        z = a + (c_ - a) * t + (b - a - (c_ - a) * .55) * (1 - abs(t / .55 - 1) ** 2.2 if t < .55 else 1 - ((t - .55) / .45) ** 2)
        return x, z + up, k * curve_of([(0, 8.4), (.10, 11.0), (.55, 10.0), (1, .8)], t)
    def tuft(t, k):
        def f(m): x, z, w = hair_line(m, t); return put(s * (x + (1.8 * k if t < .05 else 0)), z + w * (k - .5), 3.2 if k == .5 else 1.9)
        return f
    brow.strip([[tuft(i / 11, k) for i in range(12)] for k in (0, .5, 1)], M.swatch("sobrancelha"))
    # marcas que so aparecem em algumas expressoes: ficam escondidas dentro da cabeca
    def blob(cx, cz, rx, rz, name, color, drop=0, out=1.0, only=None):
        def f(a, k):
            def h(m): on = M.FACES[m].get(name, 0) and (only is None or only == s); return put(s * (cx + rx * k * math.cos(a)), cz + rz * k * math.sin(a) * (1 if math.sin(a) < 0 else 1 + drop), out if on else -9)
            return h
        c = extra.point(f(0, 0)); ids = [extra.point(f(2 * math.pi * i / 12, 1)) for i in range(12)]
        for i in range(12): extra.f.append(([c, ids[i], ids[(i + 1) % 12]], [M.swatch(color)] * 3))
    blob(58, 818, 12, 4.4, "blush", "rubor", out=1.2)
    blob(69, 845, 3.4, 4.6, "tears", "linha", 1.2, 1.4); blob(69, 844.6, 2.2, 3.2, "tears", "branco", 1.2, 2.2)
    blob(48, 834, 3.6, 5, "tear", "linha", 1.3, 1.4, 1); blob(48, 833.6, 2.4, 3.6, "tear", "branco", 1.3, 2.2, 1)
    blob(41, 914, 2.6, 4.2, "sweat", "linha", 1.2, 1.4, 1); blob(41, 913.7, 1.5, 2.9, "sweat", "branco", 1.2, 2.0, 1)
    def wrinkle(t, k):
        def f(m): on = M.FACES[m].get("frown", 0); return put(s * (4.2 + 2.2 * t + k * .8 * math.sin(math.pi * t)), 866 + 13 * t, 1.0 if on else -9)
        return f
    extra.strip([[wrinkle(i / 5, 0) for i in range(6)], [wrinkle(i / 5, 1) for i in range(6)]], M.swatch("nariz"))

# ------------------------------------------------------------ boca: beirada, fundo, dentes e lingua
inner, teeth, tongue = piece("fundo da boca"), piece("dentes"), piece("lingua"); mloops = holes[2][0]
inner.strip([[(lambda m, i=i, o=o: put(*mloops[m][i], o)) for i in list(range(24)) + [0]] for o in (-.3, -5)], M.swatch("fundo"))
inner.strip([[(lambda m, x=x, z=z: M.behind(x * (.55 if z < 750 else .75 if z < 760 else 1), chin(m, x, max(z, 750)), 13 + 12 * (x / 27) ** 2)) for x in (-27, -19, -10, 0, 10, 19, 27)] for z in (796, 787, 778, 766, 754, 745)], M.swatch("fundo"))
US = [i / 5 - 1 for i in range(11)]
def tooth(u, up, row):
    def f(m):
        show = (M.FACES[m].get("teeth") or (None, None))[0 if up else 1]; (x, a), (_, b) = M.lips(m, u * .97); mid = (a + b) / 2
        edge = (mid + (.45 if up else -.45)) if show == "junta" else (a - show * (1 - .35 * u * u) if up else b + show) if show else (a + 2.5 if up else b - 2.5)
        return M.behind(x, edge if row else (max(a, edge) + 4 if up else min(b, edge) - 4), 5.0 if show else 15)
    return f
for up in (True, False): teeth.strip([[tooth(u, up, r) for u in US] for r in (0, 1)], M.swatch("dentes"))
def lick(a, k):
    def f(m):
        e = M.FACES[m]; w, _, _, dn, *_ = e["mouth"]; on = e.get("tongue", 0); z = M.MOUTH - dn + dn * .16 if on else 770; return M.behind(w * .62 * k * math.cos(a), z + (dn * .42 * on if on else 3) * k * math.sin(a), 8.5)
    return f
c = tongue.point(lick(0, 0)); ids = [tongue.point(lick(2 * math.pi * i / 14, 1)) for i in range(14)]
for i in range(14): tongue.f.append(([c, ids[i], ids[(i + 1) % 14]], [M.swatch("lingua")] * 3))
