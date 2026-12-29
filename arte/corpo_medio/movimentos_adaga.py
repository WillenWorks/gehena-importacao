"""Mago com a adaga: segura pelo punho com a ponta para baixo. A esquerda vai na frente, aberta: protege (com ou sem vembrassa) e solta a magia pela palma.
A arma fica virada na mao, entao waz e wel dizem para onde aponta o botao do cabo; a lamina sai para o lado contrario: wel 90 ponta para o chao, 135 para a frente e para baixo, 180 para a frente.
Rodado depois de movimentos_varinha.py; usa as contas de golpes.py."""
KEEP_ = KEYS_; KEYS_ = [*KEYS_[:18], "palm"]; EARLY.update(palm=0)      # palm: quanto a palma esquerda olha para a frente, com os dedos para cima
def rite_pose(v, feet):
    global AIM_
    d = dict(zip(KEYS_, v)); keep, AIM_ = AIM_, 7.0
    try: p = strike(v, feet)
    finally: AIM_ = keep
    true_aim(p, polar(d["waz"], d["wel"]))
    if d["palm"] > 0:
        _, a = p.world("clavicula.l"); a = a + p.world("chest")[0] @ (REST["upperarm.l"] - REST["clavicula.l"]); at = a + polar(d["laz"], d["lel"], "l") * ARM_ * max(min(d["lext"], .985), .30)
        lend(p, "l", d["palm"], lambda: reach_hand(p, "l", at, [(Vector((0, 0, -1)), polar(0, 8), 3.4), (Vector((1, 0, 0)), (-.12, -.10, 1), 3.0)]))
    return p
#         x    y     z     hip  ch lean tip raz rel  rext waz wel  laz lel  lext heel nod look palm
RITE_ = (0,  .000, -.070, -24, -4,  8,  0,  30, -30, .58, -14, 112, 12, -14, .72, 16,  0,  0,  .55)
AL, AR = (.055, -.150, 0, 8, 0, 6), (.080, .150, 0, 40, 0, 6)      # pe esquerdo na frente
def a_(base=None, **k): return stance(base or RITE_, **k)
def rite_live(name, seconds, base, left, right, deep=.010, quiver=0.0):
    def at(t):
        b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); n = dict(zip(KEYS_, base))
        return rite_pose(stance(base, x=n["x"] + .006 * c, z=n["z"] - deep * b, hip=n["hip"] - 1.4 * c, chest=n["chest"] + 1.6 * late, lean=n["lean"] + b, rel=n["rel"] - 1.8 * b, raz=n["raz"] + late, wel=n["wel"] + 2.5 * late, lel=n["lel"] - 1.4 * b + quiver * math.sin(TAU * 3 * t), laz=n["laz"] + 1.2 * late, lext=n["lext"] + .012 * c), {"l": left, "r": right})
    bake(name, seconds, at)
def rite_act(name, seconds, start, keys, end, left, right):
    keys = [(0, *start), *[(t, *k) for t, k in keys], (seconds, *end)]
    def at(t): s = t * seconds; v = wave(keys, s); l, r = path(left, s), path(right, s); return rite_pose(v, {"l": (l[0], l[1], l[2], l[3], max(l[4], 0), l[5]), "r": (r[0], r[1], max(r[2], v[KEYS_.index("heel")]), r[3], max(r[4], 0), r[5])})
    bake(name, seconds, at, loop=False)
def advance(far, go=.14, land=.31, back=.50, home=.70): return [step(0, AL), step(go, AL), step((go + land) / 2, AL, y=(AL[1] + far) / 2 - .02, lift=.045, pitch=-12), step(land - .03, AL, y=far, pitch=-6), step(land + .01, AL, y=far), step(back, AL, y=far), step((back + home) / 2, AL, y=(AL[1] + far) / 2, lift=.03, pitch=6), step(home, AL)]
STAY = [step(0, AR), step(.85, AR)]
rite_live("adaga_guarda", 1.6, RITE_, AL, AR)

# 1. De cima para baixo: o punho sobe acima do ombro e a ponta desce na frente, com o peso do corpo. Contato em 0,34 s.
rite_act("adaga_descida", .85, RITE_, [
    (.09, a_(y=.012, hip=-28, chest=-10, lean=2, raz=34, rel=14, rext=.66, waz=-6, wel=128, laz=8, lel=-8, lext=.80)),
    (.18, a_(y=.015, z=-.055, hip=-32, chest=-20, lean=-5, tip=-2, raz=26, rel=56, rext=.84, waz=0, wel=152, laz=2, lel=-4, lext=.86, palm=.7)),
    (.25, a_(y=-.070, z=-.070, hip=-14, chest=-10, lean=3, raz=14, rel=54, rext=.90, waz=0, wel=156, laz=12, lel=-18, lext=.74, palm=.3, heel=26)),
    (.30, a_(y=-.160, z=-.100, hip=6, chest=6, lean=14, raz=2, rel=24, rext=.92, waz=0, wel=142, laz=30, lel=-40, lext=.60, palm=0, heel=38)),
    (.34, a_(y=-.215, z=-.130, hip=18, chest=16, lean=23, tip=2, raz=-8, rel=-8, rext=.90, waz=-2, wel=124, laz=42, lel=-52, lext=.56, palm=0, heel=46)),
    (.41, a_(y=-.230, z=-.148, hip=22, chest=20, lean=29, tip=3, raz=-14, rel=-34, rext=.84, waz=-4, wel=106, laz=48, lel=-54, lext=.56, palm=0, heel=48)),
    (.52, a_(y=-.195, z=-.130, hip=12, chest=12, lean=23, raz=-4, rel=-38, rext=.74, waz=-8, wel=102, laz=38, lel=-46, lext=.58, palm=.1, heel=38)),
    (.68, a_(y=-.060, z=-.085, hip=-14, chest=0, lean=12, raz=22, rel=-34, rext=.62, waz=-12, wel=108, laz=18, lel=-22, lext=.68, palm=.45))], RITE_, left=advance(-.42), right=STAY)
# 2. Diagonal: de fora do ombro direito ate perto do quadril esquerdo. Contato em 0,34 s.
rite_act("adaga_diagonal", .85, RITE_, [
    (.09, a_(y=.012, hip=-30, chest=-14, lean=4, raz=54, rel=4, rext=.70, waz=14, wel=124, laz=8, lel=-8, lext=.80)),
    (.18, a_(y=.014, z=-.060, hip=-36, chest=-28, lean=-1, tip=-4, raz=72, rel=38, rext=.86, waz=30, wel=146, laz=0, lel=-6, lext=.86, palm=.7)),
    (.25, a_(y=-.070, z=-.075, hip=-14, chest=-16, lean=7, tip=-2, raz=52, rel=32, rext=.93, waz=24, wel=150, laz=14, lel=-20, lext=.72, palm=.3, heel=26)),
    (.30, a_(y=-.150, z=-.100, hip=8, chest=4, lean=15, raz=22, rel=12, rext=.95, waz=14, wel=140, laz=34, lel=-38, lext=.60, palm=0, heel=38)),
    (.34, a_(y=-.200, z=-.122, hip=22, chest=16, lean=21, tip=3, raz=-4, rel=-8, rext=.93, waz=0, wel=128, laz=50, lel=-46, lext=.58, palm=0, heel=46)),
    (.41, a_(y=-.215, z=-.138, hip=32, chest=26, lean=25, tip=5, raz=-36, rel=-32, rext=.86, waz=-26, wel=114, laz=64, lel=-48, lext=.60, palm=0, heel=48)),
    (.52, a_(y=-.185, z=-.125, hip=24, chest=20, lean=21, tip=3, raz=-36, rel=-40, rext=.76, waz=-30, wel=106, laz=56, lel=-44, lext=.60, palm=.1, heel=38)),
    (.68, a_(y=-.060, z=-.085, hip=-10, chest=2, lean=12, raz=14, rel=-36, rext=.64, waz=-18, wel=108, laz=22, lel=-24, lext=.68, palm=.45))], RITE_, left=advance(-.40), right=STAY)
# 3. Do centro do peito para a frente: o punho recolhe no meio do peito, com a palma para baixo, e a ponta vai deitada ate o alvo. Contato em 0,34 s.
rite_act("adaga_peito", .85, RITE_, [
    (.09, a_(y=.014, z=-.076, hip=-12, chest=4, lean=8, raz=-10, rel=-26, rext=.50, waz=-4, wel=140, laz=22, lel=-14, lext=.74, palm=.4)),
    (.18, a_(y=.018, z=-.084, hip=2, chest=20, lean=8, tip=2, raz=-46, rel=-18, rext=.50, waz=4, wel=170, laz=44, lel=-20, lext=.72, palm=.2)),
    (.25, a_(y=-.070, z=-.094, hip=12, chest=24, lean=12, raz=-38, rel=-13, rext=.62, waz=2, wel=176, laz=62, lel=-28, lext=.68, palm=0, heel=28)),
    (.30, a_(y=-.170, z=-.115, hip=24, chest=24, lean=17, raz=-22, rel=-10, rext=.82, waz=0, wel=176, laz=80, lel=-34, lext=.70, palm=0, heel=38)),
    (.34, a_(y=-.235, z=-.135, hip=32, chest=24, lean=20, tip=2, raz=-14, rel=-10, rext=.93, waz=0, wel=174, laz=92, lel=-36, lext=.72, palm=0, heel=46)),
    (.41, a_(y=-.245, z=-.138, hip=33, chest=24, lean=20, tip=2, raz=-12, rel=-11, rext=.94, waz=2, wel=172, laz=96, lel=-36, lext=.72, palm=0, heel=46)),
    (.52, a_(y=-.190, z=-.120, hip=20, chest=18, lean=16, raz=-14, rel=-18, rext=.76, waz=0, wel=152, laz=74, lel=-34, lext=.70, palm=.1, heel=36)),
    (.68, a_(y=-.060, z=-.084, hip=-10, chest=3, lean=11, raz=18, rel=-28, rext=.60, waz=-10, wel=122, laz=28, lel=-20, lext=.70, palm=.45))], RITE_, left=advance(-.46), right=STAY)

# ------------------------------------------------------------ conjurar: a palma esquerda aberta para o alvo; a adaga espera ao lado do corpo
OPEN_ = a_(y=-.010, z=-.050, hip=-34, chest=-10, lean=4, raz=56, rel=-48, rext=.62, waz=-10, wel=104, laz=2, lel=0, lext=.86, palm=1, nod=-2, heel=14)
rite_live("adaga_conjurar", 1.2, OPEN_, AL, AR, deep=.012, quiver=.7)
# Disparar: a mesma pose; a palma empurra, e o coice a joga um pouco para tras e para cima. A magia sai em 0,24 s.
rite_act("adaga_disparar", .85, OPEN_, [
    (.10, a_(OPEN_, y=.006, z=-.056, hip=-37, chest=-13, lean=2, laz=3, lel=-3, lext=.76)),
    (.19, a_(OPEN_, y=-.045, z=-.066, hip=-35, chest=-11, lean=8, laz=1, lel=0, lext=.93, heel=20)),
    (.24, a_(OPEN_, y=-.065, z=-.072, hip=-35, chest=-11, lean=10, laz=1, lel=1, lext=.965, heel=22)),
    (.30, a_(OPEN_, y=-.030, z=-.066, hip=-41, chest=-18, lean=2, laz=2, lel=12, lext=.84, heel=14, nod=2)),
    (.37, a_(OPEN_, y=-.012, z=-.062, hip=-43, chest=-19, lean=-1, laz=3, lel=17, lext=.78, heel=10, nod=3)),
    (.52, a_(OPEN_, y=-.016, z=-.060, hip=-38, chest=-13, lean=3, laz=4, lel=6, lext=.80, palm=.95)),
    (.70, a_(y=-.004, z=-.068, hip=-27, chest=-5, lean=7, raz=36, rel=-34, rext=.59, laz=10, lel=-10, lext=.74, palm=.7))], RITE_, left=[step(0, AL), step(.85, AL)], right=STAY)

# ------------------------------------------------------------ golpe recebido: o antebraco esquerdo cobre e o corpo cede
BACKED = [step(0, AR), step(.05, AR), step(.13, AR, y=.195, lift=.02, pitch=8), step(.19, AR, y=.21), step(.36, AR, y=.21), step(.44, AR, y=.18, lift=.015, pitch=6), step(.52, AR)]
rite_act("adaga_aparar", .55, RITE_, [
    (.06, a_(y=.040, z=-.092, hip=-26, chest=4, lean=2, laz=-14, lel=-6, lext=.52, palm=0, raz=42, rel=-42, rext=.56, nod=8, heel=10)),
    (.14, a_(y=.058, z=-.106, hip=-26, chest=6, lean=0, laz=-16, lel=-5, lext=.47, palm=0, raz=46, rel=-44, rext=.56, nod=9, heel=6)),
    (.33, a_(y=.024, z=-.080, hip=-25, chest=0, lean=6, laz=0, lel=-10, lext=.62, palm=.3, nod=3))], RITE_, left=[step(0, AL), step(.55, AL)], right=BACKED)
rite_act("adaga_aparar_alto", .60, RITE_, [
    (.07, a_(y=.030, z=-.124, hip=-24, chest=4, lean=5, laz=-24, lel=36, lext=.62, palm=0, raz=44, rel=-42, rext=.56, nod=9)),
    (.17, a_(y=.040, z=-.142, hip=-24, chest=5, lean=5, laz=-26, lel=32, lext=.56, palm=0, raz=46, rel=-44, rext=.56, nod=10)),
    (.38, a_(y=.014, z=-.086, hip=-24, chest=0, lean=7, laz=-2, lel=4, lext=.64, palm=.3, nod=3))], RITE_, left=[step(0, AL), step(.60, AL)], right=[step(0, AR), step(.60, AR)])
bake("adaga_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 30, -44, .62, -12, 104, 4), **STEPS)); bake("adaga_correr", .60, Gait(wand_carried(lambda t: run(t, True), 42, -46, .62, -10, 98, 9), **PACES))

# ------------------------------------------------------------ sacar e guardar: bainha no quadril direito; a mao desce como num aperto de mao, com o polegar para cima, e puxa
RITE_HIP, RITE_WAY = Vector((-.163, -.087, .211)), Vector((.064, -.377, .85)).normalized()      # punho da adaga guardada, a partir do quadril, e para onde o botao aponta
RITE_PALM, RITE_ELBOW = Vector((1, -.24, 0)), Vector((-.55, 1.02, -.25))
def unsheathe(s, t0=.17, t1=.31, t2=.52):
    k = line([(0, 0), (t0, 1)], s); out = line([(t0, 0), (t1, 1)], s); on = line([(t1 - .05, 0), (t2, 1)], s); look = k * (1 - on)
    p = standing(0, 0, 1 - .6 * k, look=-14 * look, nod=11 * look, chest=-3 * look, free=True); p.set("chest", ("X", 6.5 + 4 * look), ("Y", 3 * look), ("Z", -9 * look - 4 * on)); p.at.z -= .020 * k; plant(p)
    q, h = p.world("hips"); way = q @ RITE_WAY; hip = h + q @ RITE_HIP; free_ = hip + way * .27 + Vector((-.02, -.05, 0)); at = hip.lerp(free_, out).lerp(Vector((-.20, -.30, 1.10)), on); w = way.slerp(polar(-14, 112), on)
    lend(p, "r", k, lambda: reach_hand(p, "r", *grip_goal(at, w, RITE_PALM.lerp(Vector((.95, .1, 0)), on), 1 - on), RITE_ELBOW.lerp(Vector((-.55, .35, -.75)), on))); return p
film("adaga_sacar", .56, lambda t: unsheathe(t * .56)); rewind("adaga_guardar", "adaga_sacar", .95, [(0, .56), (.36, .31), (.62, .17), (.70, .17), (.95, 0)], nod=7)
KEYS_ = KEEP_
