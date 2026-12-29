"""Desenha as texturas lisas do corpo base. Uso: python textura.py  (gera rosto.png 2048 e corpo.png 1024)
Medidas do rosto: d = distancia do meio (para os dois lados), y = altura de cima para baixo; cabeca inteira = 112 x 48."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SS = 3
P = dict(pele="EBC3A2", sombra="C99A7C", corada="CC8468", clara="EFD0B2", funda="A06A55", sobrancelha="3A2E29", cabelo_e="44372F", cabelo_c="655447", couro="C6A688", couro_f="96785F", linha="3A1F1D", iris="553626", iris2="875A3C", branco="EDE3D4", nariz="A8705A", boca="8E4A44",
         pano="DBCEB4", pano_s="AF9E84", brim="CDBFA3", brim_s="A08F76", dentes="EDE4D4", lingua="A65450", fundo="4C2022", rubor="D08E72",
         linho="E6D6BD", linho_s="C8B294", vinho="7A2A3B", cinto="7D553C", couro_e="5E3F2F", metal="A9A29A", calca="45413F", calca_s="302C2E", bota="70503F", bota_c="80604A", sola="4B362D", cabelo="54463D", bronze="9A7048")
C = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in P.items()}

class Pen:
    def __init__(self, w, h, scale, bg): self.k = scale * SS; self.im = Image.new("RGBA", (w * SS, h * SS), C[bg]); self.d = ImageDraw.Draw(self.im)
    def poly(self, pts, c, d=None): (d or self.d).polygon([(x * self.k, y * self.k) for x, y in pts], fill=C[c])
    def dot(self, x, y, rx, ry, c, d=None): (d or self.d).ellipse([(x - rx) * self.k, (y - ry) * self.k, (x + rx) * self.k, (y + ry) * self.k], fill=C[c])
    def stroke(self, pts, w0, w1, w2, c, d=None):
        """Traco de pena: passa pelos pontos e muda de grossura do comeco (w0) ao meio (w1) e ao fim (w2)."""
        q = curve(pts, 90); n = len(q) - 1
        for i, (x, y) in enumerate(q):
            t = i / n; w = (w0 + (w1 - w0) * t * 2 if t < 0.5 else w1 + (w2 - w1) * (t * 2 - 1)) / 2; self.dot(x, y, w, w, c, d)
    def done(self): return self.im.resize((self.im.width // SS, self.im.height // SS), Image.LANCZOS)
def curve(p, n):
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(p) - 1); k = min(int(f), len(p) - 2); t = f - k; q = [p[max(k - 1, 0)], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]]
        out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(*q)))
    return out

import sys; sys.path.insert(0, HERE); import rosto_medidas as M, medidas_molde as MM
# ------------------------------------------------------------ rosto: pele em cima (4096 x 1536), cores e iris embaixo
C["branco_s"] = (178, 156, 144, 255)
f = Pen(4096, 2048, 1, "pele")
def at(x, z): return (2048 + x * 10.24, (1002 - z) / 280 * 1536)
def F(pts): return [at(x, z) for x, z in pts]
# cabelo raspado: da testa ate a nuca
def side_x(y, z): rx, cy, f, k, ef, eb = M.level(z); d, e = (f + cy, ef) if y < cy else (k - cy, eb); return rx * max(1 - abs((y - cy) / d) ** e, 0) ** (1 / e)
TEMPLE = curve([(-66, 946), (-58, 938), (-50, 922), (-47, 900), (-33, 886), (-20, 876), (-12, 862), (-6, 850), (4, 846), (9, 846)], 90)       # vista de lado: profundidade e altura
edge = curve([(0, 942), (22, 947), (42, 949), (side_x(-72, 947), 947)], 50) + [(side_x(y, z), z) for y, z in TEMPLE] + [(112, 846)]
back = curve([(112, 846), (86, 846), (84, 830), (76, 814), (50, 804), (28, 801), (0, 801)], 80)
for s in (1, -1):
    f.poly(F([(s * x, z) for x, z in edge]) + F([(s * 112, 1002), (0, 1002)]), "couro")
    f.poly([((3072 + (100 - x) * 10.24) if s > 0 else (1024 - (100 - x) * 10.24), at(0, z)[1]) for x, z in back] + [((4096 if s > 0 else 0), 0), ((3072 if s > 0 else 1024), 0)], "couro")
    f.stroke(F([(s * 4.8, 804.4), (s * 7.6, 806.2), (s * 10.6, 806.6)]), 3, 9, 3, "funda")                                  # narinas
f.poly(F(curve([(-9, 803.5), (0, 806.5), (9, 803.5), (5, 799), (0, 797.6), (-5, 799), (-9, 803.5)], 60)), "sombra")      # sombra embaixo do nariz
f.stroke(F([(-8.5, 771.6), (0, 770), (8.5, 771.6)]), 3, 10, 3, "nariz")
for i, name in enumerate(M.SWATCH): f.poly([(i * 160, 1540), (i * 160 + 160, 1540), (i * 160 + 160, 1710), (i * 160, 1710)], name)
cx, cy, r = M.IRIS
f.dot(cx, cy, r + 12, r + 12, "linha"); f.dot(cx, cy, r * .86, r * .88, "iris")
low = [(cx + r * .80 * math.cos(a), cy + r * .82 * math.sin(a)) for a in [math.pi * (.06 + .88 * i / 40) for i in range(41)]]
f.poly(low + [(cx - r * .45, cy + r * .30), (cx, cy + r * .42), (cx + r * .45, cy + r * .30)], "iris2")                    # meia-lua clara embaixo
for i in range(15):
    a = i * 2 * math.pi / 15; q = .52 + .1 * math.sin(i * 7.3); f.stroke([(cx + r * q * math.cos(a), cy + r * q * math.sin(a)), (cx + r * .78 * math.cos(a), cy + r * .80 * math.sin(a))], 2, 9, 3, "iris" if math.sin(a) > .1 else "linha")
f.dot(cx, cy - r * .02, r * .33, r * .37, "linha")
def dyed(im, areas):
    """Marca no alfa o que muda de cor no jogo: 128 cabelo, 0 iris."""
    a = Image.new("L", im.size, 255)
    for box_, v in areas: a.paste(v, box_)
    im.putalpha(a); return im
def soft(im, color, amount, blur, shapes):
    """Aguada: mancha macia de tinta, mais forte onde as formas se sobrepoem."""
    k = 4; m = Image.new("L", (im.width // k, im.height // k), 0); d = ImageDraw.Draw(m)
    for pts in shapes: d.polygon([(x / k, y / k) for x, y in pts], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur / k)).resize(im.size, Image.BILINEAR).point(lambda v: int(v * amount)); im.paste(Image.new("RGBA", im.size, C[color]), (0, 0), m)
def oval(x, z, rx, rz, turn=0): c, s = math.cos(turn), math.sin(turn); return F([(x + rx * math.cos(a) * c - rz * math.sin(a) * s, z + rx * math.cos(a) * s + rz * math.sin(a) * c) for a in [i * math.pi / 16 for i in range(32)]])
face_im = f.done(); luck = random.Random(3)
skin_only = face_im.crop((0, 1500, 4096, 2048))
both = lambda x, z, rx, rz, t=0: [oval(x, z, rx, rz, t), oval(-x, z, rx, rz, -t)]
soft(face_im, "clara", .50, 90, [oval(0, 912, 46, 18), oval(0, 752, 14, 7)] + both(52, 822, 15, 8))
soft(face_im, "sombra", .55, 50, both(45, 872, 30, 7, .1) + both(18, 858, 5, 15))                      # orbita: a sombra que assenta o olho no rosto
soft(face_im, "nariz", .42, 22, both(22, 865, 9, 6, .5)); soft(face_im, "sombra", .50, 30, both(47, 836, 21, 3.6))
soft(face_im, "corada", .38, 85, both(56, 816, 19, 9) + [oval(0, 813, 10, 7)]); soft(face_im, "corada", .28, 34, [oval(0, 777, 22, 6)])
soft(face_im, "sombra", .62, 60, [F([(-100, 730), (-100, 800), (-90, 786), (-70, 758), (-32, 739), (32, 739), (70, 758), (90, 786), (100, 800), (100, 730), (0, 715)])] + [F([(s * 101, 720), (s * 101, 950), (s * 93, 900), (s * 93, 800)]) for s in (1, -1)])
soft(face_im, "sombra", .80, 13, [F([(-10, 804), (0, 807), (10, 804), (6, 797.5), (0, 795), (-6, 797.5)]), F([(-11, 771.5), (0, 773), (11, 771.5), (6, 766.5), (-6, 766.5)])])
soft(face_im, "sombra", .62, 13, [F([(3.5, 846), (6.5, 842), (10.5, 820), (9.5, 808), (5.5, 814)])]); soft(face_im, "sombra", .25, 16, [F([(-4, 846), (-7, 842), (-10.5, 820), (-9.5, 808), (-6, 816)])])
pen = ImageDraw.Draw(face_im)
def scratch(x, z, l, a, w=3, c="nariz"):
    """Risco curto de pena, como nas ilustracoes: afina nas pontas."""
    for i in range(15):
        t = i / 14; r = w * math.sin(math.pi * (t * .9 + .05)) / 2; px, py = at(x + l * (t - .5) * math.cos(a), z + l * (t - .5) * math.sin(a)); pen.ellipse((px - r, py - r, px + r, py + r), fill=C[c])
for s in (1, -1):
    pass
scratch(3.8, 836, 12, -1.42, 3.2)
def under(x, z):                                                      # dentro da area do cabelo raspado?
    lo = next((p[1] + (q[1] - p[1]) * (x - p[0]) / max(q[0] - p[0], .01) for p, q in zip(edge, edge[1:]) if p[0] <= x <= q[0]), 858); return z > lo + 2
for _ in range(5200):                                                 # fios curtinhos do cabelo raspado
    x, z = luck.uniform(-74, 74), luck.uniform(812, 972); front = luck.random() < .5
    if front and not under(abs(x), z): continue
    if not front and z < 812 + 30 * (abs(x) / 80) ** 2: continue
    px, py = at(x, z); px = px if front else (px + 2048) % 4096; l = luck.uniform(5, 13); pen.line((px, py, px + luck.uniform(-2, 2), py + l), fill=C["couro_f"] if luck.random() < .55 else C["sombra"], width=luck.choice((1, 1, 2)))
face_im.paste(skin_only, (0, 1500))
face_im.convert("RGB").save(os.path.join(HERE, f"rosto_{MM.WHICH}.png")); hx = M.SWATCH.index("cabelo") * 160; bx = M.SWATCH.index("sobrancelha") * 160
dyed(face_im, [((hx, 1540, hx + 160, 1710), 128), ((bx, 1540, bx + 160, 1710), 128), ((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), 0)]).save(os.path.join(HERE, f"rosto_jogo_{MM.WHICH}.png"))

# ------------------------------------------------------------ corpo: 256 x 256 unidades, 8 pixels cada
b = Pen(2048, 2048, 8, "pele"); D = MM.D
def box(x, y, w, h, c): b.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)
def on(rows, bx, x, y, e=2.45):
    """Lugar na pintura do ponto (x, y) do desenho, visto de frente, numa peca de tronco."""
    u = .5 - x / max(r[1] for r in rows) / 4; y0, y1 = rows[0][0], rows[-2][0]; return (bx[0] + .4 + (bx[2] - .8) * u, bx[1] + .4 + (bx[3] - .8) * (y - y0) / (y1 - y0))
SH, SB = D["shirt"], (0, 0, 120, 64); P_ = lambda x, y: on(SH, SB, x, y)
box(0, 0, 120.6, 64, "pano"); nl = D["neckline"]; line = [(x, y) for x, y in nl] + [(-x, y) for x, y in nl[-2::-1]]; low = curve([P_(x, y) for x, y in line], 160); b.poly([(low[0][0], -2)] + low + [(low[-1][0], -2)], "pele")
b.stroke(low, .55, .55, .55, "linha"); b.stroke(curve([(x + (x - 60) * .06, y + 2.2) for x, y in low], 60), .16, .22, .16, "pano_s")
ny = nl[-1][1]; k = 1 / MM.S
for s in (1, -1): b.stroke([P_(s * 6, ny - 15), P_(s * 18, ny - 17), P_(s * 34, ny - 20)], .2, .75, .15, "nariz"); b.stroke([P_(s * 5, ny - 14), P_(s * 3, ny - 9)], .2, .5, .1, "nariz")
h = SH[-2][0]; m0 = SH[4][0]
for pts, w in (([(-46, h - 46), (-20, h - 36), (8, h - 34)], 1.1), ([(60, h - 58), (40, h - 40), (14, h - 33)], 1.3), ([(-66, h - 80), (-60, h - 56), (-48, h - 44)], 1.2), ([(70, h - 90), (64, h - 66), (52, h - 52)], 1.0), ([(-74, m0 + 62), (-62, m0 + 78)], 1.0), ([(74, m0 + 62), (62, m0 + 78)], 1.0), ([(-30, h - 16), (0, h - 12), (26, h - 17)], .8)): b.stroke([P_(*p) for p in pts], .15, w, .15, "pano_s")
for u in (.06, .94): b.stroke([(120 * u, 26), (120 * (u + (.02 if u < .5 else -.02)), 34)], .15, 1.0, .15, "pano_s")
box(0, 61.4, 120.6, .35, "pano_s")
SR = [(D["shorts"][0][0], 1)] + [(r[0], r[1]) for r in D["shorts_leg"]]; SB2 = (0, 64, 120, 64); Q = lambda x, y: on(SR, SB2, x, y); S0, CR, HEM = D["shorts"][1][0], D["crotch"], SR[-2][0]
box(0, 64, 120.6, 64, "brim"); wy = Q(0, D["shirt"][-2][0] + 7)[1]; box(0, wy, 120.6, .3, "brim_s"); box(0, Q(0, HEM - 5)[1], 120.6, .3, "brim_s")
b.stroke([Q(0, S0), Q(.6, (S0 + CR) / 2), Q(0, CR)], .12, .3, .3, "nariz")
for s in (1, -1):
    for pts, w in (([(4, CR - 2), (24, CR - 14), (44, CR - 22)], 1.0), ([(5, CR + 1), (22, CR + 1), (40, CR + 6)], .9), ([(6, CR + 5), (17, CR + 16), (28, CR + 32)], .9), ([(52, S0 + 2), (50, S0 + 20)], .7), ([(26, S0 + 2), (27, S0 + 16)], .5), ([(88, S0 + 30), (78, S0 + 52)], .9), ([(92, HEM - 40), (80, HEM - 22)], .8)): b.stroke([Q(s * x, y) for x, y in pts], w, w * .7, .1, "brim_s")
    for pts in ([(4, CR - 2), (26, CR - 12), (46, CR - 16)], [(6, CR + 5), (16, CR + 18), (24, CR + 34)]): b.stroke([((u + 60) % 120, v) for u, v in (Q(s * x, y) for x, y in pts)], .9, .7, .1, "brim_s")
# sombra do queixo no pescoco
NK = D["neck"]; nv = lambda y: 84.4 + 19.2 * (y - NK[-1][0]) / (NK[0][0] - NK[-1][0]); cy_ = D["chin"][0]; hp = D["head_px"] / 163.5
b.poly([(119, 83)] + curve([(119, nv(cy_ - 30 * hp)), (134, nv(cy_ - 12 * hp)), (143, nv(cy_ + 10 * hp)), (150, nv(cy_ + 19 * hp)), (156, nv(cy_ + 12 * hp)), (166, nv(cy_ - 10 * hp)), (181, nv(cy_ - 30 * hp))], 60) + [(181, 83)], "sombra")
# joelho e cotovelo
L = D["leg"]; kv = lambda y: .4 + 83.2 * (y - L[0][0]) / (L[-1][0] - L[0][0]); K0 = D["joints"]["lowerleg"][1]
b.stroke([(146.6, kv(K0 + 9)), (150, kv(K0 + 14)), (153.4, kv(K0 + 9))], .1, 1.0, .1, "nariz"); b.stroke([(146, kv(K0 - 14)), (150, kv(K0 - 17)), (154, kv(K0 - 14))], .1, .4, .1, "nariz")
A = D["arm_r"]; av = lambda d: .4 + 83.2 * (d - A[0][0]) / (A[-1][0] - A[0][0]); d0 = D["arm"][0]
b.stroke([(188, av(d0 - 4)), (194, av(d0 + 2)), (201, av(d0 - 3))], .15, .7, .15, "nariz"); b.stroke([(207, av(d0 - 5)), (210, av(d0)), (213, av(d0 - 5))], .1, .5, .1, "nariz")
E = lambda pts: [(175 + x * 28, 180 - y * 46) for x, y in pts]
b.poly(E(curve([(-.36, .52), (.05, .72), (.45, .66), (.66, .30), (.58, -.06), (.34, -.36), (.02, -.52), (-.26, -.40), (-.36, -.12), (-.18, .10), (-.36, .52)], 90)), "sombra")
b.poly(E(curve([(-.30, .02), (-.02, .20), (.22, .06), (.16, -.24), (-.06, -.38), (-.26, -.28), (-.30, .02)], 60)), "nariz")
b.stroke(E([(-.40, .50), (-.02, .74), (.46, .68), (.70, .30), (.60, -.10), (.36, -.40)]), .8, 2.2, .6, "funda"); b.stroke(E([(-.06, .40), (.24, .36), (.36, .08), (.26, -.18)]), .4, 1.5, .4, "pele")
body_im = b.done(); body_im.convert("RGB").save(os.path.join(HERE, f"corpo_{MM.WHICH}.png"))
