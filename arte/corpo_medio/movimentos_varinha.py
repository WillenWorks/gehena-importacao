"""Mago com a varinha: uma mao so, corpo de lado, a ponta sempre virada para o alvo. O golpe e um estalo de braco e punho; no contato a ponta esta no alvo e solta a seta branca (o jogo e quem a desenha).
A mao esquerda fica livre, aberta, atras do corpo: serve igual com a vembrassa. Rodado depois de movimentos_mago.py; usa as contas de golpes.py."""
LEAN_IN, BEND_IN = 36, 16                                       # quanto a varinha inclina entre os dedos e quanto o punho ainda dobra para ela apontar certo, em graus
OFF_AIM = []
def true_aim(p, way):
    """A varinha so inclina no plano em que os dedos fecham (senao eles entram no cabo); o que faltar e o punho que vira."""
    q, _ = p.world("wrist.r"); v = q.inverted() @ way; tilt = min(max(math.degrees(math.atan2(-v.x, -v.y)), 0), LEAN_IN); p.e["handslot.r"] = RZ(-tilt); d = (q @ grip_way(-1, tilt)).rotation_difference(way)
    OFF_AIM.append(math.degrees(d.angle)); d = Quaternion().slerp(d, min(1, math.radians(BEND_IN) / max(d.angle, 1e-6))); p.e["wrist.r"] = p.world("lowerarm.r")[0].inverted() @ d @ q
def wand_pose(v, feet):
    """Com a varinha a pontaria manda: o braco, o antebraco e o punho se ajeitam ate a ponta olhar para onde deve."""
    global AIM_
    keep, AIM_ = AIM_, 9.0
    try: p = strike(v, feet)
    finally: AIM_ = keep
    d = dict(zip(KEYS_, v)); true_aim(p, polar(d["waz"], d["wel"])); return p
#        x    y     z    hip ch lean tip raz rel  rext waz wel laz  lel  lext heel nod look
WAND = (0,  .000, -.050, 34, 14,  3,  0,   4, -14, .87, -3,  5, 112, -46, .68,  0, -1,  0)
WR, WL = (.050, -.170, 0, 6, 0, 4), (.070, .155, 0, 46, 0, 4)
def w_(base=None, **k): return stance(base or WAND, **k)
def turned_tip(az, el, ring, t):
    """A ponta desenha um circulo em volta da direcao pedida (ring, em graus); devolve os angulos daquele instante."""
    w = polar(az, el); u = w.cross(Vector((0, -1, 0)) if abs(w.z) > .5 else Vector((0, 0, 1))).normalized(); v = w.cross(u); k = math.tan(math.radians(ring)); w = (w + (u * math.cos(TAU * t) + v * math.sin(TAU * t)) * k).normalized(); return math.degrees(math.atan2(-w.x, -w.y)), math.degrees(math.asin(w.z))
def wand_live(name, seconds, base, left, right, deep=.010, ring=0.0):
    """Guarda viva: o peso assenta, a ponta quase nao sai do alvo. ring: a ponta desenha um circulo, em graus."""
    def at(t):
        b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); n = dict(zip(KEYS_, base))
        az, el = turned_tip(n["waz"] + .8 * late, n["wel"] + 1.2 * late, ring, t)
        return wand_pose(stance(base, x=n["x"] + .006 * c, z=n["z"] - deep * b, hip=n["hip"] - 1.4 * c, chest=n["chest"] + 1.6 * late, lean=n["lean"] + b, rel=n["rel"] - 1.4 * b, raz=n["raz"] + .8 * late, waz=az, wel=el, lel=n["lel"] - 2 * b, laz=n["laz"] + 2 * late), {"l": left, "r": right})
    bake(name, seconds, at)
def wand_act(name, seconds, start, keys, end, left, right):
    keys = [(0, *start), *[(t, *k) for t, k in keys], (seconds, *end)]
    def at(t): s = t * seconds; l, r = path(left, s), path(right, s); return wand_pose(wave(keys, s), {"l": (l[0], l[1], l[2], l[3], max(l[4], 0), l[5]), "r": (r[0], r[1], r[2], r[3], max(r[4], 0), r[5])})
    bake(name, seconds, at, loop=False)
def lunge(far, go, land, back, home): return [step(0, WR), step(go, WR), step((go + land) / 2, WR, y=(WR[1] + far) / 2 - .02, lift=.045, pitch=-12), step(land - .03, WR, y=far, pitch=-6), step(land + .01, WR, y=far), step(back, WR, y=far), step((back + home) / 2, WR, y=(WR[1] + far) / 2, lift=.03, pitch=6), step(home, WR)]
def push(go, land, back, home, most): return [step(0, WL), step(go, WL, pitch=4), step(land, WL, pitch=most), step(back, WL, pitch=most - 3), step(home, WL)]
wand_live("varinha_guarda", 1.8, WAND, WL, WR)

# 1. Estalo: a varinha arma por cima do ombro e desce como a ponta de um chicote, ate parar no alvo. Contato em 0,36 s.
wand_act("varinha_estalo", .95, WAND, [
    (.10, w_(y=.015, hip=28, chest=4, lean=0, raz=22, rel=12, rext=.80, waz=8, wel=56)),
    (.20, w_(y=.020, z=-.045, hip=16, chest=-12, lean=-6, tip=-3, raz=42, rel=40, rext=.76, waz=14, wel=132, laz=92, lel=-32)),
    (.27, w_(y=-.060, z=-.055, hip=30, chest=4, lean=0, raz=24, rel=36, rext=.86, waz=6, wel=104, laz=106, lel=-40, lext=.70)),
    (.33, w_(y=-.155, z=-.085, hip=44, chest=16, lean=8, raz=4, rel=10, rext=.95, waz=-1, wel=30, laz=118, lel=-38, lext=.78)),
    (.37, w_(y=-.185, z=-.100, hip=47, chest=19, lean=11, raz=-2, rel=-10, rext=.965, waz=-3, wel=5, laz=124, lel=-38, lext=.82)),
    (.44, w_(y=-.190, z=-.102, hip=48, chest=19, lean=11, raz=-2, rel=-14, rext=.96, waz=-3, wel=0, laz=126, lel=-38, lext=.82)),
    (.56, w_(y=-.165, z=-.090, hip=44, chest=17, lean=8, raz=-1, rel=-14, rext=.92, waz=-3, wel=6, laz=122, lel=-42, lext=.76)),
    (.76, w_(y=-.055, z=-.062, hip=37, chest=15, lean=5, raz=1, rel=-14, rext=.88, waz=-3, wel=5))], WAND,
    left=push(.22, .36, .58, .82, 26), right=lunge(-.40, .20, .35, .58, .80))
# 2. Risco: recolhe ate o ombro esquerdo e abre para fora num traco deitado, que para no alvo. Contato em 0,38 s.
wand_act("varinha_risco", .98, WAND, [
    (.11, w_(y=.012, hip=42, chest=22, lean=4, raz=-26, rel=-6, rext=.70, waz=-44, wel=28, laz=96, lel=-50)),
    (.21, w_(y=.016, z=-.060, hip=50, chest=34, lean=5, tip=2, raz=-52, rel=16, rext=.72, waz=-128, wel=36, laz=84, lel=-52, lext=.60)),
    (.29, w_(y=-.060, z=-.068, hip=44, chest=28, lean=7, tip=1, raz=-38, rel=12, rext=.84, waz=-100, wel=20, laz=96, lel=-46, lext=.68)),
    (.35, w_(y=-.140, z=-.084, hip=33, chest=14, lean=9, raz=-10, rel=2, rext=.95, waz=-32, wel=6, laz=112, lel=-38, lext=.78)),
    (.39, w_(y=-.165, z=-.092, hip=26, chest=8, lean=9, raz=4, rel=-9, rext=.965, waz=-1, wel=5, laz=118, lel=-36, lext=.82)),
    (.46, w_(y=-.170, z=-.094, hip=20, chest=3, lean=9, raz=24, rel=-10, rext=.96, waz=20, wel=5, laz=122, lel=-36, lext=.82)),
    (.58, w_(y=-.145, z=-.084, hip=22, chest=5, lean=7, raz=15, rel=-14, rext=.92, waz=8, wel=6, laz=118, lel=-42, lext=.76)),
    (.78, w_(y=-.050, z=-.060, hip=31, chest=12, lean=4, raz=5, rel=-14, rext=.88, waz=-1, wel=5))], WAND,
    left=push(.24, .38, .60, .84, 22), right=lunge(-.37, .22, .37, .60, .82))
# 3. A fundo: a ponta desenha uma volta curta e o corpo inteiro vai atras dela; o braco livre abre para tras. Contato em 0,42 s.
wand_act("varinha_fundo", 1.05, WAND, [
    (.10, w_(y=.015, hip=28, chest=8, lean=2, raz=16, rel=-22, rext=.76, waz=22, wel=-4)),
    (.18, w_(y=.022, z=-.062, hip=22, chest=2, lean=1, raz=24, rel=-4, rext=.68, waz=30, wel=44, laz=98, lel=-46)),
    (.26, w_(y=.010, z=-.074, hip=24, chest=4, lean=3, raz=16, rel=4, rext=.66, waz=-14, wel=46, laz=98, lel=-44)),
    (.34, w_(y=-.130, z=-.105, hip=40, chest=14, lean=9, raz=4, rel=-2, rext=.82, waz=-12, wel=10, laz=112, lel=-34, lext=.76)),
    (.42, w_(y=-.300, z=-.165, hip=56, chest=24, lean=15, tip=1, raz=-3, rel=-8, rext=.975, waz=-3, wel=5, laz=134, lel=-20, lext=.90)),
    (.52, w_(y=-.315, z=-.172, hip=57, chest=25, lean=16, tip=1, raz=-3, rel=-9, rext=.975, waz=-3, wel=5, laz=136, lel=-22, lext=.90)),
    (.64, w_(y=-.260, z=-.140, hip=50, chest=20, lean=12, raz=-1, rel=-13, rext=.92, waz=-3, wel=6, laz=126, lel=-32, lext=.80)),
    (.84, w_(y=-.080, z=-.074, hip=38, chest=15, lean=5, raz=1, rel=-14, rext=.88, waz=-3, wel=5, laz=116, lel=-46, lext=.70))], WAND,
    left=push(.26, .42, .64, .90, 30), right=lunge(-.60, .22, .41, .66, .90))

# ------------------------------------------------------------ conjurar: a varinha erguida, a ponta girando devagar; a mao esquerda aberta sente o ar na frente
LIFT = w_(y=.008, z=-.030, hip=20, chest=2, lean=-2, raz=24, rel=42, rext=.88, waz=-2, wel=74, laz=42, lel=-26, lext=.74, nod=-4)
IL, IR = (.070, .110, 0, 34, 0, 5), (.060, -.110, 0, 8, 0, 5)
wand_live("varinha_conjurar", 1.2, LIFT, IL, IR, deep=.012, ring=17)
# Disparar: puxa atras da cabeca e desce apontando, com o passo e o braco inteiro; a varinha da um coice. Contato em 0,30 s.
wand_act("varinha_disparar", .95, LIFT, [
    (.09, w_(LIFT, y=.022, z=-.028, hip=14, chest=-6, lean=-7, tip=-2, raz=32, rel=54, rext=.88, waz=6, wel=116, laz=36, lel=-18, lext=.80, nod=0)),
    (.17, w_(LIFT, y=.010, z=-.034, hip=16, chest=-6, lean=-7, tip=-2, raz=34, rel=52, rext=.88, waz=8, wel=132, laz=44, lel=-20, lext=.78, nod=0)),
    (.24, w_(y=-.120, z=-.080, hip=36, chest=8, lean=4, raz=14, rel=34, rext=.94, waz=2, wel=66, laz=88, lel=-26, lext=.80)),
    (.30, w_(y=-.260, z=-.145, hip=54, chest=22, lean=15, tip=1, raz=-3, rel=-8, rext=.975, waz=-3, wel=6, laz=128, lel=-28, lext=.90)),
    (.36, w_(y=-.255, z=-.145, hip=52, chest=20, lean=13, tip=1, raz=-2, rel=0, rext=.93, waz=-3, wel=20, laz=134, lel=-26, lext=.90)),
    (.46, w_(y=-.265, z=-.146, hip=54, chest=22, lean=14, tip=1, raz=-3, rel=-9, rext=.965, waz=-3, wel=6, laz=132, lel=-28, lext=.88)),
    (.60, w_(y=-.215, z=-.120, hip=48, chest=19, lean=10, raz=-2, rel=-13, rext=.92, waz=-3, wel=6, laz=124, lel=-36, lext=.78)),
    (.78, w_(y=-.060, z=-.068, hip=37, chest=15, lean=5, raz=1, rel=-14, rext=.88, waz=-3, wel=5))], WAND,
    left=[step(0, IL), step(.12, IL), step(.22, WL, y=.135, lift=.02, pitch=12), step(.30, WL, pitch=26), step(.60, WL, pitch=24), step(.84, WL)], right=[step(0, IR), step(.13, IR), step(.22, WR, y=-.32, lift=.050, pitch=-13), step(.285, WR, y=-.53, pitch=-6), step(.32, WR, y=-.53), step(.58, WR, y=-.53), step(.69, WR, y=-.34, lift=.03, pitch=6), step(.80, WR)])

# ------------------------------------------------------------ golpe recebido: a varinha cruza na frente e o corpo cede para tras
HOLD_R, SLIP_L = [step(0, WR), step(.60, WR)], [step(0, WL), step(.05, WL), step(.13, WL, y=.20, lift=.02, pitch=8), step(.19, WL, y=.215), step(.36, WL, y=.215), step(.44, WL, y=.185, lift=.015, pitch=6), step(.52, WL)]
wand_act("varinha_aparar", .55, WAND, [
    (.06, w_(y=.040, z=-.075, hip=32, chest=12, lean=-3, raz=-12, rel=-8, rext=.64, waz=-52, wel=52, laz=84, lel=-30, lext=.66, nod=7)),
    (.14, w_(y=.058, z=-.088, hip=30, chest=10, lean=-5, raz=-10, rel=-8, rext=.58, waz=-56, wel=56, laz=88, lel=-28, lext=.68, nod=8)),
    (.33, w_(y=.024, z=-.060, hip=33, chest=13, lean=1, raz=-2, rel=-12, rext=.78, waz=-16, wel=22, laz=106, lel=-46, nod=2))], WAND, left=SLIP_L, right=HOLD_R)
wand_act("varinha_aparar_alto", .60, WAND, [
    (.07, w_(y=.030, z=-.110, hip=30, chest=10, lean=0, raz=-6, rel=30, rext=.70, waz=-68, wel=16, laz=80, lel=-22, lext=.66, nod=9)),
    (.17, w_(y=.042, z=-.128, hip=28, chest=9, lean=0, raz=-4, rel=26, rext=.64, waz=-70, wel=14, laz=84, lel=-22, lext=.68, nod=10)),
    (.38, w_(y=.014, z=-.070, hip=33, chest=13, lean=2, raz=0, rel=-6, rext=.78, waz=-20, wel=10, laz=104, lel=-44, nod=2))], WAND, left=[step(0, WL), step(.60, WL)], right=HOLD_R)
def wand_carried(of, raz, rel, rext, waz, wel, wave_):
    def at(t):
        p = of(t); _, a = p.world("clavicula.r"); a = a + p.world("chest")[0] @ (REST["upperarm.r"] - REST["clavicula.r"]); c = math.cos(TAU * (t - .07)); b = math.cos(2 * TAU * (t - .12)); way = polar(waz + wave_ * .4 * c, wel + wave_ * .5 * b)
        reach_hand(p, "r", a + polar(raz + wave_ * .3 * c, rel + wave_ * c) * ARM_ * rext, [(None, way, 9.0)]); true_aim(p, way); return p
    return at
bake("varinha_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 12, -36, .74, -2, 0, 3), **STEPS)); bake("varinha_correr", .60, Gait(wand_carried(lambda t: run(t, True), 34, -48, .70, 0, -6, 7), **PACES))
if ONLY and OFF_AIM: print("DESVIO", "o punho dobrou ate", round(max(OFF_AIM), 1), "graus; passou do limite em", sum(o > BEND_IN for o in OFF_AIM), "de", len(OFF_AIM))
