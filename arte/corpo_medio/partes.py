"""Corpo do Gehena na proporcao media: pele esculpida numa peca so, orelha, regata e calcao com dobras. Rodado por corpo.py."""
sys.path.insert(0, HERE); import medidas_molde as MM, regioes as RG
from regioes import *
exec(compile(open(os.path.join(HERE, "barro.py"), encoding="utf8").read(), "barro.py", "exec"))
bpy.ops.wm.read_factory_settings(use_empty=True)
PX = MM.S; lerp = lambda a, b, t: a + (b - a) * t
def soft(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def dense(rows, n):
    ys = [r[0] for r in rows]; out = []
    for i in range(n): y = ys[0] + (ys[-1] - ys[0]) * i / (n - 1); out.append([y] + [MM.smooth([(r[0], r[k]) for r in rows], y) for k in range(1, len(rows[0]))])
    return out
def torso(rows, e): return [((0, (my(b) + my(f)) / 2, mz(y)), (w * PX, 0, 0), (0, -(my(b) - my(f)) / 2, 0), e, {}) for y, w, b, f in rows]
def limb(rows, e): return [(((o + i) / 2 * PX, (my(b) + my(f)) / 2, mz(y)), ((o - i) / 2 * PX, 0, 0), (0, -(my(b) - my(f)) / 2, 0), e, {}) for y, o, i, b, f in rows]
J = {k: Vector((x * PX, my(s), mz(y))) for k, (x, y, s) in D["joints"].items()}
row = lambda name, y: [MM.smooth([(r[0], r[k]) for r in D[name]], y) for k in range(1, len(D[name][0]))]
CAV = []                                                                              # fundo das dobras, para a pintura: (textura, lugar, quanto)
def model(name, v, t, n, weight, place_uv, thin=None, mat="Corpo"):
    p = Part(name, (0, 0, 1, 1), mat); p.v = [Vector(a) for a in v]; p.c = p.v[:]; p.n = [Vector(a) for a in n]; p.w = [weight(a) for a in p.v]
    for q in t: k = sum((p.n[i] for i in q), Vector()).normalized(); p.f.append((list(map(int, q)), [(a / 256, 1 - b / 256) for a, b in place_uv([p.v[i] for i in q], k)]))
    p.thin = [thin(a) for a in p.v] if thin else [1.0] * len(p.v); return p

# ============================================================ pele
CLAY = Part("barro", (0, 0, 1, 1)); SKIN_IN = 3.6; CH = D["chin"][0]; NL = D["neckline"]; YCL = NL[-1][1] - 19      # altura das claviculas
top_ = [(y, w - SKIN_IN, b + SKIN_IN, f - SKIN_IN) for y, w, b, f in D["shirt"][:-1]]
CLAY.loft(torso(dense(top_, 60)[:46], 2.4), 44); CLAY.loft(torso(dense(D["neck"][::-1], 26), 2.0), 30)
def skin_front(x, y, bulge, r, back=False):
    """Ponto na frente (ou nas costas) do tronco, enterrado para so sobrar "bulge" para fora."""
    w, b, f = [MM.smooth([(q[0], q[k]) for q in top_], y) for k in (1, 2, 3)]; c, ry = (my(b) + my(f)) / 2, (my(b) - my(f)) / 2; d = ry * max(1 - min(abs(x) / w, 1) ** 2.4, 0) ** (1 / 2.4); return (x, c + d - r + bulge if back else c - d + r - bulge, mz(y), r)
def neck_at(deg, y, bulge, r): w, b, f = row("neck", y); a = math.radians(deg); return (max(w - r + bulge, 1) * math.sin(a), (my(b) + my(f)) / 2 - max((my(b) - my(f)) / 2 - r + bulge, 1) * math.cos(a), mz(y), r)
NB = D["neck"][0][0]
for s in (1, -1):
    flip = lambda q: [(s * a, *k) for a, *k in q]
    ropeto(CLAY, flip([neck_at(118, CH - 34, 1.5, 9), neck_at(88, CH - 8, 2.0, 8.5), neck_at(56, CH + 16, 2.4, 7), neck_at(30, lerp(CH + 16, YCL, .62), 2.6, 5.6), skin_front(6.5, YCL - 1, 2.4, 5)]))       # musculo do pescoco
    ropeto(CLAY, flip([skin_front(8, YCL, 2.2, 5.6), skin_front(26, YCL - 5, 2.6, 5.2), skin_front(46, YCL - 11, 2.6, 5.2), skin_front(66, YCL - 15, 2.4, 6), (SX - 12, SY - 12, SZ + 24, 8)]))                                  # clavicula
    ropeto(CLAY, flip([neck_at(150, CH + 4, 2, 13), skin_front(26, NB - 16, 1.5, 15, True), skin_front(56, NB - 4, 1.5, 14, True), (SX - 14, SY + 9, SZ + 17, 13)]))                                          # trapezio
HB = MM.HS; CLAY.loft([((0, (b + 6) / 2, z), (w, 0, 0), (0, -(b - 6) / 2, 0), 2.1, {}) for z, w, b in spline([(872, 50, 67), (858, 49.5, 65.5), (848, 48.5, 62.5), (842, 47, 59), (836, 44.5, 55.6), (830, 41.5, 52.6), (822, 38.5, 49.2), (814, 36, 46.6), (806, 34, 44.6), (796, 32.4, 43)], 40)], 34)      # nuca: desce do cranio ate o pescoco numa curva so
blob(CLAY, (0, neck_at(0, CH + 22, 1.2, 6)[1], mz(CH + 22)), (6, 6, 9))
# braco
A = [r for r in dense(D["arm_r"], 34) if r[0] * PX < LU + LF - 14]
CLAY.loft([((SX + d * PX, SY, SZ + up * PX), (0, -ry * PX, 0), (0, 0, rz * PX), 2.1, {}) for d, ry, rz, up in A] + [((WX - 5, SY, SZ), (0, -17.2, 0), (0, 0, 13.4), 2.2, {}), ((WX + 12, SY, SZ), (0, -20 * HK, 0), (0, 0, 12.5), 2.3, {})], 30)
blob(CLAY, (SX + 16, SY - 1, SZ + 9), (42, 37, 26), ("Y", 8)); blob(CLAY, (SX + LU * .56, SY - 11, SZ - 3), (38, 20.5, 20)); blob(CLAY, (SX + LU * .50, SY + 11, SZ + 2), (44, 20, 21))
blob(CLAY, (SX + LU + 26, SY - 7, SZ + 6), (36, 20, 20.5)); blob(CLAY, (SX + LU + 30, SY + 6, SZ - 5), (38, 20, 20)); blob(CLAY, (SX + LU + 1, SY + 20, SZ + 1), (11, 9, 9)); blob(CLAY, (WX - 10, SY + 10.5, SZ + 6.5), (10, 7, 7))
# mao
def put(q, grow=0.0): return [(*hand(x, y, z), r * HK + grow) for x, y, z, r in q]
CLAY.loft([(hand(x, y, z), (0, -ry * HK, 0), (0, 0, rz * HK), e, {}) for x, y, z, ry, rz, e in [(378, 0, 0, 16.5, 12, 2.2), (388, 0, 0, 20, 12, 2.3), (400, 0, 0, 25.5, 11.5, 2.5), (412, 0, .5, 30, 11, 2.6), (424, 0, 1, 32, 9.6, 2.6), (433, .5, 1.5, 31, 7.6, 2.4)]], 30)
for q in FINGERS.values():
    ropeto(CLAY, put(q, .5), 14, 30); k = q[1]; blob(CLAY, hand(k[0] - 1, k[1], k[2] + 5.0), (6.6 * HK, 5.6 * HK, 5.6 * HK)); ropeto(CLAY, put([(395, k[1] * .42, 8.6, 2.6), (412, k[1] * .72, 9.0, 2.8), (k[0] - 5, k[1], k[2] + 7.2, 3.0)]), 10, 10)
    tip = q[-1]; blob(CLAY, hand(tip[0] - 2.5, tip[1], tip[2] - 1.6), (6.2 * HK, 5.6 * HK, 5.0 * HK))
ropeto(CLAY, put(THUMB, .5), 16, 30); blob(CLAY, hand(403, -19, -8), (19 * HK, 11.5 * HK, 10.5 * HK), ("Z", -38)); blob(CLAY, hand(403, 17, -6.5), (21 * HK, 10 * HK, 9 * HK), ("Z", 8)); blob(CLAY, hand(416, -27, -3), (13 * HK, 8 * HK, 5 * HK), ("Z", -30)); blob(CLAY, hand(443, -61.5, -20), (6.4 * HK, 6 * HK, 5.4 * HK))
for x, y, z in ((427, -20, -4.5), (430, -4, -4.5), (427, 12, -4.5)): blob(CLAY, hand(x, y, z), (8 * HK, 8 * HK, 5.5 * HK))
# perna
CLAY.loft(limb(dense(D["leg"], 46), 2.05), 30); KZ, AZ = J["lowerleg"].z, J["foot"].z
def leg_at(z): o, i, b, f = row("leg", (1000 - z)); return (o + i) / 2 * PX, (o - i) / 2 * PX, my(f), my(b)
cx, rx, yf, yb = leg_at(KZ + 6); blob(CLAY, (cx, yf + 10.2, KZ + 7), (16, 11.5, 20)); cx, rx, yf, yb = leg_at(KZ + 42); blob(CLAY, (cx - 12, yf + 16, KZ + 36), (13, 16, 22)); blob(CLAY, (cx + 13, yf + 17, KZ + 44), (13, 16, 24))
z = lerp(AZ, KZ, .66); cx, rx, yf, yb = leg_at(z); blob(CLAY, (cx - 9, yb - 17, z - 4), (17, 19, 44)); blob(CLAY, (cx + 10, yb - 17, z + 6), (16, 18.5, 40)); ropeto(CLAY, [(leg_at(q)[0] - 3, leg_at(q)[2] + 5.4, q, 7) for q in (KZ - 22, lerp(AZ, KZ, .55), AZ + 36)])
cx, rx, yf, yb = leg_at(AZ + 8); blob(CLAY, (cx - rx + 4, J["foot"].y - 5, AZ + 13), (8, 10, 11)); blob(CLAY, (cx + rx - 4, J["foot"].y + 3, AZ + 5), (8, 9.5, 11)); ropeto(CLAY, [(leg_at(AZ + 90)[0], leg_at(AZ + 90)[3] - 9, AZ + 90, 9), (cx, yb - 7.4, AZ + 26, 7.6), (cx, yb - 7, AZ - 4, 8.5), (cx, my(D["foot"][1][0]) - 6, 20, 13)])
CLAY.loft([((x * PX, my(s), h * PX * .5), (w * PX, 0, 0), (0, 0, h * PX * .5), 2.5, {}) for s, x, w, h in [(q[0], q[1], q[2], q[3] * (1 - .38 * soft((q[0] - 745) / 28))) for q in dense(D["foot"], 60) if q[0] < D["toe_from"] + 7]], 30)
TOES = []; cx = D["foot"][-2][1]
for off, tip, r in D["toes"]:
    a, b, x, r = my(D["toe_from"]), my(tip), (cx + off) * PX, r * PX * .88; q = [(x - (x - cx) * .12, a + 14, r * 1.15, r * .95), (x, a, r * 1.25, r * .98), (x, lerp(a, b, .5), r * 1.22, r * .92), (x + .5, b + r * .9, r * .98, r * .96)]; TOES.append(q); ropeto(CLAY, q, 14, 14)

VOX = float(os.environ.get("GRAO", "1.3")); V, T = tris_of(CLAY); V, T = modified(to_mesh(V, T), "REMESH", mode="VOXEL", voxel_size=VOX, use_smooth_shade=True)
E_ = edges_of(T); V = spread(E_, len(V), V, int(8 / VOX)); more = spread(E_, len(V), V, int(26 / VOX)); hx = V[:, 0] > WX - 16; ft = V[:, 2] < 30; keep_ = (np.clip((V[:, 0] - (WX - 30)) / 24, 0, 1) + np.clip((34 - V[:, 2]) / 14, 0, 1) * np.clip((my(D["toe_from"]) + 24 - V[:, 1]) / 20, 0, 1)).clip(0, 1)[:, None]; V = more + (V - more) * keep_
V, T = cut(V, T, lambda v: v[:, 0]); V[np.abs(V[:, 0]) < 1e-4, 0] = 0
low, high = mz(D["crotch"]) - 8, mz(RG.ARM_Y + 36); V, T = cut(V, T, lambda v: np.where(v[:, 2] > (low + high) / 2, v[:, 2] - high, low - v[:, 2]))
V, T = cut(V, T, lambda v: 858 - v[:, 2])          # dentro da cabeca nao precisa de pele
print("ARGILA", len(V), len(T)); cav = hollows(V, T, VOX, 4.2); N_ = normals_of(V, T)
for p, n, c in zip(V.tolist(), N_.tolist(), cav.tolist()): CAV.append((*uv(where(*p, n), *p), c))
TOE, FX = my(D["toe_from"]), D["foot"][-2][1] * PX
def puff(P):
    """Maos e pes incham antes de virar quadrados: saem com a malha duas a tres vezes mais miuda que o resto."""
    KN, EL = J["lowerleg"].z, SX + LU; P = swell(P, 1, (FX, 0, 14), [(TOE - 6, 1.55), (TOE + 34, 1)], lambda p: p[:, 2] < 60); P = swell(P, 2, (FX, J["foot"].y, 0), [(75, 1.6), (230, 1), (400, 1)], lambda p: p[:, 2] < 400, [(KN - 52, 1), (KN - 24, 1.6), (KN + 24, 1.6), (KN + 52, 1)])
    return swell(P, 0, (0, SY, SZ), [(0, 1), (EL + 20, 1), (WX - 6, 2.3), (WX + 40, 2.3), (WX + 58, 2.8)], lambda p: p[:, 2] > 400, [(SX - 50, 1), (SX - 24, 1.7), (SX + 28, 1.7), (SX + 56, 1), (EL - 50, 1), (EL - 24, 1.7), (EL + 24, 1.7), (EL + 50, 1)])
v, t, n, _ = rings(V, T, 12, puff, "pele", lambda p: (p[:, 2] < 842) & (p[:, 2] > high + 14) | (p[:, 2] < low - 30), 3.3); CK = KDTree(len(V)); [CK.insert(p, i) for i, p in enumerate(V)]; CK.balance(); skin_cav = cav
for i, p in enumerate(v):                                          # a luz da nuca continua a luz da cabeca, sem degrau
    if p[2] > 806 and p[0] < WX * .5: h = Vector((p[0], (p[1] - MM.HY - 6 * HB) / 1.32, (p[2] - MM.CHIN - 123 * HB) / 1.9)).normalized(); k = soft((p[2] - 806) / 30) * soft((p[1] + 6) / 20); n[i] = (n[i] * (1 - k) + h * k).normalized()

JP = {f: [q[i] for i in JOINTS] for f, q in FINGERS.items()}; JP["polegar"] = [THUMB[1], THUMB[2], THUMB[4]]; CHAIN = {**FINGERS, "polegar": THUMB}
BONES = {f: [f"{f}{i + 1}" for i in range(3)] for f in CHAIN}
def merge(*sets):
    out = {}
    for k, w in sets:
        for b, x in w.items(): out[b] = out.get(b, 0) + x * k
    top = sorted(out.items(), key=lambda q: -q[1])[:4]; s = sum(x for _, x in top); return {b: x / s for b, x in top if x / s > .004}
def along(f, p):
    """Distancia ate o dedo e o osso que manda ali."""
    q = CHAIN[f]; best = (1e9, 0); s = 0; at = []
    for i in range(len(q)):
        at.append(s)
        if i < len(q) - 1:
            a, b = Vector(q[i][:3]), Vector(q[i + 1][:3]); d = b - a; k = min(max((p - a).dot(d) / d.dot(d), 0), 1); far = (p - a - d * k).length - lerp(q[i][3], q[i + 1][3], k)
            if far < best[0]: best = (far, s + d.length * k)
            s += d.length
    w = {"hand.l": 1.0}
    for bone, i in zip(BONES[f], (1, 2, 4) if f == "polegar" else JOINTS): t = soft((best[1] - at[i] + 4.5) / 9); w = {**{k: x * (1 - t) for k, x in w.items()}, bone + ".l": t}
    return best[0], w
def fan(a, half_, b, x, wide):
    """Junta com osso auxiliar: o meio da dobra segue um osso que gira so metade, e a carne nao achata."""
    return mix(a, half_, soft((x + wide) / wide)) if x < 0 else mix(half_, b, soft(x / wide))
def tri(a, half_, b, t):
    """Passa de um osso para o outro pelo auxiliar do meio, que gira metade."""
    t = min(max(t, 0), 1); return {k: w for k, w in ((a, max(1 - 2 * t, 0)), (half_, 1 - abs(1 - 2 * t)), (b, max(2 * t - 1, 0))) if w > 0}
def arm_turn(d, k=1.0):
    """O braco gira aos poucos, do ombro ate o cotovelo."""
    q = (d - LU * .12) / (LU * .66) * 2; w = mix("giro1.l", "giro2.l", q) if q < 1 else mix("giro2.l", "upperarm.l", q - 1); return {b: x * k for b, x in w.items()}
def arm_spread(w, d): k = w.get("upperarm.l", 0); return merge((1, {b: x for b, x in w.items() if b != "upperarm.l"}), (1, arm_turn(d, k))) if k > 0 else w
def skin_w(v):
    if v.z < mz(D["crotch"]):
        if v.z > (J["lowerleg"].z + J["foot"].z) / 2: x = v.z - J["lowerleg"].z; return merge((.4, fan("lowerleg.l", "joelho.l", "upperleg.l", x, 42)), (.6, mix("lowerleg.l", "upperleg.l", soft((x + 42) / 84))))      # so parte do efeito: inteiro, a rotula fica pontuda
        toe = soft((J["toes"].y + 12 - v.y) / 24) if v.z < 40 else 0; t = soft((v.z - J["foot"].z + 18) / 42) * (1 - soft((J["foot"].y - 26 - v.y) / 20) * (1 - soft((v.z - J["foot"].z - 8) / 26))); return merge((1 - toe, tri("foot.l", "tornozelo.l", "lowerleg.l", t)), (toe, {"toes.l": 1.0}))
    d = v.x - SX
    if v.x > WX - 16:
        p = Vector(((v.x - WX) / HK + W0, (v.y - SY) / HK, (v.z - SZ) / HK)); all_ = [along(f, p) for f in CHAIN]; low = min(a for a, _ in all_); w = merge(*[(math.exp(-(a - low) / 1.3), b) for a, b in all_]); t = soft((p.x - 374) / 20); c = soft((v.x - WX + 16) / 32); return merge((t, w), ((1 - t) * c, {"wrist.l": 1.0}), ((1 - t) * (1 - c), {"torcao3.l": 1.0}))
    if d < LU * .5: k = tri("chest", "pescoco", "head", soft((v.z - J["head"].z + 66 + 26 * soft((v.y + 2) / 30)) / 82)) if d < -20 else {"chest": 1.0}; c = soft((d + 66) / 50) * soft((v.z - SZ + 66) / 50); k = merge((1 - c, k), (c, {"clavicula.l": 1.0})); t = soft((d + 36) / 58) * lerp(soft((v.z - SZ + 74) / 42), 1, soft((d - 14) / 34)); return merge((1 - t, k), (t, arm_turn(d))) if t in (0, 1) else merge((max(1 - 2 * t, 0), k), (1 - abs(1 - 2 * t), {"ombro.l": 1.0}), (max(2 * t - 1, 0), arm_turn(d)))
    if d < LU + 24: return arm_spread(fan("upperarm.l", "cotovelo.l", "lowerarm.l", d - LU, 26), d)
    q = (d - LU - 24) / (LF - 24) * 3; return mix("lowerarm.l", "torcao.l", q) if q < 1 else mix("torcao.l", "torcao2.l", q - 1) if q < 2 else mix("torcao2.l", "torcao3.l", q - 2)
def skin_uv(q, k): c = sum(q, Vector()) / 3; w = where(*c, k); return [uv(w, *a) for a in q]
def skin_thin(v):
    if v.x > WX - 30: return lerp(1, .52, soft((v.x - WX + 30) / 50))
    if abs(v.x - SX - LU) < 40 and v.z > SZ - 60: return lerp(lerp(.45, .02, soft((SY + 10 - v.y) / 14)), 1, soft((abs(v.x - SX - LU) - 18) / 22))      # por dentro da dobra a linha some
    if abs(v.z - J["lowerleg"].z) < 46 and v.y > J["lowerleg"].y - 6: return lerp(1, lerp(.02, 1, soft((abs(v.z - J["lowerleg"].z) - 22) / 24)), soft((v.y - J["lowerleg"].y + 6) / 14))
    if v.x > SX - 60 and v.z > SZ - 90 and v.z < SZ + 34: return lerp(.15, 1, max(soft((abs(v.x - SX - 6) - 26) / 24), soft((v.z - SZ - 14) / 18)))      # dobra da axila
    return .62 if v.z < 34 and v.y < my(D["toe_from"]) + 20 else lerp(1, .8, soft((60 - v.z) / 40))
skin = model("Pele.l", v, t, n, skin_w, skin_uv, skin_thin); deep = [float(np.mean([skin_cav[i] for _, i, _ in CK.find_n(p, 5)])) for p in v]; skin.thin = [w * (1 - .8 * soft((c - .25) / 1.0)) for w, c in zip(skin.thin, deep)];      # no fundo da dobra a linha some, como nos jogos da Arc System Works
other = skin.mirrored(); other.n = [Vector((-a.x, a.y, a.z)) for a in skin.n]; other.thin = skin.thin[:]
# as duas metades viram uma peca so: os pontos do meio sao os mesmos
half = len(skin.v); idx = []; 
for i, a in enumerate(other.v):
    if abs(a.x) < 1e-6: idx.append(i); skin.n[i] = Vector((0, skin.n[i].y, skin.n[i].z)).normalized(); skin.w[i] = {b: x for b, x in skin.w[i].items() if not b.endswith(".l")} or {"chest": 1.0}; continue
    idx.append(len(skin.v)); [getattr(skin, k).append(getattr(other, k)[i]) for k in ("v", "c", "n", "w", "thin")]
flat_ = lambda q, p: all(abs(p.v[i].x) < 1e-6 for i in q); skin.f = [k for k in skin.f if not flat_(k[0], skin)] + [([idx[i] for i in q], t_) for q, t_ in other.f if not flat_(q, other)]; skin.name = "Pele"

# ============================================================ orelha, com relevo (medidas da cabeca)
ear = Part("barro", (0, 0, 1, 1)); EY, EZ = 33, 836; ER, EU = 23, 34.5
def ear_at(a, b, out, r): y = EY + a * ER + b * EU * .12; z = EZ + b * EU; return (side_of(y, z) + lerp(1.5, 17, soft((a + .75) / 1.7)) + out, y, z, r)
shell = [Vector(ear_at(a, b, -3.4, 0)[:3]) for a, b in ((0, 0), (-.5, 0), (.8, .1), (0, .8), (0, -.8))]; ax, up = (shell[2] - shell[1]).normalized(), (shell[3] - shell[4]).normalized(); out_ = ax.cross(up); ear.loft([(shell[0] + ax * 3 + out_ * h, ax * ER * .84 * k, up * EU * .84 * k, 2.1, {}) for h, k in ((-3, .7), (-1.6, .95), (.4, 1), (1.6, .9), (2.2, .6))], 26)
ropeto(ear, [ear_at(*q) for q in ((-.10, .06, -1.0, 2.6), (-.42, .22, .2, 3.4), (-.60, .55, 1, 3.9), (-.34, .86, 1.4, 4.2), (.10, .98, 1.6, 4.3), (.55, .86, 1.6, 4.3), (.88, .50, 1.4, 4.2), (.92, .06, 1.0, 4.0), (.72, -.36, .4, 3.8), (.40, -.66, 0, 4.4), (.08, -.86, -.4, 5.6))], 14, 60)
ropeto(ear, [ear_at(*q) for q in ((.02, .60, .2, 2.6), (.30, .44, .9, 3.0), (.46, .12, 1.0, 3.2), (.42, -.22, .6, 3.0), (.20, -.46, .4, 3.0))], 12, 30); ropeto(ear, [ear_at(-.44, .02, .6, 3.2), ear_at(-.40, -.20, 1.4, 4.0), ear_at(-.34, -.42, .2, 3.2)], 12, 14); blob(ear, ear_at(-.02, -.80, -.6, 0)[:3], (4.4, 8, 8.5))
blob(ear, ear_at(-.30, 0, -7, 0)[:3], (9, 13, 24))
V, T = tris_of(ear); V, T = modified(to_mesh(V, T), "REMESH", mode="VOXEL", voxel_size=.9); V = spread(edges_of(T), len(V), V, 5); cav = hollows(V, T, .9, 3.4); b_ = BOX["orelha"]; ear_uv = lambda q, k=None: [(b_[0] + min(max((a[1] - EY + 26) * .6, .3), b_[2] - .3), b_[1] + min(max((38 - a[2] + EZ) * .6, .3), b_[3] - .3)) for a in q]
face_out = normals_of(V, T)[:, 0] > .1; CAV += [(*ear_uv([p])[0], c) for p, c, o in zip(V.tolist(), cav.tolist(), face_out) if o]
v, t, n = light(V, T, lambda p: 3.6, 6000); ear = model("Orelha.l", v, t, n, lambda a: H, ear_uv, lambda a: .62 * soft((a.x - side_of(a.y, a.z) - 1.5) / 4))      # onde a orelha nasce da cabeca nao ha linha
ear_r = ear.mirrored(); ear_r.n = [Vector((-a.x, a.y, a.z)) for a in ear.n]; ear_r.thin = ear.thin[:]

# ============================================================ pano
def folds(V, front, strokes):
    """Dobras: cada traco levanta uma crista de um lado e afunda um vale do outro. (pontos, altura, largura)"""
    out = np.zeros(len(V)); X, Yv = V[:, 0], 1000 - V[:, 2]
    for pts, tall, wide in strokes:
        q = np.array(spline([(*p,) for p in pts], 28)); best = np.full(len(V), 1e9); sg, at = np.zeros(len(V)), np.zeros(len(V))
        for i in range(27):
            a, d = q[i], q[i + 1] - q[i]; k = np.clip(((X - a[0]) * d[0] + (Yv - a[1]) * d[1]) / (d @ d), 0, 1); ex, ey = X - a[0] - d[0] * k, Yv - a[1] - d[1] * k; r = np.hypot(ex, ey); m = r < best; best[m] = r[m]; sg[m] = np.sign(d[0] * ey - d[1] * ex)[m]; at[m] = (i + k[m]) / 27
        d = best * sg; fade = np.sin(np.clip(at, .03, .97) * np.pi) ** .6; out += np.where(front, 1, 0) * tall * fade * (np.exp(-((d + wide * .55) / wide) ** 2) - .9 * np.exp(-((d - wide * .45) / (wide * .7)) ** 2))
    return out
SKIN_TREE = BVHTree.FromPolygons([v[:] for v in skin.v], [q for q, _ in skin.f])
def cloth(name, p, strokes_f, strokes_b, holes_, count, weight, box_, wide, y0, y1, near):
    V, T = tris_of(p); N = normals_of(V, T); C_ = np.array([c[:] for c in p.c]); flip = ((V - C_) * N).sum(1).mean() < 0; T = T[:, ::-1] if flip else T; N = -N if flip else N; front = N[:, 1] < 0
    if near is not None:                                          # apaga a emenda entre o quadril e as pernas antes de por as dobras
        E = edges_of(T); k = np.exp(-((1000 - V[:, 2] - near + 6) / 36) ** 2)[:, None]; V = V + (spread(E, len(V), V, 60) - V) * k; N = normals_of(V, T); front = N[:, 1] < 0
    V = V + N * (folds(V, front, strokes_f) + folds(V, ~front, strokes_b))[:, None] * 1.35
    was = V.copy()
    for i, a in enumerate(V):                                     # o pano nunca entra na pele
        q, m, _, d = SKIN_TREE.find_nearest(Vector(a), 24)
        if q is None or high - 14 < q.z < high + 14 or low - 14 < q.z < low + 14: continue          # beirada escondida da pele nao conta
        far = (Vector(a) - q).dot(m); hug = soft((q.z - mz(290)) / 30) if near is None else 0          # no ombro a alca assenta na pele
        if far < 3.2: V[i] = q + m * 3.2
        elif hug > 0 and far < 16: V[i] = Vector(a).lerp(q + m * 2.4, hug)
    V = was + spread(edges_of(T), len(V), V - was, 8)
    for side in holes_: V, T = cut(V, T, lambda v: side(v, normals_of(V, T)[:, 1] < 0))
    E = edges_of(T); V = spread(E, len(V), V, 1, .3); cav = hollows(V, T, float(np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1).mean()), 5.5); N = normals_of(V, T)
    def spot(a, front): x = min(abs(a[0]) / wide, 1) / 4; left = a[0] >= 0; x = x if left else -x; u = .25 - x if front else .75 + x; return (box_[0] + .4 + (box_[2] - .8) * u, box_[1] + .4 + (box_[3] - .8) * min(max((1000 - a[2] - y0) / (y1 - y0), 0), 1))
    global CAV; CAV += [(*spot(a, k[1] < 0), c * (1.05 if near is None else .5)) for a, k, c in zip(V.tolist(), N.tolist(), cav.tolist())]
    v, t, n, _ = rings(V, T, count, (lambda P: swell(P, 2, (0, 0, 0), [(mz(ARM_Y) - 30, 1), (mz(ARM_Y) + 20, 1.35), (900, 1.35)])) if near is None else (lambda P: P), name); n = [Vector(a).normalized() for a in spread(edges_of(t), len(v), np.array([a[:] for a in n]), 2)]; mid_y = float(V[:, 1].mean())
    for _ in range(2):                                             # dente aberto na beirada: fecha com um triangulo
        half_ = {(int(q[i]), int(q[(i + 1) % 3])) for q in t for i in range(3)}; free = {b: a for a, b in half_ if (b, a) not in half_}; turn = np.zeros(len(v)); P_ = np.array(v)
        for i in range(3): p_, q_ = P_[t[:, (i + 1) % 3]] - P_[t[:, i]], P_[t[:, (i + 2) % 3]] - P_[t[:, i]]; np.add.at(turn, t[:, i], np.degrees(np.arccos(np.clip((p_ * q_).sum(1) / (np.linalg.norm(p_, axis=1) * np.linalg.norm(q_, axis=1) + 1e-9), -1, 1))))
        next_ = {a: b for b, a in free.items()}; add = []; used = set()
        for b, a in free.items():
            c = next_.get(b)
            if c is not None and c != a and turn[b] > 245 and not {a, b, c} & used: add.append((b, a, c)); used |= {a, b, c}
        if not add: break
        print("DENTES", name, len(add)); t = np.vstack([t, add])
    # barra: a beirada do pano dobra para dentro e ganha espessura
    seen = {}
    for q in t:
        for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0])): seen[(int(a), int(b))] = 1
    rim = [(a, b) for a, b in seen if (b, a) not in seen]; new = {}; v = [Vector(a) for a in v]; size = len(v)
    for a in {i for e in rim for i in e}: new[a] = len(v); v.append(v[a] - n[a] * 4.2); n.append((n[a] * .3 - Vector((0, 0, 1)) * .2).normalized())
    t = [tuple(map(int, q)) for q in t] + [q for a, b in rim for q in ((b, a, new[a]), (b, new[a], new[b]))]
    out = model(name, v, t, n, weight, lambda q, k: [spot(a, k[1] + (sum(b.y for b in q) / len(q) - mid_y) * .02 < 0) for a in q], None); out.thin = [1.0 if near is None else lerp(1, lerp(.04, 1, soft((abs(a.z - J["upperleg"].z + 8) - 34) / 24)), soft((-k.y - .12) / .3)) for a, k in zip(v[:size], n)] + [0.0] * (len(v) - size); return out
SH = D["shirt"]; WM = max(r[1] for r in SH); y0, y1 = SH[0][0], SH[-2][0]; fy = lambda f: lerp(y0, y1, f); raw = Part("pano", (0, 0, 1, 1)); raw.loft(torso(dense(SH[:-1], 120), 2.45), 170, (False, False))
def shirt_w(v):
    z = v.z
    if z < J["spine"].z + 34: return tri("hips", "cintura", "spine", soft((z - J["spine"].z + 38) / 72))
    w = tri("spine", "torax", "chest", soft((z - J["chest"].z + 44) / 88)); k = soft((z - mz(ARM_Y) + 30) / 40)
    if k <= 0: return w
    q = skin_w(Vector((abs(v.x), v.y, v.z))); return merge((1 - k, w), (k, q if v.x >= 0 else {b.replace(".l", ".r"): x for b, x in q.items()}))
def neck_hole(v, front):
    """Decote: distancia ate a beirada, negativa por dentro."""
    x, y = np.abs(v[:, 0]), 1000 - v[:, 2]; res = np.empty(len(v))
    for side, line_ in ((True, neckline(True)), (False, neckline(False))):
        q = np.array(line_); m = front == side; X, Y_ = x[m], y[m]; best = np.full(len(X), 1e9)
        for a, b in zip(q, q[1:]): d = b - a; k = np.clip(((X - a[0]) * d[0] + (Y_ - a[1]) * d[1]) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - d[0] * k, Y_ - a[1] - d[1] * k))
        o = np.argsort(q[:, 0]); inn = (X < q[:, 0].max()) & (Y_ < np.interp(X, q[o, 0], q[o, 1])); res[m] = np.where(inn, -best, best)
    return res
def arm_hole(v, front): x, y = np.abs(v[:, 0]), 1000 - v[:, 2]; p, q = np.array([arm_x(a) for a in y]) - x, (y - ARM_Y) * .7; return (p + q + np.sqrt((p - q) ** 2 + 18 ** 2)) / 2 - 2      # o fundo da cava e um arco, sem quina
both = lambda q: [([(-x, y) for x, y in p][::-1], a, b) for p, a, b in q]
sf = [([(84, fy(.33)), (62, fy(.43)), (36, fy(.47))], 2.8, 6), ([(-86, fy(.30)), (-66, fy(.44)), (-40, fy(.53))], 3.2, 7), ([(-80, fy(.76)), (-44, fy(.88)), (4, fy(.92))], 3.0, 7), ([(82, fy(.70)), (54, fy(.83)), (20, fy(.88))], 2.8, 6.5), ([(92, fy(.56)), (72, fy(.64)), (50, fy(.66))], 2.4, 5.5), ([(-94, fy(.60)), (-76, fy(.68)), (-58, fy(.70))], 2.4, 5.5), ([(30, fy(.20)), (28, fy(.36)), (18, fy(.52))], 1.4, 9)]
sb = [([(34, fy(.24)), (27, fy(.38)), (33, fy(.50))], 2.6, 6.5), ([(-33, fy(.50)), (-27, fy(.38)), (-34, fy(.24))], 2.6, 6.5), ([(-78, fy(.74)), (-30, fy(.86)), (26, fy(.86))], 3.0, 7), ([(82, fy(.66)), (52, fy(.78)), (14, fy(.80))], 2.6, 6)]
shirt = cloth("Camiseta", raw, sf, sb, (neck_hole, arm_hole), 11.5, shirt_w, (0, 0, 120, 64), WM * PX, y0, y1, None)
# calcao: uma peca so. O anel do quadril se divide em dois na virilha.
raw = Part("pano", (0, 0, 1, 1)); N2, IN_ = 40, 20
def thigh_z(z): return soft((J["upperleg"].z + 40 - z) / 80)
def short_w(v): k = thigh_z(v.z); s = min(max(.5 + v.x / 26, 0), 1); a, h, b = max(1 - 2 * k, 0), 1 - abs(1 - 2 * k), max(2 * k - 1, 0); return {b_: w for b_, w in (("hips", a), ("quadril.l", h * s), ("quadril.r", h * (1 - s)), ("upperleg.l", b * s), ("upperleg.r", b * (1 - s))) if w > .001}
def add_v(v, c): raw.v.append(Vector(v)); raw.c.append(Vector(c)); raw.w.append({}); return len(raw.v) - 1
hip_rings = []; quad = lambda *q: raw.f.append((list(q), [(0, 0)] * len(q)))
for y, w, b, f in dense(D["shorts"], 30):
    cy, ry, z = (my(b) + my(f)) / 2, (my(b) - my(f)) / 2, mz(y); hip_rings.append([add_v((w * PX * sup(math.sin(math.pi * i / N2), 2.5), cy + ry * sup(math.cos(math.pi * i / N2), 2.5), z), (0, cy, z)) for i in range(2 * N2)])
for a, b in zip(hip_rings, hip_rings[1:]):
    for i in range(2 * N2): j = (i + 1) % (2 * N2); quad(a[i], a[j], b[j], b[i])
last = hip_rings[-1]; yb, yf = raw.v[last[0]].y, raw.v[last[N2]].y; zc = mz(D["crotch"]); z0 = raw.v[last[0]].z
bridge = [add_v((0, yf + (yb - yf) * k / IN_, zc + (z0 - zc) * (abs(2 * k / IN_ - 1) ** 3)), (0, (yb + yf) / 2, zc)) for k in range(1, IN_)]
for s in (1, -1):
    ring_ = [last[(s * i) % (2 * N2)] for i in range(N2 + 1)] + bridge
    for y, o, i_, b, f in dense(D["shorts_leg"][:-1], 34):
        cx, rx, cy, ry, z = (o + i_) / 2 * PX, (o - i_) / 2 * PX, (my(b) + my(f)) / 2, (my(b) - my(f)) / 2, mz(y); ang = [math.pi * i / N2 for i in range(N2 + 1)] + [math.pi + math.pi * k / IN_ for k in range(1, IN_)]
        new = [add_v((s * (cx + rx * sup(math.sin(t), 2.35)), cy + ry * sup(math.cos(t), 2.35), z), (s * cx, cy, z)) for t in ang]
        for k in range(len(ang)): j = (k + 1) % len(ang); quad(*((ring_[k], ring_[j], new[j], new[k]) if s > 0 else (ring_[k], new[k], new[j], ring_[j])))
        ring_ = new
S0, CR, HEM = D["shorts"][1][0], D["crotch"], D["shorts_leg"][-2][0]; WS = max(r[1] for r in D["shorts_leg"])
half_f = [([(6, CR - 5), (32, CR - 20), (64, CR - 26)], 3.2, 5.5), ([(9, CR + 4), (34, CR + 8), (62, CR + 2)], 2.6, 5), ([(10, CR + 12), (28, CR + 30), (42, CR + 52)], 2.6, 5.5), ([(98, S0 + 22), (92, S0 + 46), (80, S0 + 66)], 2.2, 6), ([(104, CR + 8), (88, CR + 26), (66, CR + 34)], 2.4, 5.5)]
gather = [([(x, S0 + 2), (x + (1.5 if x > 0 else -1.5), S0 + 13), (x + (2 if x > 0 else -2), S0 + 24)], 1.5, 3.2) for x in (-82, -66, -50, -34, -18, 18, 34, 50, 66, 82)]
back_ = [([(5, CR - 4), (28, CR - 14), (58, CR - 14)], 3, 6), ([(10, CR + 10), (30, CR + 26), (48, CR + 50)], 2.6, 6), ([(100, CR - 10), (84, CR + 12), (62, CR + 20)], 2.4, 6)]
shorts = cloth("Calcao", raw, half_f + both(half_f) + gather, back_ + both(back_) + gather, (), 11.5, short_w, (0, 64, 120, 64), WS * PX, D["shorts"][0][0], HEM, CR)

parts = [head, *face_parts, ear, ear_r, skin, shirt, shorts]
def place(p, v, c, kind=None): return Vector((v.x * MM.HS, v.y * MM.HS + MM.HY, MM.CHIN + (v.z - 735) * MM.HS)) if p.name.split(".")[0] in ("Cabeca", "Orelha") else Vector(v)
U = {"root": (0, 0, 0), **{k: tuple(J[k]) for k in ("hips", "spine", "chest", "head")}, **{k + ".l": tuple(J[k]) for k in ("upperleg", "lowerleg", "foot", "toes")}, "upperarm.l": (SX, SY, SZ), "lowerarm.l": (SX + LU, SY, SZ), "wrist.l": (WX, SY, SZ), "torcao.l": (SX + LU + LF * .4, SY, SZ), "torcao2.l": (SX + LU + LF * .7, SY, SZ), "torcao3.l": (WX - 3, SY, SZ), "ombro.l": (SX, SY, SZ), "giro1.l": (SX, SY, SZ), "giro2.l": (SX + LU * .45, SY, SZ), "clavicula.l": (SX * .16, SY - 14, SZ + 4), "hand.l": hand(398), "handslot.l": hand(W0 + 7.6 / (HK * .175), 0, -3.15 / (HK * .175))}
HELP = {"cotovelo.": ("lowerarm.", "upperarm."), "joelho.": ("lowerleg.", "upperleg."), "quadril.": ("upperleg.", "hips"), "tornozelo.": ("foot.", "lowerleg.")}      # osso auxiliar: (quem ele imita pela metade, em quem se prende)
HELPC = {"cintura": ("spine", "hips"), "torax": ("chest", "spine"), "pescoco": ("head", "chest")}      # o mesmo, no meio do corpo
MORE = [("torcao.", "lowerarm."), ("torcao2.", "lowerarm."), ("torcao3.", "lowerarm."), ("clavicula.", "chest"), ("ombro.", "clavicula."), ("giro1.", "upperarm."), ("giro2.", "upperarm.")]      # ombro: meio caminho do braco, sem o giro; giro1 e giro2: o giro do braco aos poucos
for f in CHAIN:
    for i, (b, q) in enumerate(zip(BONES[f], JP[f])): U[b + ".l"] = hand(*q[:3]); MORE.append((b + ".", (BONES[f][i - 1] if i else "hand") + "."))
