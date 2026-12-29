"""Corpo do molde, anel por anel, nas medidas do desenho. Rodado por corpo.py."""
sys.path.insert(0, HERE); import medidas_molde as MM
D, PX = MM.D, MM.S; mz, my = MM.Z, MM.Y
def dense(rows, n):
    """Aneis a mais entre os medidos, com curva suave."""
    ys = [r[0] for r in rows]; out = []
    for i in range(n): y = ys[0] + (ys[-1] - ys[0]) * i / (n - 1); out.append([y] + [MM.smooth([(r[0], r[k]) for r in rows], y) for k in range(1, len(rows[0]))])
    return out
def keep(rows, n):
    """Como dense, mas sem perder o primeiro e os dois ultimos (as barras de pano sao quinas)."""
    return dense(rows[:-1], n) + [rows[-1]]
def torso(rows, e, weight): return [((0, (my(b) + my(f)) / 2, mz(y)), (w * PX, 0, 0), (0, -(my(b) - my(f)) / 2, 0), e(y) if callable(e) else e, weight(mz(y))) for y, w, b, f in rows]
def limb(rows, e, weight): return [(((o + i) / 2 * PX, (my(b) + my(f)) / 2, mz(y)), ((o - i) / 2 * PX, 0, 0), (0, -(my(b) - my(f)) / 2, 0), e, weight(mz(y))) for y, o, i, b, f in rows]
J = {k: Vector((x * PX, my(s), mz(y))) for k, (x, y, s) in D["joints"].items()}
def spine_w(z):
    if z < J["spine"].z + 25: return mix("hips", "spine", (z - J["spine"].z + 30) / 55)
    return mix("spine", "chest", (z - J["chest"].z + 40) / 80)
# cada peca tem o seu lugar na pintura, em 256 x 256: (x, y, largura, altura)
UV_SHIRT, UV_SHORTS, UV_CLOTH, UV_LEG, UV_ARM, UV_NECK, UV_FOOT, UV_SKIN = (0, 0, 120, 64), (0, 64, 120, 64), (0, 94, 120, 34), (120, 0, 60, 84), (180, 0, 60, 84), (120, 84, 60, 20), (120, 104, 40, 30), (250, 100, 4, 4)
def by_height(p, box, top, low, first=0):
    for q, t in p.f[first:]:
        for j, i in enumerate(q): t[j] = (t[j][0], 1 - (box[1] + .4 + (box[3] - .8) * min(max((top - p.v[i].z) / (top - low), 0), 1)) / 256)
def flat_paint(p, box, wide, top, low, middle=lambda z: None):
    """Pintura vista de frente: o desenho cai no pano sem torcer. Metade da largura para a frente, o resto para as costas."""
    for q, t in p.f:
        left = sum(p.v[i].x for i in q) >= 0
        for j, i in enumerate(q):
            v = p.v[i]; x = min(abs(v.x) / wide, 1) / 4; front = v.y < p.c[i].y + .01; u = (.5 - x if left else .5 + x) if front else (x if left else 1 - x)
            t[j] = ((box[0] + .4 + (box[2] - .8) * u) / 256, 1 - (box[1] + .4 + (box[3] - .8) * min(max((top - v.z) / (top - low), 0), 1)) / 256)
neck = Part("Pescoco", UV_NECK); neck.loft(torso(dense(D["neck"][::-1], 12), 2.0, lambda z: mix("chest", "head", (z - J["head"].z + 60) / 60)), 16, (True, True))
shirt = Part("Camiseta", UV_SHIRT); shirt.loft(torso(keep(D["shirt"], 24), 2.45, spine_w), 28, (False, True)); flat_paint(shirt, UV_SHIRT, max(r[1] for r in D["shirt"]) * PX, mz(D["shirt"][0][0]), mz(D["shirt"][-2][0]))
def thigh_z(z): return min(max((J["upperleg"].z + 40 - z) / 80, 0), 1)
# calcao: uma peca so. O anel do quadril se divide em dois na virilha.
shorts = Part("Calcao", UV_SHORTS); N2 = 14; IN_ = 7
def short_w(x, z): k = thigh_z(z); k = k * k * (3 - 2 * k); s = min(max(.5 + x / 26, 0), 1); return {b: w for b, w in (("hips", 1 - k), ("upperleg.l", k * s), ("upperleg.r", k * (1 - s))) if w > .001}
def add_v(v, c): shorts.v.append(Vector(v)); shorts.c.append(Vector(c)); shorts.w.append(short_w(v[0], v[2])); return len(shorts.v) - 1
hip_rings = []
for y, w, b, f in dense(D["shorts"], 8):
    cy, ry, z = (my(b) + my(f)) / 2, (my(b) - my(f)) / 2, mz(y); hip_rings.append([add_v((w * PX * sup(math.sin(math.pi * i / N2), 2.5), cy + ry * sup(math.cos(math.pi * i / N2), 2.5), z), (0, cy, z)) for i in range(2 * N2)])
quad = lambda *q: shorts.f.append((list(q), [(0, 0)] * len(q)))
for a, b in zip(hip_rings, hip_rings[1:]):
    for i in range(2 * N2): j = (i + 1) % (2 * N2); quad(a[i], a[j], b[j], b[i])
last = hip_rings[-1]; yb, yf = shorts.v[last[0]].y, shorts.v[last[N2]].y; zc = mz(D["crotch"]); z0 = shorts.v[last[0]].z
bridge = [add_v((0, yf + (yb - yf) * k / IN_, zc + (z0 - zc) * (abs(2 * k / IN_ - 1) ** 3)), (0, (yb + yf) / 2, zc)) for k in range(1, IN_)]      # da frente para tras, por baixo
for s in (1, -1):
    ring_ = [last[(s * i) % (2 * N2)] for i in range(N2 + 1)] + bridge
    for n_, (y, o, i_, b, f) in enumerate(keep(D["shorts_leg"], 8) + [[D["shorts_leg"][-1][0] - 22, D["shorts_leg"][-1][1] - 2, D["shorts_leg"][-1][2] + 2, D["shorts_leg"][-1][3] + 2, D["shorts_leg"][-1][4] - 2]]):
        cx, rx, cy, ry, z = (o + i_) / 2 * PX, (o - i_) / 2 * PX, (my(b) + my(f)) / 2, (my(b) - my(f)) / 2, mz(y); ang = [math.pi * i / N2 for i in range(N2 + 1)] + [math.pi + math.pi * k / IN_ for k in range(1, IN_)]
        new = [add_v((s * (cx + rx * sup(math.sin(t), 2.35)), cy + ry * sup(math.cos(t), 2.35), z), (s * cx, cy, z)) for t in ang]
        for k in range(len(ang)): j = (k + 1) % len(ang); quad(*((ring_[k], ring_[j], new[j], new[k]) if s > 0 else (ring_[k], new[k], new[j], ring_[j])))
        ring_ = new
flat_paint(shorts, UV_SHORTS, max(r[1] for r in D["shorts_leg"]) * PX, mz(D["shorts"][0][0]), mz(D["shorts_leg"][-2][0]))
def thigh_w(z): return mix("upperleg.l", "hips", (z - J["upperleg"].z + 35) / 75)
def shin_w(z): return mix("lowerleg.l", "upperleg.l", (z - J["lowerleg"].z + 26) / 52) if z > (J["lowerleg"].z + J["foot"].z) / 2 else mix("foot.l", "lowerleg.l", (z - J["foot"].z + 14) / 34)
leg = Part("Perna.l", UV_LEG); leg.loft(limb(dense(D["leg"], 19), 2.05, shin_w), 16)
foot = Part("Pe.l", UV_FOOT)
def toe_w(y): return mix("foot.l", "toes.l", (J["toes"].y + 14 - y) / 26)
foot.loft([((x * PX, my(s), h * PX * .5 + (2 if h < 20 else 0)), (w * PX, 0, 0), (0, 0, h * PX * .5), 2.5, toe_w(my(s))) for s, x, w, h in dense(D["foot"], 13)], 14)
for off, tip, r in D["toes"]:
    a, b, cx_ = my(D["toe_from"]), my(tip), D["foot"][-2][1]
    foot.loft([(((cx_ + off) * PX, a + (b - a) * t, r * PX * (.95 - .10 * t)), (r * PX * k, 0, 0), (0, 0, r * PX * k * .92), 2.2, {"toes.l": 1.0}) for t, k in ((0, .85), (.35, 1), (.75, 1.0), (.94, .72), (1.0, .35))], 8, uv=UV_SKIN)
# braco: aberto na horizontal, medido ao longo do eixo do desenho
SX, SZ = D["shoulder"][0] * PX, mz(D["shoulder"][1]); LU, LF, LH = (v * PX for v in D["arm"]); SY = my(D["side"] - 8)
def arm_w(d): return mix("chest", "upperarm.l", (d + 34) / 52) if d < LU * .5 else mix("upperarm.l", "lowerarm.l", (d - LU + 20) / 40) if d < LU + LF * .5 else mix("lowerarm.l", "wrist.l", (d - LU - LF + 14) / 22)
arm = Part("Braco.l", UV_ARM); arm.loft([((SX + d * PX, SY, SZ + up * PX), (0, -ry * PX, 0), (0, 0, rz * PX), 2.1, arm_w(d * PX)) for d, ry, rz, up in dense(D["arm_r"], 22)], 14)
SKIN, W0 = UV_SKIN, 378; HK = LH / 102; WR = D["arm_r"][-1][1] * PX / 24
KNUCKLE, MIDDLE = 429, 452
def finger_w(x): return mix("hand.l", "dedos.l", (x - KNUCKLE + 7) / 14) if x < 441 else mix("dedos.l", "pontas.l", (x - MIDDLE + 6) / 12)
def thumb_w(x): return mix("hand.l", "polegar.l", (x - 394) / 14) if x < 416 else mix("polegar.l", "polegar_ponta.l", (x - 420) / 14)
def to_hand(x, y=0.0, z=0.0):
    """Medidas da mao (punho em 378) para o corpo; no punho ela afina ate o braco."""
    k = WR + (HK - WR) * min(max((x - 380) / 24, 0), 1); return Vector((SX + LU + LF + (x - W0) * HK, SY + y * k, SZ + z * k)), k
hand = Part("Mao.l", SKIN)
def hand_ring(c, a, b, e, w): at_, k = to_hand(*c); return (at_, Vector(a) * k, Vector(b) * k, e, w)
hand.loft([hand_ring((x, y, z), (0, -ry, 0), (0, 0, rz), e, mix("wrist.l", "hand.l", (x - 372) / 26)) for x, y, z, ry, rz, e in spline([(362, 4, 0, 19, 17, 2.1), (380, 3, 0, 25, 20, 2.2), (400, 1, 1, 31, 18, 2.5), (418, 0, 1, 35, 16, 2.7), (432, 0, 0, 33, 13, 2.7), (438, 0, -1, 28, 9, 2.5)], 8)], 14)
for y, size, r in ((-24.5, 45, 8.6), (-8, 50, 9.0), (8.5, 47, 8.8), (24, 38, 7.8)):
    k = size / 50; hand.loft([hand_ring((x, y * (1 + 0.0015 * (x - 420)), z), (0, -rr, 0), (0, 0, rr * 1.05), 2.2, finger_w(x)) for x, z, rr in ((420, -1, r), (430, 0, r * 1.05), (430 + 11 * k, 0, r), (MIDDLE - 1, -0.5, r * 0.98), (MIDDLE + 7, -1, r * 0.98), (430 + 42 * k, -1.5, r * 0.9), (430 + 48 * k, -2, r * 0.55))], 8)
hand.loft([hand_ring((x, y, z), (r * 0.72, r * 0.69, 0), (0, 0, r), 2.2, thumb_w(x)) for x, y, z, r in ((390, -12, -4, 13), (401, -27, -8, 12.5), (414, -40, -12, 11), (427, -49, -15, 10), (437, -54, -17, 8.6), (442, -56, -18, 5))], 8)
parts = [head, *face_parts, neck, shirt, shorts]
for p in (ear, leg, foot, arm, hand): parts += [p, p.mirrored()]
def place(p, v, c, kind=None): return Vector((v.x * MM.HS, v.y * MM.HS + MM.HY, MM.CHIN + (v.z - 735) * MM.HS)) if p.name.split(".")[0] in ("Cabeca", "Orelha") else Vector(v)
U = {"root": (0, 0, 0), **{k: tuple(J[k]) for k in ("hips", "spine", "chest", "head")}, **{k + ".l": tuple(J[k]) for k in ("upperleg", "lowerleg", "foot", "toes")}, "upperarm.l": (SX, SY, SZ), "lowerarm.l": (SX + LU, SY, SZ), "wrist.l": (SX + LU + LF, SY, SZ)}
for k, c in {"hand.l": (398, 0, 0), "handslot.l": (440, 0, -21), "dedos.l": (KNUCKLE, 0, 0), "pontas.l": (MIDDLE, 0, -1), "polegar.l": (401, -27, -8), "polegar_ponta.l": (426, -48, -15)}.items(): U[k] = tuple(to_hand(*c)[0])
