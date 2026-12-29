"""Mago com o cajado: arma de duas maos, pesada e comprida, usada como porrete. As maos correm pela haste: perto da ponta de baixo para bater, no meio para estocar.
A seta branca sai da pedra no instante do contato (o jogo e quem a desenha). Rodado depois de movimentos_descanso.py; usa as contas de golpes.py."""
KEEP_ = KEYS_, strike, SECOND, PIVOT, TWO_HANDS, REACH_L, ELBOW_L
KEYS_ = [*KEYS_[:18], "two", "slide", "apart", "pin"]           # two: quanto a esquerda esta no cajado; slide: quanto a mao direita desceu do meio para a base (m); apart: distancia entre as maos; pin: cravado no chao
EARLY.update(two=0, slide=0, apart=0, pin=0); BUTT = .792      # do meio do cajado ate a ponta de bronze
PIN = Vector((-.13, -.52, .022)); PIVOT = 40
def lower(p, apart, ELB=[(.70, .15, -.70), (.85, -.10, -.35), (.80, -.45, .10)]):
    """Mao esquerda na haste. Com as maos altas o cotovelo abre para o lado; e a haste inclina dentro da mao o que os dedos acompanham."""
    global ELBOW_L
    _, c = p.world("handslot.r"); _, a = p.world("upperarm.l"); up = min(max((c.z - a.z + .12) / .40, 0), 1); ELBOW_L = tuple(Vector(ELB[0]).lerp(Vector(HIGH_ELBOW), up)); second_hand(p, apart)
    q, _ = p.world("handslot.r"); way = q @ Vector((0, -1, 0)); v = p.world("wrist.l")[0].inverted() @ way; p.e["handslot.l"] = RZ(min(max(math.degrees(math.atan2(v.x, -v.y)), 0), 39))
HIGH_ELBOW = (.50, -.60, -.60)
THIN = .026; TRUNK = [("chest", 1.02, 1.36), ("hips", .60, 1.02), ("head", 1.36, 1.80)]      # meia haste com folga; ate que altura vale cada parte, em repouso
def aside(p, at, way, slide):
    """Empurra o cajado inteiro para fora do tronco e da cabeca, pelo lado mais perto, sem mudar para onde ele aponta."""
    rows = [(b, *p.world(b), lo, hi) for b, lo, hi in TRUNK]; (_, mid, (rx, ry, _)), (_, mh, (hx, hy, _)) = BODY; cut = ROOM - THIN
    for _ in range(7):
        worst, move_ = 0, None
        for i in range(26):
            d = -(BUTT - slide) + i * .07
            if d > .80: break
            s = at + way * d
            for b, q, h, lo, hi in rows:
                r = q.inverted() @ (s - h) + REST[b]
                if not lo - .02 < r.z < hi + .02: continue
                m, x, y = (mh, hx - cut, hy - cut) if b == "head" else (mid, rx - cut, ry - cut); u = Vector(((r.x - m.x) / x, (r.y - m.y) / y, 0)); k = u.length
                if k >= 1.12 or k < 1e-4: continue
                n = Vector((u.x / x, u.y / y, 0)).normalized(); over = (1.12 - k) * abs(n.x * x) + (1.12 - k) * abs(n.y * y); fade = min(1, (r.z - lo + .02) / .06, (hi + .02 - r.z) / .06)
                if over * fade > worst: worst = over * fade; move_ = q @ n
        if move_ is None or worst < .0015: break
        move_ = move_ - way * move_.dot(way); at = at + move_.normalized() * worst * .8 if move_.length > .1 else at
    return at
def strike(v, feet, edge=None, plan=False, nudge=None):
    """nudge: desvio ja alisado no tempo; plan: devolve so o que ainda falta desviar com ele."""
    global SECOND
    d = dict(zip(KEYS_, v)); p = Pose(); p.at = Vector((d["x"], d["y"], d["z"])); lean, tip, hip, chest = d["lean"], d["tip"], d["hip"], d["chest"]; two, SECOND = min(max(d["two"], 0), 1), d["apart"]; way = polar(d["waz"], d["wel"])
    p.set("hips", ("X", lean * .30), ("Y", tip * .3), ("Z", hip)); p.set("spine", ("X", lean * .32), ("Y", tip * .3), ("Z", chest * .45)); p.set("chest", ("X", lean * .38), ("Y", tip * .4), ("Z", chest * .55))
    p.set("head", ("X", -lean * .80 + d["nod"]), ("Y", -tip * .6), ("Z", -(hip + chest) * .82 + d["look"])); settle(p, feet)
    def from_(side, az, el, ext): _, a = p.world("clavicula." + side); a = a + p.world("chest")[0] @ (REST["upperarm." + side] - REST["clavicula." + side]); return a + polar(az, el, side) * ARM_ * max(min(ext, .985), .30)
    to = from_("r", d["raz"], d["rel"], d["rext"]); to = to.lerp(in_front(p, to, way), two)
    to = to + nudge if nudge is not None else to
    if plan: return aside(p, to, way, d["slide"]) - to
    if nudge is None: to = aside(p, to, way, d["slide"])
    if d["pin"] > 0: to = to.lerp(PIN + way * (BUTT - d["slide"]), min(d["pin"], 1))
    to.z = max(to.z, PIN.z + way.z * (BUTT - d["slide"]))               # a ponta de bronze encosta no chao, nunca entra
    p.slide = d["slide"]; reach_hand(p, "r", to, [(None, way, 2.4)]); swivel(p, way, 1, PIVOT)
    reach_hand(p, "l", from_("l", d["laz"], d["lel"], d["lext"]), [(None, polar(d["laz"] - 50, d["lel"] + 62, "l"), .7)]); lend(p, "l", two * two * (3 - 2 * two), lambda: lower(p, SECOND)); return p
def act_(name, seconds, start, keys, end, left, right):
    """Como swing, mas pode comecar e acabar em poses diferentes."""
    keys = [(0, *start), *[(t, *k) for t, k in keys], (seconds, *end)]
    def body(s): v = wave(keys, s); l, r = path(left, s), path(right, s); return v, {"l": (l[0], l[1], l[2], l[3], max(l[4], 0), l[5]), "r": (r[0], r[1], r[2], r[3], max(r[4], 0), r[5])}
    if ONLY is not None and name not in ONLY: return
    n = round(seconds * FPS / 2); off = [Vector() for _ in range(n + 1)]
    for _ in range(4):                                          # o desvio do corpo cresce antes e some depois, sem tranco
        miss = [strike(*body(i / n * seconds), plan=True, nudge=off[i]) for i in range(n + 1)]
        if max(m.length for m in miss) < .002: break
        for _ in range(2): miss = [max((miss[min(max(i + k, 0), n)] * w for k, w in ((-2, .35), (-1, .8), (0, 1), (1, .8), (2, .35))), key=lambda m: m.length) for i in range(n + 1)]; miss = [(miss[max(i - 1, 0)] + 2 * miss[i] + miss[min(i + 1, n)]) / 4 for i in range(n + 1)]
        off = [o + m for o, m in zip(off, miss)]
    if os.environ.get("DESVIO"): print("DESVIO", name, " ".join(f"{i / n * seconds:.2f}:{o.x * 100:.0f},{o.y * 100:.0f},{o.z * 100:.0f}" for i, o in enumerate(off) if o.length > .02 and i % 2 == 0), "falta", round(max(m.length for m in miss) * 100, 1))
    def pose(t): x = t * n; i = min(int(x), n - 1); return strike(*body(t * seconds), nudge=off[i].lerp(off[i + 1], x - i))
    bake(name, seconds, pose, loop=False)

# ------------------------------------------------------------ guarda: pe direito na frente, o cajado em pe na diagonal, a pedra virada para o inimigo; a esquerda segura embaixo
#        x    y     z    hip ch lean tip raz  rel  rext waz wel laz  lel lext heel nod look two slide apart pin
ROD = (0,  .010, -.055, 34, 8,   6,  0, -30, -27, .84,  4,  56, 40, -52, .60,  0,  2,  0,  1,  .29,  .28, 0)
RR, RL = (.055, -.170, 0, 6, 0, 5), (.075, .165, 0, 42, 0, 5)
def c_(base=None, **k): return stance(base or ROD, **k)
def sway_(name, seconds, base, left, right, deep=.010, float_=0.0):
    """Peso que assenta devagar; o cajado balanca atrasado. float_: a pedra desenha um circulo, em graus."""
    def at(t):
        b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); n = dict(zip(KEYS_, base))
        return strike(stance(base, x=n["x"] + .006 * c, z=n["z"] - deep * b, hip=n["hip"] - 1.2 * c, chest=n["chest"] + 1.6 * late, lean=n["lean"] + 1.0 * b, rel=n["rel"] - 1.6 * b, raz=n["raz"] + late, waz=n["waz"] + 2 * late + float_ * math.cos(TAU * t), wel=n["wel"] + 1.6 * late + float_ * math.sin(TAU * t)), {"l": left, "r": right})
    bake(name, seconds, at)
sway_("cajado_guarda", 2.1, ROD, RL, RR)

# 1. Pancada: as maos descem para a base, o cajado sobe por tras do ombro e cai como um porrete, com o passo. Encosta em 0,50 s.
HOP_R = [step(0, RR), step(.22, RR), step(.34, RR, y=-.34, lift=.065, pitch=-12), step(.45, RR, y=-.50, pitch=-7), step(.49, RR, y=-.50), step(.76, RR, y=-.50), step(.90, RR, y=-.32, lift=.035, pitch=6), step(1.02, RR)]
PUSH_L = [step(0, RL), step(.30, RL, pitch=10), step(.48, RL, pitch=32), step(.76, RL, pitch=28), step(.92, RL, pitch=10), step(1.02, RL)]
act_("cajado_pancada", 1.25, ROD, [
    (.14, c_(y=.030, z=-.070, hip=28, chest=2, lean=2, raz=-22, rel=0, rext=.82, waz=6, wel=84, slide=.34)),
    (.28, c_(y=.035, z=-.045, hip=18, chest=-8, lean=-8, tip=-3, raz=2, rel=60, rext=.90, waz=-26, wel=126, slide=.38, apart=.25)),
    (.36, c_(y=-.050, z=-.055, hip=20, chest=-6, lean=-6, tip=-2, raz=0, rel=62, rext=.92, waz=-24, wel=134, slide=.38, apart=.24)),
    (.43, c_(y=-.170, z=-.095, hip=32, chest=4, lean=6, raz=-12, rel=42, rext=.95, waz=-6, wel=92, slide=.38, apart=.24)),
    (.50, c_(y=-.260, z=-.150, hip=40, chest=12, lean=20, tip=2, raz=-14, rel=0, rext=.98, waz=2, wel=10, slide=.38, apart=.24)),
    (.56, c_(y=-.280, z=-.180, hip=42, chest=14, lean=27, tip=3, raz=-15, rel=-18, rext=.97, waz=2, wel=-9, slide=.38, apart=.24)),
    (.66, c_(y=-.275, z=-.178, hip=42, chest=14, lean=27, tip=3, raz=-15, rel=-20, rext=.96, waz=2, wel=-6, slide=.38, apart=.24)),
    (.86, c_(y=-.160, z=-.105, hip=38, chest=10, lean=15, raz=-24, rel=-24, rext=.90, waz=3, wel=32, slide=.35, apart=.26)),
    (1.06, c_(y=-.020, z=-.060, lean=7, rel=-27, rext=.84, raz=-29, wel=54, slide=.30))], ROD, left=PUSH_L, right=HOP_R)
# 2. Varrida: a pedra abre para a direita e passa deitada na frente, com o quadril inteiro. Encosta em 0,48 s.
act_("cajado_varrida", 1.25, ROD, [
    (.14, c_(y=.030, z=-.085, hip=14, chest=-10, lean=5, raz=-4, rel=-20, rext=.84, waz=48, wel=48, slide=.34, apart=.27)),
    (.27, c_(y=.040, z=-.095, hip=-16, chest=-30, lean=5, tip=-3, raz=18, rel=-14, rext=.88, waz=112, wel=20, slide=.37, apart=.25)),
    (.35, c_(y=-.050, z=-.100, hip=-8, chest=-30, lean=7, tip=-2, raz=20, rel=-13, rext=.92, waz=110, wel=10, slide=.38, apart=.24)),
    (.42, c_(y=-.160, z=-.120, hip=18, chest=-8, lean=12, raz=14, rel=-13, rext=.92, waz=70, wel=4, slide=.38, apart=.24)),
    (.48, c_(y=-.235, z=-.140, hip=38, chest=8, lean=15, tip=3, raz=-14, rel=-10, rext=.98, waz=14, wel=3, slide=.38, apart=.24)),
    (.54, c_(y=-.250, z=-.145, hip=48, chest=18, lean=16, tip=4, raz=-30, rel=-11, rext=.98, waz=-6, wel=3, slide=.38, apart=.24)),
    (.64, c_(y=-.245, z=-.140, hip=54, chest=24, lean=15, tip=4, raz=-44, rel=-12, rext=.98, waz=-22, wel=6, slide=.38, apart=.24)),
    (.84, c_(y=-.150, z=-.100, hip=44, chest=14, lean=11, tip=1, raz=-40, rel=-20, rext=.94, waz=-6, wel=32, slide=.35, apart=.26)),
    (1.06, c_(y=-.020, z=-.060, hip=35, chest=8, lean=7, raz=-30, rext=.84, waz=2, wel=54, slide=.30))], ROD, left=PUSH_L, right=HOP_R)
# 3. Estocada: a esquerda solta, a direita corre para o meio, recolhe ao lado do quadril e empurra a pedra em linha reta. Encosta em 0,46 s.
act_("cajado_estocada", 1.20, ROD, [
    (.12, c_(y=.020, z=-.070, hip=22, chest=0, lean=3, raz=22, rel=-22, rext=.76, waz=8, wel=80, laz=34, lel=-34, lext=.74, two=.35, slide=.14)),
    (.23, c_(y=.045, z=-.100, hip=-4, chest=-18, lean=2, tip=-2, raz=66, rel=-42, rext=.72, waz=6, wel=40, laz=14, lel=-14, lext=.84, two=0, slide=.04)),
    (.32, c_(y=.040, z=-.115, hip=-14, chest=-26, lean=3, tip=-2, raz=104, rel=-46, rext=.70, waz=2, wel=8, laz=4, lel=-4, lext=.92, two=0, slide=.03)),
    (.39, c_(y=-.110, z=-.130, hip=14, chest=-6, lean=12, raz=42, rel=-36, rext=.80, waz=-6, wel=3, laz=30, lel=-18, lext=.84, two=0, slide=.03)),
    (.46, c_(y=-.285, z=-.165, hip=38, chest=12, lean=20, tip=3, raz=13, rel=-6, rext=.985, waz=-9, wel=2, laz=84, lel=-26, lext=.86, two=0, slide=.03)),
    (.56, c_(y=-.295, z=-.170, hip=40, chest=13, lean=21, tip=3, raz=12, rel=-7, rext=.985, waz=-9, wel=2, laz=92, lel=-24, lext=.88, two=0, slide=.03)),
    (.70, c_(y=-.200, z=-.120, hip=36, chest=6, lean=13, raz=34, rel=-26, rext=.86, waz=3, wel=20, laz=62, lel=-34, lext=.76, two=0, slide=.12)),
    (.84, c_(y=-.110, z=-.085, hip=32, chest=4, lean=8, raz=16, rel=-18, rext=.90, waz=2, wel=60, laz=36, lel=-36, lext=.70, two=.2, slide=.27)),
    (1.02, c_(y=-.015, z=-.060, lean=6, raz=-26, rext=.83, wel=58, two=.95, slide=.25))], ROD,
    left=[step(0, RL), step(.32, RL, pitch=6), step(.46, RL, pitch=36), step(.64, RL, pitch=34), step(.84, RL, pitch=10), step(.96, RL)],
    right=[step(0, RR), step(.24, RR), step(.35, RR, y=-.38, lift=.055, pitch=-14), step(.44, RR, y=-.58, pitch=-7), step(.475, RR, y=-.58), step(.66, RR, y=-.58), step(.80, RR, y=-.36, lift=.035, pitch=6), step(.92, RR)])

# ------------------------------------------------------------ conjurar: as duas maos na frente do peito, a pedra para cima
CALL = c_(y=.005, z=-.040, hip=-18, chest=-6, lean=1, raz=12, rel=-8, rext=.86, waz=-4, wel=88, nod=-7, slide=.00, apart=.27)
CL_, CR_ = (.070, -.080, 0, 10, 0, 5), (.075, .085, 0, 28, 0, 5)
sway_("cajado_conjurar", 1.4, CALL, CL_, CR_, deep=.014, float_=3.5)
# Disparar: ergue com a direita e crava a ponta de bronze no chao, a pedra um pouco para a frente. Bate em 0,36 s.
act_("cajado_cravar", 1.10, CALL, [
    (.10, c_(CALL, y=.010, z=-.030, hip=-20, chest=-10, lean=-4, raz=2, rel=22, rext=.80, wel=90, two=.6, laz=14, lel=-6, lext=.70, slide=-.05)),
    (.21, c_(CALL, y=.015, z=-.006, hip=-20, chest=-16, lean=-9, tip=-4, raz=10, rel=52, rext=.96, wel=92, two=0, laz=40, lel=-12, lext=.80, slide=-.07, heel=8)),
    (.27, c_(CALL, y=.000, z=-.012, hip=-16, chest=-14, lean=-7, tip=-3, raz=8, rel=50, rext=.96, wel=90, two=0, laz=52, lel=-14, lext=.84, slide=-.07, heel=10)),
    (.32, c_(CALL, y=-.050, z=-.080, hip=8, chest=0, lean=8, raz=-2, rel=12, rext=.86, wel=82, two=0, laz=66, lel=-26, lext=.84, slide=-.07, pin=.25)),
    (.36, c_(CALL, y=-.090, z=-.150, hip=20, chest=10, lean=20, tip=2, raz=-6, rel=-30, rext=.84, wel=74, two=0, laz=78, lel=-32, lext=.82, slide=-.07, pin=1, nod=0)),
    (.46, c_(CALL, y=-.095, z=-.165, hip=22, chest=12, lean=22, tip=2, raz=-6, rel=-32, rext=.84, wel=72, two=0, laz=82, lel=-30, lext=.84, slide=-.07, pin=1, nod=0)),
    (.66, c_(CALL, y=-.075, z=-.120, hip=22, chest=10, lean=16, raz=-6, rel=-30, rext=.82, wel=74, two=0, laz=66, lel=-38, lext=.76, slide=-.07, pin=1, nod=0)),
    (.78, c_(y=-.045, z=-.080, hip=28, chest=8, lean=10, raz=-12, rel=-22, rext=.82, wel=74, two=.15, laz=44, lel=-44, lext=.68, slide=.04, pin=.35)),
    (.94, c_(y=.000, z=-.058, lean=7, raz=-26, rel=-25, rext=.83, wel=60, two=.9, slide=.22))], ROD,
    left=[step(0, CL_), step(.30, CL_), step(.38, CL_, pitch=14), step(.62, CL_, pitch=12), step(.70, CL_, pitch=16), step(.80, CL_, y=.06, out=28, lift=.035, pitch=12), step(.92, RL)], right=[step(0, CR_), step(.12, CR_), step(.24, CR_, y=-.12, lift=.06, pitch=-6, out=16), step(.35, CR_, y=-.27, pitch=-4, out=8), step(.375, CR_, y=-.27, out=8), step(.88, CR_, y=-.27, out=8), step(.96, CR_, y=-.22, lift=.025, out=7), step(1.04, RR)])

# ------------------------------------------------------------ golpe recebido: a haste atravessa na frente e os bracos cedem
STAY_R, GIVE_L = [step(0, RR), step(.60, RR)], [step(0, RL), step(.05, RL), step(.13, RL, y=.19, lift=.02, pitch=8), step(.19, RL, y=.205), step(.36, RL, y=.205), step(.44, RL, y=.18, lift=.015, pitch=6), step(.52, RL)]
act_("cajado_aparar", .55, ROD, [
    (.06, c_(y=.045, z=-.085, hip=28, chest=2, lean=1, raz=-18, rel=-12, rext=.78, waz=-30, wel=74, slide=.24, apart=.30, nod=7)),
    (.14, c_(y=.062, z=-.098, hip=26, chest=0, lean=0, raz=-16, rel=-14, rext=.72, waz=-34, wel=76, slide=.22, apart=.31, nod=8)),
    (.33, c_(y=.026, z=-.066, hip=32, chest=6, lean=4, raz=-25, rel=-22, rext=.80, waz=-10, wel=62, slide=.27, apart=.29, nod=4))], ROD, left=GIVE_L, right=STAY_R)
act_("cajado_aparar_alto", .60, ROD, [
    (.07, c_(y=.030, z=-.120, hip=26, chest=0, lean=5, raz=-6, rel=20, rext=.78, waz=58, wel=20, slide=.18, apart=.34, nod=8)),
    (.17, c_(y=.040, z=-.140, hip=25, chest=-1, lean=6, raz=-4, rel=16, rext=.72, waz=60, wel=18, slide=.16, apart=.35, nod=9)),
    (.38, c_(y=.014, z=-.076, hip=32, chest=6, lean=6, raz=-22, rel=-18, rext=.80, waz=20, wel=46, slide=.26, apart=.30, nod=4))], ROD, left=[step(0, RL), step(.60, RL)], right=STAY_R)

# ------------------------------------------------------------ andar: em pe na mao direita, sem tocar o chao; correr: deitado ao lado do corpo, a pedra na frente
def carried(of, raz, rel, rext, waz, wel, slide, wave_):
    def at(t):
        p = of(t); _, a = p.world("clavicula.r"); a = a + p.world("chest")[0] @ (REST["upperarm.r"] - REST["clavicula.r"]); c = math.cos(TAU * (t - .07)); b = math.cos(2 * TAU * (t - .12)); way = polar(waz + wave_ * .4 * c, wel + wave_ * .5 * b)
        p.slide = slide; reach_hand(p, "r", a + polar(raz + wave_ * .3 * c, rel + wave_ * c) * ARM_ * rext, [(None, way, 2.4)]); swivel(p, way, 1, PIVOT); return p
    return at
bake("cajado_andar", .84, Gait(carried(lambda t: walk(t, True), 34, -34, .70, 6, 80, -.02, 4), **STEPS)); bake("cajado_correr", .60, Gait(carried(lambda t: run(t, True), 86, -62, .80, 0, 14, -.04, 6), **PACES))

# ------------------------------------------------------------ sacar e guardar: a mao pega a haste atras do quadril direito, puxa para o lado e o cajado passa em pe para a frente
BACK_ROD, BACK_WAY, LOW = Vector((.03, .152, 1.150)), Vector((.46, .03, .887)).normalized(), .36      # os mesmos numeros de armas.py; LOW: quanto abaixo do meio a mao pega
def unhook(s, t0=.20, t1=.36, t2=.68):
    k = line([(0, 0), (t0, 1)], s); on = line([(t0, 0), (t2, 1)], s); look = k * (1 - on)
    p = standing(0, 0, 1 - .6 * k, look=-16 * look, nod=6 * look, free=True); p.set("chest", ("X", 6.5 - 3 * look), ("Y", 4 * look), ("Z", -24 * look + 6 * on)); p.at.z -= .024 * k; plant(p)
    q, h = p.world("chest"); way = q @ BACK_WAY; back_ = h + q @ (BACK_ROD - REST["chest"]) - way * (LOW - .008)
    at = Vector(path([(0, *back_), (.26, -.44, .13, .92), (.60, -.40, -.22, 1.05), (1, .03, -.42, 1.09)], on)); w = turned([(0, way), (.12, (.36, .30, .88)), (.28, (.05, .26, .96)), (.50, (-.04, .02, 1)), (1, (0, -.50, .86))], on); p.slide = lerp(LOW, .29, on); at = at.lerp(aside(p, at, w, p.slide), min(on * 6, 1))
    lend(p, "r", k, lambda: reach_hand(p, "r", at, [(None, w, 3.0)], Vector((-.75, .60, -.10)).lerp(Vector((-.60, .30, -.74)), on))); swivel(p, w, k, 120); lend(p, "l", line([(t2 - .22, 0), (t2 - .02, 1)], s), lambda: lower(p, .28)); return p
film("cajado_sacar", .74, lambda t: unhook(t * .74)); rewind("cajado_guardar", "cajado_sacar", 1.05, [(0, .74), (.48, .36), (.70, .20), (.80, .20), (1.05, 0)], nod=3)
KEYS_, strike, SECOND, PIVOT, TWO_HANDS, REACH_L, ELBOW_L = KEEP_
