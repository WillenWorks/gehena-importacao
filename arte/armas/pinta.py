"""Pintura das armas do Aprendiz: aco gasto, madeira e couro, em camadas, com linha queimada. 1024 x 1024, 8,4 pontos por centimetro."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UP = 4; PPC = 8.4; random.seed(7)
from formas import HUNTER, BOW_AT, BOW_PPC, SHAFT_AT, QUIVER_BOX, CORD_AT, SCEPTER_STONE, SCEPTER_AT, SCEPTER_PPC, HONEY_AT, MAUL_AT, HEAD_AT, FACE_AT, HEAD_PPC, ATLAS as N, TALL, WAND, WAND_AT, WAND_PPC, RITE, RITE_AT, RITE_PPC, STAFF_END, STAFF_STONE, STAFF_AT, STAFF_CUT, STONE_AT, LYING, DAGGER, GREAT, AXE, BRACER_AT, GLADIUS, SHIELD_R, SHIELD_AT, SHIELD_BACK_AT, BACK_PPC, KNIFE, SWORD, BASE_Y, MID_X, SHEATH, SHEATH_AT, SPPC, BELT_X, BELT_W, BELT_PPC
im = Image.new("RGB", (N * UP, TALL * UP), (92, 84, 78)); d = ImageDraw.Draw(im, "RGBA")
def px(w, x, z): return ((MID_X[w] + z * PPC) * UP, (BASE_Y[w] + x * PPC) * UP) if w in LYING else ((MID_X[w] + x * PPC) * UP, (BASE_Y[w] - z * PPC) * UP)
def poly(w, pts, c): d.polygon([px(w, *p) for p in pts], fill=c)
def stroke(w, pts, c, wide): d.line([px(w, *p) for p in pts], fill=c, width=max(1, round(wide * PPC * UP)), joint="curve")
def rough(a, b, k=.5): return a + (b - a) * random.random() ** k
def steel(w, s, two, rust=22):
    z0, z1 = s["blade"][0][0], s["blade"][-1][0]
    poly(w, [(-9, z0 - .3), (9, z0 - .3), (9, z1 + 1), (-9, z1 + 1)], (141, 145, 146))
    for _ in range(260):                                        # pinceladas ao longo da lamina
        z, x, l = random.uniform(z0, z1), random.uniform(-4, 4), random.uniform(2, 9); c = random.choice([(168, 172, 170), (118, 122, 126), (150, 150, 146), (128, 126, 124)]); stroke(w, [(x, z), (x + random.uniform(-.15, .15), z + l)], (*c, random.randint(30, 80)), random.uniform(.12, .55))
    for z, q in [(a[0], a) for a in s["blade"]]: pass
    rows = s["dense"]; edge = [(r[2], r[0]) for r in rows]; back = [(r[1], r[0]) for r in rows]
    for side in ([edge, back] if two else [edge]):              # fio afiado a mao: faixa clara, irregular
        sg = 1 if side is edge else -1; wide = .55 if two else .75
        poly(w, [(x + sg * .6, z) for x, z in side] + [(x - sg * (wide + .16 * math.sin(z * 1.7) + .08 * math.sin(z * 4.1)), z) for x, z in side[::-1]], (196, 197, 190, 235))
        stroke(w, [(x - sg * (wide + .16 * math.sin(z * 1.7) + .08 * math.sin(z * 4.1)), z) for x, z in side], (96, 96, 98, 120), .10)
        for _ in range(9): z = random.uniform(z0 + 2, z1 - 2); x = min(side, key=lambda p: abs(p[1] - z))[0]; stroke(w, [(x, z), (x - sg * random.uniform(.5, 1.1), z + random.uniform(-.5, .5))], (84, 80, 80, 150), .08)
    if not two:
        poly(w, [(r[1] - .5, r[0]) for r in rows] + [(r[1] + .85, r[0]) for r in rows[::-1]], (102, 103, 107, 210))      # costas da faca, mais escuras
    for _ in range(rust):                                       # manchas de ferrugem perto do cabo e nas costas
        z = z0 + rough(0, (z1 - z0) * .75, 2.2); x = random.uniform(-3, 1.5); r = random.uniform(.15, .7); a, b = px(w, x, z); q = r * PPC * UP; d.ellipse((a - q, b - q * 1.6, a + q, b + q * 1.6), fill=(118, 78, 52, random.randint(30, 75)))
def wood(w, z0, z1):
    poly(w, [(-4, z0), (4, z0), (4, z1), (-4, z1)], (112, 76, 50))
    for _ in range(120): x = random.uniform(-2.4, 2.4); z = random.uniform(z0, z1); c = random.choice([(140, 99, 66), (82, 53, 36), (126, 86, 56)]); stroke(w, [(x, z), (x + random.uniform(-.2, .2), z + 2), (x + random.uniform(-.3, .3), z + 5)], (*c, random.randint(60, 130)), random.uniform(.06, .22))
def leather(w, z0, z1):
    poly(w, [(-4, z0), (4, z0), (4, z1), (-4, z1)], (98, 62, 44)); z = z0 - 3
    while z < z1 + 1: stroke(w, [(-2.6, z), (2.6, z + 1.5)], (52, 31, 24, 230), .20); stroke(w, [(-2.6, z + .45), (2.6, z + 1.95)], (140, 96, 68, 150), .32); z += 1.45
def bronze(w, x0, x1, z0, z1):
    poly(w, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (134, 104, 60))
    for _ in range(90): x, z = random.uniform(x0, x1), random.uniform(z0, z1); c = random.choice([(168, 136, 82), (96, 72, 44), (104, 104, 74)]); stroke(w, [(x, z), (x + random.uniform(.3, 1.2), z + random.uniform(-.2, .2))], (*c, random.randint(50, 110)), random.uniform(.1, .3))
steel("faca", KNIFE, False); wood("faca", -10.5, 6.2); bronze("faca", -4, 4, 5.4, KNIFE["blade"][0][0])
for z in (-4.6, 3.4): a, b = px("faca", 0, z); q = .42 * PPC * UP; d.ellipse((a - q * 1.3, b - q * 1.3, a + q * 1.3, b + q * 1.3), fill=(48, 32, 26)); d.ellipse((a - q, b - q, a + q, b + q), fill=(150, 142, 126))
steel("espada", SWORD, True); leather("espada", -7.4, 6.3); bronze("espada", -7.5, 7.5, 5.6, 8.05); bronze("espada", -8, -2.75, 5.6, 11); bronze("espada", 2.75, 8, 5.6, 11); bronze("espada", -4, 4, -11.5, -7.2)
# bainhas de couro costurado, com boca e ponta de bronze; e o cinto
def hide(x0, y0, x1, y1, base):
    d.rectangle([v * UP for v in (x0, y0, x1, y1)], fill=base)
    for _ in range(int((x1 - x0) * (y1 - y0) / 34)): x, y = random.uniform(x0, x1), random.uniform(y0, y1); c = random.choice([(124, 82, 56), (70, 44, 33), (108, 70, 48), (88, 60, 46)]); d.line([x * UP, y * UP, (x + random.uniform(-1.5, 1.5)) * UP, min(y + random.uniform(4, 16), y1) * UP], fill=(*c, random.randint(35, 95)), width=round(random.uniform(.6, 2.6) * UP))
for w, rows in SHEATH.items():
    if w in ("varinha", "adaga", "cetro", "mateira"): continue                                 # pintada em pinta_mago.py
    (cx, top), z0, z1 = SHEATH_AT[w], rows[0][0], rows[-1][0]; at = lambda x, z: ((cx + x * SPPC) * UP, (top + (z - z0) * SPPC) * UP); hide(cx - 28, top, cx + 28, top + (z1 - z0) * SPPC, (96, 62, 45))
    z = z0 + 3.2
    while z < z1 - 5: a, b = at(-.12, z); c, e = at(.12, z + .75); d.line([a, b, c, e], fill=(176, 140, 98, 235), width=round(1.5 * UP)); z += 1.35      # costura no meio
    for za, zb in ((z0 - .2, z0 + 1.9), (z1 - 5.0, z1 + .3)):
        (a, b), (c, e) = at(-4, za), at(4, zb); d.rectangle([a, b, c, e], fill=(134, 104, 60))
        for _ in range(60): x, y = random.uniform(a, c), random.uniform(b, e); d.line([x, y, x + random.uniform(4, 26), y], fill=(*random.choice([(168, 136, 82), (96, 72, 44), (104, 104, 74)]), random.randint(50, 110)), width=random.randint(2, 6))
        for y in (b, e): d.line([a, y, c, y], fill=(58, 42, 28, 200), width=round(1.2 * UP))
hide(BELT_X - 15, 0, BELT_X + 15, 511, (84, 54, 40))
for x in (BELT_X - 11, BELT_X + 11): d.line([x * UP, 0, x * UP, 512 * UP], fill=(48, 31, 25, 190), width=round(1.4 * UP))
exec(compile(open(os.path.join(HERE, "pinta_espadachim.py"), encoding="utf8").read(), "pinta_espadachim.py", "exec"))
exec(compile(open(os.path.join(HERE, "pinta_mago.py"), encoding="utf8").read(), "pinta_mago.py", "exec"))
exec(compile(open(os.path.join(HERE, "pinta_clerigo.py"), encoding="utf8").read(), "pinta_clerigo.py", "exec"))
exec(compile(open(os.path.join(HERE, "pinta_arqueiro.py"), encoding="utf8").read(), "pinta_arqueiro.py", "exec"))
im = im.filter(ImageFilter.GaussianBlur(1.4 * UP / 4)).resize((N, TALL), Image.LANCZOS)
# grao de pincel, leve
g = Image.effect_noise((N, TALL), 22).filter(ImageFilter.GaussianBlur(1.1)); im = Image.composite(im, Image.eval(im, lambda v: int(v * .90)), g.point(lambda v: 255 if v > 118 else 150)); im.save(os.path.join(HERE, "armas_aprendiz.png"))
