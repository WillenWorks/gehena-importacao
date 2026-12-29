"""Silhueta de anime: afina e alonga o corpo ja montado (medidas adultas, 1000 = altura). Vale igual para corpo, roupa, cabelo e ossos,
entao toda peca nova continua usando as medidas da folha. Rodado por corpo.py."""
def curve_at(points, x):
    if x <= points[0][0]: return points[0][1]
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b: t = (x - a) / (b - a); return p + (q - p) * t
    return points[-1][1]
HEIGHT = [(0, 0), (65, 66), (218, 232), (380, 400), (503, 517), (560, 566), (708, 704), (765, 744)]           # cabeca grande, pescoco curto
HEAD_BIG = (1.115, 1.10, 1.09)
def tall(z): return curve_at(HEIGHT, z) if z <= 765 else 744 + (z - 765) * HEAD_BIG[2]
WIDE = [(290, .85), (380, .83), (440, .79), (508, .725), (560, .75), (600, .785), (645, .79), (700, .785), (735, .70), (765, .62)]   # peito, cintura fina, quadril
DEEP = [(290, .84), (440, .80), (508, .745), (560, .765), (645, .82), (700, .79), (765, .79)]
SWAY = [(290, 3), (440, 6), (520, 1), (645, -6), (740, 1), (790, 0)]                                          # curva das costas, vista de lado
SHOULDER = 93
ARM = [(66, .80), (129, .76), (200, .75), (265, .73), (300, .77), (390, .76), (425, .96), (500, .98)]
LEG_FROM, LEG_TO = [(0, 93), (65, 91), (218, 85), (380, 80)], [(0, 72), (65, 70), (218, 63), (380, 60)]
LEG_Y, LEG = [(0, 14), (65, 18), (218, 12), (380, 6)], [(0, 1.0), (65, .92), (150, .90), (197, .87), (225, .82), (290, .82), (380, .84)]
def region(name):
    n = name.split(".")[0]
    return "head" if n in ("Cabeca", "Orelha") else "arm" if n in ("Braco", "Cava", "Mao") else "leg" if n in ("Perna", "Pe", "Calcao perna") else "neck" if n == "Pescoco" else "body"
def refine(where, v, fold=0.0):
    x, y, z = v; s = math.copysign(1, x)
    if where == "head": return Vector((x * HEAD_BIG[0], y * HEAD_BIG[1], tall(765) + (z - 765) * HEAD_BIG[2]))
    if where == "neck": return Vector((x * .68, y * .70 + curve_at(SWAY, z), tall(z) + max(z - 765, 0) * .4))
    if where == "arm":
        a = abs(x); r = curve_at(ARM, a); cy = 10 - (a - 66) * 0.016
        return Vector((s * (SHOULDER + (a - 129) * 0.93 if a > 129 else a * SHOULDER / 129), cy + (y - cy) * r, tall(708) - 9 + (z - 708) * r))
    if where == "leg":
        r, cy = curve_at(LEG, z), curve_at(LEG_Y, z)
        return Vector((s * (curve_at(LEG_TO, z) + (abs(x) - curve_at(LEG_FROM, z)) * r), cy + (y - cy) * (r if z > 75 or y > 0 else r * 1.05), tall(z)))
    g = math.atan2(x, -y); k = 1 + fold * (math.cos(5 * g + 0.6) * 0.6 + math.cos(9 * g + 2.0) * 0.4)               # pregas do pano
    return Vector((x * curve_at(WIDE, z) * k, y * curve_at(DEEP, z) * k + curve_at(SWAY, z), tall(z)))
def fold_of(p, z):
    if p.name == "Saia": return 0.055 * min(max((490 - z) / 190, 0), 1)
    if p.name == "Tunica": return 0.028 * bump(z, 548, 26)
    return 0.0
def anime(p, v):
    if getattr(p, "rigid", None) is not None:
        hang = refine("body", p.rigid); return hang + (v - p.rigid) * 0.86
    return refine(region(getattr(p, "like", None) or p.name), v, fold_of(p, v.z))
