"""Malhas das armas do Aprendiz. Cada uma: z para a ponta, x para o fio, em metros, com a mao em (0, 0, 0). make() monta uma; hang() prende na mao do boneco."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE_A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE_A)
from formas import HUNTER, SCEPTER, SCEPTER_STONE, SCEPTER_AT, SCEPTER_PPC, HONEY_AT, HEAD, HEAD_Z, MAUL_AT, HEAD_AT, FACE_AT, HEAD_PPC, ATLAS, TALL, WAND, WAND_STONE, WAND_AT, WAND_PPC, RITE, RITE_AT, RITE_PPC, RITE_STONE, STAFF, STAFF_END, STAFF_STONE, ROOTS, STAFF_AT, STAFF_CUT, STONE_AT, LYING, DAGGER, GREAT, AXE, BRACER, BRACER_AT, GLADIUS, SHIELD_FRONT, SHIELD_BACK, SHIELD_AT, SHIELD_BACK_AT, BACK_PPC, KNIFE, SWORD, BASE_Y, MID_X, SHEATH, SHEATH_AT, SPPC, BELT_X, BELT_W, BELT_PPC, dense
PPC = 8.4; CM = .01; GUARD = .008                              # a guarda comeca depois do indicador, sem morder o dedo
class Mesh:
    def __init__(s): s.v, s.f, s.sharp = [], [], []
    def loft(s, rings, sharp=(), cap=True):
        """rings: listas de pontos (x, y, z). sharp: colunas onde a quina e viva."""
        n = len(rings[0]); b = len(s.v); [s.v.extend(r) for r in rings]
        for r in range(len(rings) - 1):
            for i in range(n): j = (i + 1) % n; s.f.append((b + r * n + i, b + r * n + j, b + (r + 1) * n + j, b + (r + 1) * n + i))
            for i in sharp: s.sharp.append((b + r * n + i, b + (r + 1) * n + i))
        if cap:
            for r in (0, len(rings) - 1): s.f.append(tuple(b + r * n + i for i in range(n))); s.sharp += [(b + r * n + i, b + r * n + (i + 1) % n) for i in range(n)]
def oval(z, rx, ry, n=12, cx=0, e=2.0): return [(cx + math.copysign(abs(math.sin(2 * math.pi * i / n)) ** (2 / e), math.sin(2 * math.pi * i / n)) * rx, math.copysign(abs(math.cos(2 * math.pi * i / n)) ** (2 / e), math.cos(2 * math.pi * i / n)) * ry, z) for i in range(n)]
def knife():
    m = Mesh()
    m.loft([oval(z, rx, ry, 12, cx, 2.3) for z, rx, ry, cx in dense([(-9.6, 1.35, .95, .45), (-9.0, 1.75, 1.15, .45), (-7.6, 1.55, 1.15, .22), (-5, 1.20, 1.10, 0), (0, 1.25, 1.12, 0), (4, 1.15, 1.08, 0), (5.6, 1.25, 1.10, 0)], 16)])
    m.loft([oval(z, rx, ry, 12, .05, 3) for z, rx, ry in ((5.5, 1.45, 1.22), (5.7, 1.62, 1.32), (6.9, 1.68, 1.22), (7.2, 1.55, 1.0))])
    m.loft([[(e, 0, z), (e - (e - b) * .30, t * .62, z), (b + (e - b) * .28, t, z), (b, t * .72, z), (b, -t * .72, z), (b + (e - b) * .28, -t, z), (e - (e - b) * .30, -t * .62, z)] for z, b, e, t in dense(KNIFE["blade"], 22)], sharp=(0, 1, 3, 4, 6)); return m
def sword():
    m = Mesh()
    m.loft([oval(z, rx, ry, 12) for z, rx, ry in dense([(-7.6, 1.10, 1.02), (-5.5, 1.22, 1.10), (-1, 1.26, 1.13), (3, 1.18, 1.08), (6.4, 1.12, 1.04)], 12)])
    m.loft([oval(z, rx, ry, 12) for z, rx, ry in ((-11.0, .9, .7), (-10.7, 1.7, 1.15), (-9.7, 2.25, 1.45), (-8.6, 2.15, 1.40), (-7.7, 1.45, 1.20), (-7.4, 1.25, 1.10))])      # botao do cabo
    rows = []                                                   # guarda curta, em meia-lua virada para a ponta
    for i in range(17): u = i / 8 - 1; end = math.sqrt(max(1 - abs(u) ** 7, 0)) * .92 + .08; rows.append([(5.2 * u, math.cos(a) * (1.36 - .58 * u * u) * end, 6.85 + 1.35 * u * u + math.sin(a) * (1.0 - .30 * u * u) * end) for a in [2 * math.pi * k / 10 for k in range(10)]])
    m.loft(rows)
    m.loft([[(e, 0, z), (e * .74, t * .42, z), (.34, t, z), (-.34, t, z), (b * .74, t * .42, z), (b, 0, z), (b * .74, -t * .42, z), (-.34, -t, z), (.34, -t, z), (e * .74, -t * .42, z)] for z, b, e, t in dense(SWORD["blade"], 26)], sharp=(0, 1, 2, 3, 4, 5, 6, 7, 8, 9)); return m
def fine(blade, guard, grip, pommel, groove):
    """Espadas e punhal do Espadachim: a mesma pegada, guarda reta de bronze e botao chato. grip: onde o punho acaba; groove: ate onde vai o canal."""
    m = Mesh(); long_ = grip < -10
    m.loft([oval(z, rx, ry, 12) for z, rx, ry in dense([(grip, 1.12, 1.04), (grip + 2.2, 1.30, 1.15), *([(-12.5, 1.24, 1.12), (-7.5, 1.32, 1.16)] if long_ else [(-2.6, 1.18, 1.08)]), (0, 1.27, 1.14), (2.8, 1.17, 1.07), (6.4, 1.14, 1.05)], 22 if long_ else 14)])
    m.loft([oval(grip + z, rx * pommel, ry * (pommel + 1) / 2, 14) for z, rx, ry in ((-3.5, .8, .6), (-3.2, 2.0, 1.05), (-2.2, 2.65, 1.30), (-1.1, 2.45, 1.28), (-.3, 1.50, 1.18), (.1, 1.25, 1.10))])
    rows = []
    for i in range(15): u = i / 7 - 1; end = math.sqrt(max(1 - abs(u) ** 9, 0)) * .9 + .1; fat = 1 + .22 * max(abs(u) - .72, 0) / .28; rows.append([(guard * u, math.cos(a) * (1.34 - .50 * u * u) * end * fat, 6.95 + .35 * u * u + math.sin(a) * .82 * end * fat) for a in [2 * math.pi * k / 10 for k in range(10)]])
    m.loft(rows)
    m.loft([[(e, 0, z), (e * .72, t * .55, z), (.24 * e, t, z), (0, t * .62, z), (.24 * b, t, z), (b * .72, t * .55, z), (b, 0, z), (b * .72, -t * .55, z), (.24 * b, -t, z), (0, -t * .62, z), (.24 * e, -t, z), (e * .72, -t * .55, z)] if z < groove else [(e, 0, z), (e * .72, t * .55, z), (e * .4, t, z), (0, t, z), (b * .4, t, z), (b * .72, t * .55, z), (b, 0, z), (b * .72, -t * .55, z), (b * .4, -t, z), (0, -t, z), (e * .4, -t, z), (e * .72, -t * .55, z)] for z, b, e, t in dense(blade, 26)], sharp=(0, 1, 2, 4, 5, 6, 7, 8, 10, 11)); return m
def gladius(): return fine(GLADIUS["blade"], 5.7, -7.4, 1, 46)
def dagger(): return fine(DAGGER["blade"], 3.7, -7.4, .82, 23)
def great(): return fine(GREAT["blade"], 10.4, -18.4, 1.12, 58)
def hunter():
    """Faca de mateiro: cabo de chifre que engrossa e curva no fim, guarda pequena so do lado do gume."""
    m = Mesh(); m.loft([oval(z, rx, ry, 12, cx, 2.2) for z, rx, ry, cx in dense([(-9.4, 1.0, .85, .75), (-9.0, 1.60, 1.25, .70), (-7.6, 1.62, 1.28, .42), (-5, 1.30, 1.14, .10), (0, 1.27, 1.14, 0), (4, 1.17, 1.07, 0), (5.7, 1.25, 1.10, 0)], 18)])
    m.loft([oval(z, rx, ry, 12, cx, 2.6) for z, rx, ry, cx in ((5.5, 1.4, 1.15, .1), (5.7, 1.85, 1.28, .35), (6.5, 1.95, 1.20, .45), (6.8, 1.6, .9, .3))])
    m.loft([[(e, 0, z), (e - (e - b) * .34, t * .60, z), (b + (e - b) * .26, t, z), (b, t * .72, z), (b, -t * .72, z), (b + (e - b) * .26, -t, z), (e - (e - b) * .34, -t * .60, z)] for z, b, e, t in dense(HUNTER["blade"], 24)], sharp=(0, 1, 3, 4, 6)); return m
def axe():
    """Machado de uma mao: cabo levemente curvo, cabeca com barba."""
    m = Mesh(); m.loft([oval(z, rx, ry, 12, cx, 2.3) for z, rx, ry, cx in dense([(-13.6, 1.55, 1.25, .55), (-12.6, 1.75, 1.35, .50), (-9.5, 1.35, 1.18, .15), (-4, 1.24, 1.12, 0), (0, 1.26, 1.13, 0), (5, 1.22, 1.10, 0), (16, 1.22, 1.02, -.25), (27, 1.30, 1.0, -.10), (33, 1.35, 1.0, 0), (37.4, 1.40, 1.05, 0), (38, 1.1, .8, 0)], 20)])
    m.loft([[(x, -t, a + .25 * (b - a)), (x, -t * .7, a), (x, t * .7, a), (x, t, a + .25 * (b - a)), (x, t, a + .75 * (b - a)), (x, t * .7, b), (x, -t * .7, b), (x, -t, a + .75 * (b - a))] for x, a, b, t in AXE], sharp=(1, 2, 5, 6)); return m
def holster():
    """Capa de couro do machado: cobre a cabeca pelos dois lados e prende no cinto."""
    m = Mesh(); m.loft([[(x, -t, a + .2 * (b - a)), (x, -t * .75, a), (x, t * .75, a), (x, t, a + .2 * (b - a)), (x, t, a + .8 * (b - a)), (x, t * .75, b), (x, -t * .75, b), (x, -t, a + .8 * (b - a))] for x, a, b, t in ((-3.9, 30.2, 37.6, 1.2), (-3.4, 29.6, 38.4, 2.1), (2.4, 29.6, 38.3, 2.2), (6.0, 27.2, 38.4, 1.45), (9.0, 24.4, 39.8, 1.15), (11.6, 22.4, 41.0, .9), (12.5, 22.2, 41.2, .6))], sharp=(0, 3, 4, 7)); return straps(m, 31, 1.8)      # sem a correia a capa ficava solta no ar atras do quadril
def staff():
    """Cajado do Mago. tag: o que e pedra, para a pintura."""
    m = Mesh(); rows = dense(STAFF, 46); n = 12; knot = lambda z, i: 1 + (.07 * math.sin(i * 2.1 + z * .23) + .05 * math.sin(i * 4.2 - z * .41)) * min(max((abs(z + 15) - 48) / 8, 0), 1)      # nodoso so fora de onde a mao corre
    m.loft([[(x + math.sin(2 * math.pi * i / n) * r * knot(z, i), y + math.cos(2 * math.pi * i / n) * r * knot(z, i), z) for i in range(n)] for z, x, y, r in rows])
    m.loft([[(x + .5, y - .2, z) for x, y, z in oval(z, r, r, 12)] for z, r in ((STAFF_END, .55), (STAFF_END + .4, 1.25), (STAFF_END + 2.4, 1.70), (STAFF_END + 6.4, 1.82), (STAFF_END + 7.0, 2.02), (STAFF_END + 8.0, 2.02), (STAFF_END + 8.4, 1.6))])
    zs, wide, tall = STAFF_STONE; b = len(m.v); m.loft([[(wide * math.sin(a) * math.cos(2 * math.pi * (i + .5 * (k % 2)) / 7), wide * math.sin(a) * math.sin(2 * math.pi * (i + .5 * (k % 2)) / 7), zs - tall * math.cos(a)) for i in range(7)] for k, a in enumerate(math.pi * (.06 + .88 * j / 5) for j in range(6))]); m.stone = range(b, len(m.v))
    for start, spin, fat, thin, top in ROOTS:
        path_ = []
        for j in range(15):
            u = j / 14; z = 71 + (top - 71) * u ** .92; h = (z - zs) / (tall + 1.2); hug = (wide + .55) * math.sqrt(max(1 - h * h, .0)) if h > 0 else (wide + .75) * (1 - .30 * h * h); r = 2.4 + (hug - 2.4) * min(u / .28, 1); r = r if u < .82 else r * (1 - .55 * (u - .82) / .18); a = math.radians(start + spin * u); path_.append((Vector((math.cos(a) * r, math.sin(a) * r, z)), fat + (thin - fat) * u ** 1.2))
        rings = []
        for j, (p, r) in enumerate(path_):
            t = (path_[min(j + 1, 14)][0] - path_[max(j - 1, 0)][0]).normalized(); o = Vector((p.x, p.y, 0)); o = (o - t * o.dot(t)).normalized(); w = t.cross(o); rings.append([tuple(p + (o * math.cos(2 * math.pi * k / 8) * .85 + w * math.sin(2 * math.pi * k / 8)) * r * (1 + .10 * math.sin(k * 2.3 + j * 1.1))) for k in range(8)])
        m.loft(rings)
    return m
def wand():
    """Varinha do Mago: raiz torcida, punho de couro, uma lasca de pedra na ponta presa por dois fios de raiz."""
    m = Mesh(); n = 12; twist = lambda z, i: 1 + (.13 * math.cos(2 * (2 * math.pi * i / n) - z * .55) + .05 * math.sin(i * 2.4 + z)) * min(max((z - 6.8) / 2, 0), 1)
    m.loft([[(x + math.sin(2 * math.pi * i / n) * r * twist(z, i), y + math.cos(2 * math.pi * i / n) * r * twist(z, i), z) for i in range(n)] for z, x, y, r in dense(WAND, 54)])
    for z0, z1, r in ((5.2, 6.9, 1.42), (-6.4, -5.5, 1.44)): m.loft([oval(z, k, k, 12) for z, k in ((z0, r * .86), (z0 + .2, r), (z1 - .2, r), (z1, r * .86))])
    zs, wide, tall = WAND_STONE; b = len(m.v); m.loft([[(wide * k * math.cos(2 * math.pi * i / 6), wide * k * math.sin(2 * math.pi * i / 6), zs + tall * h) for i in range(6)] for h, k in ((-1, .35), (-.45, .95), (.05, 1), (.55, .62), (1, .06))], sharp=range(6)); m.stone = range(b, len(m.v))
    for start in (20, 200):
        pts = [(Vector((math.cos(a) * r, math.sin(a) * r, z)), f) for u in [j / 9 for j in range(10)] for a, r, z, f in [(math.radians(start + 150 * u), (.75 + .42 * math.sin(math.pi * min(u * 1.1, 1))) * (1 if u < .8 else 1 - (u - .8) * .9), 33.6 + 5.6 * u, .44 - .26 * u)]]; rings = []
        for j, (p, r) in enumerate(pts): t = (pts[min(j + 1, 9)][0] - pts[max(j - 1, 0)][0]).normalized(); o = Vector((p.x, p.y, 0)); o = (o - t * o.dot(t)).normalized(); w = t.cross(o); rings.append([tuple(p + (o * math.cos(2 * math.pi * k / 6) + w * math.sin(2 * math.pi * k / 6)) * r) for k in range(6)])
        m.loft(rings)
    return m
def rite():
    """Adaga do Mago. Guarda curta em meia-lua, botao de bronze que segura a pedra."""
    m = Mesh(); m.loft([oval(z, rx, ry, 12) for z, rx, ry in dense([(-7.6, 1.12, 1.04), (-5.4, 1.24, 1.12), (-2.4, 1.18, 1.08), (0, 1.27, 1.14), (3, 1.17, 1.07), (6.2, 1.12, 1.04)], 14)])
    rows = []
    for i in range(13): u = i / 6 - 1; end = math.sqrt(max(1 - abs(u) ** 7, 0)) * .9 + .1; rows.append([(3.5 * u, math.cos(a) * (1.30 - .55 * u * u) * end, 6.15 + 1.15 * u * u + math.sin(a) * (.80 - .22 * u * u) * end) for a in [2 * math.pi * k / 10 for k in range(10)]])
    m.loft(rows); m.loft([oval(z, r, r * .94, 12) for z, r in ((-9.6, 1.38), (-9.3, 1.55), (-8.6, 1.50), (-7.9, 1.28), (-7.2, 1.32), (-6.9, 1.16))])
    zs, wide, tall = RITE_STONE; b = len(m.v); m.loft([[(wide * k * math.cos(2 * math.pi * i / 6), wide * k * math.sin(2 * math.pi * i / 6), zs + tall * h) for i in range(6)] for h, k in ((.5, .9), (0, 1), (-.55, .78), (-1, .30))], sharp=range(6)); m.stone = range(b, len(m.v))
    m.loft([[(e, 0, z), (e * .62, t * .60, z), (0, t, z), (b * .62, t * .60, z), (b, 0, z), (b * .62, -t * .60, z), (0, -t, z), (e * .62, -t * .60, z)] for z, b, e, t in dense(RITE["blade"], 24)], sharp=(0, 2, 4, 6)); return m
def scepter():
    """Cetro do Clerigo. m.metal: o que e bronze da lanterna; m.stone: a pedra."""
    m = Mesh(); m.loft([oval(z, r, r, 12) for z, r in dense(SCEPTER, 40)]); b = len(m.v)
    m.loft([oval(z, r, r, 14) for z, r in ((29.6, 1.35), (29.9, 1.95), (31.2, 2.15), (32.2, 2.75), (32.9, 2.75), (33.3, 2.1))])      # prato da lanterna
    m.loft([oval(z, r, r, 12) for z, r in ((47.2, 1.1), (47.6, 1.95), (49.0, 2.05), (49.6, 1.4), (50.5, 1.05), (51.6, .68), (52.5, .10))])      # tampa e ponta
    for z in (-11.9, 7.4): m.loft([oval(z + h, r, r, 12) for h, r in ((-.55, 1.2), (-.35, 1.55), (.35, 1.55), (.55, 1.2))])      # aneis do punho
    for k in range(4):                                          # quatro hastes que torcem de leve em volta da pedra
        pts = []
        for j in range(13): u = j / 12; a = math.radians(45 + 90 * k + 46 * u); r = 2.0 + 3.6 * math.sin(math.pi * min(u * 1.04, 1)) ** .75 - .55 * u; pts.append((Vector((math.cos(a) * r, math.sin(a) * r, 32.2 + 16.0 * u)), .72 - .18 * math.sin(math.pi * u)))
        rings = []
        for j, (p, r) in enumerate(pts): t = (pts[min(j + 1, 12)][0] - pts[max(j - 1, 0)][0]).normalized(); o = Vector((p.x, p.y, 0)); o = (o - t * o.dot(t)).normalized(); w = t.cross(o); rings.append([tuple(p + (o * math.cos(2 * math.pi * i / 7) * .8 + w * math.sin(2 * math.pi * i / 7)) * r) for i in range(7)])
        m.loft(rings)
    m.metal = range(b, len(m.v)); zs, wide, tall = SCEPTER_STONE; b = len(m.v)
    m.loft([[(wide * k * math.cos(2 * math.pi * (i + .5 * (n % 2)) / 7), wide * k * math.sin(2 * math.pi * (i + .5 * (n % 2)) / 7), zs + tall * h) for i in range(7)] for n, (h, k) in enumerate(((-1, .25), (-.6, .80), (0, 1), (.5, .78), (1, .18)))], sharp=range(7)); m.stone = range(b, len(m.v)); return m
def maul():
    """Martelo do Clerigo: a face que bate olha para +x, como o fio das laminas. m.head: a cabeca."""
    m = Mesh(); m.loft([oval(z, rx, ry, 12, cx, 2.3) for z, rx, ry, cx in dense([(-13.4, 1.45, 1.35, 0), (-12.6, 1.75, 1.6, 0), (-11.0, 1.55, 1.42, 0), (-8, 1.24, 1.14, 0), (0, 1.27, 1.16, 0), (6, 1.22, 1.12, 0), (18, 1.28, 1.12, 0), (30, 1.42, 1.22, 0), (42, 1.45, 1.25, 0), (43.4, 1.35, 1.15, 0), (43.9, .9, .8, 0)], 22)])
    b = len(m.v); cut = .42; m.loft([[(x, y * t, HEAD_Z + z * h) for y, z in ((-1, -1 + cut), (-1 + cut, -1), (1 - cut, -1), (1, -1 + cut), (1, 1 - cut), (1 - cut, 1), (-1 + cut, 1), (-1, 1 - cut))] for x, h, t in HEAD], sharp=range(8)); n = len(HEAD)
    for r in (1, 2, 3, 4, 5, n - 6, n - 5, n - 4, n - 3, n - 2): m.sharp += [(b + r * 8 + i, b + r * 8 + (i + 1) % 8) for i in range(8)]
    m.head = range(b, len(m.v)); return m
def straps(m, z1, gap):
    """Correia dupla que prende o berco ou o capuz no cinto, uma de cada lado do cabo."""
    for s in (1, -1): m.loft([[(x * 1.25, s * g + y * .22, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, g in ((9.5, 1.75), (14, 1.75), (z1 - 8, 1.75), (z1, gap))], sharp=(0, 1, 2, 3))
    m.loft([oval(z, r, r, 12) for z, r in ((9.0, 1.55), (9.1, 2.15), (11.0, 2.15), (11.1, 1.55))]); return m
def cradle():
    """Berco de couro do martelo: a cabeca descansa nele, de cabeca para baixo, com o ferro aparecendo em cima."""
    m = Mesh(); cut = .40; m.loft([[(x * w, y * d, z) for x, y in ((-1, -1 + cut), (-1 + cut * .4, -1), (1 - cut * .4, -1), (1, -1 + cut), (1, 1 - cut), (1 - cut * .4, 1), (-1 + cut * .4, 1), (-1, 1 - cut))] for z, w, d in ((36.6, 9.0, 4.1), (36.4, 9.6, 4.6), (38.4, 9.6, 4.6), (41.6, 9.4, 4.4), (43.8, 8.2, 3.6), (45.0, 5.0, 2.2))], sharp=(1, 2, 5, 6)); return straps(m, 38, 3.9)
def cleric_uv(which, i, m, f, x, y, z):
    """Lugar na pintura das armas do Clerigo; a cabeca do martelo usa o lado da face para escolher o quadro."""
    if which == "cetro":
        if i in m.stone: return (HONEY_AT[0] + (x + y * .4) * 12) / ATLAS, 1 - (HONEY_AT[1] - (z - SCEPTER_STONE[0]) * 11) / TALL
        return (SCEPTER_AT[0] + z * SCEPTER_PPC) / ATLAS, 1 - (SCEPTER_AT[1] + max(min(x + y * .35, 3.6), -3.6) * SCEPTER_PPC) / TALL
    if i not in m.head: return (MAUL_AT[0] + z * SCEPTER_PPC) / ATLAS, 1 - (MAUL_AT[1] + (x + y * .35) * SCEPTER_PPC) / TALL
    n = f.normal
    if abs(n.x) > .75: return (FACE_AT[0] + y * HEAD_PPC) / ATLAS, 1 - (FACE_AT[1] - (z - HEAD_Z) * HEAD_PPC) / TALL
    return (HEAD_AT[0] + x * HEAD_PPC) / ATLAS, 1 - (HEAD_AT[1] - ((z - HEAD_Z) if abs(n.y) >= abs(n.z) else y) * HEAD_PPC) / TALL
def rite_uv(x, y, z, stone):
    if stone: return (STONE_AT[0] + (x + y * .4) * 16) / ATLAS, 1 - (STONE_AT[1] - (z - RITE_STONE[0]) * 16) / TALL
    return (RITE_AT[0] + (z + 12) * RITE_PPC) / ATLAS, 1 - (RITE_AT[1] + x * RITE_PPC) / TALL
def wand_uv(x, y, z, stone):
    if stone: return (STONE_AT[0] + (x + y * .4) * 16) / ATLAS, 1 - (STONE_AT[1] - (z - WAND_STONE[0]) * 16) / TALL
    return (WAND_AT[0] + (z + 10) * WAND_PPC) / ATLAS, 1 - (WAND_AT[1] + (x + y * .35) * WAND_PPC) / TALL
def toon_from(body, name, image):
    """O mesmo material do corpo, com a pintura das armas."""
    t = bpy.data.materials.get(name)
    if t: return t
    t = bpy.data.materials[body].copy(); t.name = name; i = bpy.data.images.load(image, check_existing=True)
    for n in t.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and "corpo" in n.image.name: n.image = i
    return t
def sheath(which):
    if which == "machado": return holster()
    if which == "martelo": return cradle()
    m = Mesh(); m.loft([oval(z, a, b, 14, .45 if which in ("faca", "mateira") else 0, 2.6) for z, a, b in SHEATH[which]]); return straps(m, 31.5, 2.9) if which == "cetro" else m
def place(which, cover, x, z):
    """Lugar do ponto na pintura."""
    if cover and which == "machado": u, v = BELT_X + (x - 4) * 1.4, 60 + max(z - 22, 0) * 7
    elif cover and which == "martelo": u, v = BELT_X + x, 100 + z * 7
    elif cover and which == "cetro" and z < 29: u, v = BELT_X + x * 1.4, 100 + z * 7
    elif cover: u, v = SHEATH_AT[which][0] + x * SPPC, SHEATH_AT[which][1] + (z - SHEATH[which][0][0]) * SPPC
    elif which in LYING: u, v = MID_X[which] + z * PPC, BASE_Y[which] + x * PPC
    else: u, v = MID_X[which] + x * PPC, BASE_Y[which] - z * PPC
    return u / ATLAS, 1 - v / TALL
def staff_uv(x, y, z, stone, upper):
    if stone: return (STONE_AT[0] + (x + y * .4) * 8.4) / ATLAS, 1 - (STONE_AT[1] - (z - STAFF_STONE[0]) * 8.4) / TALL
    return (STAFF_AT[0] + (z - (STAFF_CUT if upper else STAFF_END)) * PPC) / ATLAS, 1 - (STAFF_AT[2 if upper else 1] + (x + y * .35) * PPC) / TALL
def make(which, cover=False):
    m = sheath(which) if cover else {"faca": knife, "espada": sword, "gladio": gladius, "punhal": dagger, "montante": great, "machado": axe, "cajado": staff, "varinha": wand, "adaga": rite, "cetro": scepter, "martelo": maul, "mateira": hunter}[which](); stone = set(getattr(m, "stone", ())); me = bpy.data.meshes.new(which); me.from_pydata([tuple(c * CM for c in v) for v in m.v], [], m.f); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    sharp = {frozenset(e) for e in m.sharp}; uv = bm.loops.layers.uv.new("UV")
    for e in bm.edges: e.smooth = frozenset(v.index for v in e.verts) not in sharp
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            x, y, z = l.vert.co / CM; l[uv].uv = cleric_uv(which, l.vert.index, m, f, x, y, z) if not cover and which in ("cetro", "martelo") else place(which, cover, x, z) if cover or which not in ("cajado", "varinha", "adaga") else rite_uv(x, y, z, l.vert.index in stone) if which == "adaga" else wand_uv(x, y, z, l.vert.index in stone) if which == "varinha" else staff_uv(x, y, z, l.vert.index in stone, f.calc_center_median().z / CM > STAFF_CUT)
    bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(which, me); bpy.context.scene.collection.objects.link(ob)
    png = os.path.join(HERE_A, "armas_aprendiz.png"); me.materials.append(toon_from("Corpo", "Armas", png)); me.materials.append(toon_from("Corpo linha", "Armas linha", png))
    c = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT")
    for i, v in enumerate(me.vertices): z = v.co.z / CM; c.data[i].color = (.55, 1 if cover else 1 - .35 * max(0, 1 - abs(z - 6.6) / 2.2), 0, 1 / 1.25)      # linha fina; sujeira junto da guarda
    if which in DOWNWARD: me.transform(Matrix.Rotation(math.pi, 4, "X"))
    r = me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); r.data.foreach_set("vector", [k for v in me.vertices for k in v.co]); return ob
DOWNWARD = {"adaga"}                                             # seguradas com a ponta para baixo: o que aponta para o lado do polegar e o botao
def hang(rig, which, side="r"):
    """Prende na mao: a ponta sai do lado do polegar e o fio olha para onde os dedos apontam."""
    ob = make(which); s = 1 if side == "l" else -1; b = rig.data.bones["handslot." + side]; turn = Matrix(((s, 0, 0), (0, 0, -1), (0, s, 0)))      # colunas: fio, chato, ponta
    ob.data.transform(Matrix.Translation(b.head_local) @ turn.to_4x4() @ Matrix.Translation((0, 0, GUARD))); r = ob.data.attributes["Repouso"]; r.data.foreach_set("vector", [k for v in ob.data.vertices for k in v.co])
    g = ob.vertex_groups.new(name=b.name); g.add(range(len(ob.data.vertices)), 1, "REPLACE"); a = ob.modifiers.new("Esqueleto", "ARMATURE"); a.object = rig
    o = ob.modifiers.new("Contorno", "SOLIDIFY"); o.thickness = .0030; o.offset = 1; o.use_flip_normals = True; o.use_rim = False; o.material_offset = 1; return ob

# ------------------------------------------------------------ escudo: preso ao antebraco esquerdo por uma correia, com uma alca na mao
SHIELD_CENTER = Vector((.640, .014, 1.288)); SHIELD_BONE = "torcao3.l"      # na pose de repouso, em cima do antebraco (costas da mao para fora)
def shield(rig):
    """Repouso: x do cotovelo para a mao, z para fora."""
    v, f, uv, sharp = [], [], [], []; n = 36; ppc = PPC
    def disk(rows, spot, k, flip):
        b = len(v)
        for r, h in rows[:-1]:
            for i in range(n): a = 2 * math.pi * i / n; x, y = r * math.cos(a), r * math.sin(a); v.append((x, y, h)); uv.append(((spot[0] + x * k) / ATLAS, 1 - (spot[1] - y * k) / TALL))
        for r in range(len(rows) - 2):
            for i in range(n): j = (i + 1) % n; q = (b + r * n + i, b + r * n + j, b + (r + 1) * n + j, b + (r + 1) * n + i); f.append(q[::-1] if flip else q)
        v.append((0, 0, rows[-1][1])); uv.append((spot[0] / ATLAS, 1 - spot[1] / TALL)); top = len(v) - 1; e = b + (len(rows) - 2) * n
        for i in range(n): q = (e + i, e + (i + 1) % n, top); f.append(q[::-1] if flip else q)
        return b
    a = disk(SHIELD_FRONT, SHIELD_AT, ppc, False); c = disk(SHIELD_BACK, SHIELD_BACK_AT, BACK_PPC, True)
    for i in range(n): j = (i + 1) % n; f.append((c + i, c + j, a + j, a + i))
    for ring in (3, 4, 7, 8, 9): sharp += [frozenset((a + ring * n + i, a + ring * n + (i + 1) % n)) for i in range(n)]
    def band(path_, wide, thick, axis, tex):
        """Tira de couro ou madeira que segue os pontos; axis: direcao da largura."""
        b = len(v); w = Vector(axis); pts = [Vector(p) for p in path_]
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); o = t.cross(w).normalized()
            for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1)): v.append(tuple(p + w * wide / 2 * x + o * thick / 2 * y)); uv.append(((tex[0] + x * 9) / ATLAS, 1 - (tex[1] + i * 7 + y) / TALL))
        for i in range(len(pts) - 1):
            for k in range(4): j = (k + 1) % 4; f.append((b + i * 4 + k, b + i * 4 + j, b + (i + 1) * 4 + j, b + (i + 1) * 4 + k))
        f.extend([(b + 3, b + 2, b + 1, b), tuple(b + (len(pts) - 1) * 4 + k for k in range(4))])
    low = -3.9                                                  # do centro do escudo ate o eixo do antebraco
    band([(-12.5, math.cos(t) * 4.7, low - .2 + math.sin(t) * (5.2 if math.sin(t) > 0 else 4.5)) for t in [math.pi * (-.22 + 1.44 * i / 14) + math.pi for i in range(15)]], 4.2, .5, (1, 0, 0), (BELT_X, 60))
    hx, hz = 7.1, -7.1; lean_ = math.tan(math.radians(12))      # a alca passa pelo meio da mao fechada
    b = len(v); rows = [(-7.4, 2.0, 1.0), (-7.0, -4.2, 1.05), (-5.6, -6.7, 1.12), (-3.5, hz, 1.18), (0, hz, 1.22), (3.5, hz, 1.18), (5.6, -6.7, 1.12), (7.0, -4.2, 1.05), (7.4, 2.0, 1.0)]
    for i, (y, z, r) in enumerate(rows):
        y0, z0, _ = rows[max(i - 1, 0)]; y1, z1, _ = rows[min(i + 1, len(rows) - 1)]; L = math.hypot(y1 - y0, z1 - z0); ty, tz = (y1 - y0) / L, (z1 - z0) / L
        for k in range(8): a_ = 2 * math.pi * k / 8; c_, s_ = math.cos(a_) * r, math.sin(a_) * r; v.append((hx - y * lean_ + c_, y - tz * s_, z + ty * s_)); uv.append(((MID_X["faca"] + math.cos(a_) * 9) / ATLAS, 1 - (BASE_Y["faca"] + 20 + i * 5) / TALL))
    for i in range(len(rows) - 1):
        for k in range(8): j = (k + 1) % 8; f.append((b + i * 8 + k, b + i * 8 + j, b + (i + 1) * 8 + j, b + (i + 1) * 8 + k))
    me = bpy.data.meshes.new("escudo"); me.from_pydata([tuple(SHIELD_CENTER + Vector(p) * CM) for p in v], [], f); lay = me.uv_layers.new(name="UV")
    for l in me.loops: lay.data[l.index].uv = uv[l.vertex_index]
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges: e.smooth = frozenset(x.index for x in e.verts) not in sharp
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for q in bm.faces: q.smooth = True
    bm.to_mesh(me); bm.free(); png = os.path.join(HERE_A, "armas_aprendiz.png"); me.materials.append(toon_from("Corpo", "Armas", png)); me.materials.append(toon_from("Corpo linha", "Armas linha", png)); c = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT")
    for x in c.data: x.color = (.6, 1, 0, 1 / 1.25)
    me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); ob = bpy.data.objects.new("escudo", me); bpy.context.scene.collection.objects.link(ob); return finish(ob, rig, SHIELD_BONE)

CONTACT = .17                                                   # instante de "sacar" em que a mao fecha no cabo
def at_hip(rig, side="r", how="sacar"):
    """De onde a mao segura a arma para onde ela fica guardada, os dois na pose de repouso: vale o lugar da mao no instante do contato."""
    sc = bpy.context.scene; rig.animation_data_create(); keep = rig.animation_data.action; a = bpy.data.actions[how]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = CONTACT * sc.render.fps; sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
    h, s = rig.pose.bones["hips"], rig.pose.bones["handslot." + side]; m = h.bone.matrix_local @ h.matrix.inverted() @ s.matrix @ s.bone.matrix_local.inverted(); rig.animation_data.action = keep; return m
def finish(ob, rig, bone):
    """Preso inteiro a um osso, com o contorno do jogo."""
    r = ob.data.attributes["Repouso"]; r.data.foreach_set("vector", [k for v in ob.data.vertices for k in v.co]); g = ob.vertex_groups.new(name=bone); g.add(range(len(ob.data.vertices)), 1, "REPLACE"); a = ob.modifiers.new("Esqueleto", "ARMATURE"); a.object = rig
    o = ob.modifiers.new("Contorno", "SOLIDIFY"); o.thickness = .0030; o.offset = 1; o.use_flip_normals = True; o.use_rim = False; o.material_offset = 1; return ob
def stowed(rig, which, cover):
    """A bainha (ou a propria arma, para as fotos) no lugar dela na cintura."""
    ob = make(which, cover); b = rig.data.bones["handslot.r"]; turn = Matrix(((-1, 0, 0), (0, 0, -1), (0, -1, 0))); ob.data.transform(at_hip(rig, how="adaga_sacar" if which in DOWNWARD else "sacar") @ Matrix.Translation(b.head_local) @ turn.to_4x4() @ Matrix.Translation((0, 0, GUARD))); return finish(ob, rig, "hips")
BRACER_BONE = "torcao2.l"; ARM_AXIS = (.014, 1.249)
def bracer(rig):
    """Vembrassa: segue a pele do antebraco esquerdo, com folga de 3 mm; as laminas ficam nas costas do braco (z para cima no repouso)."""
    from mathutils.bvhtree import BVHTree
    o = bpy.data.objects["Pele"]; tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); n, m = 28, 9; vs, fs, uv = [], [], []; a0, a1 = BRACER; axis = lambda x: Vector((x, ARM_AXIS[0], ARM_AXIS[1]))
    def skin(x, a): way = Vector((0, math.sin(a), math.cos(a))); hit = tree.ray_cast(axis(x) + way * .12, -way)[0]; return min((hit - axis(x)).length if hit else .045, .07), way
    reach_ = [[skin(a0 + (a1 - a0) * j / (m - 1), 2 * math.pi * i / n - math.pi)[0] for i in range(n)] for j in range(m)]
    soft = lambda j, i: sum(reach_[min(max(j + b, 0), m - 1)][(i + c) % n] for b in (-1, 0, 1) for c in (-1, 0, 1)) / 9
    for j in range(-1, m + 1):
        k = min(max(j, 0), m - 1); x = a0 + (a1 - a0) * k / (m - 1); rim = j in (-1, m)
        for i in range(n + 1): a = 2 * math.pi * i / n - math.pi; way = Vector((0, math.sin(a), math.cos(a))); lift = -.001 if rim else .0036 + (.0016 if k in (0, m - 1) else 0) + (.0022 if abs(a) < .95 and 0 < k < m - 1 else 0); vs.append(axis(x) + way * (max(soft(k, i % n), reach_[k][i % n]) + lift)); uv.append(((BRACER_AT[0] + (BRACER_AT[2] - BRACER_AT[0]) * i / n) / ATLAS, 1 - (BRACER_AT[1] + (BRACER_AT[3] - BRACER_AT[1]) * k / (m - 1)) / TALL))
    for j in range(m + 1):
        for i in range(n): b = j * (n + 1) + i; fs.append((b, b + 1, b + n + 2, b + n + 1))
    me = bpy.data.meshes.new("vembrassa"); me.from_pydata([tuple(v) for v in vs], [], fs); lay = me.uv_layers.new(name="UV")
    for l in me.loops: lay.data[l.index].uv = uv[l.vertex_index]
    for f in me.polygons: f.use_smooth = True
    c0 = me.polygons[len(me.polygons) // 2]
    if c0.normal.dot(c0.center - axis(c0.center.x)) < 0: me.flip_normals()
    png = os.path.join(HERE_A, "armas_aprendiz.png"); me.materials.append(toon_from("Corpo", "Armas", png)); me.materials.append(toon_from("Corpo linha", "Armas linha", png)); c = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT")
    for x in c.data: x.color = (.5, 1, 0, 1 / 1.25)
    me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); ob = bpy.data.objects.new("vembrassa", me); bpy.context.scene.collection.objects.link(ob); return finish(ob, rig, BRACER_BONE)
# Espada de duas maos nas costas: punho atras do ombro direito, ponta para baixo e para a esquerda, chapada.
GREAT_AT, GREAT_WAY = Vector((-.175, .150, 1.385)), Vector((.46, .02, -.887)).normalized()
def slung(rig, cover):
    ob = make("montante", cover); z = GREAT_WAY; y = (Vector((0, 1, 0)) - z * z.y).normalized(); x = y.cross(z); ob.data.transform(Matrix.Translation(GREAT_AT) @ Matrix((x, y, z)).transposed().to_4x4()); return finish(ob, rig, "chest")
# Cajado nas costas: atravessado, com a cabeca atras do ombro esquerdo; a mao direita o alcanca perto do quadril.
STAFF_BACK, STAFF_WAY = Vector((.03, .152, 1.150)), Vector((.46, .03, .887)).normalized()
def staff_back(rig):
    ob = make("cajado"); z = STAFF_WAY; y = (Vector((0, 1, 0)) - z * z.y).normalized(); x = y.cross(z); ob.data.transform(Matrix.Translation(STAFF_BACK) @ Matrix((x, y, z)).transposed().to_4x4()); return finish(ob, rig, "chest")
BACK_CENTER = Vector((0, .150, 1.095))
def on_back(rig):
    """O escudo guardado: centro nas costas, face para tras. Mesma conta do jogo (Harness)."""
    ob = shield(rig); ob.name = "escudo_costas"; turn = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4(); ob.data.transform(Matrix.Translation(BACK_CENTER) @ turn @ Matrix.Translation(-SHIELD_CENTER)); ob.vertex_groups[0].name = "chest"; return ob
BELT_Z = .842
def belt(rig, z=None, tilt=.030):
    """Cinto por cima da roupa, um pouco mais baixo do lado da bainha."""
    from mathutils.bvhtree import BVHTree
    z = z or BELT_Z; tree = cloth_tree(); n = 40; rows = []; run = [0.0]; half = BELT_W / 2 * CM
    def out(a, h):                                              # de fora para dentro: a primeira roupa que encontra
        way = Vector((math.sin(a), -math.cos(a), 0)); hit = tree.ray_cast(Vector((0, -.004, h)) + way * .5, -way)[0]; return Vector((hit.x, hit.y, h)) + way * .004, way
    for i in range(n + 1):
        a = 2 * math.pi * i / n; h = z - tilt * math.sin(a); ring = []
        for up, thick in ((-half, 0), (-half * .8, .007), (half * .8, .007), (half, 0)): p, way = out(a, h + up); ring.append(p + way * thick)
        rows.append(ring)
        if i: run.append(run[-1] + (rows[-1][1] - rows[-2][1]).length)
    vs = [v for r in rows for v in r]; fs = [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + k + 1, i * 4 + k + 1) for i in range(n) for k in range(3)]; me = bpy.data.meshes.new("cinto"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new(name="UV")
    for f in me.polygons:
        f.use_smooth = True
        for li, vi in zip(f.loop_indices, f.vertices): i, k = divmod(vi, 4); uv.data[li].uv = ((BELT_X + (-13, -10, 10, 13)[k]) / ATLAS, 1 - run[i] / CM * BELT_PPC % 1000 / TALL * .9)
    png = os.path.join(HERE_A, "armas_aprendiz.png"); me.materials.append(toon_from("Corpo", "Armas", png)); me.materials.append(toon_from("Corpo linha", "Armas linha", png)); c = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT")
    for x in c.data: x.color = (.45, 1, 0, 1 / 1.25)
    me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); ob = bpy.data.objects.new("cinto", me); bpy.context.scene.collection.objects.link(ob); return finish(ob, rig, "hips")
exec(compile(open(os.path.join(HERE_A, "armas_arqueiro.py"), encoding="utf8").read(), "armas_arqueiro.py", "exec"))
def cloth_tree():
    """A roupa que o corpo tiver: a do molde antigo ou a regata e o short dos corpos do VRoid."""
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for n in ("Roupa", "Regata", "Short"):
        if n in bpy.data.objects: o = bpy.data.objects[n].data; b = len(v); v += [x.co.copy() for x in o.vertices]; f += [tuple(b + i for i in p.vertices) for p in o.polygons]
    return BVHTree.FromPolygons(v, f)
def fit():
    """Leva os pontos medidos no corpo antigo para o corpo aberto. No corpo antigo nao muda nada."""
    global SHIELD_CENTER, ARM_AXIS, BRACER, BELT_Z, GREAT_AT, STAFF_BACK, BACK_CENTER, QUIVER_TOP, BOW_BACK, CHEST_MID
    rig = bpy.data.objects.get("Esqueleto")
    if not rig or "Regata" not in bpy.data.objects: return
    h = lambda n: rig.data.bones[n].head_local; arm, hand, palm, hip, waist = h("lowerarm.l"), h("hand.l"), h("handslot.l"), h("hips"), h("spine"); tree = cloth_tree()
    SHIELD_CENTER = Vector((palm.x - .0708, arm.y, palm.z + .0709)); ARM_AXIS = (arm.y, arm.z); k = (hand.x - arm.x) / .2368; BRACER = tuple(arm.x + (x - .4325) * k for x in BRACER); BELT_Z = hip.z + (waist.z - hip.z) * .67
    tall = (arm.z - hip.z) / .4979; wide = (h("upperarm.l").x + .06) / .2482; up = lambda z: hip.z + (z - .7507) * tall
    hits = [tree.ray_cast(Vector((x * .02, .6, up(1.02 + .02 * i))), Vector((0, -1, 0)))[0] for x in range(-3, 4) for i in range(11)]; back = max(q.y for q in hits if q)
    on = lambda p: Vector((p.x * wide, back + p.y - .140, up(p.z)))
    GREAT_AT, STAFF_BACK, BACK_CENTER, QUIVER_TOP, BOW_BACK = map(on, (GREAT_AT, STAFF_BACK, BACK_CENTER, QUIVER_TOP, BOW_BACK)); STAFF_BACK = STAFF_BACK + Vector((0, .032, 0))  # cabe a mao entre a haste e o quadril
    CHEST_MID = Vector((.020 * wide, .006, up(1.180)))
    print("AJUSTE", "escudo", tuple(round(x, 3) for x in SHIELD_CENTER), "costas", round(back, 3), "altura", round(tall, 3), "largura", round(wide, 3), "cinto", round(BELT_Z, 3))
fit()
