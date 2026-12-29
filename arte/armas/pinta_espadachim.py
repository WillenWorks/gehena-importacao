"""Pintura das pecas do Espadachim, no mesmo quadro das outras: espada curta cuidada, bainha e escudo redondo. Rodado por pinta.py."""
def fine(w, shape, groove, guard, grip, rings, pommel):
    """Aco limpo, canal escuro no meio, poucos riscos; punho em couro escuro com fio de bronze; guarda e botao em bronze."""
    rows = shape["dense"]; z0, z1 = rows[0][0], rows[-1][0]; far = max(r[2] for r in rows) + 1.8
    poly(w, [(-far, z0 - .3), (far, z0 - .3), (far, z1 + 1), (-far, z1 + 1)], (150, 155, 158))
    for _ in range(int((z1 - z0) * 4.2)): z, x, l = random.uniform(z0, z1), random.uniform(-3, 3), random.uniform(4, 14); c = random.choice([(176, 181, 182), (128, 133, 139), (160, 163, 162)]); stroke(w, [(x, z), (x + random.uniform(-.08, .08), min(z + l, z1))], (*c, random.randint(30, 80)), random.uniform(.05, .3))
    g, end = groove; poly(w, [(-g, z0), (g, z0), (g * .8, end - 4), (0, end), (-g * .8, end - 4)], (98, 102, 110, 235)); stroke(w, [(g, z0), (g * .8, end - 4), (0, end)], (202, 206, 204, 220), .12); stroke(w, [(-g, z0), (-g * .8, end - 4), (0, end)], (66, 68, 76, 200), .12)
    for k, sg in ((2, 1), (1, -1)):
        side = [(r[k], r[0]) for r in rows]; poly(w, [(x + sg * .6, z) for x, z in side] + [(x - sg * .62, z) for x, z in side[::-1]], (212, 214, 208, 240)); stroke(w, [(x - sg * .62, z) for x, z in side], (104, 107, 112, 140), .09)
    for _ in range(int((z1 - z0) / 9)): z = random.uniform(z0 + 6, z1 - 10); x = random.uniform(-1.8, 1.8); stroke(w, [(x, z), (x + random.uniform(-1, 1), z + random.uniform(-.8, .8))], (92, 92, 96, 130), .07)
    poly(w, [(-3.4, grip), (3.4, grip), (3.4, 6.3), (-3.4, 6.3)], (62, 42, 36)); z = grip - 2
    while z < 7: stroke(w, [(-2.6, z), (2.6, z + 1.1)], (34, 22, 20, 240), .16); stroke(w, [(-2.6, z + .5), (2.6, z + 1.6)], (92, 64, 52, 160), .26); z += 1.05
    for z in rings: stroke(w, [(-2.6, z), (2.6, z)], (150, 118, 66), .34); stroke(w, [(-2.6, z - .22), (2.6, z - .22)], (52, 38, 26, 220), .10)
    bronze(w, -guard, guard, 5.7, z0 + .5); bronze(w, -3.6, 3.6, pommel, grip + .1); stroke(w, [(-guard, 6.95), (guard, 6.95)], (188, 156, 96, 150), .22)
fine("gladio", GLADIUS, (.62, 45), 7.0, -7.4, (-2.6, 2.8), -11.5)
fine("punhal", DAGGER, (.34, 22), 4.6, -7.4, (0,), -10.8)
fine("montante", GREAT, (.75, 58), 12.0, -18.4, (-15.4, -6.2, 3.2), -23.4)
# machado: cabo de freixo com couro onde a mao segura, cabeca de ferro escuro com o fio claro
w = "machado"; wood(w, -14.5, 40); poly(w, [(-2.2, -6.5), (2.2, -6.5), (2.2, 6.5), (-2.2, 6.5)], (66, 44, 36)); z = -7.5
while z < 7: stroke(w, [(-2.2, z), (2.2, z + 1.0)], (36, 24, 21, 240), .16); stroke(w, [(-2.2, z + .5), (2.2, z + 1.5)], (98, 68, 54, 160), .26); z += 1.05
low, high = [(a[0], a[1]) for a in AXE], [(a[0], a[2]) for a in AXE]; poly(w, [(x - .5 if i == 0 else x + (.9 if i == len(low) - 1 else 0), z - .7) for i, (x, z) in enumerate(low)] + [(x - .5 if i == len(high) - 1 else x + (.9 if i == 0 else 0), z + .7) for i, (x, z) in enumerate(high[::-1])], (92, 95, 100))
for _ in range(170): x, z = random.uniform(-3, 11), random.uniform(24, 39); stroke(w, [(x, z), (x + random.uniform(.8, 3), z + random.uniform(-.4, .4))], (*random.choice([(116, 119, 122), (70, 72, 78), (104, 100, 96)]), random.randint(40, 100)), random.uniform(.06, .3))
edge = [(11.7, 22.6), (11.9, 27), (12.1, 31.4), (11.9, 36), (11.7, 40.2)]; inner = [(9.4, 40), (9.9, 36), (10.1, 31.4), (9.9, 27), (9.4, 23)]; poly(w, edge + inner, (206, 208, 202, 245)); stroke(w, inner, (70, 72, 78, 190), .12)
for z in (31.6, 35.0): stroke(w, [(-2.8, z), (2.6, z)], (58, 58, 62, 220), .14)
for _ in range(7): z = random.uniform(25, 38); stroke(w, [(11.8, z), (11.8 - random.uniform(.5, 1.3), z + random.uniform(-.4, .4))], (96, 94, 94, 160), .09)
def scabbard(name, bands, base=(70, 44, 40)):
    (cx, top), r = SHEATH_AT[name], SHEATH[name]; a0, a1 = r[0][0], r[-1][0]; wide = 4.4 if name != "punhal" else 3.4; at = lambda x, z: ((cx + x * SPPC) * UP, (top + (z - a0) * SPPC) * UP); hide(cx - wide * SPPC, top, cx + wide * SPPC, top + (a1 - a0) * SPPC, base)
    for za, zb in bands(a0, a1):
        (a, b), (c, e) = at(-wide, za), at(wide, zb); d.rectangle([a, b, c, e], fill=(134, 104, 60))
        for _ in range(60): x, y = random.uniform(a, c), random.uniform(b, e); d.line([x, y, min(x + random.uniform(4, 26), c), y], fill=(*random.choice([(168, 136, 82), (96, 72, 44), (104, 104, 74)]), random.randint(50, 110)), width=random.randint(2, 6))
        for y in (b, e): d.line([a, y, c, y], fill=(58, 42, 28, 200), width=round(1.2 * UP))
scabbard("gladio", lambda a, b: ((a - .2, a + 2.3), (a + 13, a + 14.2), (b - 7.0, b + .3))); scabbard("punhal", lambda a, b: ((a - .2, a + 1.7), (b - 4.4, b + .3))); scabbard("montante", lambda a, b: ((a - .2, a + 2.6), (a + 18, a + 19.4), (b - 8, b + .3)))
# vembrassa: x da pintura = em volta do braco; y = do cotovelo ao punho
x0, y0, x1, y1 = BRACER_AT; hide(x0, y0, x1, y1, (84, 54, 43)); mid = (x0 + x1) / 2
for t in (.04, .96): y = y0 + (y1 - y0) * t; d.line([x0 * UP, y * UP, x1 * UP, y * UP], fill=(150, 116, 66), width=round(4.2 * UP)); d.line([x0 * UP, (y + 2.6) * UP, x1 * UP, (y + 2.6) * UP], fill=(46, 31, 24, 220), width=round(1.0 * UP))
for k in (-1, 0, 1):                                          # tres laminas nas costas do braco
    a, b = mid + k * 31 - 12.5, mid + k * 31 + 12.5; q = 12 + 5 * abs(k); d.rectangle([a * UP, (y0 + q) * UP, b * UP, (y1 - q) * UP], fill=(132, 102, 59), outline=(44, 30, 24), width=round(1.5 * UP))
    for _ in range(46): x, y = random.uniform(a + 2, b - 2), random.uniform(y0 + q + 2, y1 - q - 6); d.line([x * UP, y * UP, x * UP, (y + random.uniform(2, 9)) * UP], fill=(*random.choice([(170, 138, 84), (94, 70, 43), (108, 106, 78)]), random.randint(60, 130)), width=random.randint(2, 7))
    for y in (y0 + q + 6, y1 - q - 6): d.ellipse([(mid + k * 31 - 2.6) * UP, (y - 2.6) * UP, (mid + k * 31 + 2.6) * UP, (y + 2.6) * UP], fill=(188, 158, 104), outline=(44, 31, 24), width=round(.9 * UP))
for x in (x0 + 9, x1 - 9):                                    # cordao por dentro
    for i in range(7): y = y0 + 18 + i * 13; d.line([(x - 6) * UP, y * UP, (x + 6) * UP, (y + 8) * UP], fill=(176, 142, 102), width=round(1.8 * UP))
# escudo, frente: couro cru escurecido sobre tabuas, faixa pintada gasta, aro e umbo de bronze, marcas de golpe
sx, sy = SHIELD_AT; S_ = lambda x, y: ((sx + x * PPC) * UP, (sy - y * PPC) * UP)
def disc(r, c): (a, b), (e, g) = S_(-r, r), S_(r, -r); d.ellipse((a, b, e, g), fill=c)
def turn_(r, a): return S_(r * math.cos(a), r * math.sin(a))
def arc(r, a, b, c, wide): d.line([turn_(r, a + (b - a) * i / 12) for i in range(13)], fill=c, width=max(1, round(wide * PPC * UP)), joint="curve")
disc(24.3, (128, 98, 56)); disc(21.1, (82, 55, 43))
for _ in range(520): r_ = 21 * math.sqrt(random.random()); a = random.uniform(0, math.tau); c = random.choice([(104, 72, 54), (62, 41, 34), (92, 62, 48), (74, 50, 42)]); x, y = r_ * math.cos(a), r_ * math.sin(a); l = random.uniform(1, 4); d.line([S_(x, y), S_(x + random.uniform(-.3, .3), y + l * random.choice((-1, 1)))], fill=(*c, random.randint(40, 100)), width=random.randint(3, 12))
for i in range(150):                                         # faixa vermelha escura, com a tinta falhando
    a = math.tau * i / 150; q = random.uniform(-.35, .35); arc(15.4 + q * .4, a, a + .075, (*random.choice([(112, 38, 34), (98, 33, 31), (122, 46, 38)]), random.randint(205, 250)), 4.5 + q)
for _ in range(70): a = random.uniform(0, math.tau); r_ = random.uniform(13, 17.9); arc(r_, a, a + random.uniform(.02, .10), (82, 55, 43, random.randint(120, 220)), random.uniform(.12, .5))
for r_ in (12.9, 17.9):
    for i in range(24): arc(r_, math.tau * i / 24, math.tau * (i + 1) / 24, (44, 27, 25, 210), .20)
for _ in range(13): a = random.uniform(0, math.tau); r_ = random.uniform(9.5, 19); x, y = r_ * math.cos(a), r_ * math.sin(a); b = random.uniform(.4, 1.3); l = random.uniform(1, 3.4); d.line([S_(x, y), S_(x + l * math.cos(b), y + l * math.sin(b))], fill=(36, 23, 21, 230), width=round(.18 * PPC * UP)); d.line([S_(x + .14, y - .14), S_(x + l * math.cos(b) + .14, y + l * math.sin(b) - .14)], fill=(140, 104, 78, 170), width=round(.12 * PPC * UP))
def metal(r0, r1, n):
    for _ in range(n): a = random.uniform(0, math.tau); arc(random.uniform(r0, r1), a, a + random.uniform(.03, .22), (*random.choice([(170, 138, 84), (94, 70, 43), (108, 106, 78), (150, 118, 70)]), random.randint(60, 130)), random.uniform(.08, .4))
metal(21.3, 24, 260)
for i in range(24): arc(21.1, math.tau * i / 24, math.tau * (i + 1) / 24, (46, 32, 24, 235), .26)
disc(8.1, (126, 96, 56)); metal(.3, 7.9, 230); arc(8.1, 0, math.pi, (40, 27, 22, 240), .26); arc(8.1, math.pi, math.tau, (40, 27, 22, 240), .26)
for i in range(24): arc(6.0, math.tau * i / 24, math.tau * (i + 1) / 24, (64, 46, 30, 200), .22)
for k, r_, q in ((14, 22.3, .42), (7, 7.05, .40)):              # rebites: 14 no aro, 7 no umbo
    for i in range(k): a = math.tau * (i + .5) / k; x, y = r_ * math.cos(a), r_ * math.sin(a); (a0_, b0), (a1_, b1) = S_(x - q * 1.35, y + q * 1.35), S_(x + q * 1.35, y - q * 1.35); d.ellipse((a0_, b0, a1_, b1), fill=(44, 31, 24)); (a0_, b0), (a1_, b1) = S_(x - q, y + q), S_(x + q, y - q); d.ellipse((a0_, b0, a1_, b1), fill=(186, 156, 102))
# costas: tabuas
bx, by = SHIELD_BACK_AT; B_ = lambda x, y: ((bx + x * BACK_PPC) * UP, (by - y * BACK_PPC) * UP); (a, b), (c, e) = B_(-24, 24), B_(24, -24); d.rectangle([a, b, c, e], fill=(104, 72, 49))
for _ in range(420): x, y = random.uniform(-24, 24), random.uniform(-24, 24); d.line([B_(x, y), B_(x + random.uniform(3, 9), y + random.uniform(-.2, .2))], fill=(*random.choice([(128, 91, 62), (80, 54, 38), (116, 80, 54)]), random.randint(40, 110)), width=random.randint(2, 7))
for y in (-15.5, -9, -2.6, 4.2, 10.6, 16.6): d.line([B_(-24, y), B_(24, y)], fill=(42, 27, 21, 240), width=round(.34 * BACK_PPC * UP))
