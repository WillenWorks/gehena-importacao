"""Ferramentas para montar cabelos: tudo em medidas da cabeca (735 = queixo, 1000 = topo; frente = -y; x positivo = lado esquerdo da pessoa).
Um cabelo e uma touca justa mais mechas. Mecha: caminho no espaco, largura e grossura, sempre afinando ate a ponta."""
import bpy, math, os, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path.insert(0, BODY)
import medidas_molde as MM, rosto_medidas as M
K = 1.75 / 1000; MID = Vector((0, 8, 872))                                     # centro da cabeca
STRIP = (124, 172, 126, 22)                                                     # lugar dos fios na pintura do corpo, de 256 x 256
def to_body(v): return Vector((v.x * MM.HS, v.y * MM.HS + MM.HY, MM.CHIN + (v.z - 735) * MM.HS)) * K
def from_body(v): v = v / K; return Vector((v.x / MM.HS, (v.y - MM.HY) / MM.HS, (v.z - MM.CHIN) / MM.HS + 735))
def soft(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
lerp = lambda a, b, t: a + (b - a) * t
def way(az, el): a, e = math.radians(az), math.radians(el); return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def _in(p):
    if p.z >= 1000: return False
    rx, cy, f, b, ef, eb = M.level(max(p.z, 735)); d, e = (f + cy, ef) if p.y < cy else (b - cy, eb); return abs(p.x / rx) ** e + abs((p.y - cy) / d) ** e < 1
_seen = {}
def radius(d):
    """Distancia do centro ate a pele do cranio, numa direcao. O rosto conta como cranio liso."""
    k = (round(d.x, 3), round(d.y, 3), round(d.z, 3))
    if k not in _seen:
        a, b = 20.0, 220.0
        for _ in range(18): m = (a + b) / 2; a, b = (m, b) if _in(MID + d * m) else (a, m)
        _seen[k] = a
    return _seen[k]
def on(az, el, out=0.0): d = way(az, el); return MID + d * (radius(d) + out)
def out_of(p): d = p - MID; return d.length - radius(d.normalized())
def spline(p, n):
    out = []; L = [0]
    for a, b in zip(p, p[1:]): L.append(L[-1] + max((b - a).length, 1e-3) ** .5)      # passo pelo tamanho do trecho: sem laco nem calombo
    for i in range(n):
        t = i / (n - 1) * L[-1]; k = next(k for k in range(len(p) - 1) if t <= L[k + 1] + 1e-9)
        p1, p2 = p[k], p[k + 1]; p0 = p[k - 1] if k else p1 * 2 - p2; p3 = p[k + 2] if k + 2 < len(p) else p2 * 2 - p1
        t0 = L[k - 1] if k else L[k] - (L[k + 1] - L[k]); t1, t2 = L[k], L[k + 1]; t3 = L[k + 2] if k + 2 < len(p) else t2 + (t2 - t1)
        a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0)); a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1)); a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
        b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0)); b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1)); out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    return out
def level_of(points, t):
    for (a, p), (b, q) in zip(points, points[1:]):
        if t <= b: return p + (q - p) * soft((t - a) / max(b - a, 1e-6))
    return points[-1][1]
FULL = [(0, .16), (.16, .78), (.42, 1), (.70, .78), (.89, .38), (1, .02)]         # mecha comum
BLUNT = [(0, .55), (.2, .9), (.6, 1), (.94, .96), (1, .70)]                      # ponta cortada
ROPE = [(0, .8), (.15, 1), (.8, .92), (.95, .6), (1, .1)]                         # cacho, trança fina
ARC = [(-1, -.30), (-.52, .42), (0, .72), (.52, .42), (1, -.30)]; ARC3 = [(-1, -.25), (0, .72), (1, -.25)]                                     # lamina: costas curvas, beirada fina
OPEN = [(0, .62), (.18, .94), (.5, 1), (1, .80)]; EVEN = [(0, .6), (.2, .95), (1, 1)]
SECTION = [(-1, 0), (-.62, .62), (-.12, .86), (.30, .98), (.70, .58), (1, 0), (.35, -.42), (-.35, -.42)]      # corte da mecha: quina fora do meio, por baixo quase reta
LEAN = [(-1, 0), (-.40, .78), (.40, .94), (1, 0), (0, -.40)]
ROUND = [(math.cos(a), math.sin(a)) for a in [math.pi - 2 * math.pi * i / 8 for i in range(8)]]
class Hair:
    """far = versao leve: menos aneis e menos lados."""
    def __init__(self, name, seed=1, far=False): self.name, self.far, self.luck = name, far, random.Random(seed); self.v, self.f, self.uv, self.tone, self.thin, self.w, self.mass, self.cloth = [], [], [], [], [], [], [], []; self.body = None; self.mat = []; self.extra = True
    def r(self, a, b): return self.luck.uniform(a, b)
    def tube(self, path, wide, thick, shape=FULL, tone=1.0, section=None, n=9, ups=None, bones=None, own=None, cloth=None, roll=0.0, clear=0.0, root=.80, column=None, span=None, sway=None):
        """Uma mecha pelo caminho: lamina curva e fina com os fios desenhados (fios.png). Com section, e um corpo fechado (trança, cacho, laco).
        bones(t, ponto) diz os pesos. own = quanto da luz e da propria mecha (o resto e da massa do cabelo)."""
        flat = section is None; tied = shape[-1][1] > .25 and shape is not BLUNT; own = (.16 if flat else .34) if own is None else min(own, .2) if flat else min(own, .5)
        if self.far: n = max(4, round(n * .55))
        path = spline(path, n) if len(path) != n or self.far else list(path); sec = section or (ARC3 if self.far or not self.extra else ARC)
        if self.far and section is ROUND: sec = [ROUND[i] for i in (0, 2, 4, 6)]
        if clear and self.body: path = [self.push(p, clear) for p in path]
        if flat:                                                               # nenhum fio e reto: cada mecha tem a sua ondinha
            q, amp = self.r(0, 6.28), wide * (.16 if sway is None else sway) * (.3 if tied or shape is BLUNT else 1)
            for i in range(1, n):
                t = i / (n - 1); go = (path[min(i + 1, n - 1)] - path[i - 1]).normalized(); path[i] = path[i] + go.cross(self.away(path[i])) * amp * (math.sin(q + t * 4.4) - math.sin(q)) * min(t * 2, 1) * (1 - t if tied else 1)
        if tied and flat and self.extra: thick *= .5
        m, base, up_ = len(sec), len(self.v), None; blunt = shape is BLUNT; col = column if column is not None else self.luck.choice((8, 9)) if blunt else self.luck.randrange(8); mirror = self.luck.random() < .5; v0, v1 = span or ((.02, .50) if tied else (.0, 1.0)); u0 = self.r(0, 1)
        for i, p in enumerate(path):
            t = i / (n - 1); go = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); up = ups(t, p) if ups else self.away(p); up = (up - go * up.dot(go)); up = up.normalized() if up.length > 1e-4 else up_ or Vector((0, 0, 1))
            if up_ and up.dot(up_) < 0 and not ups: up = up_ - go * up_.dot(go); up.normalize()
            up_ = up; side = go.cross(up); k = level_of(shape, t); a = math.radians(roll * t); side, up = side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a)
            if flat: k = level_of(OPEN if not blunt else EVEN, t) if not tied else level_of([(0, .10), (.10, .50), (.28, 1), (.6, 1.05), (1, shape[-1][1])], t) * 1.18               # quem afina a ponta e o desenho
            tn = tone * (lerp(root, 1.10, soft(t / .38)) - .14 * soft((t - .5) / .5))
            for x, y in sec:
                self.v.append(p + side * (x * wide * k * (1.08 if flat else 1)) + up * (y * thick * (.35 + .65 * k) * min(1, k * 3))); self.tone.append(tn * (.90 if y < 0 and not flat else 1)); self.thin.append(lerp(.25, 1, soft(k * 2.2)) * (.35 if t == 0 else 1) * (.62 if flat else .8)); self.w.append(bones(t, p) if bones else {"head": 1.0}); self.mass.append((self.away(p), own)); self.cloth.append(cloth)
        if cloth is not None: px = lambda i, j: (cloth[0] / 256, 1 - cloth[1] / 256)
        elif flat:
            wd, x0 = (96, col * 96) if col < 10 else (64, 960); px = lambda i, j: ((x0 + 3 + (wd - 6) * ((1 - sec[j][0]) / 2 if mirror else (sec[j][0] + 1) / 2)) / 1024, 1 - (2 + 764 * lerp(v0, v1, i / (n - 1))) / 1024)
        else: px = lambda i, j: (u0 + j * .016, 1 - (770 + 140 * i / (n - 1)) / 1024)
        for i in range(n - 1):
            for j in range(m - 1 if flat else m): q = (j + 1) % m; self.f.append((base + i * m + j, base + (i + 1) * m + j, base + (i + 1) * m + q, base + i * m + q)); self.uv.append((px(i, j), px(i + 1, j), px(i + 1, j + 1 if not flat else q), px(i, j + 1 if not flat else q))); self.mat.append(0 if cloth is None else 2)
        if not flat:
            for i, order in ((0, 1), (n - 1, -1)): self.f.append(tuple(base + i * m + j for j in range(m))[::order]); self.uv.append(tuple(px(i, j) for j in range(m))[::order]); self.mat.append(0 if cloth is None else 2)
        if flat and self.extra and not self.far and column is None:                 # mechas menores por cima e do lado: nenhuma igual a outra
            self.extra = False; fine = spline(path, 24)
            for q in range(3 if tied else 2 if not blunt else 1):
                s = self.r(.35, 1.0) * (1 if (q + self.luck.random()) % 1 < .5 else -1); a, b = self.r(.02, .30), 1; line = []; out = self.r(1.2, 3.2); wander = self.r(-.45, .45) * (0 if tied or blunt else 1)
                for j in range(6): t = lerp(a, b, j / 5); c = fine[min(int(t * 23), 23)]; go = (fine[min(int(t * 23) + 1, 23)] - fine[max(int(t * 23) - 1, 0)]).normalized(); u = self.away(c); line.append(c + go.cross(u) * wide * (s * (1 - .25 * t if not tied else 1 - .8 * t) + wander * t * t) + u * (out + (thick * .55 if abs(s) < .6 else 0)) + (go * wide * self.r(-.2, .5) if j == 5 and not tied and not blunt else Vector()))
                self.tube(line, wide * self.r(.30, .55), thick * .5, shape=shape if tied or blunt else FULL, tone=tone * self.r(.94, 1.12), n=max(6, round(n * .62)), bones=bones, own=own, root=root + .06, clear=clear, column=self.luck.randrange(8) if not blunt else 8, span=(v0, v1))
            if self.luck.random() < .30:
                s = self.r(-1, 1); a = self.r(.15, .45); w = self.r(-1.1, 1.1) * (0 if tied else 1); line = []
                for j in range(5): t = lerp(a, 1, j / 4); c = fine[min(int(t * 23), 23)]; go = (fine[min(int(t * 23) + 1, 23)] - fine[max(int(t * 23) - 1, 0)]).normalized(); u = self.away(c); line.append(c + go.cross(u) * wide * (s * (1 - .8 * t if tied else 1) + w * (j / 4) ** 2) + u * (2.5 + 3.5 * math.sin(math.pi * j / 4) + (3 * (j / 4) ** 2 if not tied else 0)))
                self.tube(line, wide * .34, 1.5, shape=FULL if not tied else shape, tone=tone * 1.06, n=6, bones=bones, own=.1, root=root + .1, column=10, span=(0, 1) if not tied else (0, .6))
            self.extra = True
    def away(self, p):
        """Para fora da massa: do centro da cabeca, e abaixo do queixo do eixo do pescoco."""
        z = max(p.z, 735); k = soft((812 - p.z) / 90); c = Vector((0, lerp(MID.y, 10, k), lerp(MID.z - 14, p.z, k))); d = p - c; return d.normalized() if d.length > 1e-3 else Vector((0, 0, 1))
    def push(self, p, clear):
        """Afasta o ponto do corpo e da roupa."""
        w = to_body(p); q, n, _, d = self.body.find_nearest(w, .30)
        if q is None: return p
        far = (w - q).dot(n) / (K * MM.HS)
        if far < clear and (d < .09 or far > 0): return from_body(q + n * clear * K * MM.HS)
        return p
    # ------------------------------------------------------------ pedacos prontos
    def cap(self, edge, out=5.0, tone=.80, cols=48, rows=8, jag=.35):
        """Touca: do alto ate a linha do cabelo, edge = [(graus a partir da frente, elevacao)]. top muda a altura em cada direcao."""
        if self.far: cols, rows, jag = 20, 8, 0
        base = len(self.v); out_ = out if callable(out) else lambda az, el: out
        def low(az): return level_of(edge, abs((az + 180) % 360 - 180))
        for r in range(rows + 1):
            for i in range(cols):
                az = 360 * i / cols; t = r / rows; e = lerp(89.5, low(az) - 1.5, t ** .9); o_ = out_(az, e) + ((5 if r < rows * .6 else 2.5) if self.far else 0); p = on(az, e, lerp(o_, 1.3, soft((t - .72) / .26))); self.v.append(p); self.tone.append(tone * lerp(1.0, 1.08, t)); self.thin.append(.7 if t < .7 else 0); self.w.append({"head": 1.0}); self.mass.append((self.away(p), .1)); self.cloth.append(None)
        for r in range(rows):
            for i in range(cols): j = (i + 1) % cols; s = lambda x, y: ((i + x) / cols, 1 - (769 + 254 * y / rows) / 1024); self.f.append((base + r * cols + i, base + r * cols + j, base + (r + 1) * cols + j, base + (r + 1) * cols + i)); self.uv.append((s(0, r), s(1, r), s(1, r + 1), s(0, r + 1))); self.mat.append(0)
        self.f.append(tuple(base + i for i in range(cols))[::-1]); self.uv.append(tuple((i / cols, 1 - 770 / 1024) for i in range(cols))[::-1]); self.mat.append(0)
    def lay(self, pts, wide, thick=8, **k):
        """Mecha deitada na cabeca: pontos (graus, elevacao, distancia da pele)."""
        self.tube([on(*p) for p in pts], wide, thick, **k)
    def ring(self, at, axis, rad, fat, cloth, squash=1.0, bones=None):
        """Laco ou elastico em volta de um maco de cabelo."""
        axis = axis.normalized(); a = axis.orthogonal().normalized(); b = axis.cross(a); n, m = (9, 4) if self.far else (14, 6); base = len(self.v)
        for i in range(n):
            t = 2 * math.pi * i / n; d = a * math.cos(t) + b * math.sin(t)
            for j in range(m): q = 2 * math.pi * j / m; o = d * math.cos(q) + axis * math.sin(q) * 1.5; self.v.append(at + d * rad + o * fat); self.tone.append(1); self.thin.append(.9); self.w.append(bones or {"head": 1.0}); self.mass.append((o, 1)); self.cloth.append(cloth)
        for i in range(n):
            for j in range(m): self.f.append((base + i * m + j, base + (i + 1) % n * m + j, base + (i + 1) % n * m + (j + 1) % m, base + i * m + (j + 1) % m)); self.uv.append(((cloth[0] / 256, 1 - cloth[1] / 256),) * 4); self.mat.append(2)
    def flat(self, i): return self.mat[i] == 0
    # ------------------------------------------------------------ vira objeto do Blender, com o mesmo desenho do corpo
    def make(self, rig, blockers):
        bm_v = [to_body(p) for p in self.v]; me = bpy.data.meshes.new(self.name); me.from_pydata([v[:] for v in bm_v], [], self.f); me.update()
        turn = [False] * len(self.f)
        for p in me.polygons:
            c = sum((self.mass[i][0] for i in p.vertices), Vector()); turn[p.index] = len(p.vertices) == 4 and p.normal.dot(c) < 0 and self.flat(p.index)
        if any(turn): self.f = [f[::-1] if t else f for f, t in zip(self.f, turn)]; self.uv = [u[::-1] if t else u for u, t in zip(self.uv, turn)]; bpy.data.meshes.remove(me); me = bpy.data.meshes.new(self.name); me.from_pydata([v[:] for v in bm_v], [], self.f); me.update()
        o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o); uv = me.uv_layers.new(name="UV"); i = 0
        for u in self.uv:
            for a in u: uv.data[i].uv = a; i += 1
        for p in me.polygons: p.use_smooth = True
        import tinta; [me.materials.append(x) for x in tinta.hair()]; me.polygons.foreach_set("material_index", self.mat); me.materials.append(bpy.data.materials["Corpo"]); me.materials.append(bpy.data.materials["Corpo linha"])
        ns = [v.normal.copy() for v in me.vertices]; me.normals_split_custom_set_from_vertices([(n * k + a * (1 - k)).normalized() for n, (a, k) in zip(ns, self.mass)])
        for i, w in enumerate(self.w):
            for b, x in w.items(): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], x, "REPLACE")
        tree = BVHTree.FromPolygons(bm_v + blockers[0], [*self.f, *[[i + len(bm_v) for i in f] for f in blockers[1]]]); rays = [Vector((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z)) for i in range(24) for z in [1 - (i + .5) / 24]]
        col = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT"); rest = me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); rest.data.foreach_set("vector", [x for v in bm_v for x in v]); far = .055
        for i, (v, n) in enumerate(zip(bm_v, ns)):
            q = Vector((0, 0, 1)).rotation_difference(n); hit = 0.0; at = v + n * .003
            for r in rays:
                d = tree.ray_cast(at, q @ r, far)[3]
                if d is not None: hit += r.z * (1 - d / far)
            ao = max(1 - hit / 12 * .75, .25); e = math.degrees(math.asin(max(min((from_body(v) - MID).normalized().z, 1), -1))); shine = math.exp(-((e - 47) / 12) ** 2) * (1 if self.cloth[i] is None else 0); col.data[i].color = (self.thin[i], ao, shine, min(self.tone[i] / 1.25, 1))
        vg = o.vertex_groups.new(name="contorno"); [vg.add([i], w, "REPLACE") for i, w in enumerate(self.thin)]
        o.parent = rig; mod = o.modifiers.new("Esqueleto", "ARMATURE"); mod.object = rig; s = o.modifiers.new("Contorno", "SOLIDIFY"); s.thickness = 2.7 * K; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1; s.vertex_group = "contorno"
        o["triangulos"] = sum(len(f) - 2 for f in self.f); return o
