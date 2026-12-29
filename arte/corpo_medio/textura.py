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
        size = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); q = curve(pts, max(90, int(size / max(min(w0, w1, w2) * .3, .02)))); n = len(q) - 1      # pontos juntos o bastante para nao virar pontilhado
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
back = curve([(112, 846), (86, 846), (84, 830), (76, 806), (62, 778), (44, 750), (0, 734)], 80)
hair_ = Image.new("L", (4096, 2048), 0); hd = ImageDraw.Draw(hair_)                 # o raspado comeca aos poucos, sem recorte
for s in (1, -1):
    hd.polygon(F([(s * x, z) for x, z in edge]) + F([(s * 112, 1002), (0, 1002)]), fill=255)
    hd.polygon([((3072 + (100 - x) * 10.24) if s > 0 else (1024 - (100 - x) * 10.24), at(0, z)[1]) for x, z in back] + [((4096 if s > 0 else 0), 0), ((3072 if s > 0 else 1024), 0)], fill=255)
f.im.paste(Image.new("RGBA", f.im.size, C["couro"]), (0, 0), hair_.filter(ImageFilter.GaussianBlur(20)).resize(f.im.size, Image.BILINEAR))
for s in (1, -1):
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
import regioes as RG; from regioes import hand, uv, FINGERS, THUMB, JOINTS, SX, SY, SZ, LU, WX, HK, mz, my
P2 = dict(unha="F0CFBA", unha_c="F3E2D2", brim="CDBFA3"); C.update({k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in P2.items()})
b = Pen(2048, 2048, 8, "pele"); D = MM.D
def box(x, y, w, h, c): b.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)
def ink(where, pts, w, c="nariz", w0=.12): b.stroke([uv(where, *p) for p in pts], w0, w, w0, c)
box(0, 0, 120.6, 64, "pano"); box(0, 64, 120.6, 65, "brim")
def on(rows, bx, x, y, front=True):
    wide = max(r[1] for r in rows); u = .25 - x / wide / 4 if front else .75 + x / wide / 4; y0, y1 = rows[0][0], rows[-1][0]; return (bx[0] + .4 + (bx[2] - .8) * u, bx[1] + .4 + (bx[3] - .8) * (y - y0) / (y1 - y0))
SH, SB = D["shirt"][:-1], (0, 0, 120, 64); SR, SB2 = [D["shorts"][0]] + D["shorts_leg"][:-1], (0, 64, 120, 64); HEM = SR[-1][0]
for front in (True, False):
    nl = [q for q in RG.neckline(front) if q[1] >= SH[0][0] - 2]
    for s in (1, -1):
        b.stroke([on(SH, SB, s * x * 1.09, y + 5.5, front) for x, y in nl], .16, .22, .16, "pano_s")
        arm = [(RG.arm_x(y), y) for y in [SH[0][0] + (RG.ARM_Y - SH[0][0]) * i / 14 for i in range(15)]]; b.stroke([on(SH, SB, s * (x - 5.5), y + 2, front) for x, y in arm[1:]], .16, .22, .16, "pano_s")
box(0, 61.6, 120.6, .3, "pano_s"); box(0, 64, 120.6, .5, "brim_s"); wy = on(SR, SB2, 0, D["shirt"][-2][0] + 9)[1]; box(0, wy, 120.6, .28, "brim_s"); box(0, on(SR, SB2, 0, HEM - 7)[1], 120.6, .28, "brim_s")
for front in (True, False): b.stroke([on(SR, SB2, .01, y, front) for y in (SR[0][0] + 14, (SR[0][0] + D["crotch"]) / 2, D["crotch"])], .15, .35, .3, "brim_s")
# sombra do queixo no pescoco, e claviculas
CH = D["chin"][0]; hp = D["head_px"] / 222; nk = lambda y: MM.smooth([(r[0], r[1]) for r in D["neck"]], y)
low = [(-3, CH + 25 * hp)] + curve([(0, CH + 25 * hp), (9, CH + 24 * hp), (19, CH + 18 * hp), (30, CH + 6 * hp), (44, CH - 16 * hp)], 40); T = lambda w, q: [uv(w, x, 0, 1000 - y) for x, y in q]
YCL = D["neckline"][-1][1] - 19
b.stroke(T("torso_f", [(7, YCL + 5), (24, YCL + 1), (44, YCL - 5), (62, YCL - 8)]), .12, .5, .1, "nariz"); b.stroke(T("torso_f", [(4, YCL + 3), (2.5, YCL + 10)]), .1, .4, .1, "nariz")
NK = lambda q: [(121 + a / 180 * 130, 196 + (862 - 1000 + y) * .44) for a, y in q]                  # pintura do pescoco: angulo em volta e altura
b.poly(NK([(-2, CH + 25 * hp)] + curve([(0, CH + 25 * hp), (15, CH + 24 * hp), (33, CH + 18 * hp), (60, CH + 4 * hp), (88, CH - 14 * hp), (112, CH - 34 * hp), (128, CH - 62 * hp)], 80) + [(128, 120), (-2, 120)]), "sombra")
top = 1000 - MM.CHIN - 40 * MM.HS                                      # o cabelo raspado desce ate a nuca e some aos poucos
for i in range(40):
    k = i / 39; C["n%d" % i] = tuple(int(a + (b_ - a) * k * k * (3 - 2 * k)) for a, b_ in zip(C["pele"], C["couro"])); y = top + 17 - 24 * k
    b.poly(NK(curve([(182, y), (160, y), (142, y - 3), (128, y - 11), (119, y - 24), (113, y - 48)], 60) + [(113, 120), (182, 120)]), "n%d" % i)
# braco e pulso
E_ = SX + LU; ink("braco_f", [(E_ - 3, 0, SZ + 12), (E_ + 3, 0, SZ + 2), (E_ + 1, 0, SZ - 10)], .55); ink("braco_f", [(E_ + 7, 0, SZ + 6), (E_ + 9, 0, SZ - 2)], .3); ink("braco_t", [(E_ - 7, 0, SZ + 8), (E_ - 9, 0, SZ), (E_ - 6, 0, SZ - 8)], .5); ink("braco_t", [(E_ + 9, 0, SZ + 6), (E_ + 10, 0, SZ - 5)], .3)
H = lambda x, y: hand(x, y); ink("mao_p", [H(379, -13), H(381, 0), H(379.5, 13)], .55); ink("mao_p", [H(384, -10), H(385.5, 2), H(384, 12)], .35); ink("mao_c", [H(381, -8), H(380, 2), H(381.5, 11)], .3)
# mao: vincos das juntas, unhas e linhas da palma
for q in FINGERS.values():
    for i in JOINTS[1:]:
        x, y, _, r = q[i]
        for dx, w in ((-1.6, .32), (1.0, .42)) if i == 3 else ((0, .34),): ink("mao_c", [H(x + dx, y - r * .55), H(x + dx + (.9 if dx > 0 else -.9), y), H(x + dx, y + r * .55)], w)
        ink("mao_p", [H(x + .5, y - r * .7), H(x, y), H(x + .5, y + r * .7)], .42)
    x, y, _, r = q[1]; ink("mao_p", [H(x + 9, y - r * .7), H(x + 8, y), H(x + 9, y + r * .7)], .42)
    x, y, _, r = q[-1]; w = r * .78; nail = [(x + 4.6, y - w * .7), (x - 1, y - w), (x - 5.4, y - w * .62), (x - 6.2, y), (x - 5.4, y + w * .62), (x - 1, y + w), (x + 4.6, y + w * .7), (x + 5.4, y)]
    b.poly([uv("mao_c", *H(*p)) for p in nail], "unha"); b.poly([uv("mao_c", *H(*p)) for p in ((x + 3.6, y - w * .74), (x + 5.4, y - w * .5), (x + 6, y), (x + 5.4, y + w * .5), (x + 3.6, y + w * .74), (x + 3.0, y))], "unha_c"); ink("mao_c", [H(*p) for p in nail[:7]], .3, "nariz", .22)
for pts, w in (([(431, -30), (423, -17), (417, -2), (414, 12)], .5), ([(428, 25), (424, 12), (426, -4), (433, -14)], .45), ([(426, -30), (414, -14), (400, -5), (390, -4)], .6)): ink("mao_p", [H(*p) for p in pts], w)
x, y, _, r = THUMB[-1]; d = (.80, -.60); n = (.60, .80); th = lambda a, c: H(x + d[0] * a + n[0] * c, y + d[1] * a + n[1] * c); nail = [th(a, c) for a, c in ((4, -4), (-1, -5.4), (-5.6, -3.6), (-6.6, 0), (-5.6, 3.6), (-1, 5.4), (4, 4), (5, 0))]
b.poly([uv("mao_c", *p) for p in nail], "unha"); ink("mao_c", nail[:7], .3, "nariz", .22)
x, y, _, r = THUMB[4]; ink("mao_c", [H(x - 5, y - 3), H(x - 1, y + 1), H(x + 4, y + 5)], .38); ink("mao_p", [H(x - 5, y - 3), H(x, y + 1), H(x + 4, y + 5)], .42)
# joelho, tornozelo e pe
JL, JF = D["joints"]["lowerleg"], D["joints"]["foot"]; kx, kz = JL[0], 1000 - JL[1]; b.stroke([uv("perna_f", kx + a, 0, kz + c) for a, c in ((-11, 0), (-6, -7), (2, -9), (10, -4))], .1, .6, .1, "nariz"); b.stroke([uv("perna_f", kx + a, 0, kz + c) for a, c in ((-8, 27), (0, 30), (9, 26))], .1, .35, .1, "nariz")
b.stroke([uv("perna_t", kx + a, 0, kz + c) for a, c in ((-12, 7), (-2, 3), (10, 6))], .1, .5, .1, "nariz")
fx = D["foot"][-2][1]
for off, tip, r in D["toes"]:
    x, y = fx + off, my(tip); w = r * .62; nail = [(x - w * .8, y + 2.0), (x - w, y + r * .8), (x - w * .6, y + r * 1.25), (x + w * .6, y + r * 1.25), (x + w, y + r * .8), (x + w * .8, y + 2.0)]; b.poly([uv("pe_c", a, c, 0) for a, c in nail], "unha"); b.stroke([uv("pe_c", a, c, 0) for a, c in nail], .2, .28, .2, "nariz")
body_im = b.done(); body_im.convert("RGB").save(os.path.join(HERE, f"corpo_{MM.WHICH}.png"))
