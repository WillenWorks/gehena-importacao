"""Base dos golpes por classe. Em vez de lugares soltos no espaco, o braco e dito como no corpo: para onde aponta, que altura e quanto esta esticado.
Assim a mao descreve arcos, o cotovelo abre e fecha, e a perna pode dar um passo longo sem o braco encolher. Rodado depois de movimentos.py."""
KEYS_ = "x y z hip chest lean tip raz rel rext waz wel laz lel lext heel nod look faz fel".split()
# x y z  quadril (z e quanto agacha)      hip chest  giro do quadril e do peito (negativo: ombro direito para tras)      lean tip  inclina para a frente e para o lado
# raz rel rext  braco direito: para onde (0 frente, + para fora), altura, quanto esticado (1 = reto)      waz wel  para onde a arma aponta      laz lel lext  braco esquerdo      heel  calcanhar de tras      nod look  cabeca      faz fel  so com escudo: para onde a face dele olha (0 frente, + para o lado esquerdo) e altura
EARLY = dict(x=.016, y=.016, z=.012, hip=.034, chest=.012, lean=.008, tip=.004, raz=-.004, rel=-.004, rext=-.010, waz=-.018, wel=-.018, laz=.006, lel=.006, lext=-.010, heel=.024, nod=-.012, look=-.020, faz=.004, fel=.004)      # a forca sai do pe e do quadril; a arma chega por ultimo
ARM_ = (LU + LF) * K; LEG_ = (REST["upperleg.l"] - REST["lowerleg.l"]).length + (REST["lowerleg.l"] - REST["foot.l"]).length
def polar(az, el, side="r"): a, e = math.radians(az), math.radians(el); return Vector((-math.sin(a) * math.cos(e) * (1 if side == "r" else -1), -math.cos(a) * math.cos(e), math.sin(e)))
def ankle(side, x, y, pitch=0.0, out=0.0, lift=0.0):
    """Onde fica o tornozelo com o pe naquele lugar (a mesma conta de Pose.foot)."""
    x, y, lift = x * LEGK, y * LEGK, lift * LEGK; s = 1 if side == "l" else -1; rest = REST["foot." + side]; ball = Vector((0, REST["toes." + side].y - .02, 0)); heel = Vector((0, rest.y + .035, 0)); pivot = ball if pitch > 0 else heel
    r = turns(("Z", s * out)) @ (pivot + turns(("X", pitch)) @ (Vector((0, rest.y, rest.z)) - pivot) - Vector((0, rest.y, 0))); return Vector((rest.x + s * x, rest.y + y, lift)) + r
def settle(p, feet, full=.985):
    """Se o passo for maior que a perna, o quadril desce o que faltar; nunca o pe que escapa do lugar."""
    drop = 0
    for side, f in feet.items():
        _, h = p.world("upperleg." + side); a = ankle(side, *f[:5]); flat = math.hypot(a.x - h.x, a.y - h.y); room = math.sqrt(max((LEG_ * full) ** 2 - flat * flat, .01)); drop = max(drop, h.z - a.z - room)
    p.at.z -= drop / LEGK
    for side, f in feet.items(): p.foot(side, f[0], f[1], f[2], f[3], f[4], knee=f[5])
def brace(p, at, face, pole=(.80, .10, -.62)):
    """Braco do escudo: punho reto, preso na alca e na correia; quem vira a face e o antebraco e o cotovelo."""
    global SOFT_, EASY
    keep = SOFT_, EASY; SOFT_, EASY = np.array([70., 80., 3., 3., 1.]), np.array([0., 0., 0., 0., 12.])
    try: reach_hand(p, "l", at, [(Vector((0, 0, 1)), face, 4.0)], pole)
    finally: SOFT_, EASY = keep
PIVOT = 26                                                     # quanto o cabo pode girar dentro das maos, em graus
AIM_ = 2.4                                                     # quanto pesa a arma apontar exatamente para onde se pede
TWO_HANDS, SECOND = False, .125                               # espada de duas maos: a esquerda fecha 12,5 cm abaixo da direita
GRIP_L = Vector((.076, 0, -.032))                             # do punho ao meio da mao fechada, na mao esquerda em repouso
def swivel(p, way, k, most=45):
    """O cabo gira dentro da mao direita ate apontar para "way", na medida k (0 a 1) e no maximo most graus."""
    own = p.e.get("handslot.r", RZ(-12)); q, _ = p.world("wrist.r"); a = own @ Vector((0, -1, 0)); d = a.rotation_difference(q.inverted() @ way); p.e["handslot.r"] = Quaternion().slerp(d, k * min(1, math.radians(most) / max(d.angle, 1e-6))) @ own
ELBOW_L = (.70, .15, -.70)                                    # para onde vai o cotovelo esquerdo
def second_hand(p, apart=None, firm=1.0):
    """Mao esquerda no mesmo cabo que a direita: acha o lugar do punho para o meio da mao cair exatamente no eixo da arma."""
    q, c = p.world("handslot.r"); q = q if "handslot.r" in p.e else q @ RZ(-12); way = q @ Vector((0, -1, 0)); spot = c - way * (SECOND if apart is None else apart); _, a = p.world("upperarm.l"); at = None
    f = spot - a; f = (f - way * f.dot(way)).normalized(); f = (f + Vector((-.55, 0, 0)) - way * Vector((-.55, 0, 0)).dot(way)).normalized(); n = f.cross(way); at = spot - f * GRIP_L.x + n * GRIP_L.z
    first = at; FREE.add("l")
    try:
        for _ in range(5):
            reach_hand(p, "l", at, [(Vector((1, 0, 0)), f, .4 * firm), (Vector((0, 0, -1)), n, .4 * firm), (Vector((0, -1, 0)), way, 7)], ELBOW_L); q, w = p.world("wrist.l"); off = at + (spot - (w + q @ GRIP_L)) - first; at = first + off * min(1, .10 / max(off.length, 1e-6))
        for _ in range(3):                                     # acerto final: a mao fica virada como esta e o braco a leva ao lugar exato
            q, w = p.world("wrist.l"); at = spot - q @ GRIP_L; _, a = p.world("upperarm.l"); _, e = p.world("lowerarm.l"); d = (at - a).normalized(); s = e - a; s = s - d * s.dot(d)
            if s.length < .01: break
            p.reach("upperarm.l", "lowerarm.l", "wrist.l", at, s.normalized(), Vector((0, 1, 0)), None); shoulder(p, "l"); p.e["wrist.l"] = p.world("lowerarm.l")[0].inverted() @ q
    finally: FREE.discard("l")
REACH_L = 1.09                                                # ate onde a mao esquerda vai, em bracos (do ombro ao punho)
def in_front(p, at, way):
    """Lugar que serve para as duas maos: a de baixo fora do tronco (o cabo nunca entra na barriga) e ao alcance do braco esquerdo."""
    soft = lambda v, k: k * math.log1p(math.exp(min(v / k, 40))); chest, _ = p.world("chest"); _, near = p.world("clavicula.l"); near = near + chest @ (REST["upperarm.l"] - REST["clavicula.l"])
    bone, mid, (rx, ry, _) = BODY[0]; q, h = p.world(bone)
    for _ in range(4):
        d = at + polar(0, 0) * .05 - way * SECOND - near; at = at - d.normalized() * soft(d.length - ARM_ * REACH_L, .012)
        r = q.inverted() @ (at + polar(0, 0) * .05 - way * SECOND - h) + REST[bone] - mid; need = -ry * 1.12 * max(1 - min(abs(r.x / rx), .97) ** 2.4, .02) ** (1 / 2.4); over = r.y - need; at = at + q @ Vector((0, -.012 * math.log1p(math.exp(min(over / .012, 40))), 0))
    return at
BLADE, EDGE = .40, 3.4                                        # ponto da lamina que encosta (m a partir da mao) e quanto pesa o fio ir na frente
def strike(v, feet, edge=None, plan=False):
    d = dict(zip(KEYS_, v)); p = Pose(); p.at = Vector((d["x"], d["y"], d["z"])); lean, tip, hip, chest = d["lean"], d["tip"], d["hip"], d["chest"]
    p.set("hips", ("X", lean * .30), ("Y", tip * .3), ("Z", hip)); p.set("spine", ("X", lean * .32), ("Y", tip * .3), ("Z", chest * .45)); p.set("chest", ("X", lean * .38), ("Y", tip * .4), ("Z", chest * .55))
    p.set("head", ("X", -lean * .80 + d["nod"]), ("Y", -tip * .6), ("Z", -(hip + chest) * .82 + d["look"])); settle(p, feet)
    for side, az, el, ext, goals, e in (("r", d["raz"], d["rel"], d["rext"], [(None, polar(d["waz"], d["wel"]), AIM_)], edge), ("l", d["laz"], d["lel"], d["lext"], [(None, polar(d["laz"] - 50, d["lel"] + 62, "l"), .7)], None)):
        _, a = p.world("clavicula." + side); a = a + p.world("chest")[0] @ (REST["upperarm." + side] - REST["clavicula." + side])
        if side == "l" and TWO_HANDS: second_hand(p); continue
        if side == "l" and "faz" in d: brace(p, a + polar(az, el, side) * ARM_ * max(min(ext, .985), .30), polar(d["faz"], d["fel"], "l")); continue
        to = a + polar(az, el, side) * ARM_ * max(min(ext, .985), .30)
        if side == "r" and TWO_HANDS: to = in_front(p, to, polar(d["waz"], d["wel"]))
        if plan: return to, polar(d["waz"], d["wel"])
        reach_hand(p, side, to, goals, None, e)
        if TWO_HANDS and side == "r": swivel(p, polar(d["waz"], d["wel"]), 1, PIVOT)
    return p
def stance(base, **k): return tuple(k.get(n, b) for n, b in zip(KEYS_, base))
def wave(keys, s):
    """A pose no segundo s, com cada parte no seu tempo e sem quina na curva."""
    end = keys[-1][0]; calm = min(1, max(s, 0) / .10, max(end - s, 0) / .14); seen = {}; out = []
    for i, n in enumerate(KEYS_[:len(keys[0]) - 1]):
        at = s + EARLY[n] * calm
        if at not in seen: h = .014 * calm; a, b, c = path(keys, at - h), path(keys, at), path(keys, at + h); seen[at] = [(x + 2 * y + z) / 4 for x, y, z in zip(a, b, c)]
        out.append(seen[at][i])
    return out
def edge_plan(pose, seconds):
    """Preve o caminho da lamina e diz, a cada instante, para onde o fio tem de olhar. A mao vira antes de o golpe descer e so relaxa depois que ele passou."""
    h = .004; n = round(seconds / h); at = [pose(i * h) for i in range(n + 1)]; tip = [a + w * BLADE for a, w in at]; flat = [Vector()]
    for i in range(1, n): v = (tip[i + 1] - tip[i - 1]) / (2 * h); w = at[i][1]; flat.append(v - w * v.dot(w))
    top = max(range(1, n), key=lambda i: flat[i].length); a = b = top
    while a > 1 and flat[a - 1].length > .40 * flat[top].length: a -= 1
    while b < n - 1 and flat[b + 1].length > .40 * flat[top].length: b += 1
    def edge(s):
        i = s / h; k = 1 - (a - i) * h / .12 if i < a else 1 - (i - b) * h / .12 if i > b else 1
        if k <= 0: return None
        i = max(a, min(b, i)); j = min(int(i), b - 1); return flat[j].lerp(flat[j + 1], i - j).normalized(), EDGE * k * k * (3 - 2 * k)
    return edge
def swing(name, seconds, base, keys, left, right, cut=True):
    """left / right: caminho de cada pe (segundo, lado, lugar, ponta, para fora, altura, joelho). cut="costas": bate com a face de tras (martelo que sobe)."""
    keys = [(0, *base), *[(t, *k) for t, k in keys], (seconds, *base)]
    def pose(s, edge=None, plan=False):
        v = wave(keys, s); l, r = path(left, s), list(path(right, s)); r[2] = max(r[2], v[KEYS_.index("heel")]); return strike(v, {"l": (l[0], l[1], l[2], l[3], max(l[4], 0), l[5]), "r": (r[0], r[1], r[2], r[3], max(r[4], 0), r[5])}, edge, plan)
    edge = edge_plan(lambda s: pose(s, None, True), seconds) if cut else lambda s: None
    if cut == "costas": ahead = edge; edge = lambda s: (lambda e: e and (-e[0], e[1]))(ahead(s))
    def at(t): return pose(t * seconds, edge(t * seconds))
    bake(name, seconds, at, loop=False)
