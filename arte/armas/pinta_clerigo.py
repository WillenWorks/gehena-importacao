"""Pintura das armas do Clerigo, no fim da metade de baixo do quadro. Rodado por pinta.py, por ultimo.
Cetro: oliveira clara e polida, couro escuro, bronze quente e pedra cor de mel. Martelo: o mesmo cabo, ferro de forja quase preto, cintas de bronze."""
def rodder(at): return lambda x, z: ((at[0] + z * SCEPTER_PPC) * UP, (at[1] + x * SCEPTER_PPC) * UP)
def line2(at, pts, c, wide): d.line([at(*p) for p in pts], fill=c, width=max(1, round(wide * SCEPTER_PPC * UP)), joint="curve")
def fill2(at, x0, x1, z0, z1, c): (a, b), (e, g) = at(x0, z0), at(x1, z1); d.rectangle([a, b, e, g], fill=c)
def olive(at, z0, z1, wide):
    fill2(at, -wide, wide, z0, z1, (168, 136, 102))
    for _ in range(int((z1 - z0) * 8)):                          # veios da oliveira: ondas escuras sobre mel
        x, z, l = random.uniform(-wide, wide), random.uniform(z0, z1), random.uniform(3, 11); q = random.uniform(-.3, .3); line2(at, [(x, z), (x + q, min(z + l * .35, z1)), (x - q * .6, min(z + l * .7, z1)), (x + q * .4, min(z + l, z1))], (*random.choice([(194, 164, 128), (126, 94, 68), (182, 148, 112), (104, 76, 56), (206, 178, 142)]), random.randint(60, 150)), random.uniform(.05, .20))
    for _ in range(5): x, z = random.uniform(-.8, .8), random.uniform(z0 + 3, z1 - 3); (a, b), (e, g) = at(x - .35, z - .7), at(x + .35, z + .7); d.ellipse([a, b, e, g], fill=(86, 58, 40, 200))
def strap(at, z0, z1, wide, base=(82, 54, 44)):
    fill2(at, -wide, wide, z0, z1, base); z = z0 - 2
    while z < z1: line2(at, [(-wide, max(z, z0)), (wide, min(max(z + 1.4, z0), z1))], (42, 27, 25, 240), .15); line2(at, [(-wide, max(z + .45, z0)), (wide, min(max(z + 1.85, z0), z1))], (120, 84, 64, 150), .26); z += 1.2
def brass(at, z0, z1, wide):
    fill2(at, -wide, wide, z0, z1, (146, 112, 62))
    for _ in range(int((z1 - z0) * wide * 7)): x, z = random.uniform(-wide, wide), random.uniform(z0, z1); line2(at, [(x, z), (x + random.uniform(-.1, .1), min(z + random.uniform(.3, 1.6), z1))], (*random.choice([(186, 150, 92), (104, 78, 46), (112, 110, 80), (166, 130, 76)]), random.randint(60, 140)), random.uniform(.05, .22))
    for z in (z0, z1): line2(at, [(-wide, z), (wide, z)], (46, 32, 26, 235), .14)
R = rodder(SCEPTER_AT); olive(R, -13, 30, 3.8); strap(R, -11.4, 7.0, 3.8); brass(R, -17, -11.4, 3.8); brass(R, 6.8, 8.0, 3.8); brass(R, 29.4, 54, 3.8)
line2(R, [(-3.8, 15.4), (3.8, 15.4)], (60, 42, 30, 200), .22); line2(R, [(-3.8, 24.2), (3.8, 24.2)], (60, 42, 30, 200), .22)
# pedra cor de mel: funda embaixo, acesa no meio
cx, cy = HONEY_AT; H_ = lambda x, z: ((cx + x * 14) * UP, (cy - z * 12) * UP); (a, b), (c, e) = H_(-4.6, 6), H_(4.6, -6); d.rectangle([a, b, c, e], fill=(214, 152, 68))
for _ in range(260): x, z = random.uniform(-4.4, 4.4), random.uniform(-5.8, 5); d.line([H_(x, z), H_(x + random.uniform(-.7, .7), z + random.uniform(.4, 2))], fill=(*random.choice([(240, 194, 110), (176, 110, 44), (250, 220, 150), (200, 134, 56)]), random.randint(50, 130)), width=random.randint(3, 14))
for k in range(4): x = -2 + k * 1.3; d.line([H_(x, -4), H_(x + .5, -.6), H_(x + .1, 1.6), H_(x + .7, 4)], fill=(255, 240, 200, 180), width=random.randint(3, 8), joint="curve")
# martelo: cabo
M = rodder(MAUL_AT); olive(M, -14.4, 45, 2.6); strap(M, -10, 7.4, 2.6, (70, 46, 39)); brass(M, -14.6, -11.6, 2.6); fill2(M, -2.6, 2.6, 42.2, 45, (92, 66, 44))
# martelo: lado da cabeca e face que bate
def iron(at, w, h, n, base):
    I = lambda x, z: ((at[0] + x * HEAD_PPC) * UP, (at[1] - z * HEAD_PPC) * UP); (a, b), (c, e) = I(-w, h), I(w, -h); d.rectangle([a, b, c, e], fill=base)
    for _ in range(n): x, z = random.uniform(-w, w), random.uniform(-h, h); r = random.uniform(.15, .75); (a, b), (c, e) = I(x - r, z + r * .8), I(x + r, z - r * .8); d.ellipse([a, b, c, e], fill=(*random.choice([(132, 134, 140), (80, 82, 89), (116, 115, 118), (148, 149, 152)]), random.randint(25, 80)))      # marcas da forja
    return I
I = iron(HEAD_AT, 9.6, 5.2, 520, (104, 106, 113))
for sg in (1, -1):
    x0, x1 = sorted((sg * 4.55, sg * 6.35)); (a, b), (c, e) = I(x0, 5.2), I(x1, -5.2); d.rectangle([a, b, c, e], fill=(142, 108, 60))
    for _ in range(90): x, z = random.uniform(x0, x1 - .1), random.uniform(-5, 5); d.line([I(x, z), I(x + random.uniform(-.1, .1), z + random.uniform(.3, 1.4))], fill=(*random.choice([(182, 146, 88), (100, 74, 44), (110, 108, 78)]), random.randint(60, 140)), width=random.randint(3, 11))
    for x in (x0, x1): d.line([I(x, -5.2), I(x, 5.2)], fill=(38, 30, 28, 240), width=round(.16 * HEAD_PPC * UP))
    for z in (-2.7, 0, 2.7): q = .34; (a, b), (c, e) = I(sg * 5.45 - q, z + q), I(sg * 5.45 + q, z - q); d.ellipse([a, b, c, e], fill=(196, 162, 106), outline=(44, 31, 24), width=round(1.1 * UP))
    d.polygon([I(sg * 8.0, 5.2), I(sg * 9.6, 5.2), I(sg * 9.6, -5.2), I(sg * 8.0, -5.2)], fill=(172, 175, 178, 225))      # beirada gasta de tanto bater
for _ in range(9): x, z = random.uniform(-3.4, 3.4), random.uniform(-3, 3); d.line([I(x, z), I(x + random.uniform(.5, 1.6), z + random.uniform(-.9, .9))], fill=(132, 134, 136, 170), width=random.randint(3, 6))
F = iron(FACE_AT, 4.6, 5.0, 200, (152, 155, 158))
for _ in range(26): x, z = random.uniform(-3.4, 3.4), random.uniform(-3.6, 3.6); a = random.uniform(0, 6.28); l = random.uniform(.4, 1.8); d.line([F(x, z), F(x + l * math.cos(a), z + l * math.sin(a))], fill=(*random.choice([(76, 77, 82), (168, 170, 170)]), 170), width=random.randint(3, 7))
# capuz de couro do cetro
(cx, top), rows = SHEATH_AT["cetro"], SHEATH["cetro"]; a0, a1 = rows[0][0], rows[-1][0]; T = lambda x, z: ((cx + x * SPPC) * UP, (top + (z - a0) * SPPC) * UP); hide(cx - 7 * SPPC, top - 2, cx + 7 * SPPC, min(top + (a1 - a0) * SPPC, 2047), (82, 54, 43))
for z, w in ((a0 + .4, .8), (a0 + 3.2, .5)): (a, b), (c, e) = T(-7, z - w), T(7, z + w); d.rectangle([a, b, c, e], fill=(56, 36, 31))
for x in (-3.2, 0, 3.2):
    for i in range(14): z = a0 + 4.6 + i * 1.3; d.line([T(x - .25, z), T(x + .25, z + .7)], fill=(182, 146, 102, 230), width=round(1.4 * UP))
