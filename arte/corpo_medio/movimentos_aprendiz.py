"""Luta do Aprendiz: tem coragem e nenhuma tecnica. Serve para faca e espada curta. Rodado depois de golpes.py.
Poe o corpo inteiro em cada golpe, passa do ponto e precisa se reequilibrar; a guarda e quadrada, com a arma apertada demais e o cotovelo aberto."""
#         x     y     z    hip chest lean tip  raz  rel  rext waz  wel  laz lel  lext heel nod look
BRAVE = (0,   .000, -.050, -14,  4,   9,  0,   20, -34, .66,  -8,  58,  4, -30, .56,  8,  2, 0)
FL, FR = (.070, -.150, 0, 6, 0, 5), (.075, .130, 0, 26, 0, 5)
def w(**k): return stance(BRAVE, **k)
def step(t, foot, **k): return (t, *[k.get(n, b) for n, b in zip(("x", "y", "pitch", "out", "lift", "knee"), foot)])
def eager(t):
    """Pula de leve de um pe para o outro, sem parar quieto."""
    b, c, late = (1 - math.cos(2 * TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .12)); late2 = (1 - math.cos(2 * TAU * (t - .09))) / 2
    return strike(w(x=.020 * c, z=-.036 - .040 * b, hip=-14 - 4 * c, chest=4 + 5 * late, lean=9 + 3 * late2, tip=2.5 * c, raz=20 + 3 * late, rel=-34 - 5 * late2, rext=.66 - .04 * late2, waz=-8 + 5 * late, wel=58 + 6 * late2, laz=4 - 4 * late, lel=-30 + 6 * late2, lext=.56 + .04 * late, heel=8 + 6 * max(-c, 0), nod=2 - 2 * late2, look=1.5 * late),
        {"l": (*FL[:2], 5 * max(c, 0), *FL[3:]), "r": (*FR[:2], 8 + 6 * max(-c, 0), *FR[3:])})
bake("aprendiz_guarda", 1.2, eager)
# 1. Talho: arma la atras, passo longo, gira o corpo todo e segue ate as costas; o pe de tras vem junto para segurar o peso. Encosta em 0,38 s.
swing("aprendiz_talho", 1.10, BRAVE, [
    (.10, w(y=-.020, z=-.085, hip=-6, chest=8, lean=15, raz=6, rel=-38, rext=.56, waz=-14, wel=50, laz=14, lel=-24, lext=.52)),
    (.20, w(y=.050, z=-.060, hip=-38, chest=-22, lean=0, tip=-5, raz=78, rel=8, rext=.74, waz=70, wel=74, laz=2, lel=2, lext=.80, heel=2, look=2)),
    (.28, w(y=.060, z=-.060, hip=-46, chest=-42, lean=-7, tip=-8, raz=122, rel=30, rext=.84, waz=178, wel=48, laz=-4, lel=8, lext=.90, heel=4, look=4)),
    (.33, w(y=-.060, z=-.080, hip=-12, chest=-40, lean=6, tip=-3, raz=100, rel=24, rext=.80, waz=182, wel=18, laz=20, lel=2, lext=.80, heel=26)),
    (.38, w(y=-.230, z=-.120, hip=24, chest=4, lean=20, tip=5, raz=14, rel=2, rext=.97, waz=36, wel=8, laz=62, lel=-12, lext=.62, heel=46)),
    (.43, w(y=-.275, z=-.135, hip=42, chest=34, lean=25, tip=10, raz=-40, rel=-14, rext=.95, waz=-52, wel=-6, laz=92, lel=-14, lext=.62, heel=56)),
    (.52, w(y=-.290, z=-.130, hip=52, chest=50, lean=26, tip=12, raz=-80, rel=-20, rext=.80, waz=-126, wel=-6, laz=112, lel=10, lext=.78, heel=40, look=-4)),
    (.62, w(y=-.280, z=-.110, hip=44, chest=46, lean=22, tip=8, raz=-74, rel=-24, rext=.72, waz=-118, wel=6, laz=108, lel=14, lext=.82, heel=0, look=-4)),
    (.78, w(y=-.170, z=-.090, hip=8, chest=20, lean=14, tip=1, raz=-26, rel=-34, rext=.60, waz=-52, wel=44, laz=44, lel=-14, lext=.68, heel=4)),
    (.95, w(y=-.030, z=-.070, hip=-12, chest=5, lean=10, raz=14, rel=-36, rext=.63, waz=-12, wel=56, laz=10, lel=-29, lext=.57))],
    left=[step(0, FL), step(.20, FL), step(.29, FL, x=.115, y=-.36, lift=.10, pitch=-16), step(.37, FL, x=.115, y=-.52, pitch=-10), step(.41, FL, x=.115, y=-.52), step(.76, FL, x=.115, y=-.52), step(.85, FL, x=.115, y=-.34, lift=.05, pitch=8), step(.94, FL)],
    right=[step(0, FR), step(.42, FR), step(.49, FR, y=.02, lift=.08, pitch=26), step(.56, FR, y=-.12, x=.13, lift=.03, pitch=-10), step(.60, FR, y=-.13, x=.13, pitch=-5), step(.63, FR, y=-.13, x=.13), step(.66, FR, y=-.13, x=.13), step(.76, FR, y=.02, lift=.05, pitch=10, x=.10), step(.86, FR)])
# 2. Pancada: agacha, sobe na ponta dos pes com a arma atras da cabeca e desaba com o corpo inteiro. Encosta em 0,42 s.
swing("aprendiz_pancada", 1.15, BRAVE, [
    (.12, w(y=.010, z=-.150, hip=-10, chest=2, lean=24, raz=12, rel=-46, rext=.60, waz=-4, wel=30, laz=12, lel=-44, lext=.62, heel=12)),
    (.23, w(y=.020, z=-.010, hip=-18, chest=-10, lean=-4, tip=-2, raz=40, rel=62, rext=.80, waz=20, wel=108, laz=26, lel=14, lext=.76, heel=22, nod=-2)),
    (.31, w(y=.040, z=.020, hip=-22, chest=-16, lean=-18, tip=-4, raz=42, rel=108, rext=.80, waz=24, wel=184, laz=30, lel=24, lext=.88, heel=30, nod=2)),
    (.36, w(y=-.060, z=-.030, hip=-8, chest=-12, lean=-6, tip=-2, raz=34, rel=98, rext=.74, waz=16, wel=182, laz=34, lel=14, lext=.80, heel=36)),
    (.42, w(y=-.250, z=-.170, hip=8, chest=10, lean=32, tip=2, raz=4, rel=14, rext=.97, waz=0, wel=38, laz=66, lel=-10, lext=.74, heel=50)),
    (.48, w(y=-.290, z=-.230, hip=12, chest=16, lean=54, tip=3, raz=-6, rel=-40, rext=.95, waz=-4, wel=-34, laz=112, lel=0, lext=.86, heel=58, nod=6)),
    (.58, w(y=-.290, z=-.235, hip=12, chest=16, lean=57, tip=3, raz=-8, rel=-50, rext=.92, waz=-6, wel=-40, laz=122, lel=6, lext=.92, heel=52, nod=4)),
    (.72, w(y=-.200, z=-.160, hip=4, chest=10, lean=34, raz=0, rel=-46, rext=.80, waz=-4, wel=0, laz=84, lel=-10, lext=.76, heel=30)),
    (.92, w(y=-.040, z=-.066, hip=-11, chest=5, lean=8, raz=16, rel=-34, rext=.66, waz=-8, wel=62, laz=18, lel=-26, lext=.58, heel=10))],
    left=[step(0, FL), step(.24, FL, pitch=22), step(.32, FL, y=-.24, lift=.13, pitch=6), step(.41, FL, x=.115, y=-.54, pitch=-8), step(.45, FL, x=.115, y=-.54), step(.74, FL, x=.115, y=-.54), step(.83, FL, x=.115, y=-.35, lift=.05, pitch=8), step(.92, FL)],
    right=[step(0, FR), step(.60, FR), step(.68, FR, y=.10, lift=.03, pitch=20), step(.76, FR), step(1.15, FR)])
# 3. Estocada: recolhe o cotovelo la atras e se atira com o braco inteiro; vai longe demais e o pe de tras arrasta. Encosta em 0,35 s.
swing("aprendiz_estocada", 1.00, BRAVE, [
    (.10, w(y=.020, z=-.080, hip=-24, chest=-6, lean=10, raz=34, rel=-44, rext=.54, waz=-2, wel=40, laz=0, lel=-18, lext=.66)),
    (.20, w(y=.075, z=-.090, hip=-46, chest=-30, lean=2, tip=-3, raz=96, rel=-40, rext=.50, waz=4, wel=8, laz=-4, lel=2, lext=.90, heel=0)),
    (.26, w(y=.060, z=-.095, hip=-44, chest=-34, lean=4, tip=-3, raz=100, rel=-38, rext=.48, waz=3, wel=4, laz=-2, lel=4, lext=.92, heel=12)),
    (.30, w(y=-.090, z=-.120, hip=-14, chest=-14, lean=14, raz=40, rel=-24, rext=.62, waz=2, wel=2, laz=30, lel=0, lext=.80, heel=36)),
    (.35, w(y=-.310, z=-.170, hip=18, chest=28, lean=27, tip=3, raz=0, rel=0, rext=.985, waz=0, wel=0, laz=112, lel=0, lext=.86, heel=58)),
    (.44, w(y=-.350, z=-.185, hip=22, chest=34, lean=31, tip=4, raz=-3, rel=-3, rext=.985, waz=-1, wel=-4, laz=124, lel=6, lext=.92, heel=62)),
    (.56, w(y=-.300, z=-.150, hip=12, chest=22, lean=22, tip=2, raz=2, rel=-14, rext=.86, waz=-2, wel=10, laz=96, lel=0, lext=.78, heel=40)),
    (.72, w(y=-.130, z=-.095, hip=-10, chest=6, lean=10, raz=20, rel=-36, rext=.62, waz=-6, wel=44, laz=36, lel=-20, lext=.62, heel=16)),
    (.86, w(y=-.015, z=-.062, hip=-14, chest=4, lean=8, raz=20, rel=-35, rext=.65, waz=-8, wel=56, laz=8, lel=-29, lext=.57))],
    left=[step(0, FL), step(.19, FL), step(.27, FL, x=.115, y=-.38, lift=.10, pitch=-18), step(.345, FL, x=.115, y=-.64, pitch=-12), step(.38, FL, x=.115, y=-.64), step(.60, FL, x=.115, y=-.64), step(.70, FL, x=.115, y=-.38, lift=.05, pitch=8), step(.80, FL)],
    right=[step(0, FR), step(.33, FR), step(.44, FR, y=.04), step(.62, FR, y=.04), step(.70, FR, y=.09, lift=.03, pitch=12), step(.78, FR)], cut=False)
