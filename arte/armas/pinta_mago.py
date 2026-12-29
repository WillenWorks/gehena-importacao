"""Pintura das armas do Mago, na metade de baixo do quadro. Rodado por pinta.py.
Cajado: raiz quase preta, com veios quentes nas dobras; couro onde as maos correm; bronze gasto na ponta que bate no chao; pedra leitosa."""
def rod(upper):
    """Desenha em centimetros: z ao longo do cajado, x para a largura."""
    z0, y0 = (STAFF_CUT, STAFF_AT[2]) if upper else (STAFF_END, STAFF_AT[1]); return lambda x, z: ((STAFF_AT[0] + (z - z0) * PPC) * UP, (y0 + x * PPC) * UP)
def mark(at, pts, c, wide): d.line([at(*p) for p in pts], fill=c, width=max(1, round(wide * PPC * UP)), joint="curve")
def block(at, x0, x1, z0, z1, c): (a, b), (e, g) = at(x0, z0), at(x1, z1); d.rectangle([a, b, e, g], fill=c)
for upper in (False, True):
    at = rod(upper); a, b = (STAFF_CUT - 4, 99) if upper else (STAFF_END - 2, STAFF_CUT + 5); wide = 7.2; block(at, -wide, wide, a, b, (66, 47, 40))
    for _ in range(620):                                        # veios torcidos, como em raiz seca
        x, z, l = random.uniform(-wide, wide), random.uniform(a, b), random.uniform(3, 13); q = random.uniform(-.5, .5); c = random.choice([(92, 66, 52), (46, 32, 30), (80, 58, 47), (54, 38, 34), (108, 78, 58)]); mark(at, [(x, z), (x + q * .6 + .14 * math.sin(z), z + l * .5), (x + q, z + l)], (*c, random.randint(60, 150)), random.uniform(.06, .30))
    for _ in range(26): x, z = random.uniform(-2.2, 2.2), random.uniform(a, b); mark(at, [(x, z), (x + random.uniform(-.2, .2), z + random.uniform(4, 12))], (28, 19, 20, 230), random.uniform(.10, .18))
    for z in ((45, 65) if upper else (-67,)):                 # nos da madeira
        for r, c in ((1.5, (44, 31, 29, 200)), (1.0, (96, 69, 53, 200)), (.55, (36, 25, 25, 240))): (p0, q0), (p1, q1) = at(.5 - r * .6, z - r), at(.5 + r * .6, z + r); d.ellipse([p0, q0, p1, q1], fill=c)
def wrap(at, z0, z1):
    block(at, -2.6, 2.6, z0, z1, (88, 50, 44)); z = z0 - 2
    while z < z1: mark(at, [(-2.6, max(z, z0)), (2.6, min(max(z + 1.5, z0), z1))], (44, 25, 26, 240), .20); mark(at, [(-2.6, max(z + .5, z0)), (2.6, min(max(z + 2.0, z0), z1))], (126, 78, 62, 150), .30); z += 1.5
    for z in (z0, z1): block(at, -2.6, 2.6, z - .55, z + .55, (140, 110, 64)); mark(at, [(-2.6, z - .55), (2.6, z - .55)], (46, 32, 26, 230), .12); mark(at, [(-2.6, z + .55), (2.6, z + .55)], (46, 32, 26, 230), .12); mark(at, [(-2.6, z - .1), (2.6, z - .1)], (192, 162, 104, 170), .16)
low, high = rod(False), rod(True); wrap(low, -58, -34); wrap(low, -16, 2.2)
block(low, -3, 3, STAFF_END - 1, STAFF_END + 8.6, (126, 97, 57))
for _ in range(150): x, z = random.uniform(-3, 3), random.uniform(STAFF_END, STAFF_END + 8.4); mark(low, [(x, z), (x + random.uniform(-.3, .3), z + random.uniform(.3, 1.4))], (*random.choice([(172, 140, 86), (92, 69, 43), (104, 104, 76), (148, 116, 68)]), random.randint(60, 130)), random.uniform(.08, .3))
for z in (STAFF_END + 6.6, STAFF_END + 8.5): mark(low, [(-3, z), (3, z)], (42, 30, 26, 235), .18)
mark(low, [(-3, STAFF_END + .9), (3, STAFF_END + .9)], (190, 160, 104, 180), .6)
# pedra: leitosa, fria nas beiradas, com um risco claro por dentro
sx, sy = STONE_AT; ST = lambda x, z: ((sx + x * PPC) * UP, (sy - z * PPC) * UP); (a, b), (c, e) = ST(-10, 10), ST(10, -10); d.rectangle([a, b, c, e], fill=(196, 216, 232))
for _ in range(240): x, z = random.uniform(-8, 8), random.uniform(-9, 8); d.line([ST(x, z), ST(x + random.uniform(-1.4, 1.4), z + random.uniform(.6, 3))], fill=(*random.choice([(226, 238, 246), (150, 180, 208), (242, 246, 248), (172, 198, 220)]), random.randint(50, 120)), width=random.randint(3, 16))
for k in range(5): x = -3 + k * 1.5; d.line([ST(x, -6), ST(x + .8, -1), ST(x + .2, 2.4), ST(x + 1.1, 6)], fill=(248, 250, 248, 190), width=random.randint(3, 8), joint="curve")

# varinha: a mesma raiz, em pontos maiores porque e pequena; punho de couro fino, anel e tampa de bronze
W_ = lambda x, z: ((WAND_AT[0] + (z + 10) * WAND_PPC) * UP, (WAND_AT[1] + x * WAND_PPC) * UP)
def line_(pts, c, wide): d.line([W_(*p) for p in pts], fill=c, width=max(1, round(wide * WAND_PPC * UP)), joint="curve")
def slab(x0, x1, z0, z1, c): (a, b), (c_, e) = W_(x0, z0), W_(x1, z1); d.rectangle([a, b, c_, e], fill=c)
slab(-2.9, 2.9, -11.5, 42, (72, 51, 43))
for _ in range(420):
    x, z, l = random.uniform(-2.9, 2.9), random.uniform(-11, 41), random.uniform(1.5, 7); q = random.uniform(-.35, .35); line_([(x, z), (x + q * .6, z + l * .5), (x + q, min(z + l, 41.8))], (*random.choice([(100, 72, 56), (46, 32, 30), (84, 60, 48), (54, 38, 34), (120, 88, 65)]), random.randint(70, 160)), random.uniform(.04, .16))
for _ in range(16): x, z = random.uniform(-1.6, 1.6), random.uniform(8, 30); line_([(x, z), (x + random.uniform(-.5, .5), z + random.uniform(3, 8))], (28, 19, 20, 230), random.uniform(.06, .11))
slab(-2.9, 2.9, -5.6, 5.4, (88, 50, 44)); z = -7
while z < 5.4: line_([(-2.6, max(z, -5.6)), (2.6, min(max(z + 1.0, -5.6), 5.4))], (44, 25, 26, 240), .12); line_([(-2.6, max(z + .35, -5.6)), (2.6, min(max(z + 1.35, -5.6), 5.4))], (128, 80, 63, 150), .20); z += .95
for a_, b_ in ((-9.9, -7.9), (-6.3, -5.4), (5.2, 6.9)):
    slab(-2.9, 2.9, a_, b_, (136, 106, 61))
    for _ in range(50): x, z = random.uniform(-2.8, 2.8), random.uniform(a_, b_); line_([(x, z), (x + random.uniform(.2, .8), z)], (*random.choice([(176, 144, 88), (94, 70, 43), (106, 106, 78)]), random.randint(60, 140)), random.uniform(.05, .16))
    for z in (a_, b_): line_([(-2.9, z), (2.9, z)], (42, 30, 26, 235), .12)
scabbard("varinha", lambda a, b: ((a - .2, a + 1.8), (a + 12, a + 13), (b - 5, b + .3)), (74, 45, 42))

# adaga: aco escuro com fio claro e um veio palido no meio; punho de couro, guarda e botao de bronze
W_ = lambda x, z: ((RITE_AT[0] + (z + 12) * RITE_PPC) * UP, (RITE_AT[1] + x * RITE_PPC) * UP)
slab(-3.2, 3.2, 6.4, 30, (112, 116, 122))
for _ in range(300): x, z = random.uniform(-3, 3), random.uniform(6.6, 27); line_([(x, z), (x + random.uniform(-.1, .1), z + random.uniform(1, 3))], (*random.choice([(136, 141, 146), (88, 91, 98), (122, 122, 124), (100, 98, 104)]), random.randint(40, 100)), random.uniform(.05, .22))
for sg, col in ((1, 2), (-1, 1)):
    rows = [(r[col], r[0]) for r in RITE["dense"]]; d.polygon([W_(x + sg * .5, z) for x, z in rows] + [W_(x - sg * (.34 + .06 * math.sin(z * 2.3)), z) for x, z in rows[::-1]], fill=(202, 206, 206)); line_([(x - sg * (.34 + .06 * math.sin(z * 2.3)), z) for x, z in rows], (70, 72, 80, 150), .07)
line_([(0, 7.2), (.03, 14), (-.03, 20), (0, 25.6)], (58, 60, 70, 235), .34); line_([(0, 7.6), (.03, 14), (-.03, 20), (0, 25)], (176, 200, 218, 235), .13)
slab(-3.2, 3.2, -8.2, 5.4, (74, 44, 46)); z = -9
while z < 5.4: line_([(-2.6, max(z, -8.2)), (2.6, min(max(z + 1.0, -8.2), 5.4))], (38, 22, 26, 240), .12); line_([(-2.6, max(z + .35, -8.2)), (2.6, min(max(z + 1.35, -8.2), 5.4))], (112, 70, 62, 150), .20); z += .95
for a_, b_ in ((-12, -6.9), (5.2, 6.9)):
    slab(-5.4 if b_ > 0 else -3.2, 5.4 if b_ > 0 else 3.2, a_, b_, (136, 106, 61))
    for _ in range(80): x, z = random.uniform(-5, 5) if b_ > 0 else random.uniform(-3, 3), random.uniform(a_, b_ - .1); line_([(x, z), (x + random.uniform(.2, .8), z)], (*random.choice([(176, 144, 88), (94, 70, 43), (106, 106, 78)]), random.randint(60, 140)), random.uniform(.05, .16))
scabbard("adaga", lambda a, b: ((a - .2, a + 1.8), (a + 9, a + 9.9), (b - 4.4, b + .3)), (66, 40, 42))
