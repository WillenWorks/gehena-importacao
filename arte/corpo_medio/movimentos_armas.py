"""As outras armas do Espadachim, um jeito de lutar por arma, sempre com tecnica: espada curta sozinha, faca, machado e espada de duas maos.
Rodado depois de movimentos_espadachim.py; usa as contas de golpes.py. Nenhum golpe leva o quadril mais de 40 cm a frente."""
def sway(name, seconds, base, left, right, deep=.012, drift=1.0):
    """Guarda viva e quieta: o peso assenta, a arma respira junto."""
    keys = dict(zip(KEYS_, base))
    def at(t):
        b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t) * drift, math.sin(TAU * (t - .10)) * drift
        d = dict(x=keys["x"] + .007 * c, z=keys["z"] - deep * b, hip=keys["hip"] - 1.5 * c, chest=keys["chest"] + 2 * late, lean=keys["lean"] + 1.2 * b, rel=keys["rel"] - 2 * b, raz=keys["raz"] + 1.5 * late, waz=keys["waz"] + 2 * late, wel=keys["wel"] + 3 * late, lel=keys["lel"] - 2 * b, heel=keys["heel"] + 2 * b if keys["heel"] else 0)
        return strike(stance(base, **d), {"l": left, "r": right})
    bake(name, seconds, at)

# ------------------------------------------------------------ espada curta sozinha: pe direito na frente, corpo de lado, a mao livre junto ao peito
LONE = (0,   .000, -.060, 30, 14,   7,  0,    8, -26, .82,  -5,  26,  34, -58, .56,   0,  1, 0)
LR, LL = (.050, -.175, 0, 6, 0, 4), (.070, .150, 6, 46, 0, 4)     # pe direito na frente; esquerdo atras, aberto
def s_(**k): return stance(LONE, **k)
sway("lamina_guarda", 1.5, LONE, LL, LR)
# 1. Talho: sobe pelo ombro direito e desce em diagonal, com o pe da frente. Encosta em 0,33 s.
swing("lamina_talho", .85, LONE, [
    (.09, s_(y=.018, z=-.066, hip=18, chest=0, lean=3, raz=40, rel=6, rext=.76, waz=30, wel=88)),
    (.18, s_(y=.030, z=-.058, hip=2, chest=-28, lean=-4, tip=-4, raz=58, rel=58, rext=.84, waz=150, wel=50, laz=-6, lel=-14, lext=.80)),
    (.24, s_(y=-.050, z=-.075, hip=16, chest=-14, lean=4, tip=-2, raz=44, rel=52, rext=.88, waz=135, wel=62, laz=6, lel=-22, lext=.76)),
    (.29, s_(y=-.170, z=-.110, hip=34, chest=4, lean=14, tip=2, raz=18, rel=24, rext=.94, waz=40, wel=66, laz=40, lel=-40, lext=.72)),
    (.33, s_(y=-.250, z=-.140, hip=46, chest=18, lean=20, tip=4, raz=-8, rel=-14, rext=.975, waz=8, wel=14, laz=72, lel=-44, lext=.76)),
    (.39, s_(y=-.275, z=-.152, hip=54, chest=26, lean=23, tip=6, raz=-36, rel=-40, rext=.96, waz=-24, wel=-20, laz=92, lel=-42, lext=.80)),
    (.47, s_(y=-.260, z=-.146, hip=54, chest=26, lean=22, tip=5, raz=-50, rel=-48, rext=.90, waz=-50, wel=-30, laz=96, lel=-42, lext=.80)),
    (.62, s_(y=-.130, z=-.095, hip=38, chest=18, lean=12, raz=-10, rel=-40, rext=.80, waz=-20, wel=14, laz=60, lel=-50, lext=.68))],
    left=[step(0, LL), step(.24, LL, pitch=18), step(.34, LL, pitch=34), step(.50, LL, pitch=32), step(.62, LL, pitch=14), step(.72, LL)],
    right=[step(0, LR), step(.15, LR), step(.23, LR, y=-.40, lift=.065, pitch=-14), step(.31, LR, y=-.56, pitch=-7), step(.345, LR, y=-.56), step(.50, LR, y=-.56), step(.60, LR, y=-.36, lift=.035, pitch=6), step(.70, LR)])
# 2. Reves: a lamina recolhe ate o ombro esquerdo e abre para fora, na altura do peito, com o giro do quadril. Encosta em 0,33 s.
swing("lamina_reves", .85, LONE, [
    (.10, s_(y=.014, z=-.078, hip=44, chest=22, lean=9, raz=-24, rel=-12, rext=.72, waz=-50, wel=34, laz=24, lel=-48)),
    (.19, s_(y=.020, z=-.086, hip=54, chest=38, lean=10, tip=3, raz=-60, rel=8, rext=.74, waz=-140, wel=20, laz=26, lel=-54, lext=.60)),
    (.25, s_(y=-.080, z=-.095, hip=44, chest=30, lean=12, tip=2, raz=-48, rel=6, rext=.84, waz=-125, wel=12, laz=40, lel=-52, lext=.64)),
    (.29, s_(y=-.170, z=-.110, hip=30, chest=16, lean=14, raz=-18, rel=2, rext=.94, waz=-70, wel=6, laz=66, lel=-44, lext=.72)),
    (.33, s_(y=-.230, z=-.125, hip=16, chest=2, lean=15, tip=-2, raz=14, rel=-2, rext=.975, waz=-14, wel=4, laz=92, lel=-34, lext=.80)),
    (.39, s_(y=-.245, z=-.130, hip=4, chest=-10, lean=14, tip=-4, raz=54, rel=0, rext=.96, waz=28, wel=4, laz=112, lel=-28, lext=.84)),
    (.48, s_(y=-.225, z=-.122, hip=2, chest=-12, lean=13, tip=-3, raz=76, rel=-4, rext=.92, waz=58, wel=10, laz=110, lel=-32, lext=.82)),
    (.63, s_(y=-.100, z=-.085, hip=22, chest=6, lean=9, raz=34, rel=-26, rext=.80, waz=22, wel=28, laz=64, lel=-48, lext=.68))],
    left=[step(0, LL), step(.24, LL, pitch=14), step(.34, LL, pitch=26), step(.50, LL, pitch=24), step(.62, LL, pitch=10), step(.72, LL)],
    right=[step(0, LR), step(.16, LR), step(.235, LR, y=-.38, lift=.055, pitch=-14), step(.31, LR, y=-.51, pitch=-7), step(.345, LR, y=-.51), step(.50, LR, y=-.51), step(.60, LR, y=-.34, lift=.035, pitch=6), step(.70, LR)])
# 3. A fundo: primeiro o braco se estende, depois o corpo inteiro vai atras dele; o braco livre abre para tras e equilibra. Encosta em 0,32 s.
swing("lamina_fundo", .90, LONE, [
    (.09, s_(y=.016, z=-.080, hip=22, chest=6, lean=5, raz=26, rel=-42, rext=.60, waz=2, wel=10, laz=26, lel=-50)),
    (.17, s_(y=.010, z=-.090, hip=18, chest=2, lean=6, raz=30, rel=-44, rext=.60, waz=2, wel=2, laz=24, lel=-46)),
    (.24, s_(y=-.110, z=-.110, hip=34, chest=14, lean=12, raz=8, rel=-28, rext=.84, waz=0, wel=-4, laz=56, lel=-42, lext=.68)),
    (.32, s_(y=-.310, z=-.185, hip=56, chest=24, lean=20, tip=2, raz=-3, rel=-23, rext=.98, waz=0, wel=-5, laz=128, lel=-22, lext=.92)),
    (.40, s_(y=-.335, z=-.200, hip=58, chest=26, lean=22, tip=2, raz=-4, rel=-24, rext=.98, waz=0, wel=-6, laz=136, lel=-24, lext=.94)),
    (.50, s_(y=-.270, z=-.160, hip=48, chest=20, lean=16, raz=4, rel=-30, rext=.84, waz=-2, wel=4, laz=104, lel=-38, lext=.80)),
    (.68, s_(y=-.090, z=-.085, hip=33, chest=15, lean=9, raz=12, rel=-36, rext=.72, waz=-4, wel=22, laz=48, lel=-56, lext=.60))],
    left=[step(0, LL), step(.25, LL, pitch=14), step(.33, LL, pitch=26), step(.52, LL, pitch=26), step(.64, LL, pitch=10), step(.74, LL)],
    right=[step(0, LR), step(.14, LR), step(.225, LR, y=-.44, lift=.055, pitch=-16), step(.31, LR, y=-.66, pitch=-7), step(.35, LR, y=-.66), step(.52, LR, y=-.66), step(.63, LR, y=-.38, lift=.035, pitch=6), step(.74, LR)], cut=False)

# ------------------------------------------------------------ faca: baixo e perto; a mao esquerda vai na frente, abre caminho e protege; a faca fica atras, junto as costelas
CLOSE_ = (0,  .000, -.105, -26,  0,  19,  0,   34, -50, .55,   0,  12,  10, -16, .70,  14,  0, 0)
KL, KR = (.060, -.150, 0, 8, 0, 6), (.080, .145, 0, 34, 0, 6)
def k_(**k): return stance(CLOSE_, **k)
sway("faca_guarda", 1.1, CLOSE_, KL, KR, deep=.016, drift=1.5)
# 1. Estocada curta e reta, sem armar: a mao da frente recolhe enquanto a faca entra. Encosta em 0,26 s.
swing("faca_estocada", .70, CLOSE_, [
    (.08, k_(y=.012, z=-.118, hip=-36, chest=-8, lean=17, raz=58, rel=-54, rext=.50, waz=2, wel=4)),
    (.15, k_(y=-.030, z=-.124, hip=-32, chest=-8, lean=18, raz=58, rel=-52, rext=.52, waz=2, wel=0, laz=4, heel=20)),
    (.21, k_(y=-.150, z=-.140, hip=-4, chest=12, lean=24, raz=20, rel=-38, rext=.76, waz=0, wel=-4, laz=14, lel=-28, lext=.58, heel=34)),
    (.26, k_(y=-.245, z=-.160, hip=20, chest=26, lean=29, tip=2, raz=-3, rel=-24, rext=.97, waz=0, wel=-5, laz=32, lel=-44, lext=.50, heel=46)),
    (.31, k_(y=-.255, z=-.163, hip=22, chest=27, lean=29, tip=2, raz=-4, rel=-25, rext=.97, waz=0, wel=-5, laz=34, lel=-44, lext=.50, heel=46)),
    (.40, k_(y=-.180, z=-.135, hip=-4, chest=12, lean=23, raz=24, rel=-46, rext=.68, waz=0, wel=4, laz=18, lel=-26, lext=.60, heel=32)),
    (.54, k_(y=-.050, z=-.112, hip=-24, chest=1, lean=19, raz=34, rel=-50, rext=.56, waz=0, wel=11, heel=18))],
    left=[step(0, KL), step(.10, KL), step(.17, KL, y=-.33, lift=.040, pitch=-10), step(.245, KL, y=-.46, pitch=-5), step(.275, KL, y=-.46), step(.38, KL, y=-.46), step(.47, KL, y=-.29, lift=.03, pitch=6), step(.56, KL)],
    right=[step(0, KR), step(.26, KR), step(.36, KR, y=.10), step(.46, KR, y=.10), step(.52, KR, y=.125, lift=.02, pitch=10), step(.58, KR)], cut=False)
# 2. Corte curto: de fora para dentro, na altura do rosto, com o cotovelo dobrado; nao passa do ombro esquerdo. Encosta em 0,27 s.
swing("faca_corte", .72, CLOSE_, [
    (.08, k_(y=.014, z=-.105, hip=-38, chest=-14, lean=13, raz=72, rel=-20, rext=.56, waz=40, wel=50)),
    (.16, k_(y=.000, z=-.098, hip=-42, chest=-26, lean=10, tip=-3, raz=100, rel=14, rext=.76, waz=112, wel=40, laz=2, lel=-14, heel=20)),
    (.22, k_(y=-.110, z=-.115, hip=-14, chest=-10, lean=18, raz=56, rel=10, rext=.90, waz=90, wel=12, laz=18, lel=-24, lext=.60, heel=34)),
    (.27, k_(y=-.205, z=-.135, hip=12, chest=14, lean=24, tip=3, raz=-8, rel=0, rext=.96, waz=24, wel=0, laz=36, lel=-34, lext=.54, heel=44)),
    (.32, k_(y=-.225, z=-.142, hip=24, chest=26, lean=26, tip=5, raz=-40, rel=-8, rext=.93, waz=-8, wel=-4, laz=46, lel=-38, lext=.52, heel=46)),
    (.40, k_(y=-.195, z=-.135, hip=18, chest=22, lean=24, tip=3, raz=-52, rel=-22, rext=.76, waz=-34, wel=4, laz=36, lel=-30, lext=.58, heel=36)),
    (.55, k_(y=-.055, z=-.112, hip=-22, chest=2, lean=19, raz=24, rel=-49, rext=.56, waz=-10, wel=12, laz=14, heel=18))],
    left=[step(0, KL), step(.11, KL), step(.18, KL, y=-.32, lift=.045, pitch=-10), step(.255, KL, y=-.43, pitch=-5), step(.285, KL, y=-.43), step(.40, KL, y=-.43), step(.49, KL, y=-.28, lift=.03, pitch=6), step(.58, KL)],
    right=[step(0, KR), step(.27, KR), step(.38, KR, y=.10), step(.48, KR, y=.10), step(.54, KR, y=.125, lift=.02, pitch=10), step(.60, KR)])
# 3. Abre e crava: a esquerda varre a guarda do outro para o lado, o pe de tras passa a frente e a faca sobe por baixo. A mao toca em 0,18 s; a faca, em 0,40 s.
swing("faca_abre", 1.00, CLOSE_, [
    (.08, k_(y=.010, z=-.110, hip=-20, chest=10, lean=16, raz=44, rel=-54, rext=.52, laz=34, lel=6, lext=.64, heel=10)),
    (.18, k_(y=-.150, z=-.120, hip=-40, chest=-24, lean=20, tip=-2, raz=78, rel=-52, rext=.56, waz=6, wel=-6, laz=-24, lel=-6, lext=.90, heel=34)),
    (.26, k_(y=-.215, z=-.150, hip=-36, chest=-26, lean=22, tip=-3, raz=84, rel=-62, rext=.66, waz=4, wel=-22, laz=-38, lel=-26, lext=.72, heel=40)),
    (.33, k_(y=-.290, z=-.170, hip=-4, chest=-6, lean=24, raz=42, rel=-62, rext=.82, waz=2, wel=-6, laz=-20, lel=-34, lext=.62, heel=10)),
    (.40, k_(y=-.370, z=-.140, hip=32, chest=18, lean=16, tip=2, raz=0, rel=-22, rext=.95, waz=0, wel=26, laz=20, lel=-46, lext=.54, heel=0)),
    (.46, k_(y=-.385, z=-.125, hip=38, chest=24, lean=12, tip=2, raz=-6, rel=-10, rext=.93, waz=-2, wel=38, laz=28, lel=-48, lext=.52, heel=0)),
    (.56, k_(y=-.350, z=-.130, hip=28, chest=18, lean=16, raz=8, rel=-34, rext=.72, waz=0, wel=24, laz=24, lel=-36, lext=.58, heel=0)),
    (.78, k_(y=-.110, z=-.112, hip=-18, chest=3, lean=19, raz=32, rel=-50, rext=.56, waz=0, wel=13, laz=12, lel=-18, lext=.68, heel=8))],
    left=[step(0, KL), step(.04, KL), step(.11, KL, y=-.24, lift=.035, pitch=-10), step(.175, KL, y=-.32, pitch=-4), step(.20, KL, y=-.32), step(.32, KL, y=-.32, out=16), step(.41, KL, y=-.32, pitch=30, out=26), step(.54, KL, y=-.32, pitch=32, out=26), step(.66, KL, y=-.32, pitch=6, out=12), step(.75, KL, y=-.22, lift=.03, pitch=4), step(.84, KL)],
    right=[step(0, KR), step(.21, KR, pitch=24), step(.31, KR, y=-.28, lift=.065, pitch=6, out=18), step(.385, KR, y=-.62, pitch=-8, out=6), step(.415, KR, y=-.62, out=6), step(.54, KR, y=-.62, out=6), step(.64, KR, y=-.24, lift=.05, pitch=8, out=22), step(.74, KR, pitch=8), step(.80, KR)], cut=False)

# ------------------------------------------------------------ machado: o peso esta na ponta. Descansa junto ao ombro, arma com o corpo todo e freia com as pernas
HEAVY = (0,   .015, -.075, -34, -4,   8,  0,   50, -28, .66,  44,  66,  -6, -22, .62,   6,  2, 0)
HL, HR = (.065, -.165, 0, 6, 0, 5), (.085, .160, 0, 42, 0, 5)
def h_(**k): return stance(HEAVY, **k)
sway("machado_guarda", 1.7, HEAVY, HL, HR)
CHOP = [step(0, HL), step(.20, HL), step(.30, HL, y=-.38, lift=.085, pitch=-14), step(.395, HL, y=-.54, pitch=-7), step(.435, HL, y=-.54), step(.72, HL, y=-.54), step(.83, HL, y=-.34, lift=.04, pitch=6), step(.94, HL)]
DRAG = [step(0, HR), step(.40, HR), step(.54, HR, y=.09), step(.80, HR, y=.09), step(.88, HR, y=.13, lift=.025, pitch=10), step(.96, HR)]
# 1. Fenda: sobe por tras do ombro, para um instante no alto e cai reto; as pernas freiam. Encosta em 0,42 s.
swing("machado_fenda", 1.10, HEAVY, [
    (.12, h_(y=.020, z=-.120, hip=-36, chest=-8, lean=13, raz=62, rel=-44, rext=.62, waz=60, wel=40, laz=-4, lel=-30)),
    (.24, h_(y=.030, z=-.035, hip=-42, chest=-20, lean=-6, tip=-4, raz=50, rel=66, rext=.86, waz=110, wel=78, laz=8, lel=6, lext=.76, heel=14, nod=-2)),
    (.31, h_(y=-.010, z=-.030, hip=-34, chest=-18, lean=-9, tip=-4, raz=42, rel=82, rext=.90, waz=168, wel=40, laz=14, lel=10, lext=.80, heel=24)),
    (.365, h_(y=-.120, z=-.085, hip=-8, chest=-4, lean=10, raz=18, rel=48, rext=.94, waz=30, wel=84, laz=26, lel=-8, lext=.70, heel=36)),
    (.42, h_(y=-.240, z=-.165, hip=12, chest=12, lean=30, tip=2, raz=-4, rel=-12, rext=.975, waz=2, wel=16, laz=48, lel=-30, lext=.62, heel=46)),
    (.47, h_(y=-.265, z=-.200, hip=18, chest=16, lean=40, tip=3, raz=-8, rel=-42, rext=.96, waz=-4, wel=-14, laz=62, lel=-34, lext=.66, heel=48, nod=6)),
    (.56, h_(y=-.265, z=-.205, hip=18, chest=16, lean=42, tip=3, raz=-10, rel=-52, rext=.92, waz=-8, wel=-20, laz=64, lel=-34, lext=.66, heel=46, nod=6)),
    (.74, h_(y=-.150, z=-.130, hip=-10, chest=4, lean=22, raz=24, rel=-50, rext=.68, waz=16, wel=18, laz=26, lel=-28, lext=.62, heel=28)),
    (.94, h_(y=-.010, z=-.082, hip=-33, chest=-3, lean=9, raz=50, rel=-36, rext=.59, waz=42, wel=62, laz=-3, heel=9))], left=CHOP, right=DRAG)
# 2. Ceifa: o corpo torce, o braco abre e o machado passa deitado, de fora para dentro; o giro termina no quadril. Encosta em 0,42 s.
swing("machado_ceifa", 1.10, HEAVY, [
    (.12, h_(y=.030, z=-.098, hip=-42, chest=-20, lean=8, raz=78, rel=-26, rext=.66, waz=80, wel=48)),
    (.25, h_(y=.045, z=-.095, hip=-52, chest=-42, lean=3, tip=-5, raz=116, rel=6, rext=.92, waz=168, wel=14, laz=-10, lel=-6, lext=.74, heel=6)),
    (.32, h_(y=-.030, z=-.105, hip=-32, chest=-42, lean=6, tip=-4, raz=104, rel=2, rext=.95, waz=162, wel=5, laz=10, lel=-14, lext=.70, heel=24)),
    (.375, h_(y=-.140, z=-.125, hip=-4, chest=-18, lean=13, tip=-1, raz=50, rel=-3, rext=.97, waz=100, wel=1, laz=40, lel=-28, lext=.64, heel=38)),
    (.42, h_(y=-.215, z=-.145, hip=18, chest=4, lean=18, tip=2, raz=-8, rel=-7, rext=.98, waz=26, wel=0, laz=64, lel=-36, lext=.64, heel=46)),
    (.48, h_(y=-.240, z=-.155, hip=36, chest=26, lean=20, tip=5, raz=-46, rel=-10, rext=.95, waz=-14, wel=0, laz=84, lel=-36, lext=.70, heel=50)),
    (.58, h_(y=-.235, z=-.150, hip=40, chest=34, lean=19, tip=5, raz=-66, rel=-16, rext=.84, waz=-46, wel=6, laz=88, lel=-32, lext=.72, heel=46)),
    (.76, h_(y=-.120, z=-.110, hip=-4, chest=10, lean=12, raz=8, rel=-44, rext=.62, waz=-30, wel=40, laz=34, lel=-26, lext=.64, heel=26)),
    (.95, h_(y=.000, z=-.080, hip=-33, chest=-3, lean=8, raz=50, rel=-36, rext=.58, waz=38, wel=66, laz=-2, heel=8))], left=CHOP, right=DRAG)
# 3. Gancho: desce ao lado da perna e sobe em arco, puxando com a barba do machado; as pernas empurram para cima. Encosta em 0,42 s.
swing("machado_gancho", 1.10, HEAVY, [
    (.12, h_(y=.030, z=-.090, hip=-22, chest=6, lean=12, raz=6, rel=-30, rext=.72, waz=-20, wel=60, laz=14, lel=-6, lext=.70)),
    (.25, h_(y=.020, z=-.150, hip=-2, chest=26, lean=22, tip=-3, raz=-44, rel=-46, rext=.84, waz=-128, wel=-6, laz=34, lel=8, lext=.80, heel=10)),
    (.32, h_(y=-.060, z=-.185, hip=-4, chest=26, lean=24, tip=-3, raz=-40, rel=-48, rext=.90, waz=-126, wel=-26, laz=44, lel=2, lext=.80, heel=28)),
    (.375, h_(y=-.160, z=-.170, hip=-4, chest=16, lean=20, tip=0, raz=-20, rel=-36, rext=.96, waz=-70, wel=-34, laz=60, lel=-14, lext=.76, heel=38)),
    (.42, h_(y=-.245, z=-.125, hip=-10, chest=6, lean=12, tip=2, raz=-2, rel=-12, rext=.98, waz=-30, wel=-22, laz=72, lel=-28, lext=.74, heel=44)),
    (.48, h_(y=-.255, z=-.075, hip=-18, chest=-6, lean=8, tip=3, raz=22, rel=20, rext=.96, waz=-2, wel=0, laz=66, lel=-34, lext=.72, heel=48)),
    (.57, h_(y=-.220, z=-.070, hip=-26, chest=-14, lean=4, tip=3, raz=44, rel=44, rext=.94, waz=24, wel=26, laz=52, lel=-34, lext=.70, heel=44)),
    (.75, h_(y=-.110, z=-.085, hip=-34, chest=-8, lean=4, raz=50, rel=6, rext=.70, waz=44, wel=64, laz=16, lel=-28, lext=.64, heel=24)),
    (.95, h_(y=.000, z=-.077, hip=-33, chest=-3, lean=8, raz=49, rel=-32, rext=.58, waz=42, wel=68, laz=-2, heel=8))], left=CHOP, right=DRAG)
# Com escudo, o machado cai por cima dele. Encosta em 0,42 s.
swing("escudo_fenda", 1.05, COVER, [
    (.12, e(y=.014, z=-.100, hip=-38, chest=-6, lean=9, raz=72, rel=-16, rext=.62, waz=40, wel=74, heel=6)),
    (.24, e(y=.020, z=-.045, hip=-44, chest=-18, lean=-3, tip=-4, raz=64, rel=62, rext=.82, waz=130, wel=74, laz=-16, lel=-8, lext=.74, heel=14, fel=12)),
    (.31, e(y=-.040, z=-.050, hip=-30, chest=-14, lean=-1, tip=-3, raz=52, rel=74, rext=.86, waz=160, wel=52, laz=-4, lel=-12, lext=.72, heel=26, faz=20, fel=8)),
    (.365, e(y=-.140, z=-.100, hip=-6, chest=0, lean=13, raz=22, rel=38, rext=.93, waz=24, wel=78, laz=14, lel=-24, lext=.68, heel=36, faz=34)),
    (.42, e(y=-.235, z=-.155, hip=14, chest=14, lean=27, tip=3, raz=-4, rel=-13, rext=.975, waz=2, wel=15, laz=30, lel=-34, lext=.68, heel=45, faz=48, fel=-2)),
    (.47, e(y=-.255, z=-.175, hip=22, chest=20, lean=32, tip=5, raz=-12, rel=-40, rext=.95, waz=-8, wel=-15, laz=38, lel=-36, lext=.68, heel=47, faz=54, fel=-4)),
    (.56, e(y=-.250, z=-.172, hip=22, chest=20, lean=32, tip=4, raz=-14, rel=-48, rext=.90, waz=-12, wel=-20, laz=38, lel=-34, lext=.69, heel=44, faz=54, fel=-2)),
    (.72, e(y=-.150, z=-.115, hip=-6, chest=12, lean=17, raz=24, rel=-56, rext=.68, waz=4, wel=-10, laz=8, lel=-22, lext=.70, heel=28, faz=30)),
    (.90, e(y=-.020, z=-.076, hip=-31, chest=6, lean=10, raz=41, rel=-57, rext=.62, waz=9, wel=10, laz=-19, heel=12, faz=10))],
    left=[step(0, EL), step(.20, EL), step(.30, EL, y=-.36, lift=.07, pitch=-14), step(.395, EL, y=-.51, pitch=-7), step(.435, EL, y=-.51), step(.68, EL, y=-.51), step(.79, EL, y=-.33, lift=.035, pitch=6), step(.89, EL)], right=[step(0, ER), step(.40, ER), step(.54, ER, y=.09), step(.76, ER, y=.09), step(.84, ER, y=.12, lift=.02, pitch=10), step(.92, ER)])

# ------------------------------------------------------------ espada de duas maos: o cabo no quadril direito, a ponta no rosto do inimigo; a esquerda empurra, a direita guia
TWO_HANDS = True
LONG = (0,   .005, -.075, -30, -4,   9,  0,  -17, -42, .73,  -2,  36,   0,   0, .60,  10,  2, 0)
TL, TR = (.065, -.170, 0, 6, 0, 5), (.085, .165, 0, 42, 0, 5)
def t_(**k): return stance(LONG, **k)
sway("montante_guarda", 1.8, LONG, TL, TR)
PASS_L = [step(0, TL), step(.10, TL), step(.20, TL, y=-.26, lift=.03, pitch=-8), step(.28, TL, y=-.28), step(.38, TL, y=-.28, out=16), step(.47, TL, y=-.28, pitch=30, out=26), step(.72, TL, y=-.28, pitch=32, out=26), step(.86, TL, y=-.28, pitch=6, out=12), step(.96, TL, y=-.21, lift=.035, pitch=4), step(1.06, TL)]
PASS_R = [step(0, TR), step(.24, TR, pitch=22), step(.36, TR, y=-.26, lift=.07, pitch=6, out=20), step(.45, TR, y=-.64, pitch=-8, out=6), step(.485, TR, y=-.64, out=6), step(.72, TR, y=-.64, out=6), step(.84, TR, y=-.22, lift=.05, pitch=8, out=24), step(.94, TR, pitch=8), step(1.02, TR)]
# 1. Talho: as maos sobem ao ombro direito, o pe de tras passa a frente e a lamina desce em diagonal. Encosta em 0,46 s.
PIVOT, BLADE = 0, .70                                          # nos golpes largos o cabo girado encostaria no antebraco
swing("montante_talho", 1.25, LONG, [
    (.14, t_(y=.020, z=-.095, hip=-38, chest=-14, lean=6, raz=6, rel=-4, rext=.70, waz=8, wel=74)),
    (.26, t_(y=.010, z=-.060, hip=-30, chest=-8, lean=-6, tip=-4, raz=-6, rel=58, rext=.88, waz=-20, wel=128, heel=22)),
    (.34, t_(y=-.090, z=-.070, hip=-20, chest=-8, lean=-4, tip=-3, raz=-14, rel=60, rext=.92, waz=-8, wel=138, heel=10)),
    (.40, t_(y=-.230, z=-.110, hip=-4, chest=-2, lean=8, raz=-19, rel=36, rext=.96, waz=0, wel=92, heel=0)),
    (.46, t_(y=-.350, z=-.155, hip=6, chest=2, lean=20, tip=3, raz=-21, rel=-8, rext=.98, waz=0, wel=20, heel=0)),
    (.52, t_(y=-.380, z=-.200, hip=8, chest=4, lean=30, tip=5, raz=-22, rel=-34, rext=.97, waz=0, wel=-12, heel=0)),
    (.62, t_(y=-.380, z=-.205, hip=8, chest=4, lean=31, tip=5, raz=-23, rel=-40, rext=.95, waz=0, wel=-7, heel=0)),
    (.82, t_(y=-.230, z=-.120, hip=-8, chest=0, lean=16, raz=-20, rel=-46, rext=.78, waz=-2, wel=16, heel=0)),
    (1.05, t_(y=-.030, z=-.080, hip=-28, chest=-3, lean=10, raz=-14, rel=-51, rext=.60, waz=-3, wel=32, heel=8))], left=PASS_L, right=PASS_R)
# 2. Varrer: a ponta vai para tras, o quadril abre e a lamina corre deitada em meia-volta. Encosta em 0,46 s.
swing("montante_varre", 1.25, LONG, [
    (.14, t_(y=.025, z=-.100, hip=-42, chest=-20, lean=8, raz=8, rel=-36, rext=.62, waz=60, wel=40)),
    (.26, t_(y=.020, z=-.100, hip=-54, chest=-34, lean=6, tip=-4, raz=24, rel=-28, rext=.64, waz=140, wel=14, heel=20)),
    (.34, t_(y=-.070, z=-.110, hip=-38, chest=-36, lean=7, tip=-3, raz=24, rel=-24, rext=.72, waz=144, wel=6, heel=10)),
    (.40, t_(y=-.200, z=-.130, hip=-6, chest=-14, lean=12, raz=6, rel=-18, rext=.88, waz=96, wel=2, heel=0)),
    (.46, t_(y=-.310, z=-.150, hip=12, chest=2, lean=16, tip=3, raz=-22, rel=-13, rext=.98, waz=24, wel=0, heel=0)),
    (.52, t_(y=-.340, z=-.160, hip=34, chest=18, lean=18, tip=5, raz=-48, rel=-12, rext=.97, waz=-22, wel=0, heel=0)),
    (.62, t_(y=-.340, z=-.155, hip=46, chest=30, lean=17, tip=5, raz=-70, rel=-16, rext=.92, waz=-60, wel=6, heel=0)),
    (.72, t_(y=-.290, z=-.135, hip=34, chest=24, lean=14, tip=3, raz=-54, rel=-24, rext=.82, waz=-46, wel=22, heel=0)),
    (.85, t_(y=-.190, z=-.110, hip=8, chest=10, lean=12, raz=-28, rel=-38, rext=.76, waz=-14, wel=34, heel=0)),
    (1.05, t_(y=-.025, z=-.080, hip=-28, chest=-3, lean=9, raz=-15, rel=-50, rext=.60, waz=-4, wel=34, heel=8))], left=PASS_L, right=PASS_R)
# 3. Estocada: o cabo recolhe junto as costelas e os dois bracos empurram a ponta em linha reta. Encosta em 0,40 s.
PIVOT = 26
swing("montante_estocada", 1.10, LONG, [
    (.12, t_(y=.030, z=-.095, hip=-40, chest=-12, lean=7, raz=8, rel=-52, rext=.56, waz=-2, wel=14)),
    (.24, t_(y=.030, z=-.105, hip=-50, chest=-22, lean=6, raz=24, rel=-50, rext=.56, waz=0, wel=4, heel=12)),
    (.32, t_(y=-.110, z=-.120, hip=-24, chest=-6, lean=13, raz=2, rel=-34, rext=.76, waz=0, wel=0, heel=28)),
    (.40, t_(y=-.290, z=-.165, hip=4, chest=4, lean=22, tip=2, raz=-20, rel=-12, rext=.985, waz=0, wel=-2, heel=48)),
    (.47, t_(y=-.305, z=-.172, hip=6, chest=5, lean=24, tip=2, raz=-20, rel=-14, rext=.985, waz=0, wel=-3, heel=50)),
    (.58, t_(y=-.225, z=-.130, hip=-10, chest=4, lean=16, raz=-6, rel=-42, rext=.72, waz=0, wel=8, heel=36)),
    (.80, t_(y=-.060, z=-.085, hip=-28, chest=-3, lean=10, raz=-12, rel=-50, rext=.60, waz=-2, wel=30, heel=18))],
    left=[step(0, TL), step(.20, TL), step(.29, TL, y=-.40, lift=.055, pitch=-14), step(.385, TL, y=-.60, pitch=-7), step(.42, TL, y=-.60), step(.62, TL, y=-.60), step(.74, TL, y=-.37, lift=.035, pitch=6), step(.86, TL)],
    right=[step(0, TR), step(.38, TR), step(.52, TR, y=.10), step(.70, TR, y=.10), step(.78, TR, y=.13, lift=.02, pitch=10), step(.86, TR)], cut=False)
# Golpe recebido: a lamina atravessa na frente do corpo e os bracos cedem.
STILL_L, STILL_R = [step(0, TL), step(.60, TL)], [step(0, TR), step(.05, TR), step(.13, TR, y=.20, lift=.02, pitch=8), step(.19, TR, y=.215), step(.36, TR, y=.215), step(.43, TR, y=.18, lift=.015, pitch=6), step(.50, TR)]
swing("montante_aparar", .52, LONG, [
    (.06, t_(y=.045, z=-.108, hip=-32, chest=-4, lean=5, raz=-6, rel=-34, rext=.56, waz=-44, wel=58, nod=7)),
    (.14, t_(y=.062, z=-.120, hip=-34, chest=-6, lean=4, raz=-4, rel=-36, rext=.52, waz=-48, wel=60, nod=8)),
    (.32, t_(y=.022, z=-.090, hip=-31, chest=-4, lean=8, raz=-11, rel=-46, rext=.58, waz=-18, wel=42, nod=4))], left=STILL_L, right=STILL_R, cut=False)
swing("montante_aparar_alto", .58, LONG, [
    (.07, t_(y=.030, z=-.150, hip=-28, chest=-2, lean=8, raz=6, rel=16, rext=.66, waz=-72, wel=16, nod=8)),
    (.16, t_(y=.040, z=-.170, hip=-29, chest=-3, lean=9, raz=7, rel=12, rext=.60, waz=-74, wel=14, nod=9)),
    (.36, t_(y=.014, z=-.105, hip=-29, chest=-4, lean=9, raz=-8, rel=-36, rext=.58, waz=-30, wel=34, nod=4))], left=STILL_L, right=[step(0, TR), step(.60, TR)], cut=False)
TWO_HANDS, BLADE = False, .40
def both(of, raz, rel, rext, waz, wel, wave_):
    """Pernas de todos, com a espada nas duas maos."""
    def at(t):
        p = of(t); _, a = p.world("clavicula.r"); a = a + p.world("chest")[0] @ (REST["upperarm.r"] - REST["clavicula.r"]); c = math.cos(TAU * (t - .07)); b = math.cos(2 * TAU * (t - .12))
        reach_hand(p, "r", in_front(p, a + polar(raz + wave_ * c, rel + wave_ * .4 * b) * ARM_ * rext, polar(waz, wel)), [(None, polar(waz + wave_ * .8 * c, wel + wave_ * .5 * b), 2.4)]); second_hand(p); return p
    return at
bake("montante_andar", .84, Gait(both(lambda t: walk(t, True), -14, -50, .62, -4, 26, 3), **STEPS)); bake("montante_correr", .60, Gait(both(lambda t: run(t, True), 4, -52, .62, 108, 14, 4), **PACES))
