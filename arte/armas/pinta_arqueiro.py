"""Pintura do Arqueiro, nos espacos que sobraram do quadro. Rodado por pinta.py, por ultimo: nada do que ja existia muda.
Arco de teixo: cerne escuro e avermelhado, alburno claro nas costas; couro verde-musgo na mao; flechas de freixo com pena ferrugem; faca de aco limpo e cabo de chifre."""
MOSS, MOSS_D, MOSS_L = (66, 70, 50), (38, 42, 32), (98, 102, 72)
steel("mateira", HUNTER, False, 0)      # primeiro: o fundo do aco e largo e passa por baixo das outras faixas
def strip(at, ppc): return lambda a, z: ((at[0] + z * ppc) * UP, (at[1] + a * ppc) * UP)
def bar(at, a0, a1, z0, z1, c): (a, b), (e, g) = at(a0, z0), at(a1, z1); d.rectangle([a, b, e, g], fill=c)
def hair(at, a0, a1, z0, z1, n, colors, lo, hi, long_=(2, 9), ppc=BOW_PPC):
    for _ in range(n): a, z = random.uniform(a0, a1), random.uniform(z0, z1); q = random.uniform(-.12, .12); d.line([at(a, z), at(a + q, min(z + random.uniform(*long_), z1))], fill=(*random.choice(colors), random.randint(60, 150)), width=max(1, round(random.uniform(lo, hi) * ppc * UP)))
B_ = strip(BOW_AT, BOW_PPC); bar(B_, -3.7, 3.7, 0, 58.6, (98, 56, 40)); hair(B_, -3.6, 3.6, 7, 58, 420, [(126, 76, 52), (70, 38, 30), (112, 64, 44), (58, 32, 28), (146, 92, 62)], .04, .20)
bar(B_, 1.15, 3.7, 8.4, 56, (172, 132, 88)); hair(B_, 1.2, 3.6, 8.6, 55.6, 150, [(196, 158, 110), (142, 104, 68), (182, 140, 94)], .05, .18); d.line([B_(1.15, z) for z in range(9, 57)], fill=(60, 34, 28, 200), width=round(.14 * BOW_PPC * UP))      # o claro do alburno olha para o alvo
bar(B_, -3.7, 3.7, 0, 7.0, MOSS); z = -2.0
while z < 7: d.line([B_(-3.7, max(z, 0)), B_(3.7, min(max(z + 1.7, 0), 7))], fill=(*MOSS_D, 240), width=round(.20 * BOW_PPC * UP)); d.line([B_(-3.7, max(z + .5, 0)), B_(3.7, min(max(z + 2.2, 0), 7))], fill=(*MOSS_L, 130), width=round(.30 * BOW_PPC * UP)); z += 1.3
for a_, b_, c in ((6.7, 8.2, (150, 116, 64)), (27.4, 29.0, MOSS), (51.8, 53.0, (196, 178, 140)), (55.6, 58.6, (214, 198, 164))):      # anel de bronze, amarras, ponta de chifre
    bar(B_, -3.7, 3.7, a_, b_, c)
    for z in (a_, b_): d.line([B_(-3.7, z), B_(3.7, z)], fill=(40, 28, 24, 225), width=round(.16 * BOW_PPC * UP))
# flecha: ponta de ferro, haste de freixo, pena
S_ = strip(SHAFT_AT, BOW_PPC); bar(S_, -2.5, 2.5, 0, 58, (178, 146, 104)); hair(S_, -2.4, 2.4, 1, 52, 150, [(202, 172, 128), (146, 112, 76), (190, 156, 112)], .05, .18)
bar(S_, -2.5, 2.5, 0, 1.6, (66, 44, 36)); bar(S_, -2.5, 2.5, 51.4, 58, (128, 132, 138)); hair(S_, -2.4, 2.4, 51.6, 57.6, 60, [(178, 182, 184), (92, 95, 102)], .05, .2, (1, 3)); bar(S_, -2.5, 2.5, 50.4, 51.8, (74, 50, 40))
bar(S_, .75, 2.5, 1.8, 12.2, (150, 62, 42)); hair(S_, .8, 2.4, 1.9, 11, 90, [(182, 86, 56), (112, 42, 32), (166, 74, 48)], .05, .16, (.6, 1.6)); bar(S_, .75, 2.5, 8.6, 9.7, (214, 200, 170)); d.line([S_(.75, 1.8), S_(.75, 12.2)], fill=(52, 28, 24, 230), width=round(.2 * BOW_PPC * UP))
# faca de mateiro
bar(lambda x, z: px("mateira", x, z), -3.4, 3.4, -10.4, 5.6, (186, 164, 126))
for _ in range(150): x, z = random.uniform(-3, 3), random.uniform(-10, 5); stroke("mateira", [(x, z), (x + random.uniform(-.2, .2), min(z + random.uniform(.6, 3), 5.4))], (*random.choice([(208, 190, 154), (146, 120, 86), (122, 96, 68), (196, 176, 138)]), random.randint(50, 130)), random.uniform(.05, .22))
bar(lambda x, z: px("mateira", x, z), -3.4, 3.4, -10.4, -7.4, (116, 88, 62)); bar(lambda x, z: px("mateira", x, z), -3.4, 3.4, -2.6, 3.4, MOSS); z = -4
while z < 3.4: stroke("mateira", [(-3.2, max(z, -2.6)), (3.2, min(max(z + 1.2, -2.6), 3.4))], (*MOSS_D, 240), .14); stroke("mateira", [(-3.2, max(z + .4, -2.6)), (3.2, min(max(z + 1.6, -2.6), 3.4))], (*MOSS_L, 140), .20); z += 1.0
bronze("mateira", -3.4, 3.4, 5.4, 6.7)
def moss(x0, y0, x1, y1):
    d.rectangle([v * UP for v in (x0, y0, x1, y1)], fill=MOSS)
    for _ in range(int((x1 - x0) * (y1 - y0) / 30)): x, y = random.uniform(x0, x1), random.uniform(y0, y1); d.line([x * UP, y * UP, min(max(x + random.uniform(-2, 2), x0), x1) * UP, min(y + random.uniform(4, 15), y1) * UP], fill=(*random.choice([(84, 88, 62), (50, 54, 40), (76, 76, 52), (92, 84, 58)]), random.randint(40, 100)), width=round(random.uniform(.6, 2.6) * UP))
(cx, top), rows = SHEATH_AT["mateira"], SHEATH["mateira"]; z0, z1 = rows[0][0], rows[-1][0]; at_ = lambda x, z: ((cx + x * SPPC) * UP, (top + (z - z0) * SPPC) * UP); moss(cx - 26, top, cx + 26, top + (z1 - z0) * SPPC)
for i in range(13): z = z0 + 3 + i * 1.25; d.line([at_(1.7, z), at_(2.1, z + .7)], fill=(190, 160, 112, 235), width=round(1.4 * UP))
for za, zb in ((z0 - .2, z0 + 1.7), (z1 - 3.4, z1 + .2)): (a, b), (c, e) = at_(-3.6, za), at_(3.6, zb); d.rectangle([a, b, c, e], fill=(96, 62, 45)); [d.line([a, y, c, y], fill=(42, 30, 26, 220), width=round(1.2 * UP)) for y in (b, e)]
# aljava: couro verde, boca e fundo de couro marrom, um cervo so sugerido por tres riscos
x0, y0, x1, y1 = QUIVER_BOX; moss(x0, y0, x1, y1); tall = (y1 - y0) / 38; w_ = x1 - x0
for a_, b_ in ((0, 3.2), (33.8, 38)): hide(x0, y0 + a_ * tall, x1, min(y0 + b_ * tall, y1), (98, 64, 46)); [d.line([x0 * UP, y * UP, x1 * UP, y * UP], fill=(42, 30, 26, 230), width=round(1.4 * UP)) for y in (y0 + a_ * tall, min(y0 + b_ * tall, y1))]
for i in range(24): x = x0 + (i + .5) * w_ / 24; d.line([x * UP, (y0 + 4.0 * tall) * UP, (x + 3) * UP, (y0 + 4.9 * tall) * UP], fill=(190, 160, 112, 230), width=round(1.5 * UP))
for k in range(3): cy = y0 + (13 + 4.2 * k) * tall; d.line([(x * UP, (cy + 3.2 * math.sin((x - x0) / w_ * 2 * math.pi * 6)) * UP) for x in range(x0, x1 + 1, 2)], fill=(168, 96, 58, 215), width=round((2.0 - .4 * k) * UP), joint="curve")
cx, cy = CORD_AT; d.rectangle([(cx - 44) * UP, (cy - 14) * UP, (cx + 44) * UP, (cy + 14) * UP], fill=(204, 192, 160))
for i in range(30): x = cx - 44 + i * 3; d.line([x * UP, (cy + 14) * UP, (x + 5) * UP, (cy - 14) * UP], fill=(146, 128, 94, 210), width=round(1.1 * UP))
