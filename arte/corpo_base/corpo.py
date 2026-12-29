"""Constroi o corpo base do Gehena no Blender. Medidas: 1000 = altura total, tiradas da folha aprovada.
Uso: blender --background --python corpo.py -- <Knight.glb do KayKit> <pasta de saida>"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
GLB, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
K = 1.75 / 1000                      # altura no jogo: 1,75 m
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------ ferramentas
def spline(keys, n):
    """Passa por todas as medidas, com curva suave entre elas."""
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(keys) - 1); k = min(int(f), len(keys) - 2); t = f - k
        p = [keys[max(k - 1, 0)], keys[k], keys[k + 1], keys[min(k + 2, len(keys) - 1)]]
        out.append([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*p)])
    return out
def sup(v, n): return math.copysign(abs(v) ** (2 / n), v)

class Part:
    """Malha feita de aneis. Cada anel: centro, eixos A e B, expoente (2 = redondo, 4 = quase quadrado) e pesos dos ossos."""
    def __init__(self, name, uv, mat="Corpo"):
        self.name, self.uv, self.mat = name, uv, mat
        self.v, self.f, self.w, self.c = [], [], [], []      # c = centro do anel de cada ponto
    def loft(self, rings, seg, cap=(True, True), uv=None, vspan=(0, 1), flip=False):
        ux, uy, uw, uh = uv or self.uv
        base = len(self.v); n = len(rings)
        for c, a, b, e, w in rings:
            for i in range(seg):
                t = 2 * math.pi * i / seg
                self.v.append(Vector(c) + Vector(a) * sup(math.sin(t), e) - Vector(b) * sup(math.cos(t), e)); self.w.append(w); self.c.append(Vector(c))
        def at(r, i): return base + r * seg + i % seg
        def tex(r, i):
            s = vspan[0] + (vspan[1] - vspan[0]) * r / (n - 1)
            return ((ux + 0.4 + (uw - 0.8) * i / seg) / 256, 1 - (uy + 0.4 + (uh - 0.8) * s) / 256)
        for r in range(n - 1):
            for i in range(seg):
                self.f.append(([at(r, i), at(r, i + 1), at(r + 1, i + 1), at(r + 1, i)], [tex(r, i), tex(r, i + 1), tex(r + 1, i + 1), tex(r + 1, i)]))
        for end, r in ((0, 0), (1, n - 1)):
            if not cap[end]: continue
            c, _, _, _, w = rings[r]; self.v.append(Vector(c)); self.w.append(w); self.c.append(Vector(c)); m = len(self.v) - 1
            for i in range(seg):
                q = [at(r, i), at(r, i + 1), m]; t = [tex(r, i), tex(r, i + 1), tex(r, i + 0.5)]
                self.f.append((q, t))
    def group_is(self, name): return getattr(self, "group", None) == name
    def mirrored(self):
        p = Part(self.name.replace(".l", ".r"), self.uv, self.mat)
        p.v = [Vector((-a.x, a.y, a.z)) for a in self.v]; p.c = [Vector((-a.x, a.y, a.z)) for a in self.c]; p.f = [(q[::-1], t[::-1]) for q, t in self.f]
        p.w = [{k.replace(".l", ".r"): x for k, x in w.items()} for w in self.w]
        return p

def mix(a, b, t):
    t = min(max(t, 0), 1); return {a: 1 - t, b: t} if 0 < t < 1 else {a if t <= 0 else b: 1.0}
# A frente do corpo e -Y. "front" e "back" vem do perfil da folha.
def flat(z, x, rx, back, front, e, w): return ((x, -(front + back) / 2, z), (rx, 0, 0), (0, -(front - back) / 2, 0), e, w)
def table(keys, n, weight, x=None):
    return [flat(z, cx, rx, b, f, e, weight(z)) for z, cx, rx, b, f, e in spline(keys, n)]

SEG = 16
# ------------------------------------------------------------ cabeca
H = {"head": 1.0}
exec(compile(open(os.path.join(HERE, "rosto.py"), encoding="utf8").read(), "rosto.py", "exec"))

# Orelha: contorno de frente (a = para tras, b = para cima), presa na frente e aberta atras; o desenho de dentro vem da textura
EAR_AT, EAR_SIZE, EAR_LEAN, EAR_UV = (19, 838), (16.5, 29), 0.16, (175, 180, 28, 46)
EAR = [(-.42, .74), (-.05, .98), (.42, 1), (.82, .76), (1, .34), (.93, -.08), (.70, -.42), (.44, -.74), (.08, -1), (-.32, -.98), (-.54, -.70), (-.60, -.28), (-.62, .12), (-.58, .46)]
def side_of(y, z): rx, cy, f, b, ef, eb = M.level(z); d, e = (f + cy, ef) if y < cy else (b - cy, eb); return rx * max(1 - abs((y - cy) / d) ** e, 0) ** (1 / e)
ear = Part("Orelha.l", (0, 0, 1, 1))
def ear_ring(size, out, tex=None):
    """out = altura sobre a cabeca na beira da frente e na de tras."""
    first = len(ear.v)
    for a, b in EAR:
        a, b = a * size, b * size; y = EAR_AT[0] + a * EAR_SIZE[0] + b * EAR_SIZE[1] * EAR_LEAN; z = EAR_AT[1] + b * EAR_SIZE[1]; t = min(max((a + 0.6) / 1.6, 0), 1)
        ear.v.append(Vector((side_of(y, z) + out[0] + (out[1] - out[0]) * t, y, z))); ear.w.append(H); ear.c.append(Vector((90, 20, z)))
    s = tex or size; return first, [((EAR_UV[0] + a * s * EAR_UV[2]) / 256, 1 - (EAR_UV[1] - b * s * EAR_UV[3]) / 256) for a, b in EAR]
rows = [ear_ring(0.72, (-8, -8), 1.15), ear_ring(0.90, (-3, 6), 1.1), ear_ring(1.0, (2, 14)), ear_ring(0.90, (4.5, 18)), ear_ring(0.70, (5, 17)), ear_ring(0.45, (4.5, 13.5))]
for (p, s), (q, t) in zip(rows, rows[1:]):
    for i in range(len(EAR)): j = (i + 1) % len(EAR); ear.f.append(([p + i, p + j, q + j, q + i], [s[i], s[j], t[j], t[i]]))
p, s = rows[-1]; ear.f.append(([p + i for i in range(len(EAR))], list(s)))

# ------------------------------------------------------------ tronco
def spine(z): return mix("hips", "spine", (z - 400) / 70) if z < 520 else mix("spine", "chest", (z - 540) / 80)
neck = Part("Pescoco", (250, 100, 4, 4)); neck.loft([flat(z, 0, r, b, f, 2, mix("chest", "head", (z - 700) / 40)) for z, r, b, f in ((668, 66, -74, 44), (700, 54, -66, 36), (724, 48, -62, 32), (758, 44, -52, 34), (792, 40, -48, 30))], 12, (False, False))
shirt = Part("Camiseta", (120, 0, 120, 48))
shirt.loft(table([(722, 0, 58, -72, 34, 2.2), (712, 0, 80, -80, 45, 2.3), (694, 0, 101, -92, 58, 2.5), (664, 0, 111, -100, 70, 2.6), (614, 0, 113, -102, 78, 2.6), (557, 0, 111, -97, 80, 2.6), (505, 0, 112, -92, 84, 2.6), (474, 0, 119, -95, 89, 2.6), (456, 0, 117, -92, 86, 2.6), (458, 0, 100, -78, 72, 2.6)], 17, spine), 20, (False, True))
shorts = Part("Calcao", (120, 48, 120, 28))
shorts.loft(table([(472, 0, 104, -84, 78, 2.6), (440, 0, 113, -90, 80, 2.6), (400, 0, 124, -96, 80, 2.7), (360, 0, 130, -90, 74, 2.7), (330, 0, 126, -86, 68, 2.5), (314, 0, 92, -62, 48, 2.3)], 9, lambda z: {"hips": 1.0} if z > 380 else {"hips": 1.0}), 20)
def thigh(z): return mix("upperleg.l", "hips", (z - 325) / 60)
leg_cloth = Part("Calcao perna.l", (120, 64, 120, 24))
leg_cloth.loft(table([(388, 66, 60, -82, 66, 2.4), (350, 70, 64, -88, 72, 2.4), (310, 76, 66, -88, 69, 2.4), (272, 78, 67, -88, 67, 2.4), (268, 78, 55, -72, 54, 2.4)], 8, thigh), 14, (True, True))

# ------------------------------------------------------------ perna e pe
def shin(z): return mix("lowerleg.l", "upperleg.l", (z - 172) / 46) if z > 110 else mix("foot.l", "lowerleg.l", (z - 42) / 36)
leg = Part("Perna.l", (120, 88, 48, 56))
leg.loft(table([(320, 80, 46, -58, 44, 2.1), (250, 81, 45, -56, 40, 2.1), (212, 84, 43, -60, 36, 2.2), (190, 85, 42, -64, 30, 2.1), (165, 87, 44, -70, 24, 2), (130, 89, 38, -66, 19, 2), (95, 90, 32, -58, 13, 2), (62, 91, 32, -58, 14, 2), (40, 91, 34, -58, 18, 2)], 16, shin), 14)
foot = Part("Pe.l", (204, 88, 28, 24))
def toe(y): return mix("foot.l", "toes.l", (-y - 28) / 24)
foot.loft([((91 + max(-y, 0) * 0.10, y, zc), (rx, 0, 0), (0, 0, rz), 2.5, toe(y)) for y, zc, rx, rz in spline([(66, 26, 20, 20), (54, 31, 33, 31), (20, 34, 37, 34), (-20, 29, 41, 29), (-55, 21, 45, 21), (-82, 16, 41, 16), (-98, 13, 26, 11)], 11)], 12)

# ------------------------------------------------------------ braco e mao, abertos na horizontal, palma para baixo
Z = 676
def arm_w(x): return mix("chest", "upperarm.l", (x - 78) / 60) if x < 180 else mix("upperarm.l", "lowerarm.l", (x - 236) / 40) if x < 320 else mix("lowerarm.l", "wrist.l", (x - 362) / 24)
arm = Part("Braco.l", (246, 120, 8, 8))
arm.loft([((x, y, z), (0, -ry, 0), (0, 0, rz), 2.1, arm_w(x)) for x, y, z, ry, rz in spline([(62, 10, 664, 26, 22), (84, 10, 668, 36, 31), (112, 9, 675, 42, 38), (145, 8, 679, 42, 39), (175, 8, Z, 40, 38), (210, 7, Z, 37, 35), (248, 7, Z, 34, 33), (282, 6, Z, 37, 34), (320, 5, Z, 34, 30), (358, 4, Z, 28, 25), (386, 4, Z, 26, 23)], 16)], 12)
cuff = Part("Cava.l", (246, 134, 8, 8))          # barra da camiseta em volta do ombro
cuff.loft([((x, y, z), (0, -ry, 0), (0, 0, rz), 2.1, arm_w(x)) for x, y, z, ry, rz in ((60, 10, 660, 34, 28), (80, 10, 665, 39, 34), (95, 9.5, 669, 42.5, 37.5), (97, 9.5, 669, 36, 31))], 14, (False, False))
W = {"hand.l": 1.0}
# Mao de verdade: palma, quatro dedos e polegar. Dois ossos dobram os dedos: "dedos" (na palma) e "pontas" (no meio do dedo).
SKIN = (250, 100, 4, 4)
KNUCKLE, MIDDLE = 429, 452
hand = Part("Mao.l", SKIN)
hand.loft([((x, y, Z + z), (0, -ry, 0), (0, 0, rz), e, mix("wrist.l", "hand.l", (x - 372) / 26)) for x, y, z, ry, rz, e in
           spline([(366, 4, 0, 24, 21, 2.1), (382, 3, 0, 26, 20, 2.2), (400, 1, 1, 32, 19, 2.5), (418, 0, 1, 35, 17, 2.7), (432, 0, 0, 33, 14, 2.7), (438, 0, -1, 28, 9, 2.5)], 8)], 14)
def finger_w(x): return mix("hand.l", "dedos.l", (x - KNUCKLE + 7) / 14) if x < 441 else mix("dedos.l", "pontas.l", (x - MIDDLE + 6) / 12)
for y, size, r in ((-24.5, 45, 9.2), (-8, 50, 9.8), (8.5, 47, 9.4), (24, 38, 8.4)):
    k = size / 50
    hand.loft([((x, y * (1 + 0.0015 * (x - 420)), Z + z), (0, -rr, 0), (0, 0, rr * 1.05), 2.2, finger_w(x)) for x, z, rr in
               ((420, -1, r), (430, 0, r * 1.05), (430 + 11 * k, 0, r), (MIDDLE - 1, -0.5, r * 0.98), (MIDDLE + 7, -1, r * 0.98), (430 + 42 * k, -1.5, r * 0.9), (430 + 48 * k, -2, r * 0.55))], 8)
def thumb_w(x): return mix("hand.l", "polegar.l", (x - 394) / 14) if x < 416 else mix("polegar.l", "polegar_ponta.l", (x - 420) / 14)
hand.loft([((x, y, Z + z), (r * 0.72, r * 0.69, 0), (0, 0, r), 2.2, thumb_w(x)) for x, y, z, r in ((390, -12, -4, 13), (401, -27, -8, 13), (414, -40, -12, 11.5), (427, -49, -15, 10.5), (437, -54, -17, 9), (442, -56, -18, 5))], 8)

parts = [head, *face_parts, neck, shirt, shorts]
for p in (ear, leg_cloth, leg, foot, arm, cuff, hand): parts += [p, p.mirrored()]

# ------------------------------------------------------------ portes: mesmo esqueleto, mesmas animacoes, mesma textura
def bump(v, at, wide): return math.exp(-((v - at) / wide) ** 2)
def shape(kind, p, v, c):
    """Para onde vai o ponto v (do anel de centro c) neste porte."""
    n = p.name.split(".")[0]; d = v - c; z = v.z; side = math.copysign(1, v.x) if ".l" in p.name or ".r" in p.name else 0
    front = v.y < c.y
    if kind == "musculoso":
        if n == "Camiseta": return Vector((v.x * (1 + 0.24 * bump(z, 665, 85)), c.y + d.y * (1.02 + (0.20 if front else 0.16) * bump(z, 645, 60)), z))
        if n == "Pescoco": return c + Vector((d.x * 1.3, d.y * 1.15, d.z))
        if n in ("Braco", "Cava"): x = abs(v.x); s = 1.16 + 0.24 * bump(x, 185, 48) + 0.12 * bump(x, 292, 34) + 0.12 * bump(x, 120, 30); return c + Vector((d.x, d.y * s, d.z * s)) + Vector((20 * side, 0, 0))
        if n == "Mao": return c + d * 1.08 + Vector((20 * side, 0, 0))
        if n in ("Perna", "Calcao perna"): s = 1.10 + 0.12 * bump(z, 165, 34); return c + Vector((d.x * s, d.y * s, d.z)) + Vector((4 * side, 0, 0))
        if n == "Calcao": return c + Vector((d.x * 1.06, d.y * 1.05, d.z))
        if n == "Cabeca": return Vector((v.x * (1 + 0.07 * bump(z, 768, 26)), v.y, z))
    elif kind == "gordinho":
        if n == "Camiseta": b = bump(z, 520, 95); return Vector((v.x * (1.10 + 0.30 * b), c.y + d.y * (1.08 + (0.62 if front else 0.18) * b), z))
        if n == "Calcao": return c + Vector((d.x * 1.30, d.y * (1.42 if front else 1.18) if z > 380 else d.y * 1.22, d.z))
        if n == "Calcao perna": return c + Vector((d.x * 1.30, d.y * 1.24, d.z)) + Vector((14 * side, 0, 0))
        if n == "Perna": s = 1.26 if z > 90 else 1.12; return c + Vector((d.x * s, d.y * s, d.z)) + Vector((12 * side, 0, 0))
        if n == "Pe": return v + Vector((12 * side, 0, 0))
        if n == "Pescoco": return c + Vector((d.x * 1.35, d.y * 1.2, d.z))
        if n in ("Braco", "Cava"): s = 1.30 - 0.12 * min(max((abs(v.x) - 300) / 80, 0), 1); return c + Vector((d.x, d.y * s, d.z * s)) + Vector((10 * side, 0, 0))
        if n == "Mao": return c + d * 1.08 + Vector((10 * side, 0, 0))
        if n == "Cabeca": b = bump(z, 778, 32); return Vector((v.x * (1 + 0.20 * b), v.y + (6 * b if v.y > 0 else -3 * b), z))
    else:
        if n == "Camiseta": return Vector((v.x * (0.86 - 0.06 * bump(z, 540, 70)), c.y + d.y * 0.80, z))
        if n in ("Calcao", "Calcao perna"): return c + Vector((d.x * 0.86, d.y * 0.82, d.z)) - Vector((5 * side, 0, 0))
        if n == "Perna": return c + Vector((d.x * 0.76, d.y * 0.80, d.z)) - Vector((3 * side, 0, 0))
        if n == "Pescoco": return c + Vector((d.x * 0.80, d.y * 0.84, d.z))
        if n in ("Braco", "Cava"): return c + Vector((d.x, d.y * 0.72, d.z * 0.72)) - Vector((14 * side, 0, 0))
        if n == "Mao": return c + d * 0.94 - Vector((14 * side, 0, 0))
        if n == "Cabeca": return Vector((v.x * (1 - 0.09 * bump(z, 785, 30)), v.y, z))
    return v
# Corpo adulto: as medidas da folha (3,7 cabecas) passam para 4,2, com pernas maiores e ombros mais largos.
HEAD, ARM_UP, OUT_X = 0.885, 32, 9
ZMAP = [(0, 0), (62, 65), (195, 218), (335, 380), (465, 503), (676, 708), (735, 765), (800, 830)]
def lift(z):
    for (a, x), (b, y) in zip(ZMAP, ZMAP[1:]):
        if z <= b: return x + (y - x) * (z - a) / (b - a)
    return z + 30
def adult(name, v):
    n = name.split(".")[0]; side = math.copysign(1, v.x) if "." in name else 0
    if n in ("Cabeca", "Orelha"): return Vector((v.x * HEAD * 1.02, v.y * HEAD * 1.02, 765 + (v.z - 735) * HEAD))
    if n in ("Braco", "Cava", "Mao"): return Vector((v.x * 1.02 + OUT_X * side, v.y, v.z + ARM_UP))
    if n == "Camiseta": return Vector((v.x * (1 + 0.09 * bump(v.z, 680, 90)), v.y, lift(v.z)))
    return Vector((v.x, v.y, lift(v.z)))
exec(compile(open(os.path.join(HERE, "forma.py"), encoding="utf8").read(), "forma.py", "exec"))
BODIES = ("musculoso", "gordinho", "magrinho")
exec(compile(open(os.path.join(HERE, "aprendiz.py"), encoding="utf8").read(), "aprendiz.py", "exec"))
parts += clothes

# ------------------------------------------------------------ cena, esqueleto e animacoes
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
old = next(o for o in bpy.data.objects if o.type == "ARMATURE")
U = {"root": (0, 0, 0), "hips": (0, 0, 345), "spine": (0, 0, 440), "chest": (0, 0, 580), "head": (0, 6, 735), "upperarm.l": (118, 9, Z), "lowerarm.l": (256, 7, Z), "wrist.l": (378, 4, Z), "hand.l": (398, 3, Z), "handslot.l": (440, 0, Z - 21), "dedos.l": (KNUCKLE, 0, Z), "pontas.l": (MIDDLE, 0, Z - 1), "polegar.l": (401, -27, Z - 8), "polegar_ponta.l": (426, -48, Z - 15),
     "upperleg.l": (80, 6, 335), "lowerleg.l": (85, 10, 195), "foot.l": (91, 20, 62), "toes.l": (94, -40, 16)}
for k, (x, y, z) in U.items():
    U[k] = (x * 1.02 + OUT_X, y, z + ARM_UP) if k in ("upperarm.l", "lowerarm.l", "wrist.l", "hand.l", "handslot.l", "dedos.l", "pontas.l", "polegar.l", "polegar_ponta.l") else (x, y, lift(z))
    where = "arm" if k.startswith(("upperarm", "lowerarm", "wrist", "hand", "dedos", "pontas", "polegar")) else "leg" if k.endswith(".l") else "neck" if k == "head" else "body"
    U[k] = tuple(refine(where, Vector(U[k])))
U["root"] = (0, 0, 0)
EXTRA = {"cabelo": ("head", (0, 4, tall(985))), "lamparina": ("hips", tuple(refine("body", lamp.rigid))), "saia.l": ("upperleg.l", U["upperleg.l"]), "saia.r": ("upperleg.r", (-U["upperleg.l"][0], *U["upperleg.l"][1:]))}   # balancam sozinhos no jogo
for k in [k for k in U if k.endswith(".l")]: U[k[:-2] + ".r"] = (-U[k][0], *U[k][1:])
bpy.context.view_layer.objects.active = old; bpy.ops.object.mode_set(mode="EDIT")
rest = {b.name: (b.matrix.to_3x3().copy(), b.parent.name if b.parent else None, b.length) for b in old.data.edit_bones}
old_hip = old.data.edit_bones["upperleg.l"].head.z
bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects.new("Esqueleto", bpy.data.armatures.new("Esqueleto")); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for name in rest:
    if name not in U: continue
    m, parent, length = rest[name]; b = rig.data.edit_bones.new(name)
    b.head = (0, 0, 0); b.tail = (0, 0.1, 0)
    b.matrix = Matrix.Translation(Vector(U[name]) * K) @ m.to_4x4(); b.length = 0.08
    if parent: b.parent = rig.data.edit_bones[parent]
for side in "lr":                                   # ossos dos dedos, que o KayKit nao tem
    for name, parent in (("dedos.", "hand."), ("pontas.", "dedos."), ("polegar.", "hand."), ("polegar_ponta.", "polegar.")):
        b = rig.data.edit_bones.new(name + side); b.head = Vector(U[name + side]) * K; b.tail = b.head + Vector((0.04 if side == "l" else -0.04, 0, 0)); b.parent = rig.data.edit_bones[parent + side]
for name, (parent, at) in EXTRA.items():
    b = rig.data.edit_bones.new(name); b.head = Vector(at) * K; b.tail = b.head + Vector((0, 0, -0.06)); b.parent = rig.data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")

NAMES = {"Death_A": "cair", "Block": "defender", "Interact": "interagir", "Cheer": "vitoria", "Lie_StandUp": "levantar"}      # o resto e nosso: movimentos.py
scale = U["upperleg.l"][2] * K / old_hip
def curves(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags: yield bag
for a in list(bpy.data.actions):
    key = next((k for k in NAMES if a.name == k or a.name.startswith(k + "_Rig") or a.name == k + ".001"), None)
    if key is None: bpy.data.actions.remove(a); continue
    a.name = NAMES[key]; a.use_fake_user = True
    for bag in curves(a):
        for c in list(bag.fcurves):
            bone = c.data_path.split('"')[1] if '"' in c.data_path else ""
            if bone not in U or c.data_path.endswith("scale") or (c.data_path.endswith("location") and bone != "hips"): bag.fcurves.remove(c); continue
            if c.data_path.endswith("location"):
                for k in c.keyframe_points: k.co.y *= scale; k.handle_left.y *= scale; k.handle_right.y *= scale
for o in [o for o in bpy.data.objects if o != rig]: bpy.data.objects.remove(o, do_unlink=True)
for b in rig.pose.bones: b.rotation_mode = "QUATERNION"

# ------------------------------------------------------------ materiais
def toon(name, limit, line=False, soft_edge=.20):
    """O mesmo desenho do jogo (Pessoa.shader): tres tons de tinta com beirada de pincel, e a linha na cor escura do lugar."""
    img = bpy.data.images.get(name.lower() + ".png") or bpy.data.images.load(os.path.join(HERE, name.lower() + ".png")); brush = bpy.data.images.get("pincel.png") or bpy.data.images.load(os.path.join(HERE, "pincel.png")); brush.colorspace_settings.name = "Non-Color"
    for i in (img, brush):
        if not i.packed_file: i.pack()
    m = bpy.data.materials.new(name + (" linha" if line else "")); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    def node(kind, **k):
        n = N.new("ShaderNode" + kind)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def put(sock, v): L.new(v, sock) if hasattr(v, "node") else setattr(sock, "default_value", v)
    def calc(op, a, b=0.0, c=0.0): n = node("Math", operation=op); [put(s, v) for s, v in zip(n.inputs, (a, b, c))]; return n.outputs[0]
    def step(a, b, v): n = node("MapRange", interpolation_type="SMOOTHSTEP"); put(n.inputs[0], v); n.inputs[1].default_value, n.inputs[2].default_value = a, b; return n.outputs[0]
    def blend(a, b, t, mode="MIX"): n = node("Mix", data_type="RGBA", blend_type=mode); put(n.inputs[0], t); put(n.inputs[6], a); put(n.inputs[7], b); return n.outputs[2]
    t = node("TexImage"); t.image = img; paint = t.outputs[0]; out = node("OutputMaterial"); e = node("Emission"); L.new(e.outputs[0], out.inputs[0])
    if line: L.new(blend(blend(paint, (.20, .15, .14, 1), 1.0, "MULTIPLY"), (.030, .013, .011, 1), .5), e.inputs[0]); return m
    c = node("Attribute", attribute_name="Contorno"); rgb = node("SeparateColor"); L.new(c.outputs[0], rgb.inputs[0]); ao, warm, tone = rgb.outputs[1], rgb.outputs[2], c.outputs[3]
    at = node("Attribute", attribute_name="Repouso"); p = node("SeparateXYZ"); L.new(at.outputs[1], p.inputs[0]); uv = node("CombineXYZ"); deep = calc("MULTIPLY", p.outputs[1], -1.0)
    L.new(calc("MULTIPLY", calc("MULTIPLY_ADD", deep, .5, p.outputs[0]), 2.6), uv.inputs[0]); L.new(calc("MULTIPLY", calc("MULTIPLY_ADD", deep, .3, p.outputs[2]), 2.6), uv.inputs[1])
    b = node("TexImage"); b.image = brush; L.new(uv.outputs[0], b.inputs[0]); br = node("SeparateColor"); L.new(b.outputs[0], br.inputs[0])
    sun = node("CombineXYZ", name="Sol"); g = node("NewGeometry"); d = node("VectorMath", operation="DOT_PRODUCT"); L.new(g.outputs["Normal"], d.inputs[0]); L.new(sun.outputs[0], d.inputs[1])
    side = calc("SUBTRACT", calc("MULTIPLY_ADD", calc("SUBTRACT", br.outputs[0], .5), soft_edge, d.outputs["Value"]), calc("MULTIPLY", calc("SUBTRACT", 1.0, ao), .75))
    lit, half = step(limit + .16, limit + .30, side), step(limit - .10, limit - .02, side)
    paint = blend(paint, blend(paint, (.98, .70, .62, 1), 1.0, "MULTIPLY"), warm)
    shade = blend(blend((.40, .285, .27, 1), (.76, .60, .51, 1), half), (1, 1, 1, 1), lit); pen = calc("MULTIPLY", calc("SUBTRACT", .5, br.outputs[1]), calc("SUBTRACT", 1.0, lit))
    v = calc("MULTIPLY", calc("MULTIPLY_ADD", calc("SUBTRACT", br.outputs[2], .5), .16, tone), calc("SUBTRACT", 1.0, calc("MULTIPLY", pen, .22))); v = calc("MULTIPLY", v, calc("MULTIPLY_ADD", ao, .35, .65)); gray = node("CombineColor"); [L.new(calc("MULTIPLY", v, 1.0), gray.inputs[i]) for i in range(3)]
    L.new(blend(blend(paint, shade, 1.0, "MULTIPLY"), gray.outputs[0], 1.0, "MULTIPLY"), e.inputs[0]); return m
MAT = {"Corpo": toon("Corpo", 0.0), "Rosto": toon("Rosto", -0.16, soft_edge=.13)}; INK = {k: toon(k, 0, True) for k in MAT}

class As:
    def __init__(self, name): self.name = name
def place(p, v, c, kind=None): return anime(p, dressed(p, v, c, kind))
def dressed(p, v, c, kind=None):
    """Onde fica o ponto no corpo adulto, neste porte."""
    like = getattr(p, "like", None)
    if like is None: return adult(p.name, shape(kind, p, v, c) if kind else v)
    if kind is None: return v
    n = like + (p.name[-2:] if p.name[-2:] in (".l", ".r") else "")
    if p.rigid is not None: mid = Vector((0, 0, p.rigid.z)); return v + adult(n, shape(kind, As(n), young(like, p.rigid), young(like, mid))) - p.rigid
    return adult(n, shape(kind, As(n), young(like, v), young(like, c)))
def build(name, group):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UV"); weights = []
    for p in group:
        vs = [bm.verts.new(place(p, v, None) * K) for v in p.v]; weights += p.w
        for q, t in p.f:
            f = bm.faces.new([vs[i] for i in q]); f.smooth = True
            for l, c in zip(f.loops, t): l[uv].uv = c
    # Cada peca e fechada em si: normais para fora por peca.
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if group[0].group_is("Rosto"):                                # pecas abertas: sempre viradas para fora da cabeca
        mid = place(group[0], Vector((0, 0, 850)), None) * K
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - mid) < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(MAT[group[0].mat]); me.materials.append(INK[group[0].mat])
    for i, w in enumerate(weights):
        for bone, x in w.items(): (ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)).add([i], x, "REPLACE")
    ob.shape_key_add(name="normal")
    for kind in BODIES:
        key = ob.shape_key_add(name=kind); key.value = 0; i = 0
        for p in group:
            for v, c in zip(p.v, p.c): key.data[i].co = place(p, v, c, kind) * K; i += 1
    if group[0].group_is("Rosto"):
        for mood in MOODS:
            key = ob.shape_key_add(name=mood); key.value = 0; i = 0
            for p in group:
                for v in p.morph[mood]: key.data[i].co = place(p, v, None) * K; i += 1
        # Luz de anime: a sombra segue o volume simples da cabeca, com so um pouco do relevo
        real = [v.normal.copy() for v in me.vertices]; mid = place(group[0], Vector((0, 6, 858)), None) * K; soft = []
        for v, n in zip(me.vertices, real):
            d = v.co - mid; r = Vector((d.x / 1.0, d.y / 1.32, d.z / 1.9)).normalized(); soft.append((r * .8 + n * .2).normalized() if v.index < len(group[0].v) and group[0].ink[min(v.index, len(group[0].ink) - 1)] == 1 else r)
        me.normals_split_custom_set_from_vertices(soft)
    if group[0].group_is("Cabelo"):                               # as mechas recebem luz como uma massa so, com um pouco de cada uma
        mid = place(group[0], Vector((0, 8, 880)), None) * K; me.normals_split_custom_set_from_vertices([(v.normal * .32 + (v.co - mid).normalized() * .68).normalized() for v in me.vertices])
    ob.parent = rig; mod = ob.modifiers.new("Esqueleto", "ARMATURE"); mod.object = rig
    s = ob.modifiers.new("Contorno", "SOLIDIFY"); s.thickness = 2.7 * K; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1
    ink_of = [w for p in group for w in ((p.ink + [1.0] * (len(p.v) - len(p.ink)) if p.piece == "pele" else [0.0] * len(p.v)) if hasattr(p, "piece") else getattr(p, "thin", None) or [1.0] * len(p.v))]
    if min(ink_of) < 1:                                          # grossura do contorno por ponto: nada nas pecas do rosto e na beirada dos olhos e da boca
        vg = ob.vertex_groups.new(name="contorno"); s.vertex_group = "contorno"
        for i, w in enumerate(ink_of): vg.add([i], w, "REPLACE")
    paint = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT")
    warm = [warm_of(p, v) for p in group for v in p.v]; tone = [t for p in group for t in (getattr(p, "tone", None) or [(1.0, 0)] * len(p.v))]
    for i, w in enumerate(ink_of): paint.data[i].color = (w, 1, warm[i], tone[i][0] / 1.25)
    rest = me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); flat_ = [x for v in me.vertices for x in v.co]; rest.data.foreach_set("vector", flat_)
    ob["pele"] = len(group[0].v) if group[0].group_is("Rosto") else len(me.vertices)
    return ob
def warm_of(p, v):
    """Onde o sangue aparece na pele: orelha, cotovelo, dedos, joelho."""
    n = p.name.split(".")[0]; x = abs(v.x)
    if n == "Orelha": return .75
    if n == "Mao": return .15 + .6 * bump(x, 432, 16) + .5 * bump(x, 475, 14)
    if n == "Braco": return .5 * bump(x, 262, 22) * (1 if v.y > 6 else .3)
    if n == "Perna": return .55 * bump(v.z, 200, 22) * (1 if v.y < 0 else .3)
    return .5 if n == "Pe" and v.y < -70 else 0.0
GROUP = {"Cabeca": "Rosto", "Orelha": "Pele", "Pescoco": "Pele", "Braco": "Pele", "Mao": "Pele", "Perna": "Pernas", "Pe": "Pes"}
def group_of(p): return getattr(p, "group", None) or GROUP.get(p.name.split(".")[0], "RoupaDeBaixo")
obs = [build(g, [p for p in parts if group_of(p) == g]) for g in dict.fromkeys(map(group_of, parts))]
# Sombra de contato: quanto cada ponto esta cercado (debaixo do queixo, axila, dobra, entre mechas). O cabelo nao suja o rosto, porque e trocavel.
from mathutils.bvhtree import BVHTree
DRESSED, BARE = ("Rosto", "Pele", "Tunica", "Cinto", "Calca", "Botas", "Cabelo"), ("Rosto", "Pele", "RoupaDeBaixo", "Pernas", "Pes")
def tree(names):
    vs, fs = [], []
    for n in names:
        o = bpy.data.objects[n]; base = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[base + i for i in p.vertices] for p in o.data.polygons if max(p.vertices) < o["pele"]]
    return BVHTree.FromPolygons(vs, fs)
TREES = {True: tree(DRESSED), False: tree([n for n in DRESSED if n != "Cabelo"]), None: tree(BARE)}
RAYS = [Vector((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z)) for i in range(40) for z in [1 - (i + .5) / 40]]
for o in obs:
    bvh = TREES[None if o.name in ("RoupaDeBaixo", "Pernas", "Pes") else o.name == "Cabelo"]; far = .10 if o.name != "Cabelo" else .05; col = o.data.color_attributes["Contorno"]
    for i, v in enumerate(o.data.vertices):
        if i >= o["pele"]: continue
        q = Vector((0, 0, 1)).rotation_difference(v.normal); hit = 0.0; from_ = v.co + v.normal * .004
        for r in RAYS:
            d = bvh.ray_cast(from_, q @ r, far)[3]
            if d is not None: hit += r.z * (1 - d / far)
        c = col.data[i].color; c[1] = max(1 - hit / 20 * (1.5 if o.name != "Rosto" else 1.5 if v.normal.y > -.2 and v.normal.z < .2 else .35), 0); col.data[i].color = c
tri = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
print("TRIANGULOS", tri, {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs}, "OSSOS", len(rig.data.bones), "ACOES", sorted(a.name for a in bpy.data.actions))
# Bracos mais perto do corpo: as animacoes foram feitas para bonecos largos.
from mathutils import Quaternion
for name, deg in {"defender": 8, "interagir": 14}.items():
    for bag in curves(bpy.data.actions[name]):
        for side, s in (("l", 1), ("r", -1)):
            fc = sorted((c for c in bag.fcurves if c.data_path == f'pose.bones["upperarm.{side}"].rotation_quaternion'), key=lambda c: c.array_index)
            if len(fc) != 4: continue
            m = rig.data.bones["upperarm." + side].matrix_local.to_3x3().to_quaternion(); e = Quaternion((0, 1, 0), math.radians(deg * s)); local = m.inverted() @ e @ m
            for ks in zip(*(c.keyframe_points for c in fc)):
                q = local @ Quaternion([k.co.y for k in ks])
                for k, v in zip(ks, q): k.co.y = v; k.interpolation = "LINEAR"
# ------------------------------------------------------------ dedos em cada animacao, e a pose parada nossa
def world(bone, *turns):
    """Giro de um osso dito nos eixos do corpo: X para o lado esquerdo dele, Y para tras, Z para cima."""
    m = rig.data.bones[bone].matrix_local.to_3x3().to_quaternion(); e = Quaternion()
    for axis, deg in turns: e = Quaternion({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis], math.radians(deg)) @ e
    return m.inverted() @ e @ m
def key(bone, frame, q=None, up=None):
    b = rig.pose.bones[bone]
    if q is not None: b.rotation_quaternion = q; b.keyframe_insert("rotation_quaternion", frame=frame)
    if up is not None: b.location = (0, up * K, 0); b.keyframe_insert("location", frame=frame)
rig.animation_data_create()
def use(action):
    rig.animation_data.action = action
    if action.slots: rig.animation_data.action_slot = action.slots[0]
exec(compile(open(os.path.join(HERE, "movimentos.py"), encoding="utf8").read(), "movimentos.py", "exec"))
FIST, SOFT, OPEN, GRIP = (82, 96), (24, 30), (4, 6), (68, 84)
# Dedos por movimento: os dois lados, ou (esquerdo, direito). A direita quase sempre segura a arma.
HANDS = {"parado": (SOFT, GRIP), "andar": ((30, 38), GRIP), "correr": ((62, 78), FIST), "apanhar": ((40, 50), FIST), "cair": (18, 24), "conjurar": (OPEN, FIST), "lancar": (OPEN, FIST), "interagir": (10, 14), "levantar": (12, 16), "bocejar": ((12, 16), GRIP), "olhar": (SOFT, GRIP), "bocejar_ocupado": (GRIP, GRIP)}
def bend(name, side):
    h = HANDS.get(name, FIST); return h if not isinstance(h[0], tuple) else h[0 if side == "l" else 1]
for a in bpy.data.actions:
    use(a); first = int(a.frame_range[0])
    for side, s in (("l", 1), ("r", -1)): one, two = bend(a.name, side); key("dedos." + side, first, world("dedos." + side, ("Y", s * one))); key("pontas." + side, first, world("pontas." + side, ("Y", s * two)))
# Polegar: aberto em descanso, dobrado por cima dos dedos no punho.
def thumb(side, first, closed):
    s = 1 if side == "l" else -1; m = Vector((s, 1, 1))
    def turn(a, b): return (Vector(a) * m).rotation_difference(Vector(b) * m)
    one = Quaternion().slerp(turn((25, -21, -7), (17, -9, -27)), closed); both = Quaternion().slerp(turn((16, -8, -3), (6, 24, -9)), closed)
    for bone, e in (("polegar.", one), ("polegar_ponta.", one.inverted() @ both)):
        r = rig.data.bones[bone + side].matrix_local.to_3x3().to_quaternion(); key(bone + side, first, r.inverted() @ e @ r)
for a in bpy.data.actions:
    use(a)
    for side in "lr": thumb(side, int(a.frame_range[0]), min(max((bend(a.name, side)[0] - 12) / 62, 0), 1))
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = Quaternion(); b.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "corpo_base.blend"))
