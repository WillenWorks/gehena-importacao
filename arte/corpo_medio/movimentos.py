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
SMALL = {b for q in BONES.values() for b in q} | {b for b in HELPC}; REAL = {b.name: b.matrix_local.to_3x3().to_quaternion() for b in rig.data.bones}
class Pose:
    """Giros de cada osso nos eixos do corpo, a partir do repouso (bracos abertos)."""
    slide = 0.0                                                 # quanto a arma corre para a frente dentro da mao direita, em metros
    fold = 125                                                  # ate quanto o cotovelo dobra, em graus (puxar a corda pede um pouco mais)
    put = None                                                  # deslocamento do lugar da arma direita, em metros nos eixos do punho (a flecha, que segue os dedos)
    seat = (.5, .5)                                             # quanto a nadega acompanha a coxa, de cada lado
    def __init__(self): self.e, self.at = {}, Vector()
    def set(self, bone, *t): self.e[bone] = t[0] if isinstance(t[0], Quaternion) else turns(*t)
    def world(self, bone):
        """Giro total e lugar da cabeca do osso."""
        up = UP[bone]
        if up is None: return self.e.get(bone, Quaternion()), REST[bone].copy()
        q, p = self.world(up); at = p + q @ (REST[bone] - REST[up])
        if bone == "hips": at = at + self.at * LEGK
        return q @ self.e.get(bone, Quaternion()), at
    def reach(self, first, second, last, target, pole, rest_pole, end, full=.997):
        """Dois ossos ate o alvo, dobrando para o lado do polo; o ultimo fica com o giro dado."""
        q, _ = self.world(UP[first]); _, a = self.world(first); u, l = REST[second] - REST[first], REST[last] - REST[second]
        way = target - a; near = math.sqrt(u.length ** 2 + l.length ** 2 + 2 * u.length * l.length * math.cos(math.radians(self.fold))) if first.startswith("upperarm") else 0.05; L = min(max(way.length, near), (u.length + l.length) * full); d = way.normalized(); p = (pole - d * pole.dot(d)).normalized()
        k = (u.length ** 2 - l.length ** 2 + L * L) / (2 * L); mid = a + d * k + p * math.sqrt(max(u.length ** 2 - k * k, 0)); tip = a + d * L
        h = p
        def turn(rest, now): return (frame3(now, h) @ frame3(rest, rest_pole).transposed()).to_quaternion()
        one, two = turn(u, mid - a), turn(l, tip - mid)
        self.e[first] = q.inverted() @ one; self.e[second] = one.inverted() @ two
        if end is not None: self.e[last] = two.inverted() @ end
    def foot(self, side, x, y, pitch=0.0, out=0.0, lift=0.0, knee=0.0, toe=.7):
        """Pe pisado em (x, y) metros do lugar de repouso. pitch > 0 levanta o calcanhar, < 0 a ponta."""
        x, y, lift = x * LEGK, y * LEGK, lift * LEGK; s = 1 if side == "l" else -1; rest = REST["foot." + side]; ball = Vector((0, REST["toes." + side].y - 0.02, 0)); heel = Vector((0, rest.y + 0.035, 0))
        pivot = ball if pitch > 0 else heel; q = turns(("X", pitch)); r = pivot + q @ (Vector((0, rest.y, rest.z)) - pivot); yaw = turns(("Z", s * out))
        r = yaw @ (r - Vector((0, rest.y, 0))); target = Vector((rest.x + s * x, rest.y + y, lift)) + r
        self.reach("upperleg." + side, "lowerleg." + side, "foot." + side, target, turns(("Z", s * (out * 0.8 + knee))) @ Vector((0, -1, 0)), Vector((0, -1, 0)), yaw @ q)
        self.set("toes." + side, ("X", -max(pitch, 0) * toe))      # toe = 1: os dedos ficam deitados no chao enquanto o calcanhar sobe
    def arm(self, side, down, swing=0.0, elbow=15.0, twist=0.0, inward=0.0):
        """down: 0 aberto, 90 colado; swing > 0 para tras; elbow: dobra; twist: antebraco; inward: cruza na frente do corpo."""
        s = 1 if side == "l" else -1
        self.set("upperarm." + side, ("X", twist * 0.3), ("Y", s * down), ("X", swing), ("Z", -s * inward)); self.set("lowerarm." + side, ("X", 0), ("Z", -s * elbow)); self.set("wrist." + side, ("X", twist * 0.7)); self.e.pop("clavicula." + side, None); shoulder(self, side)
from respiracao import air
exec(compile(open(os.path.join(HERE, "braco.py"), encoding="utf8").read(), "braco.py", "exec"))
STEP_ = 2                                                       # o braco e resolvido 30 vezes por segundo e o meio e completado por curva
ONLY = globals().get("ONLY")                                    # so estes movimentos (None = todos), para refazer um sem refazer o resto
def bake(name, seconds, pose_at, loop=True):
    if ONLY is not None and name not in ONLY: return
    if name in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[name])
    a = bpy.data.actions.new(name); a.use_fake_user = True; slot = a.slots.new(id_type="OBJECT", name=rig.name); bag = a.layers.new("Base").strips.new(type="KEYFRAME").channelbag(slot, ensure=True); use(a)
    last = round(seconds * FPS); solved = sorted({*range(0, last, STEP_), last}); TRACK.clear(); LAST.clear()
    def pose(f): NOW["frame"] = f; NOW["count"] = {}; return pose_at(0.0 if loop and f == last else f / last)
    NOW["mode"] = "solve"                                       # primeiro acha os bracos quadro a quadro (volta que se repete: duas vezes, para o fim emendar no comeco)
    for turn in range(2 if loop else 1):
        for f in solved[:-1] if loop else solved: pose(f)
    smooth_tracks(solved, loop); NOW["mode"] = "play"; turn_, place_, prev, seat_, slid, puts = {}, [], {}, [], [], []
    for f in range(last + 1):
        p = pose(f); seat_.append(p.seat); slid.append(p.slide); puts.append(p.put)
        for s in "lr":                                          # o antebraco gira aos poucos, do cotovelo ate o punho; o punho so dobra
            q = p.e.get("wrist." + s, Quaternion()); q = Quaternion((q.w, q.x, 0, 0)).normalized() if abs(q.w) + abs(q.x) > .01 else Quaternion(); q = -q if q.w < 0 else q
            for b, k in (("torcao.", .36), ("torcao2.", .70), ("torcao3.", 1)): p.e[b + s] = Quaternion().slerp(q, k)
            q = p.e.get("upperarm." + s, Quaternion()); tw = Quaternion((q.w, q.x, 0, 0)); tw = tw.normalized() if tw.magnitude > .01 else Quaternion(); tw = -tw if tw.w < 0 else tw; swing = q @ tw.inverted(); swing = -swing if swing.w < 0 else swing      # o mesmo no braco: o ombro acompanha a direcao, e o giro chega aos poucos
            p.e["ombro." + s] = Quaternion().slerp(swing, .5); p.e["giro1." + s], p.e["giro2." + s] = (tw.inverted() @ Quaternion().slerp(tw, k) for k in (.12, .55))
            p.e.setdefault("handslot." + s, RZ((1 if s == "l" else -1) * 12))
        for b in ORDER:
            if b.split(".")[0] in SMALL: continue
            r = REAL[b]; q = r.inverted() @ p.e.get(b, Quaternion()) @ r
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q; turn_.setdefault(b, []).append(tuple(q))
            if b == "hips": place_.append(tuple(r.inverted() @ (p.at * LEGK)))
    def write(way, rows):
        for i, col in enumerate(zip(*rows)):
            c = bag.fcurves.new(way, index=i); n = len(col); c.keyframe_points.add(n); c.keyframe_points.foreach_set("co", [x for f, v in enumerate(col) for x in (f, v)])
            for k in c.keyframe_points: k.interpolation = "LINEAR"
            c.update()
    for b, rows in turn_.items(): write(f'pose.bones["{b}"].rotation_quaternion', rows)
    write('pose.bones["hips"].location', place_)
    r = REAL["handslot.r"]; rows = [tuple(r.inverted() @ ((r @ Quaternion(q) @ r.inverted()) @ Vector((0, -k, 0)))) for k, q in zip(slid, turn_["handslot.r"])]; rows = [tuple(r.inverted() @ v) for v in puts] if puts[0] is not None else rows; write('pose.bones["handslot.r"].location', rows if any(slid) or puts[0] is not None else rows[:1])      # a haste corre dentro da mao; vai em todo movimento, para nao sobrar de um no outro
    for i, s in enumerate("lr"):                                # vai em todo movimento, para o valor de um nao sobrar no outro
        c = bag.fcurves.new(f'pose.bones["quadril.{s}"].constraints["metade"].influence'); rows = [r[i] for r in seat_]; rows = rows[:1] if max(rows) - min(rows) < 1e-6 else rows; c.keyframe_points.add(len(rows)); c.keyframe_points.foreach_set("co", [x for f, v in enumerate(rows) for x in (f, v)]); c.update()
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
def aim(p, side, way):
    """O braco ja esta posto: so gira o antebraco e o punho para a arma apontar para "way", ate onde da."""
    two, _ = p.world("lowerarm." + side); set_hand(p, side, solve(p, side, lambda phi: (two, 2), [(None, Vector(way).normalized(), 2.2)], None, False))
_R = SH[len(SH) // 2]; ROOM = 34 * K                                                   # meia mao fechada
BODY = [("chest", Vector((0, (my(_R[2]) + my(_R[3])) / 2, 0)) * K, (max(r[1] for r in SH) * PX * K + ROOM, abs(my(_R[2]) - my(_R[3])) / 2 * K + ROOM, None)), ("head", Vector((0, 2, (MM.CHIN + 1000) / 2)) * K, (84 * K + ROOM, 98 * K + ROOM, (1000 - MM.CHIN) / 2 * K + ROOM))]
FREE = set()                                                    # maos cujo lugar ja foi escolhido fora do corpo
def clear(p, side, at):
    """Se a mao fechada cair dentro do tronco ou da cabeca, devolve o punho empurrado para fora, aos poucos."""
    if side in FREE: return at
    q, w = p.world("wrist." + side); grip = q @ (REST["medio1." + side] - REST["wrist." + side]) * .8
    for bone, mid, (rx, ry, rz) in BODY:
        q, h = p.world(bone); r = q.inverted() @ (at + grip - h) + REST[bone]; a = r - mid; a.z = a.z if rz else 0; n = (abs(a.x / rx) ** 2.4 + abs(a.y / ry) ** 2.4 + (abs(a.z / rz) ** 2.4 if rz else 0)) ** (1 / 2.4)
        k = 1 if rz else min(max((SZ * K + .02 - r.z) / .06, 0), 1)
        if n < 1.4 and k > 0: n = max(n, .05); at = at + q @ (a * (((n ** 10 + 1) ** .1 / n - 1) * k))
    return at
def reach_hand(p, side, at, goals, pole=None, edge=None):
    """Leva o punho ate "at" (metros, no mundo) e vira a mao para os alvos, com o corpo todo ajudando."""
    s = 1 if side == "l" else -1; up, low, end = "upperarm." + side, "lowerarm." + side, "wrist." + side; at = Vector(at); goals = [(v, Vector(w).normalized(), k) for v, w, k in goals]; q, h = p.world("chest"); pole = q @ Vector(pole or (s * .55, .35, -.75))
    where_ = {"at": at}
    def place(phi):
        for _ in range(2):
            _, a = p.world(up); d = (where_["at"] - a).normalized(); side_ = pole - d * pole.dot(d); side_ = side_.normalized() if side_.length > .05 else Vector((s, 0, 0))
            p.reach(up, low, end, where_["at"], Quaternion(d, math.radians(s * phi)) @ side_, Vector((0, 1, 0)), None); shoulder(p, side)
        p.reach(up, low, end, where_["at"], Quaternion(d, math.radians(s * phi)) @ side_, Vector((0, 1, 0)), None); roll = arm_roll(p, side)
        two, e = p.world(low); r = q.inverted() @ (e - h) + REST["chest"] - BODY[0][1]; rx, ry, _ = BODY[0][2]; return two, math.hypot(r.x / rx, r.y / ry), roll
    keep = NOW["count"].get(side, -1)
    for turn in range(2):                                       # acha a posicao, tira a mao de dentro do corpo e acerta de novo
        NOW["count"][side] = keep; x = solve(p, side, place, goals, edge, True); set_hand(p, side, x)
        if turn == 0: where_["at"] = clear(p, side, at)
def hold(p, side, at, way, pole=None, up=0.0, edge=None, cup=0.0, press=0.0):
    """Mao na posicao "at" (medidas do primeiro boneco) com a arma apontando para "way". up = 1: palma aberta para a frente, dedos para cima. cup = 1: em concha, palma para cima. press = 1: palma para o chao."""
    s = 1 if side == "l" else -1; old = Vector((s * OLD.x, OLD.y, OLD.z)); at = Vector((s * SX, SY, SZ)) * K + (Vector(at) - old) * ARMK
    reach_hand(p, side, at, [(None, way, 2.6 * (1 - .6 * up) * (1 - cup) * (1 - press)), (Vector((s, 0, 0)), (-s * .20, -1, .05), 2.0 * press), (Vector((0, 0, -1)), (0, -.15, -1), 2.0 * press), (Vector((s, 0, 0)), (-s * .25, -.9, .30), 2.0 * cup), (Vector((0, 0, -1)), (-s * .45, .05, .85), 1.8 * cup), (Vector((s, 0, 0)), (0, -.25, 1), 2.4 * up), (Vector((0, 0, -1)), (0, -1, -.1), 2.0 * up)], pole, edge)

# ------------------------------------------------------------ parado: peso numa perna, ombros soltos, respirando
def plant(p): p.foot("r", 0.004, 0.016, 0, 14); p.foot("l", 0.050, -0.066, 0, 20, knee=6)
def standing(sway=0.0, breath=0.0, shift=1.0, look=0.0, tilt=0.0, chest=0.0, nod=0.0, shrug=0.0, arms=True, free=False):
    """free: sem arma na mao, o braco direito pende como o esquerdo."""
    p = Pose(); k = shift
    p.at = Vector((-0.030 * k + 0.008 * sway, 0.004, -0.022 - 0.006 * breath))
    p.set("hips", ("X", -2), ("Y", 6.0 * k + 1.2 * sway), ("Z", 7 * k)); p.set("spine", ("X", -2.5 + chest * 0.4), ("Y", -5.2 * k - 0.6 * sway), ("Z", -3 * k + look * 0.12))
    p.set("chest", ("X", 6.5 - 5.0 * breath + chest * 0.6), ("Y", -4.6 * k - 1.2 * sway), ("Z", -2 * k + look * 0.2)); p.set("head", ("X", -2 + 3.4 * breath + nod), ("Y", 5.6 * k + 2.0 * sway + tilt), ("Z", 1.5 * k + 4 * sway + look * 0.68))
    plant(p)
    if arms:
        if free: p.arm("r", 72 - 3.4 * breath - shrug, 3 + 1.8 * sway, 24 + 4 * breath, 12)
        else: p.arm("r", 74 - 3.2 * breath - shrug, 5 + 1.6 * sway, 17 + 3 * breath, 6); aim(p, "r", (-.16, -.84, -.52 + .03 * breath))
        p.arm("l", 70 - 3.4 * breath - shrug, -1 - 2.0 * sway, 29 + 4 * breath, 12)
    return p

# ------------------------------------------------------------ depois de muito tempo parado
def yawn(t, cover=True):
    s = t * 3.8
    air = line([(0.15, 0), (1.35, 1), (1.9, 1), (2.5, -0.35), (3.1, 0), (3.8, 0)], s); hand = line([(0.35, 0), (1.45, 1), (2.15, 1), (2.95, 0)], s) if cover else 0
    shake = math.sin((s - 2.65) * 21) * line([(2.6, 0), (2.8, 1), (3.3, 0)], s) if 2.6 < s < 3.3 else 0
    p = standing(0, max(air, 0) * 0.6, 1 - 0.35 * max(air, 0), look=shake * 7, tilt=-5 * hand, chest=-13 * air, nod=-15 * air, shrug=-3 * air, free=True)
    p.at += Vector((0, 0, 0.012 * max(air, 0) - 0.010 * max(-air, 0))); plant(p)
    p.set("head", ("X", -2 + 2.0 * max(air, 0) - 15 * air), ("Y", 5.6 - 6 * hand), ("Z", 1.5 + shake * 7 - 5 * hand))
    p.arm("r", 74 - 20 * max(air, 0), 5 + 16 * max(air, 0), 24 - 13 * max(air, 0), 8)                # o outro braco se estica para tras
    # Mao esquerda: sobe por fora e vem tapar a boca ja no fim, para a cara aparecer.
    free = {b: p.e[b].copy() for b in ("clavicula.l", "upperarm.l", "lowerarm.l", "wrist.l")}
    if hand > 0:
        q, at = p.world("head"); shut = line([(1.0, 0), (1.75, 1), (2.15, 1), (2.6, 0)], s)
        goal = at + q @ ((MOUTH_AT + Vector((60, -30, -84 + 14 * shut)) * HK) * K + Vector((0.05, -0.03, -0.075)) * (1 - shut))
        # Dedos para o lado direito dele e um pouco para cima, palma virada para o rosto.
        f = Vector((-0.86, 0.10, 0.42)).normalized(); n = Vector((0.05, 1, 0.1)); n = (n - f * n.dot(f)).normalized()          # n = para onde a palma olha
        reach_hand(p, "l", goal, [(Vector((1, 0, 0)), q @ f, 2.2), (Vector((0, 0, -1)), q @ n, 2.2)], (.9, .25, -.75))
        for b in free: p.e[b] = free[b].slerp(p.e[b] if free[b].dot(p.e[b]) >= 0 else -p.e[b], hand)
    return p
bake("bocejar", 3.8, yawn, loop=False)
def around(t):
    s = t * 4.2; look = line([(0.1, 0), (0.75, 46), (1.55, 46), (2.45, -44), (3.25, -44), (4.0, 0)], s); w = line([(0.2, 1), (1.0, 1), (2.3, 0.1), (3.2, 0.1), (4.0, 1)], s)
    return standing(math.sin(TAU * t) * 0.5, .10 * air(t), w, look=look, tilt=-look * 0.07, nod=line([(0.7, 0), (1.1, -5), (1.6, 0), (2.5, 0), (2.9, 4), (3.3, 0)], s), free=True)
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
BASE = (0, 0, -.070, -20, 6, 14, 0, -.23, -.19, 1.04, -.10, -.66, .72, .17, -.27, 1.08, -.5, -.3, .8, 8); FRONT, BACK = -.15, .13
FEET = (.045, 6, 2, .055, 38, 0)                                 # pe da frente e pe de tras: para fora, ponta, joelho
def fighter(v, head=0.0, palm=0.0, edge=None, cup=0.0, press=0.0, lead=(FRONT, 0, 0), rear=(BACK, 0), feet=FEET, look=(0, 0)):
    x, y, z, hip, chest, lean, tip, rx, ry, rz, rwx, rwy, rwz, lx, ly, lz, lwx, lwy, lwz, heel = v; p = Pose(); p.at = Vector((x, y, z))
    p.set("hips", ("X", lean * 0.35), ("Y", tip * 0.3), ("Z", hip)); p.set("spine", ("X", lean * 0.3), ("Y", tip * 0.3), ("Z", chest * 0.45)); p.set("chest", ("X", lean * 0.35), ("Y", tip * 0.4), ("Z", chest * 0.55))
    p.set("head", ("X", -lean * 0.85 + head), ("Y", -tip * 0.6 + look[1]), ("Z", -(hip + chest) * 0.85 + look[0]))
    p.foot("l", feet[0], lead[0], lead[2], feet[1], max(lead[1], 0), knee=feet[2]); p.foot("r", feet[3], rear[0], max(heel, 0), feet[4] - max(heel - 8, 0) * 0.5 * min(feet[4] / 38, 1), max(rear[1], 0), knee=feet[5])
    hold(p, "r", (rx, ry, rz), (rwx, rwy, rwz), edge=edge); hold(p, "l", (lx, ly, lz), (lwx, lwy, lwz), up=palm, cup=cup, press=press); return p
NAMES_ = "x y z hip chest lean tip rx ry rz rwx rwy rwz lx ly lz lwx lwy lwz heel".split()
def move(base=BASE, **k): return tuple(k.get(n, b) for n, b in zip(NAMES_, base))
def ready(t):
    b, late, w, lag = (1 - math.cos(TAU * t)) / 2, (1 - math.cos(TAU * (t - .10))) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12))      # o peso desce, o tronco vem depois, as maos por ultimo
    return fighter(move(x=.008 * w, z=-.064 - .022 * b, hip=-20 - 2 * w, chest=6 + 2.5 * lag, lean=14 + 2 * late, ry=-.20 - .012 * lag, rz=1.048 - .030 * late, rwz=.72 + .05 * lag, ly=-.27 + .012 * lag, lz=1.088 - .032 * late, heel=8 + 3 * b), head=-1.5 * late)
bake("parado_armado", 1.1, ready)
# O corpo nao se mexe todo junto: a forca sai do pe e do quadril, passa pelo peito e pelo ombro, e a arma chega por ultimo. Adianto em segundos de cada numero da pose.
WAVE_ = dict(zip(NAMES_, (.014, .014, .012, .036, .016, .010, .004, 0, 0, 0, -.014, -.014, -.014, -.016, -.016, -.016, -.028, -.028, -.028, .022)))
def flowing(keys, s):
    """A pose no segundo s, com cada parte do corpo no seu tempo e sem quina nenhuma na curva."""
    end = keys[-1][0]; calm = min(1, max(s, 0) / .10, max(end - s, 0) / .14); seen = {}; out = []
    for i, n in enumerate(NAMES_):
        at = s + WAVE_[n] * calm
        if at not in seen: h = .016 * calm; a, b, c = path(keys, at - h), path(keys, at), path(keys, at + h); seen[at] = [(x + 2 * y + z) / 4 for x, y, z in zip(a, b, c)]
        out.append(seen[at][i])
    return out
def cut_of(keys, s):
    """Para onde a ponta da arma corre: e para la que o fio olha, tanto mais quanto mais rapido."""
    def tip(v): return Vector(v[7:10]) + Vector(v[10:13]).normalized() * .5
    d = (tip(flowing(keys, s + .015)) - tip(flowing(keys, s - .015))) / .03; return (d.normalized(), min(d.length / 7, 1) * .9) if d.length > .3 else None
def act(name, seconds, keys, cut=False, head=((0, 0),), palm=((0, 0),), cup=((0, 0),), press=((0, 0),), lead=((0, FRONT, 0, 0),), rear=((0, BACK, 0),), feet=FEET, look=((0, 0, 0),)):
    """lead / rear: passo do pe da frente e do de tras (segundo, lugar, altura, ponta)."""
    def at(t): s = t * seconds; return fighter(flowing(keys, s), head=line(head, s), palm=line(palm, s), cup=line(cup, s), press=line(press, s), edge=cut_of(keys, s) if cut else None, lead=path(lead, s), rear=path(rear, s), feet=feet, look=path(look, s))
    bake(name, seconds, at, loop=False)
def stride(go, land, back, home, far, high=.045): return ((0, FRONT, 0, 0), (go, FRONT, 0, 0), ((go + land) / 2, (FRONT + far) / 2 - .01, high, -12), (land, far, 0, -5), (land + .05, far, 0, 0), (back, far, 0, 0), ((back + home) / 2, (FRONT + far) / 2, high * .5, 8), (home, FRONT, 0, 0))

# ---- quatro ataques comuns. Em cada um: junta forca para o lado contrario, sobe, solta, passa do ponto, volta por outro caminho e assenta.
# 1. Diagonal, de cima do ombro para o lado de baixo. Encosta em 0,36 s.
act("golpe", 0.95, [(0, *BASE),
    (.09, *move(y=-.006, z=-.088, hip=-15, chest=4, lean=16, rx=-.25, ry=-.21, rz=1.00, rwx=-.10, rwy=-.62, rwz=.78, lx=.17, ly=-.28, lz=1.07)),
    (.18, *move(y=.018, z=-.064, hip=-29, chest=-16, lean=9, tip=-3, rx=-.44, ry=-.10, rz=1.24, rwx=-.35, rwy=-.10, rwz=.95, lx=.14, ly=-.34, lz=1.14, heel=5)),
    (.26, *move(y=.036, z=-.055, hip=-37, chest=-31, lean=4, tip=-5, rx=-.40, ry=.07, rz=1.43, rwx=-.32, rwy=.76, rwz=.56, lx=.13, ly=-.37, lz=1.17, heel=5)),
    (.31, *move(y=.014, z=-.064, hip=-30, chest=-33, lean=6, tip=-5, rx=-.39, ry=.04, rz=1.47, rwx=-.20, rwy=.90, rwz=.38, lx=.15, ly=-.36, lz=1.16, heel=14)),
    (.36, *move(y=-.072, z=-.100, hip=4, chest=10, lean=19, tip=3, rx=-.10, ry=-.65, rz=1.20, rwx=-.05, rwy=-.90, rwz=.42, lx=.25, ly=-.14, lz=1.05, heel=27)),
    (.42, *move(y=-.088, z=-.112, hip=15, chest=33, lean=23, tip=6, rx=.19, ry=-.55, rz=.95, rwx=.74, rwy=-.66, rwz=-.10, lx=.32, ly=.01, lz=1.00, heel=36)),
    (.50, *move(y=-.088, z=-.110, hip=17, chest=39, lean=23, tip=7, rx=.27, ry=-.42, rz=.90, rwx=.95, rwy=-.22, rwz=-.20, lx=.33, ly=.05, lz=.99, heel=37)),
    (.60, *move(y=-.080, z=-.104, hip=14, chest=36, lean=21, tip=6, rx=.26, ry=-.40, rz=.91, rwx=.95, rwy=-.25, rwz=-.12, lx=.32, ly=.04, lz=1.00, heel=33)),
    (.74, *move(y=-.036, z=-.090, hip=-6, chest=16, lean=17, tip=2, rx=.02, ry=-.39, rz=.95, rwx=.35, rwy=-.85, rwz=.30, lx=.25, ly=-.14, lz=1.03, heel=18)),
    (.86, *move(y=-.002, z=-.080, hip=-21, chest=4, lean=15, rx=-.22, ry=-.22, rz=1.02, rwx=-.10, rwy=-.72, rwz=.66, lx=.18, ly=-.27, lz=1.07, heel=9)), (.95, *BASE)],
    cut=True, lead=stride(.25, .36, .64, .84, -.21), head=((0, 0), (.27, -3), (.37, 5), (.60, 3), (.9, 0)))
# 2. De volta: comeca cruzado no lado esquerdo e abre para a direita, com as costas da mao na frente. Encosta em 0,33 s.
act("golpe_volta", 0.90, [(0, *BASE),
    (.09, *move(y=.004, z=-.084, hip=-14, chest=12, lean=14, rx=-.13, ry=-.31, rz=1.05, rwx=.18, rwy=-.60, rwz=.80, lx=.21, ly=-.22, lz=1.05)),
    (.18, *move(y=.018, z=-.078, hip=8, chest=29, lean=10, tip=4, rx=.15, ry=-.31, rz=1.18, rwx=.60, rwy=.02, rwz=.80, lx=.29, ly=-.13, lz=1.02, heel=14)),
    (.24, *move(y=.014, z=-.082, hip=12, chest=35, lean=10, tip=5, rx=.21, ry=-.25, rz=1.22, rwx=.80, rwy=.25, rwz=.55, lx=.32, ly=-.09, lz=1.01, heel=17)),
    (.28, *move(y=-.020, z=-.090, hip=2, chest=30, lean=13, tip=3, rx=.14, ry=-.40, rz=1.20, rwx=.82, rwy=-.18, rwz=.45, lx=.30, ly=-.20, lz=1.02, heel=20)),
    (.33, *move(y=-.074, z=-.102, hip=-12, chest=2, lean=16, rx=-.13, ry=-.66, rz=1.16, rwx=-.02, rwy=-.95, rwz=.30, lx=.24, ly=-.33, lz=1.05, heel=25)),
    (.39, *move(y=-.082, z=-.102, hip=-26, chest=-22, lean=15, tip=-4, rx=-.50, ry=-.44, rz=1.13, rwx=-.84, rwy=-.50, rwz=.16, lx=.15, ly=-.40, lz=1.09, heel=28)),
    (.47, *move(y=-.080, z=-.098, hip=-29, chest=-28, lean=14, tip=-5, rx=-.57, ry=-.24, rz=1.12, rwx=-.97, rwy=-.06, rwz=.14, lx=.11, ly=-.46, lz=1.11, heel=27)),
    (.57, *move(y=-.070, z=-.094, hip=-28, chest=-26, lean=14, tip=-4, rx=-.55, ry=-.22, rz=1.10, rwx=-.94, rwy=-.10, rwz=.24, lx=.11, ly=-.45, lz=1.11, heel=24)),
    (.71, *move(y=-.028, z=-.084, hip=-24, chest=-8, lean=14, tip=-1, rx=-.38, ry=-.24, rz=1.02, rwx=-.45, rwy=-.62, rwz=.62, lx=.14, ly=-.36, lz=1.10, heel=14)),
    (.81, *move(z=-.079, hip=-20, chest=4, lean=15, rx=-.25, ry=-.20, rz=1.02, rwx=-.14, rwy=-.68, rwz=.70, lx=.17, ly=-.275, lz=1.07)), (.90, *BASE)],
    cut=True, lead=stride(.22, .33, .60, .79, -.20, .035), head=((0, 0), (.24, -2), (.34, 4), (.57, 2), (.85, 0)))
# 3. Estocada: recolhe o cotovelo, avanca o pe e estica o braco inteiro. Encosta em 0,33 s.
act("estocada", 0.88, [(0, *BASE),
    (.09, *move(y=.012, z=-.084, hip=-24, chest=-4, lean=11, rx=-.27, ry=-.13, rz=1.06, rwx=-.04, rwy=-.80, rwz=.58, lx=.15, ly=-.33, lz=1.12)),
    (.18, *move(y=.046, z=-.092, hip=-35, chest=-20, lean=6, tip=-2, rx=-.30, ry=.05, rz=1.11, rwx=.04, rwy=-.95, rwz=.24, lx=.12, ly=-.43, lz=1.17, heel=2)),
    (.25, *move(y=.044, z=-.100, hip=-36, chest=-24, lean=7, tip=-3, rx=-.31, ry=.09, rz=1.12, rwx=.05, rwy=-.98, rwz=.14, lx=.12, ly=-.44, lz=1.17, heel=8)),
    (.29, *move(y=-.030, z=-.118, hip=-18, chest=-10, lean=12, rx=-.24, ry=-.20, rz=1.15, rwx=.03, rwy=-1, rwz=.06, lx=.19, ly=-.28, lz=1.12, heel=26)),
    (.34, *move(y=-.150, z=-.150, hip=8, chest=24, lean=19, tip=2, rx=-.05, ry=-.88, rz=1.15, rwx=0, rwy=-1, rwz=-.02, lx=.46, ly=.12, lz=1.06, heel=44)),
    (.42, *move(y=-.158, z=-.156, hip=10, chest=27, lean=20, tip=2, rx=-.04, ry=-.89, rz=1.14, rwx=0, rwy=-1, rwz=-.02, lx=.49, ly=.18, lz=1.05, heel=46)),
    (.52, *move(y=-.146, z=-.148, hip=8, chest=24, lean=18, tip=2, rx=-.06, ry=-.82, rz=1.14, rwx=0, rwy=-1, rwz=.06, lx=.47, ly=.13, lz=1.03, heel=42)),
    (.66, *move(y=-.058, z=-.106, hip=-12, chest=6, lean=14, rx=-.19, ry=-.36, rz=1.10, rwx=-.06, rwy=-.90, rwz=.42, lx=.29, ly=-.14, lz=1.02, heel=22)),
    (.78, *move(y=.004, z=-.080, hip=-22, chest=3, lean=14, rx=-.24, ry=-.18, rz=1.03, rwx=-.10, rwy=-.70, rwz=.68, lx=.17, ly=-.28, lz=1.08, heel=9)), (.88, *BASE)],
    lead=stride(.20, .34, .54, .75, -.33, .055), head=((0, 0), (.25, 3), (.35, -3), (.55, -2), (.8, 0)))
# 4. Golpe forte: de cima para baixo, com o corpo inteiro. Encosta em 0,40 s.
act("golpe_forte", 1.10, [(0, *BASE),
    (.10, *move(y=.002, z=-.108, hip=-16, chest=2, lean=19, rx=-.24, ry=-.24, rz=.97, rwx=-.05, rwy=-.72, rwz=.66, lx=.16, ly=-.27, lz=1.04, heel=10)),
    (.20, *move(y=.022, z=-.050, hip=-24, chest=-9, lean=0, rx=-.27, ry=-.19, rz=1.42, rwx=-.12, rwy=-.06, rwz=1, lx=.14, ly=-.31, lz=1.22, heel=6)),
    (.28, *move(y=.034, z=-.028, hip=-27, chest=-14, lean=-10, rx=-.18, ry=.02, rz=1.70, rwx=.02, rwy=.80, rwz=.60, lx=.12, ly=-.31, lz=1.33, heel=4)),
    (.34, *move(y=.012, z=-.030, hip=-21, chest=-15, lean=-10, rx=-.16, ry=.03, rz=1.74, rwx=.05, rwy=.97, rwz=.25, lx=.13, ly=-.32, lz=1.33, heel=12)),
    (.40, *move(y=-.098, z=-.130, hip=-2, chest=8, lean=26, rx=-.08, ry=-.74, rz=1.24, rwx=0, rwy=-.88, rwz=.48, lx=.29, ly=-.22, lz=.96, heel=32)),
    (.46, *move(y=-.112, z=-.170, hip=2, chest=12, lean=37, rx=-.04, ry=-.70, rz=.87, rwx=.04, rwy=-.97, rwz=-.22, lx=.36, ly=-.12, lz=.84, heel=41)),
    (.55, *move(y=-.112, z=-.176, hip=3, chest=14, lean=39, rx=-.03, ry=-.66, rz=.82, rwx=.06, rwy=-.95, rwz=-.32, lx=.38, ly=-.09, lz=.83, heel=42)),
    (.68, *move(y=-.102, z=-.160, hip=2, chest=12, lean=35, rx=-.04, ry=-.64, rz=.86, rwx=.06, rwy=-.96, rwz=-.20, lx=.37, ly=-.10, lz=.85, heel=38)),
    (.85, *move(y=-.044, z=-.112, hip=-11, chest=8, lean=20, rx=-.15, ry=-.38, rz=.95, rwx=-.03, rwy=-.90, rwz=.42, lx=.27, ly=-.21, lz=.98, heel=20)),
    (1.00, *move(y=-.002, z=-.080, hip=-21, chest=5, lean=15, rx=-.23, ry=-.20, rz=1.02, rwx=-.10, rwy=-.70, rwz=.68, lx=.17, ly=-.27, lz=1.07, heel=9)), (1.10, *BASE)],
    cut=True, lead=stride(.27, .40, .74, .95, -.25, .06), head=((0, 0), (.28, 4), (.42, 2), (.68, 0)))
# Defender: a arma atravessada na frente do peito, a outra mao aberta apoia. A pancada chega e o corpo todo cede e volta.
act("defender", 1.05, [(0, *BASE),
    (.07, *move(y=.004, z=-.090, hip=-16, chest=4, lean=13, rx=-.25, ry=-.28, rz=1.04, rwx=.20, rwy=-.55, rwz=.80, lx=.21, ly=-.33, lz=1.10)),
    (.16, *move(y=.022, z=-.108, hip=-14, chest=0, lean=10, rx=-.27, ry=-.47, rz=1.12, rwx=.90, rwy=-.16, rwz=.30, lx=.17, ly=-.47, lz=1.15, lwx=-1, lwy=0, lwz=.05, heel=14)),
    (.26, *move(y=.050, z=-.126, hip=-16, chest=-4, lean=6, rx=-.27, ry=-.42, rz=1.10, rwx=.92, rwy=-.14, rwz=.26, lx=.17, ly=-.42, lz=1.12, lwx=-1, lwy=0, lwz=.05, heel=20)),
    (.44, *move(y=.034, z=-.112, hip=-15, chest=-1, lean=9, rx=-.27, ry=-.45, rz=1.12, rwx=.91, rwy=-.15, rwz=.28, lx=.17, ly=-.45, lz=1.14, lwx=-1, lwy=0, lwz=.05, heel=16)),
    (.76, *move(y=.034, z=-.118, hip=-15, chest=-1, lean=10, rx=-.27, ry=-.45, rz=1.11, rwx=.91, rwy=-.15, rwz=.28, lx=.17, ly=-.45, lz=1.13, lwx=-1, lwy=0, lwz=.05, heel=16)),
    (1.05, *move(y=.034, z=-.112, hip=-15, chest=-1, lean=9, rx=-.27, ry=-.45, rz=1.12, rwx=.91, rwy=-.15, rwz=.28, lx=.17, ly=-.45, lz=1.14, lwx=-1, lwy=0, lwz=.05, heel=16))], palm=((0, 0), (.15, .8)), head=((0, 0), (.16, 5)))

# ---- tres jeitos de conjurar, cada um com o seu jeito de soltar
SPELL = move(z=-.045, hip=-12, chest=5, lean=5, rx=-.30, ry=-.33, rz=1.15, rwx=-.02, rwy=-.14, rwz=1, lx=.17, ly=-.45, lz=1.14, lwx=.8, lwy=-.05, lwz=.6, heel=10)
SKY = move(z=-.032, hip=-10, chest=2, lean=-3, rx=-.31, ry=-.20, rz=1.50, rwx=-.08, rwy=-.10, rwz=1, lx=.47, ly=-.20, lz=1.47, lwx=.8, lwy=-.05, lwz=.6, heel=10)
EARTH = move(y=.010, z=-.165, hip=-16, chest=8, lean=24, rx=-.36, ry=-.13, rz=1.04, rwx=-.35, rwy=-.40, rwz=.85, lx=.19, ly=-.47, lz=.88, lwx=-1, lwy=0, lwz=0, heel=24)
def chant(base, head, circle, **how):
    """A respiracao comeca no quadril, sobe pelo tronco e chega nas maos; a mao livre gira juntando forca."""
    def at(t):
        def s(lag): return math.sin(TAU * (t - lag))
        def c(lag): return math.cos(TAU * (t - lag))
        v = dict(zip(NAMES_, base)); add = dict(x=.006 * c(0), z=.012 * s(0), hip=1.5 * c(0), chest=3 * c(.08), lean=2.5 * s(.08), rz=.018 * s(.16), ry=.008 * c(.16), rwx=.07 * c(.24), rwy=.05 * s(.24), lx=circle[0] * c(.18), ly=-circle[1] * s(.18), lz=circle[2] * s(.10), heel=3 * s(0))
        return fighter(tuple(v[n] + add.get(n, 0) for n in NAMES_), head=head + 2 * s(.14), **how)
    return at
bake("conjurar", 1.4, chant(SPELL, 7, (.05, .035, .045), cup=1))                      # junto ao peito
bake("conjurar_alto", 1.4, chant(SKY, -14, (.03, .02, .04), cup=1))                 # chamando do ceu
bake("conjurar_baixo", 1.4, chant(EARTH, 6, (.06, .05, .025), press=1))             # puxando do chao
PUSH = dict(lwx=-1, lwy=0, lwz=.05)
# Empurra a magia com a palma. Sai em 0,24 s.
act("lancar", 0.90, [(0, *SPELL),
    (.08, *move(SPELL, y=.012, z=-.066, hip=-18, chest=-4, lean=2, rx=-.32, ry=-.25, rz=1.15, lx=.20, ly=-.32, lz=1.13, lwx=.1, lwy=0, lwz=1, heel=8)),
    (.15, *move(SPELL, y=.034, z=-.062, hip=-26, chest=-16, lean=-3, tip=2, rx=-.35, ry=-.15, rz=1.18, rwx=-.10, rwy=.10, lx=.22, ly=-.19, lz=1.17, lwx=-.6, lwy=.1, lwz=.8, heel=8)),
    (.19, *move(SPELL, y=-.010, z=-.074, hip=-16, chest=-12, lean=6, rx=-.36, ry=-.17, rz=1.17, rwx=-.10, rwy=0, lx=.19, ly=-.42, lz=1.24, **PUSH, heel=20)),
    (.24, *move(SPELL, y=-.086, z=-.098, hip=-2, chest=-10, lean=18, rx=-.36, ry=-.24, rz=1.12, rwx=-.18, rwy=-.24, rwz=.95, lx=.10, ly=-.80, lz=1.30, **PUSH, heel=31)),
    (.33, *move(SPELL, y=-.096, z=-.104, hip=0, chest=-12, lean=20, rx=-.37, ry=-.20, rz=1.10, rwx=-.22, rwy=-.26, rwz=.95, lx=.09, ly=-.83, lz=1.31, **PUSH, heel=33)),
    (.48, *move(SPELL, y=-.088, z=-.098, hip=-2, chest=-10, lean=18, rx=-.36, ry=-.21, rz=1.10, rwx=-.20, rwy=-.28, rwz=.94, lx=.10, ly=-.79, lz=1.31, **PUSH, heel=30)),
    (.64, *move(y=-.036, z=-.088, hip=-12, chest=0, lean=15, rx=-.29, ry=-.22, rz=1.06, rwx=-.14, rwy=-.50, rwz=.84, lx=.16, ly=-.46, lz=1.17, lwx=-.8, lwy=-.1, lwz=.5, heel=17)),
    (.79, *move(z=-.079, hip=-21, chest=5, lean=14, rz=1.03, lz=1.07)), (.90, *BASE)],
    palm=((.10, 0), (.21, 1), (.50, 1), (.74, 0)), cup=((0, 1), (.12, 0)), lead=stride(.12, .24, .52, .74, -.22), head=((0, 7), (.15, 3), (.25, 0)))
# Derruba a magia de cima, com a arma. Sai em 0,28 s.
act("lancar_alto", 0.95, [(0, *SKY),
    (.09, *move(SKY, y=.012, z=-.052, hip=-16, chest=-6, lean=-5, rx=-.33, ry=-.10, rz=1.54, rwx=-.10, rwy=.25, rwz=.95, lx=.36, ly=-.34, lz=1.44, lwx=0, heel=8)),
    (.18, *move(SKY, y=.034, z=-.034, hip=-26, chest=-18, lean=-11, rx=-.26, ry=.04, rz=1.67, rwx=-.05, rwy=.80, rwz=.60, lx=.18, ly=-.46, lz=1.34, lwx=-.5, lwy=-.3, lwz=.8, heel=6)),
    (.23, *move(SKY, y=.002, z=-.046, hip=-18, chest=-16, lean=-6, rx=-.24, ry=.00, rz=1.71, rwx=0, rwy=.85, rwz=.50, lx=.17, ly=-.36, lz=1.32, lwx=-.5, lwy=-.3, lwz=.8, heel=16)),
    (.28, *move(y=-.080, z=-.100, hip=2, chest=12, lean=20, rx=-.08, ry=-.72, rz=1.33, rwx=0, rwy=-.92, rwz=.38, lx=.26, ly=-.12, lz=1.10, heel=30)),
    (.36, *move(y=-.096, z=-.114, hip=6, chest=20, lean=25, rx=-.03, ry=-.75, rz=1.17, rwx=.03, rwy=-1, rwz=.02, lx=.32, ly=0, lz=1.05, heel=35)),
    (.52, *move(y=-.090, z=-.108, hip=5, chest=18, lean=23, rx=-.04, ry=-.72, rz=1.18, rwx=.02, rwy=-1, rwz=.08, lx=.32, ly=.01, lz=1.05, heel=33)),
    (.69, *move(y=-.038, z=-.090, hip=-10, chest=9, lean=17, rx=-.16, ry=-.40, rz=1.07, rwx=-.05, rwy=-.90, rwz=.42, lx=.23, ly=-.16, lz=1.05, heel=18)),
    (.84, *move(z=-.079, hip=-21, chest=5, lean=14, rz=1.03, lz=1.07)), (.95, *BASE)], cut=True, cup=((0, 1), (.14, 0)), lead=stride(.15, .28, .56, .78, -.22), head=((0, -14), (.18, 2), (.30, 3), (.6, 0)))
# Ergue a magia do chao com a mao aberta. Sai em 0,30 s.
act("lancar_baixo", 0.95, [(0, *EARTH),
    (.10, *move(EARTH, y=.016, z=-.186, hip=-12, chest=16, lean=29, tip=3, lx=.21, ly=-.40, lz=.80, heel=26)),
    (.19, *move(EARTH, y=.006, z=-.180, hip=-14, chest=16, lean=27, tip=3, rx=-.36, ry=-.10, rz=1.02, lx=.20, ly=-.42, lz=.80, lwx=.6, lwy=-.3, lwz=.6, heel=28)),
    (.24, *move(EARTH, y=-.030, z=-.130, hip=-14, chest=4, lean=16, rx=-.38, ry=-.06, rz=1.06, lx=.16, ly=-.60, lz=1.02, lwx=.8, lwy=-.05, lwz=.6, heel=26)),
    (.30, *move(EARTH, y=-.060, z=-.066, hip=-14, chest=-14, lean=0, tip=-3, rx=-.42, ry=.02, rz=1.08, rwx=-.50, rwy=-.20, rwz=.84, lx=.13, ly=-.66, lz=1.46, lwx=.8, lwy=-.05, lwz=.6, heel=22)),
    (.40, *move(EARTH, y=-.060, z=-.050, hip=-14, chest=-18, lean=-4, tip=-4, rx=-.43, ry=.04, rz=1.08, rwx=-.52, rwy=-.18, rwz=.84, lx=.14, ly=-.60, lz=1.55, lwx=.8, lwy=-.05, lwz=.6, heel=20)),
    (.54, *move(EARTH, y=-.052, z=-.056, hip=-14, chest=-16, lean=-2, tip=-3, rx=-.42, ry=.02, rz=1.07, rwx=-.48, rwy=-.24, rwz=.84, lx=.15, ly=-.58, lz=1.51, lwx=.8, lwy=-.05, lwz=.6, heel=18)),
    (.70, *move(y=-.022, z=-.076, hip=-18, chest=-2, lean=9, rx=-.31, ry=-.13, rz=1.04, rwx=-.24, rwy=-.48, rwz=.80, lx=.17, ly=-.42, lz=1.24, lwx=-.1, lwy=-.2, lwz=.9, heel=13)),
    (.84, *move(z=-.079, hip=-21, chest=5, lean=14, rz=1.03, lz=1.07)), (.95, *BASE)], press=((0, 1), (.15, 0)), cup=((.13, 0), (.22, 1), (.56, 1), (.76, 0)), head=((0, 6), (.2, 4), (.32, -8), (.55, -6), (.8, 0)))
# Atirar: de lado, puxa ate o rosto e solta. Sai em 0,30 s.
AIM = dict(z=-.055, hip=-44, chest=-20, lean=2, lx=.03, ly=-.64, lz=1.31, lwx=0, lwy=0, lwz=1, rwx=0, rwy=.1, rwz=1, heel=0)
act("atirar", 0.90, [(0, *BASE), (.09, *move(z=-.080, hip=-30, chest=-6, lean=9, rx=-.12, ry=-.36, rz=1.17, rwx=-.05, rwy=-.30, rwz=.95, lx=.09, ly=-.48, lz=1.19, lwx=-.2, lwy=-.2, lwz=1, heel=4)), (.17, *move(**AIM, rx=-.02, ry=-.34, rz=1.32)), (.24, *move(**AIM, rx=-.08, ry=-.14, rz=1.35)), (.30, *move(**{**AIM, "z": -.060}, rx=-.13, ry=-.02, rz=1.36)),
    (.35, *move(**{**AIM, "chest": -27, "lean": 0}, rx=-.27, ry=.13, rz=1.38)), (.46, *move(**{**AIM, "chest": -28, "lean": 0}, rx=-.30, ry=.16, rz=1.34)), (.58, *move(**{**AIM, "chest": -24, "ly": -.60}, rx=-.29, ry=.10, rz=1.28)), (.73, *move(z=-.072, hip=-28, chest=-2, lean=10, rx=-.26, ry=-.10, rz=1.10, rwx=-.10, rwy=-.45, rwz=.88, lx=.13, ly=-.40, lz=1.16, heel=5)), (.90, *BASE)])

# ---- tres jeitos de apanhar: no peito, de lado e na barriga. O golpe entra rapido, a cabeca e os bracos vao depois, os joelhos seguram.
act("apanhar", 0.50, [(0, *BASE), (.06, *move(y=.072, z=-.092, hip=-9, chest=-14, lean=-14, tip=6, rx=-.33, ry=-.12, rz=1.07, rwx=-.4, rwy=-.7, rwz=.4, lx=.32, ly=-.21, lz=1.13)), (.13, *move(y=.084, z=-.112, hip=-12, chest=-16, lean=-12, tip=8, rx=-.38, ry=-.06, rz=1.04, rwx=-.5, rwy=-.5, rwz=.55, lx=.36, ly=-.14, lz=1.12, heel=12)),
    (.23, *move(y=.056, z=-.112, hip=-15, chest=-6, lean=1, tip=4, rx=-.31, ry=-.12, rz=1.01, lx=.27, ly=-.21, lz=1.07, heel=12)), (.36, *move(y=.010, z=-.088, hip=-20, chest=6, lean=16, rz=1.02, lz=1.06, heel=10)), (.50, *BASE)], head=((0, 0), (.05, 9), (.13, -14), (.26, 4), (.42, 0)), rear=((0, BACK, 0), (.03, BACK, 0), (.08, BACK + .035, .02), (.13, BACK + .06, 0), (.26, BACK + .06, 0), (.34, BACK + .03, .015), (.42, BACK, 0)))
act("apanhar_lado", 0.55, [(0, *BASE), (.06, *move(x=.045, y=.020, z=-.090, hip=2, chest=30, lean=8, tip=12, rx=-.24, ry=-.27, rz=1.10, rwx=-.2, rwy=-.9, rwz=.35, lx=.36, ly=-.10, lz=1.10)), (.14, *move(x=.060, y=.026, z=-.116, hip=8, chest=38, lean=12, tip=16, rx=-.20, ry=-.32, rz=1.06, rwx=-.1, rwy=-.95, rwz=.20, lx=.40, ly=-.02, lz=1.06, heel=14)),
    (.26, *move(x=.034, y=.016, z=-.108, hip=-6, chest=22, lean=16, tip=7, rx=-.21, ry=-.26, rz=1.01, rwy=-.80, rwz=.55, lx=.28, ly=-.16, lz=1.04, heel=12)), (.40, *move(x=.004, z=-.086, hip=-19, chest=7, lean=16, tip=1, rz=1.02, lz=1.06)), (.55, *BASE)], head=((0, 0), (.14, 6), (.3, 0)))
act("apanhar_baixo", 0.58, [(0, *BASE), (.06, *move(y=.090, z=-.100, hip=-14, chest=4, lean=30, rx=-.25, ry=-.26, rz=1.02, rwx=-.2, rwy=-.9, rwz=.2, lx=.22, ly=-.26, lz=1.04)), (.15, *move(y=.108, z=-.150, hip=-13, chest=6, lean=42, rx=-.24, ry=-.25, rz=.92, rwx=-.2, rwy=-.95, rwz=.05, lx=.14, ly=-.22, lz=.98, heel=18)),
    (.28, *move(y=.074, z=-.138, hip=-16, chest=6, lean=34, rx=-.24, ry=-.24, rz=.95, rwx=-.15, rwy=-.90, rwz=.25, lx=.14, ly=-.23, lz=.99, heel=16)), (.43, *move(y=.012, z=-.092, hip=-20, chest=6, lean=17, rz=1.02, lz=1.06, heel=10)), (.58, *BASE)], head=((0, 0), (.06, -8), (.15, 16), (.32, 8), (.48, 0)), rear=((0, BACK, 0), (.03, BACK, 0), (.08, BACK + .04, .02), (.14, BACK + .07, 0), (.30, BACK + .07, 0), (.38, BACK + .035, .015), (.46, BACK, 0)))

# ------------------------------------------------------------ fora da luta: comemorar, pegar alguma coisa, ajeitar a arma
def lend(p, side, k, how):
    """O braco sai do descanso e vai ate a posicao nova na medida k."""
    if k <= 0: return
    names = [b + side for b in ("clavicula.", "upperarm.", "lowerarm.", "wrist.", "handslot.")]; free = {b: p.e.get(b, Quaternion()).copy() for b in names}; free[names[4]] = p.e.get(names[4], RZ((1 if side == "l" else -1) * 12)); how()
    for b in names: q = p.e.get(b, Quaternion()); p.e[b] = free[b].slerp(q if free[b].dot(q) >= 0 else -q, min(k, 1))
def cheer(t):
    s = t * 1.9; dip = line([(0, 0), (.16, 1), (.32, 0), (1.45, 0), (1.62, .5), (1.8, 0)], s); up = line([(.14, 0), (.42, 1), (1.40, 1), (1.8, 0)], s); hop = math.sin((s - .42) * TAU * 1.9) * line([(.42, 0), (.55, 1), (1.05, .8), (1.40, 0)], s)
    p = standing(0, .5 * up, 1 - .7 * up, chest=-9 * up + 8 * dip, nod=-9 * up + 7 * dip); p.at += Vector((0, 0, .016 * up - .050 * dip + .008 * hop)); plant(p)
    lend(p, "r", line([(.10, 0), (.40, 1), (1.42, 1), (1.84, 0)], s), lambda: hold(p, "r", (-.27, -.12, 1.62 + .030 * hop), (-.12, .10 + .10 * hop, 1)))
    lend(p, "l", line([(.14, 0), (.46, 1), (1.36, 1), (1.80, 0)], s), lambda: hold(p, "l", (.29, -.27, 1.34 - .035 * hop), (-.2, -.25, 1))); return p
bake("vitoria", 1.9, cheer, loop=False)
def pick(t):
    s = t * 1.3; go = line([(0, 0), (.46, 1), (.68, 1), (1.18, 0)], s); arm_ = line([(.06, 0), (.50, 1), (.70, 1), (1.24, 0)], s); near = line([(.62, 0), (1.0, 1)], s)
    p = standing(0, 0, 1 - .5 * go, look=6 * go, chest=17 * go, nod=6 * go); p.at += Vector((0, .02, -.045)) * go; p.e["hips"] = turns(("X", 11 * go)) @ p.e["hips"]; plant(p)
    def take():
        a = Vector((s_x, SY, SZ)) * K + (Vector((.10 + .05 * near, -.52 + .26 * near, .98 + .06 * near)) - OLD) * ARMK; reach_hand(p, "l", a, [(Vector((1, 0, 0)), (-.15, -.92, -.30), 2.0), (Vector((0, 0, -1)), (-.55, .05, -.80), 1.6)])
    s_x = SX; lend(p, "l", arm_, take); return p
bake("interagir", 1.3, pick, loop=False)
def tidy(t):
    """Ergue a arma, vira a lamina para olhar, solta o ombro e volta."""
    s = t * 3.4; up = line([(.15, 0), (.85, 1), (2.05, 1), (2.75, 0)], s); roll = line([(.9, 0), (1.45, 1), (2.0, 0)], s); shrug = line([(2.5, 0), (2.8, 1), (3.2, 0)], s)
    p = standing(math.sin(TAU * t) * .4, (1 - math.cos(2 * TAU * t)) / 2, 1 - .35 * up, look=-15 * up, tilt=5 * up - 5 * roll, nod=9 * up, chest=-3 * shrug, shrug=9 * shrug); plant(p)
    lend(p, "r", up, lambda: hold(p, "r", (-.19, -.36, 1.12 + .02 * roll), (.30 - .55 * roll, -.30, .90)))
    lend(p, "l", line([(.55, 0), (1.05, 1), (1.9, 1), (2.5, 0)], s), lambda: hold(p, "l", (.15, -.36, 1.10), (0, 0, 1), cup=.8)); return p
bake("ajeitar", 3.4, tidy, loop=False)

# ------------------------------------------------------------ andar e correr
def smooth(keys, t, first, last):
    """Curva que passa pelos pontos, com a inclinacao da entrada e da saida dadas e sem passar do ponto entre um e outro."""
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= t + 1e-9); d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(keys, keys[1:])]
    def m(j):
        if j == 0: return first
        if j == len(keys) - 1: return last
        return 0 if d[j - 1] * d[j] <= 0 else 2 * d[j - 1] * d[j] / (d[j - 1] + d[j])
    (a, p), (b, q) = keys[i], keys[i + 1]; w = b - a; u = (t - a) / w; return (2 * u ** 3 - 3 * u * u + 1) * p + (u ** 3 - 2 * u * u + u) * m(i) * w + (3 * u * u - 2 * u ** 3) * q + (u ** 3 - u * u) * m(i + 1) * w
import numpy as np
def spline(xs, ys, first, last):
    """Curva pelos pontos com velocidade e aceleracao continuas; first / last: velocidade nas pontas."""
    xs, ys = np.array(xs, float), np.array(ys, float); n = len(xs); h = np.diff(xs); A = np.zeros((n, n)); v = np.zeros(n); A[0, 0] = A[-1, -1] = 1; v[0], v[-1] = first, last
    for i in range(1, n - 1): A[i, i - 1], A[i, i], A[i, i + 1] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]; v[i] = 3 * (h[i] * (ys[i] - ys[i - 1]) / h[i - 1] + h[i - 1] * (ys[i + 1] - ys[i]) / h[i])
    s = np.linalg.solve(A, v)
    def at(t): i = int(np.clip(np.searchsorted(xs, t) - 1, 0, n - 2)); w = h[i]; u = (t - xs[i]) / w; return float((2 * u ** 3 - 3 * u * u + 1) * ys[i] + (u ** 3 - 2 * u * u + u) * s[i] * w + (3 * u * u - 2 * u ** 3) * ys[i + 1] + (u ** 3 - u * u) * s[i + 1] * w)
    return at
class Gait:
    """A passada. No apoio o pe manda: fica parado no chao e a perna o acompanha. No ar quem manda e a perna: coxa e joelho seguem curvas de gente andando, e o pe vai junto.
    Assim o joelho nunca bate no fim do curso, que e o que faz parecer que ele estala."""
    def __init__(self, body, **k): self.body = body; self.__dict__.update(k); self.ready = False
    def pitch(self, t): return smooth(self.pe, t % 1, self.assenta, self.assenta)      # assenta: a ponta ja vem descendo quando o calcanhar toca
    def sizes(self): u = (REST["upperleg.l"] - REST["lowerleg.l"]).length; return u, (REST["lowerleg.l"] - REST["foot.l"]).length
    def reach_of(self, knee): u, l = self.sizes(); return math.sqrt(u * u + l * l + 2 * u * l * math.cos(math.radians(knee)))
    def planted(self, side, t):
        """Lugar do tornozelo com o pe no chao."""
        s = 1 if side == "l" else -1; pitch = self.pitch(t); rest = REST["foot." + side]; ball = Vector((0, REST["toes." + side].y - .02, 0)); heel = Vector((0, rest.y + .035, 0)); pv = ball if pitch > 0 else heel
        r = turns(("Z", s * self.fora)) @ (pv + turns(("X", pitch)) @ (Vector((0, rest.y, rest.z)) - pv) - Vector((0, rest.y, 0))); return Vector((rest.x + s * self.junto * LEGK, rest.y + (self.chega + self.anda * t) * LEGK, 0)) + r
    def joints(self, way):
        """Coxa (para a frente) e joelho de uma perna que vai do quadril ao tornozelo por este caminho."""
        u, l = self.sizes(); L = min(way.length, (u + l) * .9995); knee = math.degrees(math.acos(max(-1, min(1, (L * L - u * u - l * l) / (2 * u * l))))); return math.degrees(math.atan2(-way.y, -way.z)) + math.degrees(math.asin(max(-1, min(1, l * math.sin(math.radians(knee)) / L)))), knee
    def prepare(self):
        rows, want = [], []; wave = lambda t: [1, math.cos(2 * TAU * t), math.sin(2 * TAU * t), math.cos(4 * TAU * t), math.sin(4 * TAU * t)]
        for i in range(120):
            t = i / 120; p = self.body(t)
            for side, off in (("l", 0), ("r", .5)):
                q = (t + off) % 1
                if q > self.apoio: continue
                _, h = p.world("upperleg." + side); a = self.planted(side, q); L = self.reach_of(smooth(self.dobra, q, 0, 0)); z = a.z + math.sqrt(max(L * L - (a.x - h.x) ** 2 - (a.y - h.y) ** 2, .01)) - h.z; w = smooth(self.peso, q, 0, 0); rows.append([w * v for v in wave(t)]); want.append(w * z)
        for i, v in ((3, self.firme), (4, self.firme)): rows.append([v if j == i else 0 for j in range(5)]); want.append(0)
        A, v = np.array(rows, float), np.array(want, float); w = np.ones(len(v))
        for _ in range(12):                                     # onde a perna ficaria esticada demais, o pedido pesa mais: o quadril desce ate sobrar joelho
            c = np.linalg.lstsq(A * w[:, None], v * w, rcond=None)[0]; over = A @ c - v; over[-2:] = 0; w = np.where(over > .001, w * 1.5, w); w[-2:] = w.max()
        self.high = lambda t: float(np.dot(c, wave(t))) / LEGK; self.ready = True
        def leg(t): p = self.body(t); p.at.z += self.high(t); return self.joints(self.planted("l", t) - p.world("upperleg.l")[1])
        e = .004; z0, z1, y0, y1 = leg(0), leg(e), leg(self.apoio - e), leg(self.apoio)
        self.thigh, self.knee = (spline([self.apoio, *[k[0] for k in keys], 1], [y1[i], *[k[1] for k in keys], z0[i]], (y1[i] - y0[i]) / e, (z1[i] - z0[i]) / e) for i, keys in ((0, self.coxa), (1, self.joelho)))
    def __call__(self, t):
        if not self.ready: self.prepare()
        p = self.body(t); p.at.z += self.high(t)
        for side, off in (("l", 0), ("r", .5)):
            q = (t + off) % 1; s = 1 if side == "l" else -1; pitch = self.pitch(q); _, h = p.world("upperleg." + side)
            if q <= self.apoio: target = self.planted(side, q); toe = 1.0
            else:
                u, l = self.sizes(); knee = max(self.knee(q), 2); L = self.reach_of(knee); tilt = math.radians(self.thigh(q)) - math.asin(l * math.sin(math.radians(knee)) / L); k = (q - self.apoio) / (1 - self.apoio); k = k * k * (3 - 2 * k)
                x = self.planted(side, self.apoio).x * (1 - k) + self.planted(side, 0).x * k - h.x; flat = math.sqrt(L * L - x * x); target = h + Vector((x, -math.sin(tilt) * flat, -math.cos(tilt) * flat)); toe = 1 - .75 * min((q - self.apoio) / .20, 1)
            yaw = turns(("Z", s * self.fora)); p.reach("upperleg." + side, "lowerleg." + side, "foot." + side, target, turns(("Z", s * self.fora * .8)) @ Vector((0, -1, 0)), Vector((0, -1, 0)), yaw @ turns(("X", pitch)), full=.9998); p.set("toes." + side, ("X", -max(pitch, 0) * toe))
        return p
# apoio: parte da volta com o pe no chao; chega: onde o calcanhar toca; anda: quanto o chao corre por volta. Chega o calcanhar, deita a planta, e por ultimo sai a ponta.
def walk(t, armed=False):
    """O calcanhar chega com a perna esticada, o corpo passa por cima dela e o pe de tras empurra ate a ponta."""
    p = Pose(); c = math.cos(TAU * t); q = math.cos(TAU * (t + .04)); up = -math.cos(2 * TAU * (t - .02)); w = math.sin(TAU * t)
    p.at = Vector((.020 * w, 0, 0))
    p.set("hips", ("X", 3), ("Y", -4.5 * w), ("Z", -12 * c)); p.set("spine", ("X", 1.5), ("Y", 3.4 * w), ("Z", 10 * c)); p.set("chest", ("X", 2 - 2 * up), ("Y", 2 * w), ("Z", 13 * q)); p.set("head", ("X", -4 + 2.4 * up), ("Y", -1.8 * w), ("Z", -10.5 * q))
    for side, off in (("l", 0), ("r", .5)):
        k = math.cos(TAU * (t + off - .03)); e = math.cos(TAU * (t + off - .13)); p.arm(side, 75, 4 + 36 * k, 28 - 20 * e, 8, inward=max(-k, 0) * 12)
        if side == "r" and armed: aim(p, "r", (-.16, -.90, -.24 - .30 * k))
    return p
# apoio: parte da volta com o pe no chao; chega: onde o calcanhar toca; anda: quanto o chao corre por volta; pe: inclinacao (< 0: calcanhar embaixo e ponta para cima).
# dobra: joelho desejado no apoio, de onde sai a altura do quadril; coxa e joelho: a perna no ar.
STEPS = dict(apoio=.62, chega=-.285, anda=1.10, fora=7, junto=-.018, firme=4.0, assenta=170,
    pe=[(0, -19), (.05, -9), (.11, 0), (.34, 0), (.42, 4), (.52, 17), (.57, 30), (.62, 47), (.67, 57), (.74, 31), (.80, 5), (.86, -9), (.94, -21), (1, -19)],
    dobra=[(0, 14), (.06, 17), (.13, 20), (.22, 18), (.33, 13), (.42, 12), (.50, 18), (.57, 29), (.62, 40)], peso=[(0, 3), (.12, 1), (.45, 1), (.52, .5), (.62, .3)],
    coxa=[(.71, 20), (.80, 31), (.89, 32), (.955, 28)], joelho=[(.71, 67), (.80, 55), (.89, 28), (.955, 15.5)])
WALK = Gait(walk, **STEPS); bake("andar", .84, WALK); bake("andar_armado", .84, Gait(lambda t: walk(t, True), **STEPS))
def run(t, armed=False):
    p = Pose(); c = math.cos(TAU * (t - .02)); q = math.cos(TAU * (t + .02)); up = -math.cos(2 * TAU * (t - .155)); w = math.sin(TAU * t); late = -math.cos(2 * TAU * (t - .21))      # mais baixo no meio do apoio, mais alto no meio do voo
    p.at = Vector((.012 * w, -.02, 0))
    p.set("hips", ("X", 11), ("Y", -5 * w), ("Z", -19 * c)); p.set("spine", ("X", 6), ("Y", 3.5 * w), ("Z", 17 * c)); p.set("chest", ("X", 7 - 3.5 * late), ("Y", 2.5 * w), ("Z", 24 * q)); p.set("head", ("X", -19 + 4 * late), ("Y", -1.5 * w), ("Z", -20 * q))
    for side, off in (("l", 0), ("r", .5)):                     # atras o cotovelo abre, na frente ele fecha e a mao chega perto do queixo
        k = math.cos(TAU * (t + off - .02)); e = math.cos(TAU * (t + off - .10)); r_ = side == "r" and armed
        p.arm(side, 66 if r_ else 70, 6 + (54 if r_ else 62) * k, 86 - 24 * e, 6, inward=(2 if r_ else 10) + max(-k, 0) * (10 if r_ else 18))
        if r_: aim(p, "r", (-.46, -.74, .46 - .34 * k))      # a arma fica para fora e para a frente, longe das pernas
    return p
PACES = dict(apoio=.27, chega=-.245, anda=2.36, fora=4, junto=-.034, firme=12.0, assenta=170,
    pe=[(0, -17), (.035, -8), (.07, 0), (.12, 2), (.17, 15), (.22, 37), (.27, 59), (.35, 84), (.45, 97), (.55, 82), (.64, 46), (.73, 12), (.82, -10), (.93, -20), (1, -17)],
    dobra=[(0, 27), (.06, 32), (.13, 35), (.20, 34), (.27, 32)], peso=[(0, 2), (.10, 1), (.20, 1), (.27, 3)],
    coxa=[(.37, -14), (.50, 12), (.63, 45), (.75, 58), (.86, 48), (.95, 33)], joelho=[(.37, 56), (.50, 95), (.61, 106), (.75, 78), (.86, 43), (.95, 27)])
RUN = Gait(run, **PACES); bake("correr", .60, RUN); bake("correr_armado", .60, Gait(lambda t: run(t, True), **PACES))

# ------------------------------------------------------------ cair de costas e levantar, com o corpo mesmo encostando no chao
def flow(keys, t):
    """Curva suave por varios valores ao mesmo tempo, parada nas duas pontas."""
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= t + 1e-9); a, b = keys[i], keys[i + 1]; w = b[0] - a[0]; u = min((t - a[0]) / w, 1); out = []
    def slope(j, k): return 0 if j in (0, len(keys) - 1) else (keys[j + 1][k] - keys[j - 1][k]) / (keys[j + 1][0] - keys[j - 1][0]) * (1 if (keys[j + 1][k] - keys[j][k]) * (keys[j][k] - keys[j - 1][k]) > 0 else 0)
    for k in range(1, len(a)): out.append((2 * u ** 3 - 3 * u * u + 1) * a[k] + (u ** 3 - 2 * u * u + u) * w * slope(i, k) + (3 * u * u - 2 * u ** 3) * b[k] + (u ** 3 - u * u) * w * slope(i + 1, k))
    return out
def ground(v, down=0.0):
    """Quadril (tras, altura), giros do tronco e da cabeca, pes (tras, altura, ponta), joelhos (para cima, para fora) e bracos (abaixa, tras, dobra)."""
    y, z, hip, spine, chest, head, side_, ly, lz, lp, ry, rz, rp, up, lout, rout, *arms = v; p = Pose(); p.at = Vector((0, y, z - REST["hips"].z)) / LEGK
    p.set("hips", ("X", hip)); p.set("spine", ("X", spine)); p.set("chest", ("X", chest)); p.set("head", ("X", head), ("Z", side_))
    for s, side, dy, dz, tip, out in ((1, "l", ly, lz, lp, lout), (-1, "r", ry, rz, rp, rout)):
        n = "foot." + side; pole = Vector((s * out, up - 1, up)).normalized()
        p.reach("upperleg." + side, "lowerleg." + side, n, Vector((REST[n].x + s * .02 * (1 + out), REST[n].y + dy, dz)), pole, Vector((0, -1, 0)), turns(("X", tip), ("Z", s * (10 + 22 * out))))
    p.arm("l", *arms[:3]); p.arm("r", *arms[3:]); aim(p, "r", Vector((-.16, -.84, -.52)).lerp(Vector((-.80, -.60, .03)), down)); return p      # caido, a arma deita no chao
AN = REST["foot.l"].z; HZ = REST["hips"].z; UPRIGHT = (0, HZ - .006, 0, 0, 0, 0, 0, 0, AN, 0, 0, AN, 0, 0, .1, .1, 66, 0, 14, 66, 0, 14)
LYING = (.56, .138, -89, -1, 0, 5, 16, -.03, .100, -70, .15, .112, -34, 1, .25, .9, 40, 13, 10, 50, 11, 16)
bake("cair", 0.9, lambda t: ground(flow([(0, *UPRIGHT),
    (.15, .03, .72, -8, -6, -6, 14, 0, 0, AN, 0, 0, AN, 0, 0, .1, .1, 42, -25, 40, 48, -20, 50),
    (.38, .22, .50, -24, 8, 6, 22, 0, 0, AN, 0, 0, AN, 0, .2, .1, .3, 24, -35, 45, 28, -30, 45),
    (.58, .46, .22, -52, 10, 8, 26, 0, -.01, .10, -25, .06, AN, -8, .7, .15, .5, 20, -6, 30, 24, -8, 30),
    (.74, .55, .142, -85, 0, 0, 22, 2, -.03, .102, -60, .12, .114, -28, 1, .2, .7, 28, 8, 20, 34, 6, 28),
    (.84, .56, .150, -87, -1, 0, 3, 8, -.03, .10, -66, .14, .112, -33, 1, .25, .85, 34, 6, 16, 44, 4, 24), (1, *LYING)], t), line([(.10, 0), (.74, 1)], t)), loop=False)
bake("levantar", 1.1, lambda t: ground(flow([(0, *LYING),
    (.24, .52, .155, -42, 18, 14, 12, 0, .02, .115, -12, .10, AN, 0, .8, .2, .4, 40, 38, 10, 40, -30, 40),
    (.46, .30, .25, 14, 20, 14, -10, 0, 0, AN, 0, .03, AN + .012, 8, .4, .25, .35, 48, 24, 16, 60, -45, 50),
    (.66, .13, .41, 34, 16, 8, -22, 0, 0, AN, 0, .01, AN, 0, .1, .2, .25, 62, -28, 48, 62, -20, 45),
    (.85, .03, .65, 14, 6, 4, -8, 0, 0, AN, 0, 0, AN, 0, 0, .1, .1, 66, -6, 25, 66, -4, 25), (1, *UPRIGHT)], t), line([(.20, 1), (.80, 0)], t)), loop=False)
