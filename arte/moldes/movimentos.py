"""Movimentos proprios do Gehena, por contas: o corpo e posto quadro a quadro e as pernas acham sozinhas o joelho para o pe ficar no chao.
Eixos do corpo: X para o lado esquerdo dele, -Y para a frente, Z para cima. Girar em X positivo inclina para a frente. Rodado por corpo.py."""
FPS = bpy.context.scene.render.fps
LEGK = U["upperleg.l"][2] / 424; ARMK = (LU + LF) / 257; OLD = Vector((.187, .0175, 1.2845)); MOUTH_AT = Vector((0, MM.HY - J["head"].y - 100 * MM.HS, MM.CHIN - J["head"].z + 46 * MM.HS))
REST = {b.name: b.head_local.copy() for b in rig.data.bones}; UP = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
ORDER = [b.name for b in rig.data.bones]
AX = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}
def turns(*t):
    e = Quaternion()
    for axis, deg in t: e = Quaternion(AX[axis], math.radians(deg)) @ e
    return e
def frame3(along, pole):
    d = along.normalized(); h = pole.cross(d).normalized(); return Matrix((d, h, d.cross(h))).transposed()
class Pose:
    """Giros de cada osso nos eixos do corpo, a partir do repouso (bracos abertos)."""
    def __init__(self): self.e, self.at = {}, Vector()
    def set(self, bone, *t): self.e[bone] = t[0] if isinstance(t[0], Quaternion) else turns(*t)
    def world(self, bone):
        """Giro total e lugar da cabeca do osso."""
        up = UP[bone]
        if up is None: return self.e.get(bone, Quaternion()), REST[bone].copy()
        q, p = self.world(up); at = p + q @ (REST[bone] - REST[up])
        if bone == "hips": at = at + self.at * LEGK
        return q @ self.e.get(bone, Quaternion()), at
    def reach(self, first, second, last, target, pole, rest_pole, end):
        """Dois ossos ate o alvo, dobrando para o lado do polo; o ultimo fica com o giro dado."""
        q, _ = self.world(UP[first]); _, a = self.world(first); u, l = REST[second] - REST[first], REST[last] - REST[second]
        way = target - a; L = min(max(way.length, 0.05), (u.length + l.length) * 0.997); d = way.normalized(); p = (pole - d * pole.dot(d)).normalized()
        k = (u.length ** 2 - l.length ** 2 + L * L) / (2 * L); mid = a + d * k + p * math.sqrt(max(u.length ** 2 - k * k, 0)); tip = a + d * L
        h = p
        def turn(rest, now): return (frame3(now, h) @ frame3(rest, rest_pole).transposed()).to_quaternion()
        one, two = turn(u, mid - a), turn(l, tip - mid)
        self.e[first] = q.inverted() @ one; self.e[second] = one.inverted() @ two
        if end is not None: self.e[last] = two.inverted() @ end
    def foot(self, side, x, y, pitch=0.0, out=0.0, lift=0.0, knee=0.0):
        """Pe pisado em (x, y) metros do lugar de repouso. pitch > 0 levanta o calcanhar, < 0 a ponta."""
        x, y, lift = x * LEGK, y * LEGK, lift * LEGK; s = 1 if side == "l" else -1; rest = REST["foot." + side]; ball = Vector((0, REST["toes." + side].y - 0.02, 0)); heel = Vector((0, rest.y + 0.035, 0))
        pivot = ball if pitch > 0 else heel; q = turns(("X", pitch)); r = pivot + q @ (Vector((0, rest.y, rest.z)) - pivot); yaw = turns(("Z", s * out))
        r = yaw @ (r - Vector((0, rest.y, 0))); target = Vector((rest.x + s * x, rest.y + y, lift)) + r
        self.reach("upperleg." + side, "lowerleg." + side, "foot." + side, target, turns(("Z", s * (out * 0.8 + knee))) @ Vector((0, -1, 0)), Vector((0, -1, 0)), yaw @ q)
        self.set("toes." + side, ("X", -max(pitch, 0) * 0.7))
    def arm(self, side, down, swing=0.0, elbow=15.0, twist=0.0, inward=0.0):
        """down: 0 aberto, 90 colado; swing > 0 para tras; elbow: dobra; twist: antebraco; inward: cruza na frente do corpo."""
        s = 1 if side == "l" else -1
        self.set("upperarm." + side, ("X", twist * 0.3), ("Y", s * down), ("X", swing), ("Z", -s * inward)); self.set("lowerarm." + side, ("X", 0), ("Z", -s * elbow)); self.set("wrist." + side, ("X", twist * 0.7))
def bake(name, seconds, pose_at, loop=True, step=1):
    a = bpy.data.actions.new(name); a.use_fake_user = True; use(a); last = round(seconds * FPS); prev = {}
    for f in sorted(set(list(range(0, last, step)) + [last])):
        t = f / last; p = pose_at(0.0 if loop and f == last else t)
        for b in ORDER:
            if b.startswith(("dedos", "pontas", "polegar")): continue
            r = rig.data.bones[b].matrix_local.to_3x3().to_quaternion(); q = r.inverted() @ p.e.get(b, Quaternion()) @ r
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q; pb = rig.pose.bones[b]; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
            if b == "hips": pb.location = r.inverted() @ (p.at * LEGK); pb.keyframe_insert("location", frame=f)
    return a
def cycle(keys, t):
    """Curva suave e fechada que passa pelos pontos (instante, valores...)."""
    t %= 1; n = len(keys); i = max(k for k in range(n) if keys[k][0] <= t + 1e-9)
    def g(j): c = j // n; k = keys[j % n]; return (k[0] + c, *k[1:])
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); w = c[0] - b[0]; u = (t - b[0]) / w; out = []
    for k in range(1, len(b)):
        m0, m1 = (c[k] - a[k]) / (c[0] - a[0]) * w, (d[k] - b[k]) / (d[0] - b[0]) * w
        out.append((2 * u ** 3 - 3 * u * u + 1) * b[k] + (u ** 3 - 2 * u * u + u) * m0 + (3 * u * u - 2 * u ** 3) * c[k] + (u ** 3 - u * u) * m1)
    return out
def line(keys, t):
    """Vai de um valor ao outro com arranque e parada suaves."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return p + (q - p) * u
    return keys[-1][1]
TAU = 2 * math.pi
def aim(p, side, way, up=0.0):
    """Vira o punho para a arma apontar para "way". up = 1 poe os dedos para cima, de palma aberta."""
    s = 1 if side == "l" else -1; way = Vector(way).normalized(); two, _ = p.world("lowerarm." + side)
    f = (two @ Vector((s, 0, 0))).lerp(Vector((0, 0, 1)), up); f = f - way * f.dot(way)
    f = f.normalized() if f.length > 0.15 else (two @ Vector((0, 0, 1)) - way * (two @ Vector((0, 0, 1))).dot(way)).normalized()
    a, w = Vector((s, 0, 0)), Vector((0, -1, 0)); now = Matrix((way, f, way.cross(f))).transposed(); rest = Matrix((w, a, w.cross(a))).transposed()
    p.set("wrist." + side, two.inverted() @ (now @ rest.transposed()).to_quaternion())
def hold(p, side, at, way, pole=None, up=0.0):
    """Leva o punho ate "at" (metros, no mundo) com a arma apontando para "way"."""
    s = 1 if side == "l" else -1; old = Vector((s * OLD.x, OLD.y, OLD.z)); at = Vector((s * SX, SY, SZ)) * K + (Vector(at) - old) * ARMK
    p.reach("upperarm." + side, "lowerarm." + side, "wrist." + side, Vector(at), Vector(pole or (s * 0.8, 0.35, -0.7)), Vector((0, 1, 0)), None); aim(p, side, way, up)

# ------------------------------------------------------------ parado: peso numa perna, ombros soltos, respirando
def plant(p): p.foot("r", 0.004, 0.016, 0, 14); p.foot("l", 0.050, -0.066, 0, 20, knee=6)
def standing(sway=0.0, breath=0.0, shift=1.0, look=0.0, tilt=0.0, chest=0.0, nod=0.0, shrug=0.0, arms=True):
    p = Pose(); k = shift
    p.at = Vector((-0.030 * k + 0.008 * sway, 0.004, -0.022 - 0.006 * breath))
    p.set("hips", ("X", -2), ("Y", 6.0 * k + 1.2 * sway), ("Z", 7 * k)); p.set("spine", ("X", -2.5 + chest * 0.4), ("Y", -5.2 * k - 0.6 * sway), ("Z", -3 * k + look * 0.12))
    p.set("chest", ("X", 6.5 - 5.0 * breath + chest * 0.6), ("Y", -4.6 * k - 1.2 * sway), ("Z", -2 * k + look * 0.2)); p.set("head", ("X", -2 + 3.4 * breath + nod), ("Y", 5.6 * k + 2.0 * sway + tilt), ("Z", 1.5 * k + 4 * sway + look * 0.68))
    plant(p)
    if arms:
        p.arm("r", 74 - 3.2 * breath - shrug, 5 + 1.6 * sway, 17 + 3 * breath, 6); aim(p, "r", (-.16, -.84, -.52 + .03 * breath)); p.arm("l", 70 - 3.4 * breath - shrug, -1 - 2.0 * sway, 29 + 4 * breath, 12)
    return p
bake("parado", 4.0, lambda t: standing(math.sin(TAU * t), (1 - math.cos(2 * TAU * t)) / 2))

# ------------------------------------------------------------ depois de muito tempo parado
def yawn(t, cover=True):
    s = t * 3.8
    air = line([(0.15, 0), (1.35, 1), (1.9, 1), (2.5, -0.35), (3.1, 0), (3.8, 0)], s); hand = line([(0.35, 0), (1.45, 1), (2.15, 1), (2.95, 0)], s) if cover else 0
    shake = math.sin((s - 2.65) * 21) * line([(2.6, 0), (2.8, 1), (3.3, 0)], s) if 2.6 < s < 3.3 else 0
    p = standing(0, max(air, 0) * 0.6, 1 - 0.35 * max(air, 0), look=shake * 7, tilt=-5 * hand, chest=-13 * air, nod=-15 * air, shrug=-3 * air)
    p.at += Vector((0, 0, 0.012 * max(air, 0) - 0.010 * max(-air, 0))); plant(p)
    p.set("head", ("X", -2 + 2.0 * max(air, 0) - 15 * air), ("Y", 5.6 - 6 * hand), ("Z", 1.5 + shake * 7 - 5 * hand))
    p.arm("r", 74 - 20 * max(air, 0), 5 + 16 * max(air, 0), 17 - 6 * max(air, 0), 6); aim(p, "r", (-.30 - .2 * max(air, 0), -.78, -.52))                # o outro braco se estica para tras
    # Mao esquerda: sobe por fora e vem tapar a boca ja no fim, para a cara aparecer.
    free = {b: p.e[b].copy() for b in ("upperarm.l", "lowerarm.l", "wrist.l")}
    if hand > 0:
        q, at = p.world("head"); shut = line([(1.0, 0), (1.75, 1), (2.15, 1), (2.6, 0)], s)
        goal = at + q @ ((MOUTH_AT + Vector((60, -30, -84 + 14 * shut)) * HK) * K + Vector((0.05, -0.03, -0.075)) * (1 - shut))
        p.reach("upperarm.l", "lowerarm.l", "wrist.l", goal, Vector((1.0, 0.25, -0.75)), Vector((0, 1, 0)), None)
        two, _ = p.world("lowerarm.l")
        # Dedos para o lado direito dele e um pouco para cima, palma virada para o rosto.
        f = Vector((-0.86, 0.10, 0.42)).normalized(); n = Vector((0.05, 1, 0.1)); n = (n - f * n.dot(f)).normalized()          # n = para onde a palma olha
        want = Matrix((f, (-n).cross(f), -n)).transposed().to_quaternion()
        p.e["wrist.l"] = two.inverted() @ (q @ want)
        for b in free: p.e[b] = free[b].slerp(p.e[b] if free[b].dot(p.e[b]) >= 0 else -p.e[b], hand)
    return p
bake("bocejar", 3.8, yawn, loop=False)
bake("bocejar_ocupado", 3.8, lambda t: yawn(t, False), loop=False)      # escudo ou arco na mao esquerda
def around(t):
    s = t * 4.2; look = line([(0.1, 0), (0.75, 46), (1.55, 46), (2.45, -44), (3.25, -44), (4.0, 0)], s); w = line([(0.2, 1), (1.0, 1), (2.3, 0.1), (3.2, 0.1), (4.0, 1)], s)
    return standing(math.sin(TAU * t) * 0.5, (1 - math.cos(3 * TAU * t)) / 2, w, look=look, tilt=-look * 0.07, nod=line([(0.7, 0), (1.1, -5), (1.6, 0), (2.5, 0), (2.9, 4), (3.3, 0)], s))
bake("olhar", 4.2, around, loop=False)

# ------------------------------------------------------------ luta. A arma sai do punho; "way" e para onde ela aponta.
def path(keys, t):
    """Passa por todos os pontos (instante, valores...) sem parar neles."""
    n = len(keys)
    if t <= keys[0][0]: return keys[0][1:]
    if t >= keys[-1][0]: return keys[-1][1:]
    i = next(k for k in range(n - 1) if t <= keys[k + 1][0]); a, b, c, d = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, n - 1)]; w = c[0] - b[0]; u = (t - b[0]) / w; out = []
    for k in range(1, len(b)):
        m0 = (c[k] - a[k]) / (c[0] - a[0]) * w if i > 0 else 0; m1 = (d[k] - b[k]) / (d[0] - b[0]) * w if i + 2 < n else 0
        if (c[k] - b[k]) * (b[k] - a[k]) <= 0: m0 = 0
        if (d[k] - c[k]) * (c[k] - b[k]) <= 0: m1 = 0
        out.append((2 * u ** 3 - 3 * u * u + 1) * b[k] + (u ** 3 - 2 * u * u + u) * m0 + (3 * u * u - 2 * u ** 3) * c[k] + (u ** 3 - u * u) * m1)
    return out
# Uma pose de luta em numeros: quadril (x, y, z), giro do quadril, giro do peito, inclinacao, tombo; mao direita e arma; mao esquerda e arma; calcanhar de tras
BASE = (0, 0, -.070, -20, 6, 14, 0, -.23, -.19, 1.04, -.10, -.66, .72, .17, -.27, 1.08, -.5, -.3, .8, 8)
def fighter(v, head=0.0, front=-0.15, back=0.13, palm=0.0):
    x, y, z, hip, chest, lean, tip, rx, ry, rz, rwx, rwy, rwz, lx, ly, lz, lwx, lwy, lwz, heel = v; p = Pose(); p.at = Vector((x, y, z))
    p.set("hips", ("X", lean * 0.35), ("Y", tip * 0.3), ("Z", hip)); p.set("spine", ("X", lean * 0.3), ("Y", tip * 0.3), ("Z", chest * 0.45)); p.set("chest", ("X", lean * 0.35), ("Y", tip * 0.4), ("Z", chest * 0.55))
    p.set("head", ("X", -lean * 0.85 + head), ("Y", -tip * 0.6), ("Z", -(hip + chest) * 0.85))
    p.foot("l", 0.045, front, 0, 6, knee=2); p.foot("r", 0.055, back, max(heel, 0), 38 - max(heel - 8, 0) * 0.5)
    hold(p, "r", (rx, ry, rz), (rwx, rwy, rwz)); hold(p, "l", (lx, ly, lz), (lwx, lwy, lwz), up=palm); return p
def move(**k):
    names = "x y z hip chest lean tip rx ry rz rwx rwy rwz lx ly lz lwx lwy lwz heel".split(); return tuple(k.get(n, b) for n, b in zip(names, BASE))
def ready(t):
    b = (1 - math.cos(TAU * t)) / 2; w = math.sin(TAU * t)
    return fighter(move(x=.005 * w, z=-.066 - .018 * b, chest=6 + 1.5 * w, lean=14 + 1.5 * b, ry=-.20 - .008 * w, rz=1.045 - .024 * b, ly=-.27 + .008 * w, lz=1.085 - .026 * b))
bake("parado_armado", 1.1, ready)
def act(name, seconds, keys, palm=((0, 0),), **how): bake(name, seconds, lambda t: fighter(path(keys, t * seconds), palm=line(palm, t * seconds), **how), loop=False)
# Golpe na diagonal: arma atras do ombro, corta cruzando o corpo. Encosta em 0,36 s.
act("golpe", 0.85, [(0, *BASE),
    (.24, *move(y=.035, z=-.055, hip=-36, chest=-30, lean=4, tip=-5, rx=-.38, ry=.06, rz=1.42, rwx=-.35, rwy=.75, rwz=.6, lx=.14, ly=-.34, lz=1.16)),
    (.29, *move(y=.030, z=-.060, hip=-36, chest=-34, lean=4, tip=-6, rx=-.37, ry=.09, rz=1.44, rwx=-.25, rwy=.9, rwz=.4, lx=.15, ly=-.33, lz=1.16)),
    (.36, *move(y=-.070, z=-.100, hip=2, chest=12, lean=20, tip=3, rx=-.10, ry=-.44, rz=1.14, rwx=-.05, rwy=-1, rwz=.10, lx=.24, ly=-.10, lz=1.04, heel=26)),
    (.43, *move(y=-.085, z=-.110, hip=14, chest=34, lean=23, tip=6, rx=.20, ry=-.33, rz=.93, rwx=.92, rwy=-.35, rwz=-.30, lx=.30, ly=.04, lz=1.00, heel=36)),
    (.56, *move(y=-.080, z=-.105, hip=15, chest=37, lean=22, tip=6, rx=.22, ry=-.28, rz=.92, rwx=.90, rwy=.15, rwz=-.35, lx=.30, ly=.06, lz=1.00, heel=36)), (.85, *BASE)], back=.13)
# Golpe forte: de cima para baixo, com o corpo inteiro. Encosta em 0,40 s.
act("golpe_forte", 0.95, [(0, *BASE),
    (.26, *move(y=.030, z=-.030, hip=-26, chest=-14, lean=-9, rx=-.17, ry=.02, rz=1.70, rwx=.05, rwy=.75, rwz=.65, lx=.12, ly=-.30, lz=1.32, heel=4)),
    (.32, *move(y=.025, z=-.028, hip=-26, chest=-15, lean=-11, rx=-.16, ry=.05, rz=1.71, rwx=.05, rwy=.95, rwz=.3, lx=.12, ly=-.31, lz=1.33, heel=4)),
    (.40, *move(y=-.095, z=-.130, hip=-2, chest=8, lean=27, rx=-.07, ry=-.47, rz=1.06, rwx=0, rwy=-1, rwz=0, lx=.22, ly=-.05, lz=.98, heel=32)),
    (.47, *move(y=-.105, z=-.165, hip=2, chest=12, lean=36, rx=-.04, ry=-.42, rz=.80, rwx=.05, rwy=-.85, rwz=-.5, lx=.27, ly=.06, lz=.96, heel=40)),
    (.62, *move(y=-.100, z=-.155, hip=2, chest=12, lean=34, rx=-.04, ry=-.41, rz=.81, rwx=.05, rwy=-.85, rwz=-.48, lx=.27, ly=.06, lz=.97, heel=38)), (.95, *BASE)])
# Conjurar: arma em pe diante do corpo, a mao livre junta a forca em circulos.
def chant(t):
    c, s = math.cos(TAU * t), math.sin(TAU * t)
    return fighter(move(z=-.045 + .010 * s, hip=-12, chest=4 + 2 * c, lean=5 + 2 * s, rx=-.19, ry=-.30, rz=1.27 + .014 * s, rwx=.06 * c, rwy=-.12, rwz=1, lx=.17 + .05 * c, ly=-.37 - .03 * s, lz=1.19 + .06 * s, lwx=-.2, lwy=-.15 + .2 * s, lwz=1, heel=10), head=7)
bake("conjurar", 1.4, chant)
CHANT = move(z=-.045, hip=-12, chest=5, lean=5, rx=-.19, ry=-.30, rz=1.27, rwx=.05, rwy=-.12, rwz=1, lx=.20, ly=-.37, lz=1.19, lwx=-.2, lwy=-.15, lwz=1, heel=10)
# Soltar a magia: empurra tudo para a frente. Sai em 0,24 s.
act("lancar", 0.85, [(0, *CHANT),
    (.15, *move(y=.030, z=-.060, hip=-24, chest=-14, lean=-3, rx=-.25, ry=-.12, rz=1.34, rwx=-.1, rwy=.25, rwz=1, lx=.20, ly=-.20, lz=1.24, lwx=-.1, lwy=.1, lwz=1)),
    (.24, *move(y=-.080, z=-.095, hip=2, chest=8, lean=19, rx=-.13, ry=-.46, rz=1.27, rwx=.05, rwy=-.45, rwz=.9, lx=.10, ly=-.50, lz=1.24, lwx=-1, lwy=0, lwz=.05, heel=30)),
    (.46, *move(y=-.082, z=-.092, hip=3, chest=9, lean=18, rx=-.13, ry=-.45, rz=1.28, rwx=.05, rwy=-.40, rwz=.9, lx=.10, ly=-.49, lz=1.25, lwx=-1, lwy=0, lwz=.05, heel=30)), (.85, *BASE)], palm=((.08, 0), (.22, .95), (.48, .95), (.75, 0)))
# Atirar: de lado, puxa ate o rosto e solta. Sai em 0,30 s.
AIM = dict(z=-.055, hip=-46, chest=-20, lean=2, lx=.04, ly=-.50, lz=1.33, lwx=0, lwy=0, lwz=1, rwx=0, rwy=.1, rwz=1, heel=0)
act("atirar", 0.85, [(0, *BASE), (.17, *move(**AIM, rx=-.02, ry=-.30, rz=1.33)), (.29, *move(**AIM, rx=-.10, ry=-.06, rz=1.36)), (.35, *move(**{**AIM, "chest": -26}, rx=-.24, ry=.10, rz=1.36)), (.55, *move(**{**AIM, "chest": -25}, rx=-.25, ry=.10, rz=1.33)), (.85, *BASE)])
# Apanhar: o tronco dobra para tras, a cabeca vai depois, os joelhos seguram.
act("apanhar", 0.42, [(0, *BASE), (.07, *move(y=.075, z=-.095, hip=-10, chest=-16, lean=-15, tip=7, rx=-.36, ry=-.08, rz=1.06, rwx=-.4, rwy=-.7, rwz=.4, lx=.35, ly=-.16, lz=1.12)), (.17, *move(y=.070, z=-.110, hip=-12, chest=-10, lean=-6, tip=5, rx=-.32, ry=-.12, rz=1.02, lx=.30, ly=-.20, lz=1.08)), (.42, *BASE)], head=-6)

# ------------------------------------------------------------ andar e correr
STEP = [(0, -.225, 0, -20), (.08, -.165, 0, -3), (.2, -.075, 0, 0), (.4, .075, 0, 3), (.5, .15, 0, 16), (.6, .225, .004, 38), (.7, .16, .045, 46), (.8, -.03, .055, 22), (.9, -.20, .035, -12)]
def walk(t):
    p = Pose(); c = math.cos(TAU * t); q = math.cos(TAU * (t + 0.04)); up = -math.cos(2 * TAU * (t - 0.02))
    p.at = Vector((0.016 * math.sin(TAU * t), 0, -0.034 + 0.014 * up))
    p.set("hips", ("X", 2.5), ("Y", 3.2 * math.sin(TAU * t) * -1), ("Z", -8 * c)); p.set("spine", ("X", 1), ("Y", 2.4 * math.sin(TAU * t)), ("Z", 7 * c)); p.set("chest", ("X", 2 - 1.5 * up), ("Y", 1.4 * math.sin(TAU * t)), ("Z", 9 * q))
    p.set("head", ("X", -3 + 1.8 * up), ("Y", -1.2 * math.sin(TAU * t)), ("Z", -7.5 * q))
    for side, off, s in (("l", 0, 1), ("r", 0.5, -1)):
        y, lift, pitch = cycle(STEP, t + off); p.foot(side, -0.018, y, pitch, 7, max(lift, 0))
        k = math.cos(TAU * (t + off - 0.03)); e = math.cos(TAU * (t + off - 0.10)); p.arm(side, 75, 3 + 27 * k, 26 - 15 * e, 8, inward=max(-k, 0) * 9)
        if side == "r": aim(p, "r", (-.12, -.90, -.30 - .22 * k))
    return p
bake("andar", 0.80, walk)
STRIDE = [(0, -.20, 0, -6), (.05, -.095, 0, 0), (.14, .09, 0, 6), (.22, .26, 0, 26), (.29, .40, .012, 52), (.40, .43, .15, 82), (.52, .24, .25, 84), (.64, -.08, .22, 44), (.76, -.32, .16, 4), (.88, -.34, .06, -14)]
def run(t):
    p = Pose(); c = math.cos(TAU * (t - 0.02)); q = math.cos(TAU * (t + 0.02)); up = -math.cos(2 * TAU * (t - 0.10)); w = math.sin(TAU * t)
    p.at = Vector((0.010 * w, -0.01, -0.030 + 0.034 * up))
    p.set("hips", ("X", 12), ("Y", -3 * w), ("Z", -13 * c)); p.set("spine", ("X", 5), ("Y", 2 * w), ("Z", 11 * c)); p.set("chest", ("X", 5 - 2 * up), ("Y", 1.5 * w), ("Z", 15 * q)); p.set("head", ("X", -17 + 2.5 * up), ("Y", -1 * w), ("Z", -12 * q))
    for side, off, s in (("l", 0, 1), ("r", 0.5, -1)):
        y, lift, pitch = cycle(STRIDE, t + off); p.foot(side, -0.034, y, pitch, 4, max(lift, 0))
        k = math.cos(TAU * (t + off - 0.03)); e = math.cos(TAU * (t + off - 0.09)); p.arm(side, 70, -2 + 46 * k, 84 - 14 * e, 6, inward=12 + max(-k, 0) * 14)
    return p
bake("correr", 0.56, run)
