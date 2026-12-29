"""Roupa e cabelo do Aprendiz, medidos na folha fontes/gemini/aprendiz_roupa.jpeg. Medidas ja no corpo adulto (1000 = altura).
Cada peca copia os portes da parte do corpo que ela veste (like). Rodado por corpo.py."""
def unlift(z):
    for (a, x), (b, y) in zip(ZMAP, ZMAP[1:]):
        if z <= y: return a + (b - a) * (z - x) / (y - x)
    return z - 30
def young(n, v):
    side = math.copysign(1, v.x)
    if n == "Cabeca": return Vector((v.x / (HEAD * 1.02), v.y / (HEAD * 1.02), 735 + (v.z - 765) / HEAD))
    if n in ("Braco", "Mao"): return Vector(((v.x - OUT_X * side) / 1.02, v.y, v.z - ARM_UP))
    z = unlift(v.z)
    return Vector((v.x / (1 + 0.09 * bump(z, 680, 90)) if n == "Camiseta" else v.x, v.y, z))
class Cloth(Part):
    def __init__(self, name, group, like, uv, rigid=None):
        super().__init__(name, uv); self.group, self.like, self.rigid = group, like, rigid
    def mirrored(self):
        p = super().mirrored(); p.group, p.like, p.rigid = self.group, self.like, self.rigid; return p
    def by_height(self, top, low, first=0):
        ux, uy, uw, uh = self.uv
        for q, t in self.f[first:]:
            for j, i in enumerate(q): t[j] = (t[j][0], 1 - (uy + 0.4 + (uh - 0.8) * min(max((top - self.v[i].z) / (top - low), 0), 1)) / 256)
        return self
def rows(keys, n, weight): return [flat(z, cx, rx, b, f, e, weight(z)) for z, cx, rx, b, f, e in (spline(keys, n) if n else keys)]

# ------------------------------------------------------------ tunica: tronco, saia e mangas
tunic = Cloth("Tunica", "Tunica", "Camiseta", (0, 0, 118, 60))
tunic.loft(rows([(759, 0, 57, -70, 40, 2.2), (748, 0, 84, -83, 52, 2.3), (730, 0, 106, -96, 65, 2.5), (700, 0, 121, -104, 77, 2.6), (645, 0, 122, -107, 84, 2.6), (592, 0, 120, -102, 87, 2.6), (560, 0, 125, -101, 94, 2.5), (541, 0, 127, -99, 97, 2.5), (524, 0, 118, -93, 88, 2.5), (508, 0, 108, -86, 80, 2.5)], 17, lambda z: mix("hips", "spine", (z - 535) / 50) if z < 590 else spine(unlift(z))), 22, (False, True)); tunic.by_height(760, 505)
skirt = Cloth("Saia", "Tunica", "Calcao", (0, 60, 118, 46))
outer = [(506, 0, 108, -86, 82, 2.5), (490, 0, 116, -93, 90, 2.5), (440, 0, 127, -103, 95, 2.5), (380, 0, 142, -116, 98, 2.5), (325, 0, 153, -125, 100, 2.5), (301, 0, 156, -128, 101, 2.5)]
skirt.loft(rows(outer, 11, lambda z: {}) + rows([(299, 0, 146, -119, 92, 2.5), (340, 0, 134, -108, 84, 2.5), (400, 0, 112, -88, 70, 2.5)], 0, lambda z: {}), 40, (False, True)); skirt.by_height(506, 299)
def skirt_w(v):
    k = min(max((478 - v.z) / 130, 0), 1); k = k * k * (3 - 2 * k) * 0.92; s = min(max(0.5 + v.x / 150, 0), 1); s = s * s * (3 - 2 * s)
    return {b: x for b, x in (("hips", 1 - k), ("saia.l", k * s), ("saia.r", k * (1 - s))) if x > 0.001}
skirt.w = [skirt_w(v) for v in skirt.v]
sleeve = Cloth("Manga.l", "Tunica", "Braco", (0, 118, 60, 34))
sleeve.loft([((x, y, z), (0, -ry, 0), (0, 0, rz), 2.2, arm_w((x - OUT_X) / 1.02)) for x, y, z, ry, rz in
             spline([(66, 10, 698, 40, 32), (92, 10, 703, 50, 43), (122, 9, 707, 53, 48), (160, 8, 708, 51, 48), (200, 8, 706, 54, 51), (246, 7, 703, 59, 56)], 11) + [(247, 7, 703, 50, 47), (215, 7, 706, 43, 41)]], 16, (False, True))

# ------------------------------------------------------------ cinto e lamparina
belt = Cloth("Cinto", "Cinto", "Camiseta", (0, 106, 118, 12))
belt.loft(rows([(533, 0, 115, -91, 86, 2.5), (534, 0, 124, -100, 95, 2.5), (508, 0, 124, -100, 96, 2.5), (481, 0, 126, -102, 99, 2.5), (480, 0, 114, -91, 86, 2.5)], 0, lambda z: {"hips": 1.0}), 22, (False, False)); belt.by_height(534, 480)
BRONZE, STRAP = (46, 192, 14, 14), (66, 192, 12, 12)
at, turn = Vector((108, -96, 424)), Matrix.Rotation(math.radians(30), 3, "Z")
lamp = Cloth("Lamparina", "Cinto", "Camiseta", BRONZE, rigid=Vector((108, -80, 505)))
L_W = {"lamparina": 1.0}
def ring(c, a, b, e=2): return (at + turn @ Vector(c), turn @ Vector(a), turn @ Vector(b), e, L_W)
lamp.loft([ring((0, 0, z), (rx, 0, 0), (0, -ry, 0)) for z, rx, ry in ((-31, 19, 15), (-27, 21, 17), (-23, 13, 10), (-17, 25, 19), (-6, 35, 26), (4, 34, 25), (12, 22, 17), (17, 10, 8), (22, 5, 5), (27, 7, 7), (32, 3, 3))], 12)
lamp.loft([ring((x, 0, z), (0, -ry, 0), (rz * 0.35, 0, rz)) for x, z, ry, rz in ((-20, -7, 15, 12), (-38, -4, 11, 9), (-53, 3, 8, 6.5), (-64, 9, 8, 5.5), (-68, 11, 4, 3))], 8)
hoop = [(28, 2), (42, 16), (56, 14), (59, 0), (48, -13), (30, -14)]; hoop = spline(hoop, 9)
lamp.loft([ring((x, 0, z), (0, -4.5, 0), Vector((-(hoop[min(i + 1, 8)][1] - hoop[max(i - 1, 0)][1]), 0, hoop[min(i + 1, 8)][0] - hoop[max(i - 1, 0)][0])).normalized() * 4) for i, (x, z) in enumerate(hoop)], 6)
lamp.loft([(Vector((x, y, z)), turn @ Vector((9, 0, 0)), turn @ Vector((0, -3.5, 0)), 3, L_W) for x, y, z in ((101, -78, 538), (104, -86, 534), (106, -89, 508), (107, -92, 480), (108, -95, 452))], 8, uv=STRAP)

# ------------------------------------------------------------ calca e botas
def leg_w(z): z = unlift(z); return thigh(z) if z > 240 else shin(z)
pants = Cloth("Calca.l", "Calca", "Perna", (60, 118, 58, 30))
pants.loft(rows([(432, 58, 56, -82, 66, 2.4), (385, 70, 60, -86, 70, 2.4), (335, 77, 56, -76, 60, 2.3), (290, 79, 53, -67, 51, 2.2), (252, 81, 50, -66, 46, 2.2), (218, 84, 48, -68, 38, 2.1), (190, 86, 45, -70, 29, 2.1), (170, 87, 41, -66, 22, 2.1)], 14, leg_w), 14); pants.by_height(432, 170)
boot = Cloth("Bota.l", "Botas", "Perna", (0, 152, 58, 34))
boot.loft(rows([(194, 87, 45, -71, 28, 2.2), (197, 87, 54, -81, 37, 2.2), (182, 88, 57, -84, 40, 2.2), (150, 88, 57, -83, 39, 2.2), (134, 89, 55, -80, 37, 2.2), (131, 89, 45, -69, 28, 2.2), (112, 90, 44, -67, 27, 2.2), (84, 91, 43, -66, 26, 2.2), (60, 92, 43, -67, 30, 2.2), (34, 93, 42, -66, 36, 2.2)], 0, leg_w), 14); boot.by_height(197, 34)
shoe = Cloth("Sapato.l", "Botas", "Pe", (60, 152, 58, 34))
shoe.loft([((92 + max(-y, 0) * 0.08, y, zc), (rx, 0, 0), (0, 0, rz), 2.6, toe(y)) for y, zc, rx, rz in spline([(76, 27, 26, 22), (68, 33, 41, 33), (30, 38, 47, 38), (-20, 35, 50, 35), (-60, 27, 52, 27), (-90, 21, 47, 21), (-107, 16, 29, 13)], 12)], 14); shoe.by_height(76, 0)

# ------------------------------------------------------------ cabelo: touca justa e mechas grandes
skull = [(765 + (z - 735) * HEAD, rx * HEAD * 1.02, (b - f) / 2 * HEAD * 1.02, (f + b) / 2 * HEAD * 1.02, (ef + eb) / 2) for z, rx, cy, f, b, ef, eb in M.SKULL]
def on_head(deg, z, out):
    """Ponto a "out" da pele, na direcao deg (0 = frente, 90 = lado esquerdo dele, 180 = costas). De 996 a 1010 a altura caminha para o centro do alto da cabeca."""
    near = min(max((1010 - z) / 14, 0), 1); z = min(z, 996) + max(z - 996, 0) * .3
    zz = min(max(z, skull[-1][0]), skull[0][0]); k = next(i for i in range(len(skull) - 1) if skull[i + 1][0] <= zz); a, b = skull[k], skull[k + 1]; t = (a[0] - zz) / (a[0] - b[0])
    _, rx, cy, ry, e = [p + (q - p) * t for p, q in zip(a, b)]; g = math.radians(deg); dx, dy = math.sin(g), -math.cos(g)
    r = (abs(dx / rx) ** e + abs(dy / ry) ** e) ** (-1 / e)
    up = min(max((z - 930) / 70, 0), 1) ** 1.5
    return Vector((dx * (r + out * (1 - 0.45 * up)) * near, cy + dy * (r + out * (1 - 0.45 * up)) * near, z + out * up))
def smooth(points, x):
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b: t = (x - a) / (b - a); t = t * t * (3 - 2 * t); return p + (q - p) * t
    return points[-1][1]
HAIR = (2, 192, 38, 40)
hair = Cloth("Cabelo", "Cabelo", "Cabeca", HAIR)
EDGE = [(0, 944), (45, 938), (66, 900), (78, 872), (112, 866), (130, 830), (150, 806), (180, 798)]
N, R = 30, 9; base = len(hair.v)
for r in range(R + 1):
    for i in range(N):
        d = i * 360 / N; d = d - 360 if d > 180 else d; low = smooth(EDGE, abs(d)); s = min(r / (R - 1), 1)
        p = on_head(d, low + (998 - low) * math.cos(s * math.pi / 2) ** 0.8, 13 if r < R else -3); hair.v.append(p); hair.w.append(H); hair.c.append(p)
tone = lambda s: ((HAIR[0] + 19) / 256, 1 - (HAIR[1] + 1 + 24 * s) / 256)
for r in range(R):
    for i in range(N): j = (i + 1) % N; hair.f.append(([base + r * N + i, base + r * N + j, base + (r + 1) * N + j, base + (r + 1) * N + i], [tone(r / R), tone(r / R), tone((r + 1) / R), tone((r + 1) / R)]))
hair.v.append(Vector((0, 4, 1012))); hair.w.append(H); hair.c.append(Vector((0, 4, 1012)))
for i in range(N): hair.f.append(([base + (i + 1) % N, base + i, len(hair.v) - 1], [tone(0)] * 3))
import random
LUCK = random.Random(5)
hair.tone, hair.thin = [(.80, .5)] * len(hair.v), [1.0] * len(hair.v)
def lock(points, wide, thick=8, n=7, deep=0.0):
    """Mecha: passa por pontos (graus, altura, distancia da pele) e afina ate a ponta. deep = quao escondida ela esta (0 por cima, 1 por baixo)."""
    path = [on_head(*p) for p in spline(points, n)]; rings, thin_ = [], []
    for i, p in enumerate(path):
        t = i / (n - 1); way = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); out = Vector((p.x, p.y - 4, (p.z - 880) * 0.6)); out = (out - way * out.dot(way)).normalized()
        body = min(.5 + t * 1.6, 1) * (1 - max((t - .34) / .66, 0) ** 1.22); w = max(wide * body, .15); thin_.append((.22 + .78 * min(body * 1.5, 1)) * min(.15 + t * 2.2, 1))
        rings.append((p, way.cross(out) * w, out * max(thick * (.25 + .75 * body) * min(body * 3, 1) * min(.35 + t * 1.3, 1), .15), 1.7, {"head": 1 - 0.85 * t ** 1.4, "cabelo": 0.85 * t ** 1.4} if t > 0.02 else H))
    first = len(hair.v); u = LUCK.uniform(0, 14); hair.loft(rings, 4, uv=(HAIR[0] + u, HAIR[1], 24, HAIR[3])); tint = LUCK.uniform(1.02, 1.20) - .28 * deep
    hair.tone += [(tint, 0)] * (len(hair.v) - first); hair.thin += [k for k in thin_ for _ in range(4)] + [thin_[0], thin_[-1]]
def tress(a, b, low, out, wide, deep=0.0, bend=0.0, high=1004, split=.6):
    """Mecha com a sua mecha menor: sai do alto em a graus e termina em b graus, na altura low, afastada out da pele."""
    a, b, low, out = a + LUCK.uniform(-3, 3), b + LUCK.uniform(-5, 5), low + LUCK.uniform(-9, 9), out * LUCK.uniform(.8, 1.2); m = (a + b) / 2 + bend; base = 7 + 8 * (1 - deep)
    path = [(a, high, base * 1.1), (a + (m - a) * .7, high - (high - low) * .26, base + 9), (m + (b - m) * .4, high - (high - low) * .66, base + 3 + max(out - 14, 0) * .22), (b, low, out)]; lock(path, wide, deep=deep)
    if LUCK.random() < split:
        s = LUCK.choice((-1, 1)); d = LUCK.uniform(6, 11) * s; r = LUCK.uniform(-2, 16); lock([(p + d * k, z - r * k, o + 1 + k * 2) for (p, z, o), k in zip(path, (.3, .6, .9, 1.4))], wide * .5, 6, 6, deep)
# nuca
for d in range(144, 220, 12): tress(d, d + (180 - d) * .05, 786, 17, 19, .8)
# atras: tres camadas de pontas que saem para fora, cada uma para o seu lado
for d in (102, 124, 147, 170, 192, 214, 237, 259): tress(d, d + (d - 180) * .10, 832, 33, 23, .55)
for d in (92, 118, 143, 168, 194, 219, 244, 268): tress(d, d + LUCK.uniform(-9, 9), 876, 37, 25, .25)
for d in (84, 114, 146, 180, 212, 246, 276): tress(d, d + LUCK.uniform(-10, 10), 928, 36, 25, .0)
# lados: costeleta na frente da orelha, e as mechas que cobrem o alto dela
for s in (1, -1):
    tress(s * 58, s * 77, 822, 5, 13, .4, split=0); tress(s * 52, s * 70, 852, 9, 15, .2); tress(s * 72, s * 96, 868, 24, 20, .35); tress(s * 80, s * 112, 850, 32, 19, .4); tress(s * 66, s * 86, 858, 12, 18, .5)
# franja: nasce na risca, do lado esquerdo dele, e cai em pontas desiguais
for a, b, low, w in ((4, -70, 874, 18), (7, -55, 893, 17), (10, -41, 882, 17), (13, -27, 897, 16), (16, -12, 886, 15), (19, 3, 897, 15), (23, 20, 890, 16), (27, 36, 900, 17), (30, 52, 884, 17), (33, 69, 872, 17)): tress(a, b, low, 12, w, .12, bend=(b - a) * .10)
for a, b, low, w in ((2, -62, 928, 21), (8, -28, 934, 20), (18, 8, 938, 18), (28, 44, 930, 21), (36, 74, 930, 20)): tress(a, b, low, 24, w, .0, bend=(b - a) * .12)
# redemoinho: cobre o alto e deixa poucos fios finos escaparem
for i in range(13): tress(150 + i * 27.7, 176 + i * 27.7, 962, 20, 24, .0, bend=-6, high=1009, split=0)
for path in ([(20, 998, 4), (0, 1000, 12), (-16, 992, 22), (-26, 972, 34)], [(140, 998, 4), (158, 1000, 13), (170, 994, 26), (178, 976, 42)], [(28, 998, 4), (44, 1000, 12), (56, 990, 24), (64, 968, 37)]): lock(path, 3.2, 2.6)

clothes = [tunic, skirt, belt, lamp, hair]
for p in (sleeve, pants, boot, shoe): clothes += [p, p.mirrored()]
