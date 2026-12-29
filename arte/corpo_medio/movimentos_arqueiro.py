"""Arqueiro. Com o arco: na guarda a flecha ja esta na corda; ele ergue, puxa ate o queixo, solta, busca outra na aljava e encaixa. Um jeito so de atirar.
Sem flechas: passa o arco para a mao direita e bate com as pontas dele. Com a faca de mateiro: leve, na ponta dos pes, entra e sai.
A mao da corda e colocada pela propria corda, e a flecha segue os dedos: nada e aproximado a olho. Rodado depois de movimentos_clerigo.py."""
_f = {}; exec(compile(open(os.path.join(HERE, "..", "armas", "formas.py"), encoding="utf8").read(), "formas.py", "exec"), _f); BRACE, DRAW, NOCK_Z, REST_Y, ARROW = (_f[k] for k in ("BRACE", "DRAW", "NOCK_Z", "REST_Y", "ARROW")); LIFT = .008
QUIVER_TOP, QUIVER_WAY = Vector((-.165, .180, 1.290)), Vector((.40, .03, -.916)).normalized()      # iguais aos de armas_arqueiro.py
_a, _b = REST["medio1.r"], REST["medio2.r"]; HOOK = _a + RY(-20) @ (_b - _a) + Vector((-.004, 0, -.011)) - REST["wrist.r"]      # onde a corda passa: na dobra dos dedos, com a base deles quase reta
BOW_REST = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))           # colunas: x (alvo), y, z (para cima) do arco na mao esquerda em repouso
SHOOT = "x y z hip chest lean tip baz bel bext aaz ael cant pull heel nod look".split()
# baz bel bext: braco do arco, do ombro (0 = frente, + = para fora)      aaz ael: para onde a flecha aponta (+ = direita)      cant: quanto o alto do arco tomba para a direita      pull: corda puxada, em cm
EARLY.update(baz=.004, bel=.006, bext=-.004, aaz=0, ael=0, cant=0, pull=0)
OFF_BOW = []
def exact(p, side, spot, point, turns_=4):
    """A mao fica virada como esta e o braco leva "point" (no punho em repouso) ao lugar exato."""
    up, low, end = "upperarm." + side, "lowerarm." + side, "wrist." + side
    for _ in range(turns_):
        q, _w = p.world(end); at = spot - q @ point; _, a = p.world(up); _, e = p.world(low); d = (at - a).normalized(); s = e - a; s = s - d * s.dot(d)
        if s.length < .01: break
        p.reach(up, low, end, at, s.normalized(), Vector((0, 1, 0)), None); shoulder(p, side); p.e[end] = p.world(low)[0].inverted() @ q
class Bow:
    """O arco na mao esquerda: leva um ponto do arco (cm) ao mundo."""
    def __init__(b, p, aim, up): b.z = (up - aim * up.dot(aim)).normalized(); b.x = aim; b.y = b.z.cross(aim); b.m = Matrix((b.x, b.y, b.z)).transposed(); b.o = p.world("handslot.l")[1]
    def at(b, x, y, z): return b.o + b.m @ (Vector((x, y, z)) * .01 + Vector((0, 0, LIFT)))
def tilted(aim, cant): u = Vector((0, 0, 1)); u = (u - aim * u.dot(aim)).normalized(); return Quaternion(aim, math.radians(cant)) @ u
def chest_at(p, v): q, h = p.world("chest"); return h + q @ (Vector(v) - REST["chest"])
def flight(p, bow, nock, aim, u, roll=0):
    """Caminho da mao depois do tiro. u: 0 na corda, 1 recuada, 2 por fora do ombro, 3 na aljava, 4 flecha fora, 5 ao lado do ombro, 6 na frente do peito, 7 de volta a corda. Devolve lugar da corda na mao, dedos, palma e direcao da flecha."""
    q, _ = p.world("chest"); way = q @ QUIVER_WAY; top = chest_at(p, QUIVER_TOP) - way * .125; up = bow.z; palm = Quaternion(aim, math.radians(roll)) @ up.cross(aim); D = lambda *v: q @ Vector(v)
    spots = [(nock, aim, palm, aim), (nock - aim * .030 - bow.y * .055 + up * .010, aim, palm, aim), (chest_at(p, (-.300, .020, 1.440)), D(.45, -.20, .80), D(.60, .70, -.10), way), (top, D(.30, .62, -.70), D(.90, -.10, .30), way), (top - way * .27 + D(-.02, -.03, 0), D(.15, .70, .45), D(.97, -.10, -.15), D(.16, .26, -.95)),
        (chest_at(p, (-.290, -.110, 1.440)), D(.05, -.45, .85), D(.95, .25, .08), D(-.66, .05, -.75)), (nock.lerp(chest_at(p, (-.190, -.320, 1.240)), .55), aim, palm, (aim - bow.y * .45 - up * .10).normalized()), (nock, aim, palm, aim)]
    i = min(int(u), 6); k = u - i; P_ = lambda j: spots[min(max(j, 0), 7)][0]; a, b, c, d = P_(i - 1), P_(i), P_(i + 1), P_(i + 2); at = .5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3)
    e = k * k * (3 - 2 * k); f, n, w = (spots[i][j].normalized().slerp(spots[i + 1][j].normalized(), e) for j in (1, 2, 3)); return at, f, n, w
# para onde o cotovelo aponta, instante a instante, em arco_atirar: o caminho mais curto e continuo que nao entra no corpo (achado por busca)
ELBOWS = [(0.000, (-.53, -.33, -.59)), (0.100, (-.45, -.35, .85)), (0.220, (-.55, -.20, .95)), (0.360, (-.70, .10, .95)), (0.500, (-.70, .10, .95)), (0.527, (-0.85, -0.41, 0.34)), (0.560, (-0.85, -0.49, -0.18)), (0.593, (-0.53, -0.63, -0.57)), (0.627, (-0.13, -0.70, -0.70)), (0.660, (-0.26, -0.83, -0.50)), (0.693, (-0.49, -0.81, -0.32)), (0.727, (-0.62, -0.71, -0.34)), (0.760, (-0.73, -0.50, -0.47)), (0.793, (-0.81, -0.26, -0.52)), (0.827, (-0.81, 0.00, -0.58)), (0.860, (-0.72, 0.28, -0.63)), (0.893, (-0.65, 0.47, -0.59)), (0.927, (-0.66, 0.40, -0.63)), (0.960, (-0.67, 0.16, -0.72)), (0.993, (-0.76, 0.22, -0.61)), (1.027, (-0.79, 0.07, -0.61)), (1.060, (-0.69, -0.10, -0.71)), (1.093, (-0.64, -0.32, -0.70)), (1.110, (-.53, -.33, -.59)), (1.260, (-.53, -.33, -.59))]
HAND = [(0, 0), (.50, 0), (.55, 1), (.64, 2), (.74, 3), (.83, 4), (.93, 5), (1.03, 6), (1.11, 7), (1.26, 7)]; CLOCK = [None]
def elbow_at(own):
    t = CLOCK[0]
    if t is None: return own
    for (a, v), (b, w) in zip(ELBOWS, ELBOWS[1:]):
        if t <= b: return Vector(v).lerp(Vector(w), (t - a) / (b - a))
    return Vector(ELBOWS[-1][1])
def archer(v, feet, u=0.0, free=None, **more):
    """u: ver flight(). free="solta": a mao direita fica onde esta (correr)."""
    d = dict(zip(SHOOT, v)); p = Pose(); p.at = Vector((d["x"], d["y"], d["z"])); lean, tip, hip, chest = d["lean"], d["tip"], d["hip"], d["chest"]
    p.set("hips", ("X", lean * .30), ("Y", tip * .3), ("Z", hip)); p.set("spine", ("X", lean * .32), ("Y", tip * .3), ("Z", chest * .45)); p.set("chest", ("X", lean * .38), ("Y", tip * .4), ("Z", chest * .55))
    p.set("head", ("X", -lean * .80 + d["nod"]), ("Y", -tip * .6), ("Z", -(hip + chest) * .82 + d["look"])); settle(p, feet); return arms_(p, d, u, free, **more)
def arms_(p, d, u=0.0, free=None, pole=None, roll=None):
    aim, up = d["dir"] if "dir" in d else (polar(d["aaz"], d["ael"]), None); up = up or tilted(aim, d["cant"]); _, a = p.world("clavicula.l"); a = a + p.world("chest")[0] @ (REST["upperarm.l"] - REST["clavicula.l"])
    reach_hand(p, "l", a + polar(d["baz"], d["bel"], "l") * ARM_ * min(d["bext"], .985), [(None, up, 3.0), (Vector((1, 0, 0)), aim, 1.5)], (.60, .30, -.62)); m = Matrix((aim, up.cross(aim), up)).transposed() @ BOW_REST.transposed(); own = p.e["handslot.l"]; p.e["handslot.l"] = p.world("wrist.l")[0].inverted() @ m.to_quaternion(); OFF_BOW.append(math.degrees((own.inverted() @ p.e["handslot.l"]).angle))
    bow = Bow(p, aim, up)
    if free == "solta": return p
    nock = bow.at(-BRACE - d["pull"], 0, NOCK_Z); p.fold = 142; shaft = (bow.at(0, REST_Y, NOCK_Z) - nock).normalized(); k = min(max(d["pull"] / 30, 0), 1); pole = pole or Vector((-.53, -.33, -.59)).lerp(Vector((-.35, -.65, .62)), k); pole = elbow_at(pole); roll = -30 - 22 * k if roll is None else roll; FREE.add("r")
    try:
        at, f, n, way = flight(p, bow, nock, shaft, u, roll)
        reach_hand(p, "r", at - f * (-HOOK.x) - n * (-HOOK.z), [(Vector((-1, 0, 0)), f, 4.0), (Vector((0, 0, -1)), n, 4.0)], pole); exact(p, "r", at, HOOK)
    finally: FREE.discard("r")
    q, w = p.world("wrist.r"); p.e["handslot.r"] = q.inverted() @ Vector((0, -1, 0)).rotation_difference(way); p.put = HOOK - (REST["handslot.r"] - REST["wrist.r"]); return p
def shot(name, seconds, base, keys, left, right, hand=((0, 0),), loop=False):
    global KEYS_
    keep, KEYS_ = KEYS_, SHOOT; rows = [(0, *base), *[(t, *k) for t, k in keys], (seconds, *base)]
    def at(t): s = t * seconds; CLOCK[0] = s if name == "arco_atirar" else None; return archer(wave(rows, s), split_feet(left, right, s), path(list(hand), s)[0] if len(hand) > 1 else 0)
    try: bake(name, seconds, at, loop=loop)
    finally: KEYS_ = keep; CLOCK[0] = None
#       x    y     z    hip  ch lean tip baz  bel bext aaz ael cant pull heel nod look
LOW_B = (0, .000, -.050, -24, -8, 5, 0, -14, -40, .92,  0, -28, 34, 3.0, 5, 0, 0)
AL, AR = (.045, -.150, 0, 6, 0, 4), (.060, .135, 0, 50, 0, 5)      # pe esquerdo na frente, corpo de lado
def b_(base=None, **k): return tuple(k.get(n, v) for n, v in zip(SHOOT, base or LOW_B))
def ready(t):
    b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); n = dict(zip(SHOOT, LOW_B))
    return archer(b_(x=n["x"] + .008 * c, z=n["z"] - .012 * b, hip=n["hip"] - 1.4 * c, chest=n["chest"] + 1.6 * late, lean=n["lean"] + 1.2 * b, bel=n["bel"] + 1.6 * late, ael=n["ael"] + 1.6 * late, pull=n["pull"] + .5 * b, look=1.5 * late, heel=n["heel"] + 2 * b), {"l": AL, "r": (AR[0], AR[1], n["heel"] + 2 * b, *AR[3:])})
bake("arco_guarda", 1.6, ready)
DRAWN = b_(y=.022, z=-.040, hip=-54, chest=-34, lean=-3, tip=-3, baz=-20, bel=7, bext=.985, ael=0, cant=14, pull=49.5, heel=0, nod=1, look=12)
# Atirar: ergue o arco com o cotovelo alto (0,10), abre os dois bracos (ate 0,36), ancora e mira com o cotovelo atras, na linha da flecha, e solta em 0,50 s. Depois a mao recua, vai a aljava (0,74 s), traz a flecha e encaixa (1,11 s).
shot("arco_atirar", 1.26, LOW_B, [
    (.12, b_(y=.004, z=-.046, hip=-34, chest=-16, lean=-2, baz=-17, bel=22, bext=.93, ael=22, cant=20, pull=8, heel=3, nod=-5, look=4)),
    (.23, b_(y=.012, z=-.036, hip=-44, chest=-25, lean=-4, tip=-2, baz=-19, bel=19, bext=.96, ael=16, cant=16, pull=25, heel=1, nod=-4, look=8)),
    (.36, b_(DRAWN, pull=47, bel=9, ael=2)), (.44, DRAWN), (.50, b_(DRAWN, pull=51)),
    (.56, b_(DRAWN, chest=-37, lean=-5, baz=-16, bel=6, ael=-2, cant=9, pull=48)),
    (.66, b_(DRAWN, hip=-46, chest=-28, lean=-3, baz=-18, bel=-10, bext=.95, ael=-11, cant=17, pull=16, nod=0, look=5)),
    (.78, b_(z=-.044, hip=-35, chest=-18, lean=2, baz=-15, bel=-26, bext=.91, ael=-20, cant=28, pull=3, nod=2)),
    (.96, b_(z=-.050, hip=-27, chest=-9, lean=4, baz=-14, bel=-37, bext=.92, ael=-26, cant=33, pull=0, nod=4)),
    (1.11, b_(pull=.5, nod=4))],
    left=[step(0, AL), step(.03, AL), step(.11, AL, y=-.20, lift=.026, pitch=-8), step(.19, AL, y=-.245), step(.80, AL, y=-.245), step(.89, AL, y=-.19, lift=.02, pitch=5), step(.98, AL)],
    right=[step(0, AR), step(1.26, AR)], hand=HAND)
# ------------------------------------------------------------ arco: golpe recebido, andar e correr
A_BACK = [step(0, AR), step(.05, AR), step(.13, AR, y=.185, lift=.02, pitch=8), step(.19, AR, y=.20), step(.36, AR, y=.20), step(.44, AR, y=.165, lift=.015, pitch=6), step(.52, AR)]
shot("arco_aparar", .55, LOW_B, [
    (.06, b_(y=.040, z=-.064, hip=-23, chest=-8, lean=-1, baz=-26, bel=-20, bext=.95, ael=5, cant=20, pull=3, nod=7, heel=0)), (.14, b_(y=.058, z=-.080, hip=-23, chest=-9, lean=-3, baz=-28, bel=-17, bext=.93, ael=8, cant=20, pull=3, nod=9, heel=0)),
    (.33, b_(y=.022, z=-.056, hip=-23, chest=-6, lean=1, baz=-19, bel=-33, bext=.93, ael=-20, cant=28, nod=2))], left=[step(0, AL), step(.55, AL)], right=A_BACK)
shot("arco_aparar_alto", .60, LOW_B, [
    (.07, b_(y=.024, z=-.098, hip=-23, chest=-8, lean=2, baz=-24, bel=14, bext=.97, ael=10, cant=40, pull=3, nod=10, heel=0)), (.17, b_(y=.036, z=-.118, hip=-23, chest=-9, lean=2, baz=-25, bel=11, bext=.96, ael=12, cant=42, pull=3, nod=12, heel=0)),
    (.38, b_(y=.014, z=-.064, hip=-24, chest=-9, lean=3, baz=-19, bel=-28, bext=.88, ael=-18, cant=42, nod=3))], left=[step(0, AL), step(.60, AL)], right=[step(0, AR), step(.60, AR)])
def bow_carried(of, wave_, free=None, side=0, **k):
    def at(t):
        p = of(t); p.e["spine"] = RZ(side * .4) @ p.e["spine"]; p.e["chest"] = RZ(side * .6) @ p.e["chest"]; p.e["head"] = p.e["head"] @ RZ(-side * .85); c = math.cos(TAU * (t - .07)); b = math.cos(2 * TAU * (t - .12)); d = dict(k); d["baz"] += wave_ * .5 * c; d["bel"] += wave_ * (.4 * b if free is None else -c); d["ael"] += wave_ * .4 * b; arms_(p, d, 0, free)
        if free: p.put = p.e.get("handslot.r", RZ(-12)) @ Vector((0, .13, 0))      # correndo, a flecha vai fechada na mao, segura perto das penas
        return p
    return at
bake("arco_andar", .84, Gait(bow_carried(walk, 3, side=-34, baz=-20, bel=-36, bext=.97, aaz=0, ael=-28, cant=36, pull=3), **STEPS))
bake("arco_correr", .60, Gait(bow_carried(lambda t: run(t, True), 9, "solta", baz=34, bel=-58, bext=.86, ael=0, pull=0, dir=(Vector((.35, -.12, -.92)).normalized(), Vector((.14, -.97, .12)))), **PACES))

# ============================================================ sem flechas: o arco vai para a mao direita e bate com as pontas; ele bate e se afasta, sempre querendo a distancia de volta
#        x    y     z     hip  ch lean tip raz rel  rext waz wel laz  lel  lext heel nod look
STAVE = (0, .000, -.060, -18, -6, 7, 0,  28, -36, .72, -8, 40, 26, -32, .66,  8, 0, 0)
VL, VR = (.060, -.140, 0, 8, 0, 5), (.074, .140, 0, 38, 0, 5)
def v_(**k): return stance(STAVE, **k)
def away(far, go, land, foot=VL): return [step(0, foot), step(go, foot), step((go + land) / 2, foot, y=(foot[1] + far) / 2, lift=.055, pitch=-13), step(land - .02, foot, y=far, pitch=-6), step(land + .015, foot, y=far), step(land + .15, foot, y=far), step(land + .25, foot, y=(far + foot[1]) / 2, lift=.045, pitch=8), step(land + .35, foot, y=foot[1] + .03), step(land + .45, foot)]
def spring(land, most, foot=VR): return [step(0, foot), step(land - .14, foot, pitch=4), step(land, foot, pitch=most), step(land + .14, foot, pitch=most - 6), step(land + .22, foot, y=foot[1] + .03, lift=.03, pitch=12), step(land + .30, foot, y=foot[1] + .06), step(land + .38, foot, y=foot[1] + .06), step(land + .44, foot, y=foot[1] + .02, lift=.015, pitch=6), step(land + .50, foot)]
sway("arcada_guarda", 1.3, STAVE, VL, VR, deep=.014, drift=1.2); keep_, BLADE = BLADE, .42
# 1. Desce: a ponta de cima sobe por tras do ombro e cai em diagonal. Encosta em 0,38 s.
swing("arcada_desce", .95, STAVE, [
    (.10, v_(y=.014, z=-.068, hip=-24, chest=-14, lean=3, raz=44, rel=8, rext=.78, waz=30, wel=84, laz=14, lel=-26)),
    (.21, v_(y=.026, z=-.050, hip=-34, chest=-28, lean=-5, tip=-3, raz=54, rel=56, rext=.88, waz=140, wel=60, laz=0, lel=-10, lext=.80, nod=-2)),
    (.28, v_(y=-.060, z=-.072, hip=-20, chest=-16, lean=4, tip=-2, raz=38, rel=52, rext=.90, waz=110, wel=74, laz=16, lel=-20, lext=.76)),
    (.33, v_(y=-.150, z=-.098, hip=-2, chest=2, lean=13, raz=16, rel=24, rext=.94, waz=30, wel=62, laz=42, lel=-34, lext=.72)),
    (.38, v_(y=-.215, z=-.122, hip=12, chest=16, lean=19, tip=2, raz=-2, rel=-9, rext=.975, waz=-14, wel=20, laz=70, lel=-36, lext=.78)),
    (.44, v_(y=-.225, z=-.130, hip=18, chest=22, lean=22, tip=3, raz=-6, rel=-22, rext=.97, waz=-34, wel=6, laz=84, lel=-32, lext=.82)),
    (.55, v_(y=-.150, z=-.104, hip=10, chest=14, lean=14, tip=1, raz=0, rel=-28, rext=.93, waz=-34, wel=18, laz=70, lel=-38, lext=.74)),
    (.72, v_(y=.020, z=-.074, hip=-8, chest=0, lean=6, raz=14, rel=-37, rext=.76, waz=-12, wel=38, laz=38, lel=-34, lext=.68))], left=away(-.44, .18, .36), right=spring(.38, 30))
# 2. Volta: recolhe ate o ombro esquerdo e abre para fora com o giro do corpo. Encosta em 0,38 s.
swing("arcada_volta", .95, STAVE, [
    (.10, v_(y=.010, z=-.070, hip=-4, chest=10, lean=8, raz=-18, rel=-14, rext=.70, waz=-44, wel=44, laz=22, lel=-42)),
    (.21, v_(y=.018, z=-.078, hip=10, chest=30, lean=9, tip=3, raz=-54, rel=8, rext=.76, waz=-128, wel=30, laz=20, lel=-52, lext=.58)),
    (.28, v_(y=-.100, z=-.084, hip=8, chest=26, lean=10, tip=2, raz=-44, rel=8, rext=.86, waz=-112, wel=20, laz=34, lel=-48, lext=.62)),
    (.33, v_(y=-.240, z=-.096, hip=0, chest=14, lean=12, raz=-16, rel=2, rext=.94, waz=-62, wel=12, laz=60, lel=-40, lext=.72)),
    (.38, v_(y=-.360, z=-.140, hip=-10, chest=0, lean=12, tip=-2, raz=14, rel=-2, rext=.97, waz=-8, wel=10, laz=84, lel=-32, lext=.80)),
    (.44, v_(y=-.370, z=-.144, hip=-20, chest=-12, lean=11, tip=-3, raz=50, rel=0, rext=.96, waz=34, wel=10, laz=98, lel=-28, lext=.84)),
    (.55, v_(y=-.240, z=-.112, hip=-26, chest=-18, lean=8, tip=-2, raz=64, rel=-8, rext=.88, waz=56, wel=22, laz=84, lel=-32, lext=.78)),
    (.72, v_(y=.020, z=-.072, hip=-22, chest=-10, lean=6, raz=42, rel=-28, rext=.76, waz=12, wel=36, laz=42, lel=-34, lext=.68))], left=away(-.58, .18, .36), right=spring(.38, 26))
# 3. Ponta: recolhe o arco junto da costela e empurra a ponta no alvo, para tirar o bicho de perto. Encosta em 0,36 s.
swing("arcada_ponta", .90, STAVE, [
    (.10, v_(y=.018, z=-.074, hip=-26, chest=-14, lean=6, raz=56, rel=-42, rext=.62, waz=-6, wel=24, laz=8, lel=-24, lext=.74)),
    (.19, v_(y=.024, z=-.082, hip=-32, chest=-20, lean=6, raz=64, rel=-42, rext=.60, waz=-6, wel=16, laz=0, lel=-18, lext=.80)),
    (.27, v_(y=-.100, z=-.096, hip=-12, chest=-2, lean=12, raz=36, rel=-30, rext=.80, waz=-2, wel=12, laz=26, lel=-28, lext=.70)),
    (.36, v_(y=-.190, z=-.126, hip=14, chest=18, lean=19, tip=1, raz=0, rel=-14, rext=.975, waz=0, wel=8, laz=72, lel=-30, lext=.82)),
    (.42, v_(y=-.200, z=-.130, hip=16, chest=20, lean=20, tip=1, raz=-1, rel=-14, rext=.975, waz=0, wel=8, laz=80, lel=-28, lext=.84)),
    (.53, v_(y=-.150, z=-.104, hip=0, chest=8, lean=12, raz=20, rel=-28, rext=.78, waz=-3, wel=22, laz=52, lel=-34, lext=.74)),
    (.70, v_(y=.020, z=-.072, hip=-15, chest=-4, lean=7, raz=30, rel=-36, rext=.70, waz=-7, wel=36, laz=32, lel=-33, lext=.68))], left=away(-.42, .16, .34), right=spring(.36, 34), cut=False)
V_BACK = [step(0, VR), step(.05, VR), step(.13, VR, y=.20, lift=.022, pitch=8), step(.19, VR, y=.215), step(.36, VR, y=.215), step(.44, VR, y=.175, lift=.015, pitch=6), step(.52, VR)]
swing("arcada_aparar", .55, STAVE, [
    (.06, v_(y=.036, z=-.076, hip=-12, chest=4, lean=-1, raz=4, rel=-18, rext=.86, waz=-52, wel=58, laz=14, lel=-16, lext=.62, nod=7)), (.14, v_(y=.056, z=-.090, hip=-12, chest=5, lean=-4, raz=6, rel=-18, rext=.84, waz=-54, wel=60, laz=16, lel=-14, lext=.60, nod=9)),
    (.33, v_(y=.020, z=-.070, hip=-16, chest=-2, lean=4, raz=18, rel=-30, rext=.70, waz=-20, wel=50, laz=24, lel=-28, nod=2))], left=[step(0, VL), step(.55, VL)], right=V_BACK, cut=False)
swing("arcada_aparar_alto", .60, STAVE, [
    (.07, v_(y=.024, z=-.104, hip=-14, chest=2, lean=3, raz=2, rel=30, rext=.84, waz=-78, wel=12, laz=26, lel=10, lext=.66, nod=9)), (.17, v_(y=.036, z=-.122, hip=-14, chest=2, lean=3, raz=4, rel=26, rext=.78, waz=-80, wel=10, laz=28, lel=8, lext=.64, nod=11)),
    (.38, v_(y=.014, z=-.074, hip=-16, chest=-3, lean=5, raz=20, rel=-18, rext=.70, waz=-26, wel=40, laz=26, lel=-24, nod=3))], left=[step(0, VL), step(.60, VL)], right=[step(0, VR), step(.60, VR)], cut=False)
bake("arcada_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 40, -46, .80, 10, 30, 4), **STEPS)); bake("arcada_correr", .60, Gait(wand_carried(lambda t: run(t, True), 58, -48, .78, 22, 20, 8), **PACES))

# ============================================================ faca de mateiro: jeito de escoteiro. Leve, baixo, na ponta dos pes; a faca e ferramenta que ele conhece de cor: corta curto, entra num pulo e ja saiu
HUNT = (0, .000, -.088, 22, 8, 13, 0,  16, -36, .66, -10, 34, 36, -36, .58, 14, 1, 0)
HR, HL = (.058, -.150, 5, 8, 0, 6), (.078, .140, 10, 40, 0, 6)      # pe direito na frente, calcanhares soltos do chao
def h_(**k): return stance(HUNT, **k)
def bounce(t):
    """Balanca de um pe para o outro, solto, como quem vai correr a qualquer instante."""
    n = dict(zip(KEYS_, HUNT)); b, c, late = (1 - math.cos(2 * TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); w = max(c, 0), max(-c, 0)
    return strike(h_(x=n["x"] + .014 * c, z=n["z"] - .020 * b, hip=n["hip"] - 3 * c, chest=n["chest"] + 4 * late, lean=n["lean"] + 1.5 * b, tip=1.5 * c, raz=n["raz"] + 2.5 * late, rel=n["rel"] - 3 * b, waz=n["waz"] + 4 * late, wel=n["wel"] + 4 * b, lel=n["lel"] - 3 * b, laz=n["laz"] - 2 * late), {"r": (HR[0], HR[1], 3 + 6 * w[0], *HR[3:]), "l": (HL[0], HL[1], 8 + 7 * w[1], *HL[3:])})
bake("mateira_guarda", 1.2, bounce); BLADE, edge_, EDGE = .22, EDGE, 4.2
def hop(far, go, land, back): return [step(0, HR), step(go, HR), step((go + land) / 2, HR, y=(HR[1] + far) / 2, lift=.060, pitch=-10), step(land - .015, HR, y=far, pitch=-5), step(land + .015, HR, y=far, pitch=0), step(back, HR, y=far, pitch=4), step(back + .09, HR, y=(far + HR[1]) / 2 + .04, lift=.055, pitch=10), step(back + .18, HR, y=HR[1] + .05), step(back + .25, HR, y=HR[1] + .05), step(back + .31, HR, y=HR[1] + .02, lift=.012, pitch=6), step(back + .36, HR)]
def push(land, back, most): return [step(0, HL), step(land - .12, HL, pitch=16), step(land, HL, pitch=most), step(back, HL, pitch=most - 8), step(back + .07, HL, y=HL[1] + .05, lift=.045, pitch=18), step(back + .15, HL, y=HL[1] + .10, pitch=12), step(back + .24, HL, y=HL[1] + .10, pitch=12), step(back + .30, HL, y=HL[1] + .04, lift=.015, pitch=14), step(back + .36, HL)]
# 1. Talho: curto, de cima para baixo, como quem tira um galho. Encosta em 0,30 s.
swing("mateira_talho", .82, HUNT, [
    (.08, h_(y=.012, z=-.098, hip=14, chest=-2, lean=10, raz=34, rel=0, rext=.70, waz=16, wel=78)),
    (.16, h_(y=.016, z=-.086, hip=4, chest=-20, lean=3, tip=-3, raz=48, rel=46, rext=.78, waz=100, wel=70, laz=16, lel=-26, lext=.64)),
    (.22, h_(y=-.070, z=-.096, hip=16, chest=-6, lean=9, tip=-1, raz=34, rel=40, rext=.84, waz=70, wel=78, laz=26, lel=-34)),
    (.26, h_(y=-.180, z=-.122, hip=30, chest=8, lean=18, tip=2, raz=12, rel=12, rext=.93, waz=20, wel=54, laz=46, lel=-44, lext=.60)),
    (.30, h_(y=-.260, z=-.146, hip=42, chest=18, lean=24, tip=4, raz=-8, rel=-16, rext=.97, waz=2, wel=14, laz=64, lel=-48, lext=.66)),
    (.35, h_(y=-.270, z=-.152, hip=48, chest=24, lean=27, tip=5, raz=-32, rel=-42, rext=.93, waz=-28, wel=-12, laz=74, lel=-48, lext=.70)),
    (.45, h_(y=-.150, z=-.112, hip=40, chest=20, lean=19, tip=2, raz=-26, rel=-48, rext=.78, waz=-40, wel=10, laz=60, lel=-46, lext=.64)),
    (.62, h_(y=.030, z=-.096, hip=26, chest=10, lean=13, raz=8, rel=-40, rext=.66, waz=-18, wel=30, laz=40, lel=-38, lext=.58))], left=push(.30, .38, 36), right=hop(-.52, .10, .28, .38))
# 2. Lasca: do quadril esquerdo para fora e para cima, como quem afia uma estaca. Encosta em 0,30 s.
swing("mateira_lasca", .82, HUNT, [
    (.08, h_(y=.008, z=-.104, hip=34, chest=20, lean=16, raz=-18, rel=-36, rext=.62, waz=-46, wel=14, laz=26, lel=-20, lext=.60)),
    (.16, h_(y=.010, z=-.122, hip=46, chest=34, lean=20, tip=4, raz=-46, rel=-46, rext=.66, waz=-116, wel=-8, laz=24, lel=-6, lext=.60)),
    (.22, h_(y=-.110, z=-.126, hip=40, chest=28, lean=20, tip=3, raz=-36, rel=-40, rext=.80, waz=-98, wel=-8, laz=36, lel=-10, lext=.64)),
    (.26, h_(y=-.260, z=-.144, hip=28, chest=16, lean=18, tip=1, raz=-14, rel=-24, rext=.93, waz=-48, wel=2, laz=58, lel=-20, lext=.72)),
    (.30, h_(y=-.345, z=-.150, hip=16, chest=2, lean=14, tip=-1, raz=10, rel=-6, rext=.97, waz=-4, wel=14, laz=80, lel=-26, lext=.78)),
    (.35, h_(y=-.350, z=-.140, hip=6, chest=-10, lean=9, tip=-3, raz=40, rel=16, rext=.95, waz=38, wel=34, laz=94, lel=-26, lext=.82)),
    (.45, h_(y=-.190, z=-.098, hip=8, chest=-6, lean=9, tip=-1, raz=46, rel=0, rext=.80, waz=36, wel=54, laz=72, lel=-34, lext=.70)),
    (.62, h_(y=.030, z=-.094, hip=19, chest=5, lean=12, raz=24, rel=-30, rext=.68, waz=0, wel=42, laz=44, lel=-37, lext=.60))], left=push(.30, .38, 30), right=hop(-.58, .10, .28, .38))
# 3. Bote: agacha, estica o corpo inteiro atras da ponta e volta num pulo. Encosta em 0,32 s.
swing("mateira_bote", .90, HUNT, [
    (.09, h_(y=.020, z=-.130, hip=14, chest=0, lean=18, raz=34, rel=-50, rext=.56, waz=2, wel=12, laz=26, lel=-32, heel=20)),
    (.17, h_(y=.016, z=-.150, hip=10, chest=-4, lean=20, raz=40, rel=-50, rext=.54, waz=2, wel=4, laz=20, lel=-28, heel=22)),
    (.24, h_(y=-.120, z=-.150, hip=30, chest=12, lean=23, raz=12, rel=-32, rext=.82, waz=0, wel=-2, laz=54, lel=-36, lext=.68)),
    (.32, h_(y=-.290, z=-.186, hip=54, chest=24, lean=27, tip=2, raz=-4, rel=-20, rext=.98, waz=0, wel=-3, laz=122, lel=-22, lext=.90)),
    (.37, h_(y=-.305, z=-.192, hip=56, chest=25, lean=28, tip=2, raz=-5, rel=-20, rext=.98, waz=0, wel=-3, laz=128, lel=-22, lext=.92)),
    (.49, h_(y=-.180, z=-.120, hip=38, chest=16, lean=18, raz=8, rel=-34, rext=.76, waz=-2, wel=14, laz=84, lel=-34, lext=.76)),
    (.68, h_(y=.034, z=-.094, hip=24, chest=9, lean=13, raz=15, rel=-37, rext=.66, waz=-8, wel=32, laz=42, lel=-37, lext=.60))], left=push(.32, .42, 40), right=hop(-.62, .11, .30, .42), cut=False)
BLADE, EDGE = keep_, edge_
H_BACK = [step(0, HL), step(.05, HL), step(.12, HL, y=.22, lift=.03, pitch=14), step(.18, HL, y=.245, pitch=8), step(.35, HL, y=.245, pitch=8), step(.43, HL, y=.18, lift=.02, pitch=12), step(.51, HL)]
swing("mateira_aparar", .52, HUNT, [
    (.05, h_(y=.040, z=-.104, hip=16, chest=0, lean=2, raz=26, rel=-42, rext=.52, waz=-14, wel=48, laz=-6, lel=-10, lext=.62, nod=7)), (.13, h_(y=.064, z=-.118, hip=14, chest=-3, lean=-2, raz=30, rel=-44, rext=.50, waz=-14, wel=50, laz=-8, lel=-8, lext=.58, nod=9)),
    (.32, h_(y=.024, z=-.096, hip=20, chest=6, lean=9, raz=20, rel=-38, rext=.62, laz=20, lel=-28, nod=3))], left=H_BACK, right=[step(0, HR), step(.52, HR)], cut=False)
swing("mateira_aparar_alto", .56, HUNT, [
    (.06, h_(y=.024, z=-.142, hip=18, chest=2, lean=8, raz=24, rel=-30, rext=.54, waz=-12, wel=56, laz=2, lel=30, lext=.66, nod=9)), (.15, h_(y=.034, z=-.160, hip=18, chest=2, lean=9, raz=26, rel=-32, rext=.52, waz=-12, wel=58, laz=2, lel=26, lext=.62, nod=12)),
    (.36, h_(y=.014, z=-.104, hip=21, chest=7, lean=12, raz=18, rel=-36, rext=.62, laz=26, lel=-18, nod=3))], left=[step(0, HL), step(.56, HL)], right=[step(0, HR), step(.56, HR)], cut=False)
bake("mateira_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 26, -46, .66, -6, 26, 4), **STEPS)); bake("mateira_correr", .60, Gait(wand_carried(lambda t: run(t, True), 40, -44, .62, 2, 12, 9), **PACES))
