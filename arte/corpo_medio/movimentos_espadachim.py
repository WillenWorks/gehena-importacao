"""Luta do Espadachim com espada curta e escudo: tecnica e economia. O escudo fica entre ele e o inimigo ate a hora do golpe, a forca vem do passo e do quadril,
e depois de encostar ele volta coberto. Rodado depois de movimentos_aprendiz.py; usa as mesmas contas (golpes.py)."""
#         x     y     z    hip chest lean tip  raz  rel  rext waz  wel  laz  lel  lext heel nod look faz fel
COVER = (0,   .000, -.070, -32,  6,  10,  0,   42, -56, .62,   9,  12, -22, -20, .68,  10,  2, 0,  8,  4)
EL, ER = (.050, -.175, 0, 4, 0, 4), (.070, .150, 0, 44, 0, 4)     # pe da frente aponta para o inimigo; o de tras abre
def e(**k): return stance(COVER, **k)
def watch(t):
    """Quieto e pronto: o peso assenta entre os dois pes e o escudo quase nao sai do lugar."""
    b, c, late = (1 - math.cos(TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .10))
    return strike(e(x=.007 * c, y=.006 * late, z=-.068 - .012 * b, hip=-32 - 1.5 * c, chest=6 + 2 * late, lean=10 + 1.2 * b, raz=42 + 1.5 * late, rel=-56 - 2 * b, waz=9 + 2 * late, wel=12 + 3 * late, lel=-20 - 1.5 * b, heel=10 + 2 * b), {"l": EL, "r": ER})
bake("escudo_guarda", 1.6, watch)
# 1. Estocada: sai de tras do escudo, em linha reta e baixa, com o passo; o escudo abre so o que a lamina precisa e fecha antes dela voltar. Encosta em 0,32 s.
swing("escudo_estocada", .85, COVER, [
    (.09, e(y=.016, z=-.092, hip=-40, chest=0, lean=9, raz=56, rel=-58, rext=.57, waz=10, wel=4, heel=6)),
    (.18, e(y=.012, z=-.105, hip=-46, chest=-8, lean=9, raz=76, rel=-56, rext=.54, waz=10, wel=0, laz=-20, lel=-16, lext=.74, heel=8)),
    (.25, e(y=-.120, z=-.118, hip=-22, chest=4, lean=15, raz=40, rel=-52, rext=.66, waz=6, wel=-3, laz=-8, lel=-15, lext=.70, heel=26, faz=20)),
    (.32, e(y=-.280, z=-.160, hip=16, chest=24, lean=22, tip=2, raz=2, rel=-27, rext=.97, waz=1, wel=-6, laz=14, lel=-18, lext=.62, heel=48, faz=36)),
    (.38, e(y=-.295, z=-.166, hip=19, chest=27, lean=23, tip=2, raz=1, rel=-28, rext=.975, waz=0, wel=-7, laz=18, lel=-18, lext=.62, heel=50, faz=38)),
    (.48, e(y=-.225, z=-.130, hip=-6, chest=14, lean=16, raz=36, rel=-50, rext=.68, waz=8, wel=0, laz=-6, lel=-16, lext=.70, heel=34, faz=20)),
    (.64, e(y=-.080, z=-.092, hip=-28, chest=7, lean=11, raz=42, rel=-56, rext=.62, waz=10, wel=9, heel=16))],
    left=[step(0, EL), step(.15, EL), step(.23, EL, y=-.42, lift=.055, pitch=-14), step(.305, EL, y=-.60, pitch=-7), step(.34, EL, y=-.60), step(.50, EL, y=-.60), step(.60, EL, y=-.37, lift=.035, pitch=6), step(.70, EL)],
    right=[step(0, ER), step(.30, ER), step(.42, ER, y=.09), step(.56, ER, y=.09), step(.63, ER, y=.125, lift=.02, pitch=10), step(.70, ER)], cut=False)
# 2. Talho: a lamina sobe por fora, colada no ombro, e desce em diagonal por cima da borda do escudo, que baixa e abre para o lado; para embaixo, sem passar do ponto. Encosta em 0,36 s.
swing("escudo_talho", .95, COVER, [
    (.11, e(y=.010, z=-.082, hip=-38, chest=-6, lean=7, raz=74, rel=-6, rext=.60, waz=30, wel=84, heel=6)),
    (.20, e(y=.020, z=-.060, hip=-44, chest=-20, lean=0, tip=-4, raz=78, rel=56, rext=.80, waz=152, wel=56, laz=-20, lel=-12, lext=.74, heel=10, fel=8)),
    (.26, e(y=-.050, z=-.075, hip=-28, chest=-18, lean=4, tip=-2, raz=62, rel=56, rext=.84, waz=150, wel=56, laz=-8, lel=-14, lext=.72, heel=24, faz=18)),
    (.31, e(y=-.150, z=-.105, hip=-4, chest=0, lean=13, tip=2, raz=28, rel=30, rext=.92, waz=36, wel=66, laz=10, lel=-22, lext=.68, heel=36, faz=30, fel=2)),
    (.36, e(y=-.235, z=-.140, hip=16, chest=16, lean=22, tip=5, raz=-6, rel=-12, rext=.975, waz=8, wel=14, laz=24, lel=-30, lext=.66, heel=45, faz=42, fel=-2)),
    (.41, e(y=-.258, z=-.156, hip=26, chest=26, lean=26, tip=7, raz=-26, rel=-36, rext=.95, waz=-18, wel=-18, laz=34, lel=-34, lext=.66, heel=48, faz=50, fel=-4)),
    (.49, e(y=-.250, z=-.154, hip=28, chest=28, lean=26, tip=6, raz=-38, rel=-46, rext=.88, waz=-42, wel=-30, laz=34, lel=-32, lext=.68, heel=44, faz=50, fel=-2)),
    (.62, e(y=-.175, z=-.120, hip=2, chest=16, lean=16, tip=2, raz=16, rel=-54, rext=.70, waz=-4, wel=-14, laz=12, lel=-22, lext=.70, heel=30, faz=34)),
    (.78, e(y=-.040, z=-.080, hip=-29, chest=7, lean=11, raz=40, rel=-57, rext=.62, waz=9, wel=9, laz=-18, heel=13, faz=11))],
    left=[step(0, EL), step(.18, EL), step(.26, EL, y=-.38, lift=.07, pitch=-14), step(.34, EL, y=-.53, pitch=-7), step(.375, EL, y=-.53), step(.58, EL, y=-.53), step(.68, EL, y=-.34, lift=.035, pitch=6), step(.78, EL)],
    right=[step(0, ER), step(.36, ER), step(.48, ER, y=.09), step(.64, ER, y=.09), step(.71, ER, y=.12, lift=.02, pitch=10), step(.78, ER)])
# 3. Investida: bate com o escudo no passo da frente, para abrir a guarda do outro, e entra com o pe de tras num corte de fora para dentro. O escudo encosta em 0,21 s; a lamina, em 0,45 s.
swing("escudo_investida", 1.20, COVER, [
    (.09, e(y=.030, z=-.110, hip=-36, chest=-2, lean=12, raz=54, rel=-52, rext=.57, waz=20, wel=26, laz=-26, lel=-22, lext=.56, heel=4)),
    (.21, e(y=-.139, z=-.115, hip=-46, chest=-26, lean=20, tip=-2, raz=88, rel=-22, rext=.64, waz=70, wel=54, laz=-10, lel=2, lext=.95, heel=40, faz=2, fel=8)),
    (.27, e(y=-.170, z=-.110, hip=-44, chest=-32, lean=16, tip=-3, raz=108, rel=8, rext=.86, waz=150, wel=20, laz=-4, lel=0, lext=.90, heel=48, faz=10, fel=6)),
    (.34, e(y=-.252, z=-.105, hip=-16, chest=-32, lean=13, tip=-2, raz=100, rel=8, rext=.92, waz=150, wel=8, laz=22, lel=-10, lext=.76, heel=30, faz=34)),
    (.40, e(y=-.263, z=-.120, hip=14, chest=-10, lean=17, tip=1, raz=50, rel=2, rext=.96, waz=96, wel=4, laz=46, lel=-18, lext=.70, heel=0, faz=54)),
    (.45, e(y=-.377, z=-.135, hip=34, chest=12, lean=21, tip=4, raz=-8, rel=-6, rext=.98, waz=24, wel=0, laz=60, lel=-22, lext=.68, heel=0, faz=66)),
    (.50, e(y=-.394, z=-.142, hip=44, chest=26, lean=22, tip=5, raz=-40, rel=-10, rext=.95, waz=-10, wel=-2, laz=66, lel=-26, lext=.68, heel=0, faz=74)),
    (.59, e(y=-.388, z=-.135, hip=44, chest=30, lean=20, tip=4, raz=-58, rel=-18, rext=.86, waz=-44, wel=4, laz=64, lel=-26, lext=.68, heel=0, faz=72)),
    (.76, e(y=-.224, z=-.110, hip=6, chest=18, lean=13, raz=14, rel=-48, rext=.68, waz=-18, wel=4, laz=20, lel=-20, lext=.70, heel=0, faz=40)),
    (.96, e(y=-.041, z=-.080, hip=-29, chest=7, lean=10, raz=40, rel=-56, rext=.62, waz=8, wel=11, laz=-18, heel=8, faz=11))],
    left=[step(0, EL), step(.05, EL), step(.13, EL, y=-.23, lift=.05, pitch=-12), step(.20, EL, y=-.26, pitch=-5), step(.23, EL, y=-.26), step(.34, EL, y=-.26, out=14), step(.45, EL, y=-.26, pitch=34, out=26), step(.60, EL, y=-.26, pitch=38, out=26), step(.76, EL, y=-.26, pitch=8, out=12), step(.86, EL, y=-.21, lift=.035, pitch=4), step(.96, EL)],
    right=[step(0, ER), step(.22, ER, pitch=24), step(.34, ER, y=-.24, lift=.075, pitch=6, out=22), step(.435, ER, y=-.68, x=.080, pitch=-9, out=6), step(.465, ER, y=-.68, x=.080, out=6), step(.60, ER, y=-.68, x=.080, out=6), step(.71, ER, y=-.27, lift=.055, pitch=8, out=26), step(.82, ER, pitch=8), step(.89, ER)])
# Golpe recebido: o escudo aguenta, o braco cede para perto do corpo e os joelhos amortecem.
swing("escudo_aparar", .48, COVER, [
    (.06, e(y=.045, z=-.105, hip=-36, chest=2, lean=13, laz=-26, lel=-10, lext=.55, raz=46, rel=-58, heel=4, nod=8, fel=6)),
    (.13, e(y=.062, z=-.118, hip=-38, chest=0, lean=12, laz=-28, lel=-10, lext=.53, raz=50, rel=-58, heel=2, nod=9, fel=8)),
    (.28, e(y=.020, z=-.086, hip=-33, chest=6, lean=11, laz=-23, lel=-17, lext=.66, nod=4))], left=[step(0, EL), step(.48, EL)], right=[step(0, ER), step(.05, ER), step(.12, ER, y=.19, lift=.02, pitch=8), step(.18, ER, y=.205), step(.32, ER, y=.205), step(.38, ER, y=.17, lift=.015, pitch=6), step(.44, ER)], cut=False)
swing("escudo_aparar_alto", .55, COVER, [
    (.07, e(y=.030, z=-.150, hip=-34, chest=8, lean=17, tip=-2, laz=-20, lel=20, lext=.72, raz=52, rel=-58, heel=8, nod=10, faz=6, fel=34)),
    (.15, e(y=.040, z=-.172, hip=-35, chest=8, lean=19, tip=-2, laz=-20, lel=16, lext=.68, raz=54, rel=-58, heel=8, nod=12, faz=6, fel=38)),
    (.34, e(y=.012, z=-.100, hip=-32, chest=6, lean=12, laz=-22, lel=-12, lext=.69, nod=4, fel=10))], left=[step(0, EL), step(.55, EL)], right=[step(0, ER), step(.55, ER)], cut=False)
# Andar e correr: as pernas de todos (as mesmas passadas), com o escudo na frente do corpo e a espada baixa.
def low_guard(p, c): _, a = p.world("clavicula.r"); a = a + p.world("chest")[0] @ (REST["upperarm.r"] - REST["clavicula.r"]); reach_hand(p, "r", a + polar(46 - 10 * c, -58 + 5 * c) * ARM_ * .74, [(None, polar(22, -16 + 5 * c), 2.4)])
def carried(of, laz, lel, lext, faz, fel, wave_):
    def at(t):
        p = of(t); _, a = p.world("clavicula.l"); a = a + p.world("chest")[0] @ (REST["upperarm.l"] - REST["clavicula.l"]); c = math.cos(TAU * (t - .05)); b = math.cos(2 * TAU * (t - .12)); low_guard(p, -math.cos(TAU * (t - .07)) * wave_ / 9)
        brace(p, a + polar(laz + wave_ * c, lel + wave_ * .35 * b, "l") * ARM_ * lext, polar(faz + wave_ * .6 * c, fel, "l")); return p
    return at
bake("escudo_andar", .84, Gait(carried(lambda t: walk(t, True), -16, -28, .68, 20, 2, 5), **STEPS)); bake("escudo_correr", .60, Gait(carried(lambda t: run(t, True), -10, -24, .70, 24, 4, 7), **PACES))
