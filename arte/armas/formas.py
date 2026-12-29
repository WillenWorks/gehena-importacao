"""Medidas das armas, em centimetros: z ao longo da arma (0 = meio da mao, + = ponta), x para o fio. Cabo sempre com a mesma grossura (pega.py)."""
ATLAS, TALL = 1024, 2048                                        # largura e altura da pintura, em pontos (a metade de baixo e do Mago em diante)
BASE_Y = {"faca": 300, "espada": 412, "gladio": 490, "punhal": 805, "machado": 722, "montante": 932, "mateira": 609}; MID_X = {"faca": 110, "espada": 330, "gladio": 960, "punhal": 592, "machado": 146, "montante": 186, "mateira": 112}
LYING = {"punhal", "machado", "montante", "mateira"}                     # deitadas na pintura: o comprimento corre para a direita
def dense(rows, n=60):
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(rows) - 1); k = min(int(f), len(rows) - 2); t = f - k; p = [rows[max(k - 1, 0)], rows[k], rows[k + 1], rows[min(k + 2, len(rows) - 1)]]
        out.append([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(*p)])
    return out
# (z, costas x, fio x, meia espessura). Faca de trabalho: costas quase retas, barriga larga, ponta caida.
KNIFE = {"blade": [(7.0, -1.45, 1.60, .34), (8.8, -1.55, 2.35, .34), (12, -1.60, 2.60, .33), (17, -1.62, 2.72, .31), (22, -1.50, 2.55, .28), (26, -1.10, 1.95, .22), (28.8, -.42, .98, .14), (30.2, .16, .30, .05)]}
# Espada curta em folha: estreita perto da guarda, larga no terco final, com nervura no meio.
SWORD = {"blade": [(7.6, -2.45, 2.45, .52), (12, -2.25, 2.25, .52), (19, -2.05, 2.05, .50), (27, -2.35, 2.35, .47), (34, -2.85, 2.85, .43), (40, -2.65, 2.65, .37), (45, -1.70, 1.70, .27), (48.6, -.65, .65, .15), (50, -.10, .10, .05)]}
# Espada curta do Espadachim: aco cuidado, laterais quase retas, canal no meio e ponta longa, feita para estocar.
GLADIUS = {"blade": [(7.4, -2.75, 2.75, .55), (10, -2.60, 2.60, .55), (18, -2.35, 2.35, .53), (27, -2.30, 2.30, .50), (36, -2.50, 2.50, .46), (42, -2.35, 2.35, .41), (48, -1.55, 1.55, .33), (53, -.62, .62, .20), (55.4, -.08, .08, .05)]}
# Faca do Espadachim: punhal de dois gumes. Espada de duas maos: a esquerda segura 12,5 cm abaixo da direita.
DAGGER = {"blade": [(7.4, -1.85, 1.85, .45), (10, -1.80, 1.80, .45), (16, -1.62, 1.62, .42), (22, -1.35, 1.35, .36), (27, -.85, .85, .26), (30, -.38, .38, .14), (31.4, -.06, .06, .05)]}
GREAT = {"blade": [(7.8, -3.20, 3.20, .62), (12, -3.05, 3.05, .62), (30, -2.80, 2.80, .58), (50, -2.55, 2.55, .52), (68, -2.30, 2.30, .46), (78, -1.95, 1.95, .38), (84, -1.05, 1.05, .25), (87.5, -.10, .10, .06)]}; SECOND_HAND = -12.5
# Machado: (x para o fio, z de baixo, z de cima, meia espessura), do olho ate o fio; a barba desce para o lado da mao.
AXE = [(-3.0, 31.0, 35.6, 1.35), (-1.6, 30.6, 36.2, 1.75), (1.4, 30.8, 36.0, 1.75), (3.2, 30.4, 35.9, 1.15), (6.0, 28.4, 36.6, .75), (8.6, 25.6, 37.9, .50), (10.6, 23.6, 39.2, .28), (11.5, 23.0, 39.8, .05)]
# Vembrassa: couro duro com tres laminas de bronze. Do cotovelo ao punho, na pose de repouso (metros); lugar na pintura.
BRACER = (.468, .604); BRACER_AT = (492, 632, 744, 748)
# Escudo redondo, em centimetros a partir do centro. (raio, altura para fora): frente do aro ate o meio do umbo; e as costas.
SHIELD_R = 23.0; SHIELD_FRONT = [(23.0, .1), (23.2, .8), (22.7, 1.5), (21.3, 1.75), (20.9, 1.35), (17, 2.35), (12.5, 3.15), (8.0, 3.65), (7.7, 4.05), (6.3, 4.15), (5.8, 4.7), (4.6, 6.2), (2.6, 7.25), (0, 7.6)]; SHIELD_BACK = [(22.6, -.3), (21.0, .15), (12, 1.5), (5.5, 2.1), (0, 2.2)]
SHIELD_AT, SHIELD_BACK_AT, BACK_PPC = (712, 200), (616, 506), 4.2
# Bainhas e cinto, na faixa direita da pintura, 7 pontos por centimetro. (z, meia largura, meia espessura)
SHEATH = {"faca": [(7.0, 2.75, 1.05), (7.3, 3.05, 1.25), (9, 3.0, 1.2), (16, 3.05, 1.15), (23, 2.85, 1.05), (28, 2.15, .9), (31, 1.2, .72), (32, .55, .5)],
    "punhal": [(8.0, 2.45, 1.15), (8.3, 2.75, 1.35), (10, 2.62, 1.28), (18, 2.40, 1.18), (25, 2.0, 1.02), (30, 1.25, .82), (32.6, .7, .6), (33.4, .4, .4)],
    "montante": [(56, 3.58, 1.42), (56.4, 3.88, 1.62), (59, 3.68, 1.50), (64, 3.55, 1.42), (70, 3.35, 1.30), (80, 2.75, 1.15), (87, 1.45, .9), (89, .6, .55)],
    "gladio": [(8.0, 3.35, 1.3), (8.3, 3.65, 1.5), (10.5, 3.5, 1.42), (24, 3.15, 1.3), (36, 3.2, 1.22), (45, 2.85, 1.1), (52, 1.8, .92), (56.2, 1.0, .8), (57.4, .55, .5)],
    "espada": [(8.2, 3.15, 1.25), (8.5, 3.5, 1.45), (10.5, 3.4, 1.4), (22, 3.35, 1.35), (34, 3.35, 1.25), (42, 2.95, 1.1), (47.5, 1.95, .95), (51, 1.05, .8), (52, .6, .55)]}
SHEATH_AT = {"faca": (448, 334), "espada": (448, 6), "gladio": (800, 412), "punhal": (870, 606), "montante": (962, 604)}; SPPC = 7.0; BELT_X, BELT_W, BELT_PPC = 495, 4.0, 5.0      # onde cada bainha comeca na pintura
for w in (KNIFE, SWORD, GLADIUS, DAGGER, GREAT): w["dense"] = dense(w["blade"])
# Cajado do Mago: raiz escura que cresceu em volta de uma pedra clara. (z, desvio x, desvio y, meia grossura). Reto e com a grossura da mao entre -66 e 34, por onde as maos correm.
STAFF_END, STAFF_TOP = -80.0, 97.0; STAFF_STONE = (84.5, 4.7, 6.6)      # ponta de bronze, alto; a pedra: altura, meia largura, meia altura
STAFF = [(-74, .5, -.2, 1.55), (-70, .5, .1, 1.45), (-66, .2, .1, 1.33), (-63, .02, 0, 1.26), (-40, 0, 0, 1.25), (0, 0, 0, 1.25), (32, 0, 0, 1.30), (39, .35, .10, 1.62), (45, .95, .05, 2.35), (50, .85, -.30, 1.95), (57, -.15, -.45, 2.10), (63, -.95, -.10, 2.85), (68, -.70, .20, 3.35), (73, -.10, .10, 3.95), (77, 0, 0, 3.4)]
# Raizes que abracam a pedra: angulo onde nasce, volta que da subindo, meia grossura no pe e na ponta, ate que altura vai
ROOTS = [(20, 115, 2.15, .75, 97.5), (140, 100, 1.95, .70, 93.0), (255, 130, 2.30, .80, 99.5)]
STAFF_AT, STAFF_CUT, STONE_AT = (40, 1096, 1236), 3.0, (930, 1110)      # na pintura: x onde comeca, altura da metade de baixo e da de cima; onde as metades se separam; centro da pedra
# Varinha do Mago: a mesma raiz escura do cajado, fina e um pouco torta, com uma lasca da mesma pedra presa na ponta. (z, desvio x, desvio y, meia grossura)
WAND = [(-9.6, .25, 0, .75), (-8.9, .30, 0, 1.45), (-7.7, .15, .05, 1.62), (-6.4, 0, 0, 1.30), (-4, 0, 0, 1.18), (0, 0, 0, 1.26), (4, 0, 0, 1.16), (6.6, 0, 0, 1.12), (10, .10, .05, 1.02), (15, .42, .12, 1.12), (18, .40, 0, .88), (24, -.15, -.15, .80), (28, -.35, 0, .92), (32, -.12, .08, .78), (35, 0, 0, .92), (36.4, 0, 0, .60)]
WAND_STONE = (38.0, .95, 2.6); WAND_TIP = 40.6                  # a lasca: altura, meia largura, meia altura; a ponta, de onde sai a seta
WAND_AT, WAND_PPC = (70, 1372), 16.0                            # na pintura: x onde z = 0 fica 10 cm adiante, altura do meio; pontos por centimetro
SHEATH["varinha"] = [(7.6, 1.75, 1.55), (7.9, 2.05, 1.85), (9.6, 1.95, 1.75), (18, 1.85, 1.65), (30, 1.65, 1.45), (39, 1.45, 1.3), (42.0, 1.05, 1.0), (43.0, .5, .5)]; SHEATH_AT["varinha"] = (60, 1450)
# Adaga do Mago: lamina de dois gumes, estreita na base e larga no meio, com a mesma pedra no botao do cabo. Desenhada com a ponta para +z; make() vira, porque ele a segura com a ponta para baixo.
RITE = {"blade": [(6.9, -1.30, 1.30, .46), (9, -1.12, 1.12, .46), (13, -1.38, 1.38, .44), (18, -1.72, 1.72, .40), (22.5, -1.45, 1.45, .32), (26.5, -.72, .72, .20), (29, -.06, .06, .05)]}; RITE["dense"] = dense(RITE["blade"])
RITE_AT, RITE_PPC, RITE_STONE = (130, 1545), 16.0, (-9.6, 1.25, 1.55)      # na pintura: x onde z = -12 cai, altura do meio; a pedra: altura, meia largura, meia altura
SHEATH["adaga"] = [(7.2, 2.05, 1.0), (7.5, 2.35, 1.2), (9.2, 2.2, 1.12), (18, 2.15, 1.05), (24, 1.7, .95), (28.6, .9, .7), (30.4, .5, .5)]; SHEATH_AT["adaga"] = (60, 1760)
# Cetro do Clerigo: cajado de uma mao, em madeira clara de oliveira, com uma lanterna de bronze na ponta e uma pedra cor de mel dentro. (z, meia grossura)
SCEPTER = [(-15.6, .9), (-15.2, 1.75), (-13.9, 2.05), (-12.6, 1.65), (-11.8, 1.22), (-8, 1.24), (-3, 1.18), (0, 1.26), (5, 1.18), (7.6, 1.22), (12, 1.16), (20, 1.08), (27, 1.12), (30.4, 1.30)]
SCEPTER_STONE, SCEPTER_TIP = (40.0, 3.4, 5.2), 52.5             # a pedra: altura, meia largura, meia altura; a ponta, de onde sai a seta
SCEPTER_AT, SCEPTER_PPC, HONEY_AT = (290, 1700), 10.0, (950, 1700)      # na pintura: x onde z = 0 cai, altura do meio; pontos por centimetro; centro da pedra
SHEATH["cetro"] = [(29.6, 1.7, 1.7), (30.0, 2.1, 2.1), (32.4, 3.9, 3.8), (35.6, 5.9, 5.7), (39.8, 6.5, 6.3), (44.5, 5.7, 5.5), (49.0, 3.4, 3.3), (53.2, 1.7, 1.7), (54.6, .6, .6)]; SHEATH_AT["cetro"] = (930, 1800)
# Martelo do Clerigo: cabo de oliveira com couro na mao, cabeca de ferro com duas cintas de bronze. HEAD: (x, meia altura, meia espessura), de uma face a outra; bate com a face, que olha para o lado do fio.
HEAD_Z, HEAD = 37.6, [(-8.8, 3.2, 2.8), (-8.3, 3.9, 3.5), (-6.5, 4.0, 3.6), (-6.2, 4.45, 4.0), (-4.7, 4.45, 4.0), (-4.4, 3.8, 3.4), (-2.4, 3.9, 3.4), (0, 4.2, 3.6), (2.4, 3.9, 3.4), (4.4, 3.8, 3.4), (4.7, 4.45, 4.0), (6.2, 4.45, 4.0), (6.5, 4.0, 3.6), (8.3, 3.9, 3.5), (8.8, 3.2, 2.8)]
MAUL_AT, HEAD_AT, FACE_AT, HEAD_PPC = (290, 1800), (300, 1930), (520, 1930), 14.0      # cabo (x onde z = 0), lado da cabeca, face que bate
# Faca de mateiro do Arqueiro: um gume so, barriga larga, costas que caem no fim; cabo de chifre claro. z ate 27: ferramenta antes de ser arma.
HUNTER = {"blade": [(6.6, -1.30, 1.25, .36), (7.6, -1.34, 1.30, .36), (8.6, -1.36, 1.95, .36), (12, -1.38, 2.15, .35), (17, -1.36, 2.32, .32), (21, -1.20, 2.15, .28), (24, -.66, 1.55, .20), (26, .02, .86, .12), (27, .40, .46, .05)]}; HUNTER["dense"] = dense(HUNTER["blade"])
SHEATH["mateira"] = [(6.9, 2.25, 1.0), (7.2, 2.55, 1.2), (9, 2.5, 1.15), (16, 2.6, 1.08), (22, 2.2, .98), (26.5, 1.2, .75), (28.6, .5, .5)]; SHEATH_AT["mateira"] = (410, 522)
# Arco do Arqueiro, em centimetros: z ao longo dele, x para o alvo. Metade de cima; a de baixo e igual. (z, x, meia largura, meia grossura)
BOW = [(0, 0, 1.14, 1.27), (4.5, 0, 1.12, 1.22), (7, .10, 1.20, 1.25), (9, .25, 1.45, 1.05), (13, .20, 1.72, .78), (20, -1.0, 1.70, .66), (28, -3.6, 1.55, .60), (36, -7.2, 1.36, .54), (43, -11.0, 1.12, .50), (49, -14.0, .86, .46), (53, -15.3, .70, .44), (56, -15.0, .60, .42), (58.4, -13.4, .42, .34)]
BRACE, DRAW, NOCK_Z, REST_Y = 15.4, 54.0, 4.6, 1.55           # corda em repouso atras da mao; quanto ainda puxa; altura e lado por onde a flecha passa
STRING_Z, FLEX = 53.6, 28.0                                    # onde a corda prende; quantos graus a ponta gira com a corda toda puxada
ARROW = 72.0                                                   # do encaixe a ponta
BOW_AT, BOW_PPC, SHAFT_AT = (20, 545), 5.4, (20, 664)          # na pintura: comeco e meio da faixa do arco (as duas metades usam a mesma) e da flecha
QUIVER = [(0, 5.0, 3.7), (-.8, 5.3, 4.0), (-2.6, 5.2, 3.9), (-3.2, 4.8, 3.55), (-14, 4.6, 3.4), (-26, 4.2, 3.1), (-34, 3.8, 2.8), (-34.6, 4.05, 3.0), (-37, 4.0, 2.95), (-37.6, 3.2, 2.3)]      # (z, meia largura, meia grossura), da boca para o fundo
QUIVER_BOX, CORD_AT = (604, 1856, 866, 1996), (650, 2020)      # aljava: a volta dela na horizontal, a altura na vertical; barbante da corda
