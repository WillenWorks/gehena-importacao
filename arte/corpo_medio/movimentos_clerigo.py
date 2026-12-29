"""Clerigo. Com o cetro: solene, de corpo erguido, arcos largos que terminam com a lanterna apontada para o alvo e soltam a seta branca (o jogo e quem a desenha).
Com o martelo: so forca e nenhuma tecnica; o ferro pesa, puxa o corpo depois do golpe e ele precisa de um passo para nao cair. O escudo muda so o braco esquerdo.
Conjurar e um gesto so, com qualquer arma: ergue a arma como quem levanta uma lanterna; disparar desce ela apontando para o alvo. Rodado depois de movimentos_adaga.py."""
def split_feet(left, right, s, heel=0): l, r = path(left, s), path(right, s); return {"l": (l[0], l[1], l[2], l[3], max(l[4], 0), l[5]), "r": (r[0], r[1], max(r[2], heel), r[3], max(r[4], 0), r[5])}
def offered(p, v, k):
    """A mao esquerda aberta para cima, na frente do corpo."""
    if k <= 0: return p
    d = dict(zip(KEYS_, v)); _, a = p.world("clavicula.l"); a = a + p.world("chest")[0] @ (REST["upperarm.l"] - REST["clavicula.l"]); at = a + polar(d["laz"], d["lel"], "l") * ARM_ * max(min(d["lext"], .985), .30)
    lend(p, "l", k, lambda: reach_hand(p, "l", at, [(Vector((0, 0, -1)), (-.10, -.25, 1), 2.6), (Vector((1, 0, 0)), (-.35, -.93, .10), 2.4)])); return p
def pointed(name, seconds, start, keys, end, left, right, offer=None):
    """Golpes em que a ponta e que importa (cetro) e o disparo, com qualquer arma."""
    keys = [(0, *start), *[(t, *k) for t, k in keys], (seconds, *end)]
    def at(t): s = t * seconds; v = wave(keys, s); p = wand_pose(v, split_feet(left, right, s)); return offered(p, v, line(offer, s)) if offer else p
    bake(name, seconds, at, loop=False)
def pointed_live(name, seconds, base, left, right, deep=.010, ring=0.0, offer=0):
    def at(t):
        b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); n = dict(zip(KEYS_, base)); az, el = turned_tip(n["waz"] + 1.0 * late, n["wel"] + 1.6 * late, ring, t)
        v = stance(base, x=n["x"] + .006 * c, z=n["z"] - deep * b, hip=n["hip"] - 1.2 * c, chest=n["chest"] + 1.5 * late, lean=n["lean"] + b, rel=n["rel"] - 1.6 * b, raz=n["raz"] + .8 * late, waz=az, wel=el, lel=n["lel"] - 1.6 * b, laz=n["laz"] + 1.5 * late); return offered(wand_pose(v, {"l": left, "r": right}), v, offer)
    bake(name, seconds, at)

# ============================================================ cetro
#          x    y     z    hip  ch lean tip raz rel  rext waz wel laz  lel  lext heel nod look
SCEP = (0,  .000, -.038, -10, -4,  2,  0,  24, -34, .68,  2, 72, 16, -46, .60,  0, -1,  0)
CL, CR = (.060, -.120, 0, 8, 0, 5), (.072, .120, 0, 30, 0, 5)      # pe esquerdo um pouco na frente
def c_(base=None, **k): return stance(base or SCEP, **k)
def tread(far, go, land, back, home, foot=None): f = foot or CL; return [step(0, f), step(go, f), step((go + land) / 2, f, y=(f[1] + far) / 2 - .02, lift=.050, pitch=-12), step(land - .03, f, y=far, pitch=-6), step(land + .01, f, y=far), step(back, f, y=far), step((back + home) / 2, f, y=(f[1] + far) / 2, lift=.03, pitch=6), step(home, f)]
def rise(go, land, back, home, most, foot=None): f = foot or CR; return [step(0, f), step(go, f, pitch=4), step(land, f, pitch=most), step(back, f, pitch=most - 4), step(home, f)]
pointed_live("cetro_guarda", 2.0, SCEP, CL, CR)
# 1. Desce: o cetro sobe acima da cabeca e baixa inteiro na frente, ate a lanterna olhar para o alvo. Contato em 0,46 s.
pointed("cetro_desce", 1.10, SCEP, [
    (.12, c_(y=.010, hip=-16, chest=-8, lean=-1, raz=30, rel=4, rext=.76, waz=4, wel=92, laz=12, lel=-36)),
    (.24, c_(y=.020, z=-.024, hip=-26, chest=-20, lean=-8, tip=-2, raz=30, rel=66, rext=.92, waz=8, wel=124, laz=0, lel=-14, lext=.78, nod=-3)),
    (.32, c_(y=-.040, z=-.040, hip=-18, chest=-14, lean=-4, raz=22, rel=62, rext=.94, waz=4, wel=112, laz=12, lel=-20, lext=.74)),
    (.39, c_(y=-.140, z=-.072, hip=0, chest=4, lean=6, raz=8, rel=26, rext=.95, waz=0, wel=58, laz=36, lel=-34, lext=.68)),
    (.44, c_(y=-.205, z=-.098, hip=12, chest=16, lean=13, tip=1, raz=-3, rel=-8, rext=.965, waz=-2, wel=6, laz=54, lel=-42, lext=.68)),
    (.53, c_(y=-.215, z=-.104, hip=14, chest=18, lean=14, tip=1, raz=-4, rel=-14, rext=.955, waz=-3, wel=-2, laz=58, lel=-42, lext=.68)),
    (.68, c_(y=-.180, z=-.088, hip=8, chest=12, lean=10, raz=2, rel=-16, rext=.88, waz=-2, wel=12, laz=46, lel=-44, lext=.65)),
    (.90, c_(y=-.045, z=-.048, hip=-7, chest=-1, lean=4, raz=19, rel=-31, rext=.71, waz=1, wel=60, laz=22, lel=-46, lext=.61))], SCEP, left=tread(-.44, .20, .43, .68, .94), right=rise(.26, .44, .68, .92, 32))
# 2. Abre: recolhe ate o ombro esquerdo e passa deitado por toda a frente, abrindo o peito; para no alvo e so depois se solta para fora. Contato em 0,46 s.
pointed("cetro_abre", 1.10, SCEP, [
    (.12, c_(y=.008, hip=2, chest=10, lean=3, raz=-14, rel=-10, rext=.68, waz=-36, wel=62, laz=24, lel=-44)),
    (.24, c_(y=.014, z=-.052, hip=16, chest=32, lean=4, tip=2, raz=-52, rel=12, rext=.74, waz=-124, wel=38, laz=22, lel=-54, lext=.56)),
    (.32, c_(y=-.050, z=-.060, hip=14, chest=28, lean=6, tip=1, raz=-44, rel=12, rext=.84, waz=-108, wel=24, laz=34, lel=-50, lext=.60)),
    (.39, c_(y=-.140, z=-.076, hip=4, chest=14, lean=8, raz=-16, rel=2, rext=.95, waz=-44, wel=8, laz=60, lel=-42, lext=.70)),
    (.44, c_(y=-.180, z=-.088, hip=-4, chest=5, lean=8, raz=4, rel=-7, rext=.965, waz=-2, wel=5, laz=78, lel=-36, lext=.78)),
    (.52, c_(y=-.190, z=-.090, hip=-14, chest=-5, lean=7, tip=-1, raz=32, rel=-7, rext=.96, waz=28, wel=8, laz=92, lel=-32, lext=.82)),
    (.66, c_(y=-.160, z=-.080, hip=-14, chest=-6, lean=6, raz=34, rel=-14, rext=.88, waz=26, wel=24, laz=78, lel=-38, lext=.76)),
    (.90, c_(y=-.040, z=-.046, hip=-11, chest=-4, lean=3, raz=26, rel=-31, rext=.71, waz=6, wel=62, laz=28, lel=-46, lext=.62))], SCEP, left=tread(-.40, .20, .43, .68, .94), right=rise(.26, .44, .68, .92, 26))
# 3. Ergue: a lanterna desce ao lado da perna, quase no chao, e sobe em arco para a frente, com o corpo crescendo junto. Contato em 0,46 s.
pointed("cetro_ergue", 1.15, SCEP, [
    (.13, c_(y=.012, z=-.070, hip=-20, chest=-8, lean=6, raz=38, rel=-52, rext=.80, waz=20, wel=24, laz=10, lel=-30)),
    (.26, c_(y=.022, z=-.120, hip=-34, chest=-22, lean=14, tip=-3, raz=72, rel=-58, rext=.92, waz=70, wel=-34, laz=0, lel=-14, lext=.76, nod=4)),
    (.34, c_(y=-.040, z=-.122, hip=-24, chest=-16, lean=14, tip=-2, raz=52, rel=-56, rext=.94, waz=48, wel=-42, laz=10, lel=-18, lext=.74, nod=3)),
    (.40, c_(y=-.130, z=-.105, hip=-6, chest=0, lean=11, raz=22, rel=-36, rext=.95, waz=16, wel=-22, laz=34, lel=-30, lext=.70)),
    (.46, c_(y=-.210, z=-.082, hip=8, chest=12, lean=7, raz=0, rel=-4, rext=.965, waz=-2, wel=8, laz=60, lel=-34, lext=.76)),
    (.55, c_(y=-.225, z=-.058, hip=10, chest=14, lean=3, raz=0, rel=12, rext=.96, waz=-2, wel=24, laz=72, lel=-28, lext=.82, nod=-3)),
    (.70, c_(y=-.180, z=-.062, hip=4, chest=8, lean=2, raz=5, rel=0, rext=.86, waz=-1, wel=36, laz=56, lel=-36, lext=.72, nod=-2)),
    (.94, c_(y=-.040, z=-.044, hip=-8, chest=-2, lean=2, raz=20, rel=-29, rext=.71, waz=1, wel=66, laz=24, lel=-45, lext=.62))], SCEP, left=tread(-.46, .22, .45, .72, .98), right=rise(.28, .46, .72, .96, 38))

# ============================================================ conjurar e disparar: o mesmo gesto, com cetro, com martelo ou com martelo e escudo
#             x    y     z     hip  ch lean tip raz rel rext waz wel laz  lel  lext heel nod look
ALOFT = (0,  .006, -.024, -14, -6, -4,  0,  22, 40, .86,  2, 86, 22, -34, .66,  0, -7,  0)
HL_, HR_ = (.062, -.110, 0, 10, 0, 5), (.074, .110, 0, 30, 0, 5)
def raised(name, base, shield, feet, low=0):
    """name: comeco do nome; base: a guarda para onde volta; shield: posicao do escudo, se houver. low: quanto a arma pesa a mais (0 cetro, 1 martelo)."""
    global KEYS_
    keep, more_ = KEYS_, () if shield is None else (8, 4)
    if shield is not None: KEYS_ = [*KEYS_[:18], "faz", "fel"]
    up = stance((*ALOFT, *more_), rel=40 - 4 * low, rext=.86 - .04 * low, lean=-4 - low, **({} if shield is None else dict(laz=4, lel=-34, lext=.62, faz=26, fel=2))); arm = lambda **k: k if shield is None else dict(laz=k["laz"] * .45 - 8, lel=max(k["lel"], -34), lext=.66, faz=14 + k["laz"] * .4, fel=2)
    def u(b, **k): left = {n: k.pop(n) for n in ("laz", "lel", "lext") if n in k}; return stance(b, **k, **(arm(**left) if left else {}))
    pointed_live(name + "conjurar", 1.4, up, HL_, HR_, deep=.012, ring=5, offer=0 if shield is not None else 1)
    pointed(name + "disparar", 1.0, up, [
        (.09, u(up, y=.020, z=-.022, hip=-20, chest=-12, lean=-8 - low, tip=-2, rel=54, rext=.88, wel=108, laz=14, lel=-20, lext=.74, nod=-3)),
        (.17, u(up, y=.012, z=-.030, hip=-20, chest=-13, lean=-8 - low, tip=-2, raz=26, rel=58, rext=.90, wel=122, laz=14, lel=-16, lext=.78, nod=-1)),
        (.24, u(base, y=-.110, z=-.066, hip=-2, chest=2, lean=4, tip=0, raz=12, rel=32, rext=.94, waz=1, wel=66, laz=40, lel=-28, lext=.74, nod=0)),
        (.30, u(base, y=-.230, z=-.120, hip=14, chest=18, lean=16, tip=1, raz=-3, rel=-8 - 3 * low, rext=.97, waz=-2, wel=6, laz=72, lel=-36, lext=.80, heel=0, nod=0)),
        (.37, u(base, y=-.222, z=-.118, hip=12, chest=16, lean=13, tip=1, raz=-2, rel=0, rext=.93, waz=-2, wel=19, laz=78, lel=-34, lext=.82, heel=0, nod=0)),
        (.47, u(base, y=-.232, z=-.122, hip=14, chest=18, lean=15, tip=1, raz=-3, rel=-10 - 6 * low, rext=.96, waz=-2, wel=4 - 6 * low, laz=74, lel=-36, lext=.80, heel=0, nod=0)),
        (.62, u(base, y=-.180, z=-.096, hip=6, chest=10, lean=10, tip=0, raz=6, rel=-20 - 10 * low, rext=.88, waz=0, wel=12 - 10 * low, laz=52, lel=-40, lext=.70, heel=0, nod=0)),
        (.84, u(base, y=-.045, heel=4))], base, left=[step(0, HL_), step(.12, HL_), step(.205, HL_, y=-.30, lift=.055, pitch=-13), step(.285, HL_, y=-.47, pitch=-6), step(.32, HL_, y=-.47), step(.60, HL_, y=-.47), step(.72, HL_, y=-.29, lift=.03, pitch=6), step(.84, feet[0])],
        right=[step(0, HR_), step(.14, HR_, pitch=6), step(.30, HR_, pitch=34), step(.60, HR_, pitch=30), step(.76, HR_, pitch=8), step(.86, feet[1], lift=.012, pitch=6), step(.94, feet[1])], offer=None if shield is not None else [(0, 1), (.08, 1), (.24, 0)])
    KEYS_ = keep
raised("cetro_", SCEP, None, (CL, CR))

# ------------------------------------------------------------ cetro: golpe recebido, andar e correr
C_BACK = [step(0, CR), step(.05, CR), step(.13, CR, y=.17, lift=.02, pitch=8), step(.19, CR, y=.185), step(.36, CR, y=.185), step(.44, CR, y=.15, lift=.015, pitch=6), step(.52, CR)]
pointed("cetro_aparar", .55, SCEP, [
    (.06, c_(y=.040, z=-.066, hip=-12, chest=2, lean=-3, raz=-6, rel=-16, rext=.62, waz=-52, wel=54, laz=14, lel=-30, lext=.60, nod=7)),
    (.14, c_(y=.056, z=-.080, hip=-13, chest=2, lean=-5, raz=-4, rel=-16, rext=.56, waz=-56, wel=58, laz=16, lel=-28, lext=.62, nod=8)),
    (.33, c_(y=.022, z=-.050, hip=-11, chest=-2, lean=0, raz=14, rel=-28, rext=.64, waz=-16, wel=70, laz=16, lel=-42, nod=2))], SCEP, left=[step(0, CL), step(.55, CL)], right=C_BACK)
pointed("cetro_aparar_alto", .60, SCEP, [
    (.07, c_(y=.028, z=-.098, hip=-12, chest=2, lean=2, raz=0, rel=32, rext=.70, waz=-70, wel=18, laz=10, lel=-16, lext=.64, nod=9)),
    (.17, c_(y=.040, z=-.116, hip=-13, chest=2, lean=2, raz=2, rel=27, rext=.64, waz=-72, wel=16, laz=12, lel=-16, lext=.66, nod=10)),
    (.38, c_(y=.014, z=-.060, hip=-11, chest=-2, lean=2, raz=16, rel=-14, rext=.64, waz=-22, wel=54, laz=15, lel=-38, nod=2))], SCEP, left=[step(0, CL), step(.60, CL)], right=[step(0, CR), step(.60, CR)])
bake("cetro_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 24, -38, .68, 4, 66, 3), **STEPS)); bake("cetro_correr", .60, Gait(wand_carried(lambda t: run(t, True), 38, -50, .66, 8, 36, 8), **PACES))

# ============================================================ martelo: pende ao lado, pesado; o tronco se inclina para o outro lado para aguentar
#          x    y     z     hip  ch lean tip raz rel  rext waz wel laz  lel  lext heel nod look
MAUL = (0,  .008, -.058, -20, -6,  7,  3,  40, -62, .85, 16, -32, 22, -36, .66,  8,  3,  0)
ML, MR = (.085, -.125, 0, 14, 0, 5), (.095, .125, 0, 32, 0, 5)      # pes abertos demais
COVERED = (*MAUL[:12], -16, -24, .66, 8, 3, 0, 10, 4)          # com o escudo: na frente, um pouco baixo e aberto
SHIELDED = [*KEYS_[:18], "faz", "fel"]
def heavy(name, seconds, keys, left, right, cut=True, firm=3.4):
    """Grava o golpe duas vezes: solto e com o escudo. keys: (segundo, corpo e braco direito, braco esquerdo solto, braco do escudo com a face)."""
    global KEYS_, BLADE, EDGE
    keep, blade, edge_ = KEYS_, BLADE, EDGE; BLADE, EDGE = .37, firm
    swing("martelo_" + name, seconds, MAUL, [(t, stance(MAUL, **k, **dict(zip(("laz", "lel", "lext"), a)))) for t, k, a, _ in keys], left, right, cut)
    KEYS_ = SHIELDED; swing("escudo_martelo_" + name, seconds, COVERED, [(t, stance(COVERED, **k, **dict(zip(("laz", "lel", "lext", "faz", "fel"), b)))) for t, k, _, b in keys], left, right, cut); KEYS_, BLADE, EDGE = keep, blade, edge_
def slack(base, left, right):
    """Guarda viva: o martelo balanca devagar e ele se ajeita embaixo do peso."""
    n = dict(zip(KEYS_, base))
    def at(t):
        b, c, late, late2 = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .14)), math.sin(TAU * (t - .24))
        return strike(stance(base, x=n["x"] + .013 * c, z=n["z"] - .014 * b, hip=n["hip"] - 2.4 * c, chest=n["chest"] + 3 * late, lean=n["lean"] + 1.6 * b, tip=n["tip"] + 1.4 * late, raz=n["raz"] + 2.5 * late, rel=n["rel"] - 2 * b, waz=n["waz"] + 6 * late2, wel=n["wel"] - 5 * late2, laz=n["laz"] - 2 * late, lel=n["lel"] + 2.5 * late, heel=n["heel"] + 3 * b), {"l": left, "r": right})
    return at
bake("martelo_guarda", 1.7, slack(MAUL, ML, MR)); keep_ = KEYS_; KEYS_ = SHIELDED; bake("escudo_martelo_guarda", 1.7, slack(COVERED, ML, MR)); KEYS_ = keep_
# 1. Marreta: joga o ferro para tras, sobe na ponta dos pes embaixo dele e desaba; o martelo quase leva a testa dele junto. Encosta em 0,52 s.
heavy("marreta", 1.25, [
    (.12, dict(y=.010, z=-.105, hip=-24, chest=-12, lean=13, tip=2, raz=54, rel=-60, rext=.86, waz=34, wel=-26), (16, -30, .66), (-14, -22, .68, 14, 4)),
    (.25, dict(y=.030, z=-.050, hip=-42, chest=-28, lean=-2, tip=-5, raz=98, rel=2, rext=.92, waz=136, wel=14, heel=12, nod=-1), (4, -6, .80), (-14, -12, .74, 16, 8)),
    (.35, dict(y=.040, z=.002, hip=-32, chest=-22, lean=-15, tip=-5, raz=54, rel=80, rext=.90, waz=150, wel=58, heel=28, nod=2), (14, 10, .84), (-8, -4, .76, 22, 12)),
    (.43, dict(y=-.090, z=-.040, hip=-12, chest=-8, lean=2, tip=-2, raz=26, rel=62, rext=.92, waz=40, wel=92, heel=38), (28, 0, .76), (10, -16, .70, 34, 6)),
    (.50, dict(y=-.225, z=-.160, hip=10, chest=12, lean=32, tip=2, raz=-2, rel=-10, rext=.975, waz=2, wel=14, heel=50), (62, -16, .72), (32, -30, .68, 50, 0)),
    (.56, dict(y=-.255, z=-.220, hip=14, chest=16, lean=50, tip=3, raz=-7, rel=-42, rext=.965, waz=-2, wel=-22, heel=56, nod=6), (104, -2, .84), (46, -30, .70, 62, 0)),
    (.67, dict(y=-.268, z=-.228, hip=16, chest=18, lean=54, tip=4, raz=-9, rel=-50, rext=.95, waz=-5, wel=-28, heel=30, nod=4), (122, 6, .92), (52, -26, .72, 66, 2)),
    (.86, dict(y=-.190, z=-.158, hip=0, chest=8, lean=32, tip=3, raz=10, rel=-60, rext=.92, waz=6, wel=-32, heel=4), (82, -14, .78), (24, -28, .69, 40, 2)),
    (1.08, dict(y=-.040, z=-.074, hip=-17, chest=-4, lean=11, tip=3, raz=34, rel=-60, rext=.83, waz=13, wel=-12, heel=6), (32, -34, .67), (-10, -25, .66, 16, 4))],
    left=[step(0, ML), step(.26, ML, pitch=18), step(.35, ML, y=-.22, lift=.12, pitch=4), step(.485, ML, x=.115, y=-.47, pitch=-8), step(.52, ML, x=.115, y=-.47), step(.88, ML, x=.115, y=-.47), step(.98, ML, y=-.34, lift=.05, pitch=8), step(1.08, ML)],
    right=[step(0, MR), step(.60, MR), step(.68, MR, y=-.02, lift=.06, pitch=24), step(.75, MR, y=-.12, x=.13, pitch=-4), step(.78, MR, y=-.12, x=.13), step(.90, MR, y=-.12, x=.13), step(1.00, MR, y=.03, lift=.045, pitch=10, x=.11), step(1.10, MR)])
# 2. Roda: torce o corpo e solta o ferro de lado; ele nao consegue parar, da a volta junto e so se firma no passo seguinte. Encosta em 0,50 s.
heavy("roda", 1.25, [
    (.12, dict(y=.022, z=-.088, hip=-32, chest=-18, lean=9, tip=1, raz=72, rel=-48, rext=.86, waz=62, wel=-16), (10, -26, .70), (-16, -20, .68, 12, 4)),
    (.27, dict(y=.045, z=-.085, hip=-50, chest=-42, lean=2, tip=-6, raz=118, rel=-4, rext=.95, waz=158, wel=4, heel=4, look=4), (-6, 2, .88), (-18, -14, .74, 12, 6)),
    (.36, dict(y=-.020, z=-.092, hip=-30, chest=-42, lean=6, tip=-4, raz=106, rel=-4, rext=.96, waz=158, wel=-14, heel=24), (14, -4, .82), (0, -18, .72, 28, 4)),
    (.43, dict(y=-.140, z=-.112, hip=-2, chest=-18, lean=14, tip=0, raz=52, rel=-8, rext=.975, waz=100, wel=-22, heel=40), (46, -14, .72), (28, -24, .68, 50, 2)),
    (.48, dict(y=-.225, z=-.130, hip=20, chest=6, lean=19, tip=4, raz=-6, rel=-11, rext=.98, waz=26, wel=-24, heel=50), (74, -16, .70), (48, -26, .68, 68, 0)),
    (.545, dict(y=-.265, z=-.138, hip=40, chest=32, lean=23, tip=9, raz=-46, rel=-14, rext=.96, waz=-24, wel=-22, heel=54), (100, -8, .74), (62, -26, .70, 80, 0)),
    (.65, dict(y=-.285, z=-.128, hip=54, chest=48, lean=23, tip=11, raz=-76, rel=-20, rext=.86, waz=-84, wel=-6, heel=20, look=-4), (116, 12, .86), (72, -22, .72, 86, 2)),
    (.76, dict(y=-.265, z=-.112, hip=44, chest=42, lean=18, tip=8, raz=-66, rel=-34, rext=.80, waz=-78, wel=-12, heel=0, look=-4), (104, 10, .84), (62, -22, .70, 76, 2)),
    (.94, dict(y=-.140, z=-.088, hip=4, chest=14, lean=11, tip=4, raz=-8, rel=-54, rext=.76, waz=-24, wel=-22, heel=2), (56, -16, .72), (18, -24, .67, 38, 3)),
    (1.12, dict(y=-.020, z=-.064, hip=-17, chest=-3, lean=8, tip=3, raz=32, rel=-58, rext=.79, waz=10, wel=-8, heel=6), (27, -34, .67), (-12, -24, .66, 14, 4))],
    left=[step(0, ML), step(.26, ML), step(.37, ML, y=-.36, lift=.09, pitch=-15), step(.465, ML, x=.115, y=-.50, pitch=-8), step(.50, ML, x=.115, y=-.50), step(.90, ML, x=.115, y=-.50), step(1.00, ML, y=-.33, lift=.05, pitch=8), step(1.10, ML)],
    right=[step(0, MR), step(.52, MR), step(.60, MR, y=.02, lift=.08, pitch=26), step(.68, MR, y=-.13, x=.14, lift=.02, pitch=-8), step(.715, MR, y=-.14, x=.14, pitch=-4), step(.74, MR, y=-.14, x=.14), step(.84, MR, y=-.14, x=.14), step(.96, MR, y=.03, lift=.05, pitch=10, x=.11), step(1.08, MR)], firm=6)
# 3. Sobe: balanca o ferro la atras, baixo, e joga para cima com as pernas; o peso continua subindo, puxa ele para tras e o faz recuar um passo. Encosta em 0,48 s.
heavy("sobe", 1.30, [
    (.13, dict(y=-.012, z=-.080, hip=-10, chest=2, lean=12, tip=2, raz=18, rel=-56, rext=.86, waz=4, wel=-6), (26, -28, .66), (-6, -24, .67, 14, 4)),
    (.28, dict(y=.030, z=-.150, hip=-38, chest=-30, lean=22, tip=-4, raz=122, rel=-50, rext=.95, waz=120, wel=-66, heel=8, nod=5), (-2, -12, .84), (-14, -18, .72, 14, 6)),
    (.36, dict(y=-.040, z=-.155, hip=-26, chest=-24, lean=22, tip=-3, raz=80, rel=-70, rext=.96, waz=20, wel=-58, heel=26, nod=5), (10, -16, .80), (4, -20, .70, 28, 4)),
    (.43, dict(y=-.225, z=-.120, hip=-4, chest=-4, lean=14, raz=8, rel=-50, rext=.97, waz=4, wel=-10, heel=40), (32, -24, .74), (28, -26, .68, 48, 2)),
    (.48, dict(y=-.320, z=-.092, hip=8, chest=8, lean=5, tip=1, raz=-4, rel=-18, rext=.98, waz=0, wel=26, heel=48), (52, -18, .76), (42, -26, .68, 62, 0)),
    (.55, dict(y=-.290, z=-.032, hip=8, chest=6, lean=-6, tip=0, raz=0, rel=32, rext=.97, waz=2, wel=78, heel=54, nod=-4), (60, 8, .88), (44, -14, .72, 60, 4)),
    (.65, dict(y=-.080, z=-.004, hip=-6, chest=-6, lean=-17, tip=-2, raz=24, rel=74, rext=.93, waz=30, wel=112, heel=30, nod=0), (54, 22, .94), (30, -4, .74, 46, 8)),
    (.76, dict(y=.040, z=-.050, hip=-18, chest=-14, lean=-13, tip=-1, raz=44, rel=50, rext=.86, waz=60, wel=92, heel=0, nod=5), (48, 14, .90), (14, -6, .73, 32, 8)),
    (.92, dict(y=.060, z=-.100, hip=-24, chest=-12, lean=2, tip=2, raz=60, rel=-12, rext=.74, waz=50, wel=50, heel=0, nod=5), (34, -14, .76), (-4, -18, .68, 18, 5)),
    (1.12, dict(y=.022, z=-.066, hip=-21, chest=-7, lean=7, tip=3, raz=42, rel=-52, rext=.78, waz=18, wel=6, heel=5), (24, -34, .67), (-14, -24, .66, 11, 4))],
    left=[step(0, ML), step(.27, ML), step(.38, ML, y=-.34, lift=.07, pitch=-15), step(.465, ML, y=-.59, pitch=-7), step(.50, ML, y=-.59), step(.57, ML, y=-.59, pitch=8), step(.70, ML, y=-.28, lift=.06, pitch=8), step(.82, ML), step(1.30, ML)],
    right=[step(0, MR), step(.58, MR), step(.67, MR, y=.20, lift=.045, pitch=14), step(.75, MR, y=.27), step(.79, MR, y=.27), step(.96, MR, y=.27), step(1.05, MR, y=.18, lift=.03, pitch=10), step(1.14, MR)], cut="costas")

raised("martelo_", MAUL, None, (ML, MR), 1); raised("escudo_martelo_", COVERED, True, (ML, MR), 1)
# ------------------------------------------------------------ martelo sem escudo: ele se encolhe atras do cabo e da mao aberta, cede demais e se recompoe
def m_(**k): return stance(MAUL, **k)
M_BACK = [step(0, MR), step(.05, MR), step(.13, MR, y=.21, lift=.03, pitch=8), step(.19, MR, y=.235), step(.38, MR, y=.235), step(.46, MR, y=.18, lift=.02, pitch=6), step(.54, MR)]
swing("martelo_aparar", .58, MAUL, [
    (.09, m_(y=.045, z=-.092, hip=-16, chest=4, lean=-2, tip=2, raz=6, rel=-34, rext=.60, waz=-40, wel=66, laz=0, lel=-8, lext=.62, nod=9, heel=2)),
    (.17, m_(y=.070, z=-.112, hip=-16, chest=4, lean=-6, tip=2, raz=8, rel=-34, rext=.54, waz=-42, wel=70, laz=0, lel=-6, lext=.56, nod=11, heel=0)),
    (.36, m_(y=.034, z=-.076, hip=-19, chest=-3, lean=3, tip=3, raz=28, rel=-50, rext=.68, waz=0, wel=28, laz=16, lel=-26, lext=.64, nod=5))], left=[step(0, ML), step(.58, ML)], right=M_BACK, cut=False)
swing("martelo_aparar_alto", .62, MAUL, [
    (.05, m_(y=.014, z=-.095, hip=-18, chest=-1, lean=6, tip=2, raz=24, rel=-26, rext=.74, waz=-14, wel=14, laz=14, lel=-6, lext=.66, nod=7, heel=6)),
    (.12, m_(y=.034, z=-.138, hip=-16, chest=4, lean=5, tip=1, raz=12, rel=24, rext=.86, waz=-66, wel=22, laz=38, lel=10, lext=.70, nod=10, heel=4)),
    (.21, m_(y=.044, z=-.152, hip=-17, chest=4, lean=6, tip=1, raz=14, rel=20, rext=.80, waz=-68, wel=20, laz=40, lel=8, lext=.66, nod=13, heel=2)),
    (.40, m_(y=.018, z=-.086, hip=-19, chest=-3, lean=7, tip=2, raz=28, rel=-36, rext=.66, waz=-8, wel=18, laz=30, lel=-18, lext=.66, nod=5))], left=[step(0, ML), step(.62, ML)], right=[step(0, MR), step(.62, MR)], cut=False)
bake("martelo_andar", .84, Gait(wand_carried(lambda t: walk(t, True), 34, -62, .84, 16, -10, 5), **STEPS)); bake("martelo_correr", .60, Gait(wand_carried(lambda t: run(t, True), 56, -54, .76, 26, 14, 10), **PACES))
