"""Desenha as texturas lisas do corpo base. Uso: python textura.py  (gera rosto.png 2048 e corpo.png 1024)
Medidas do rosto: d = distancia do meio (para os dois lados), y = altura de cima para baixo; cabeca inteira = 112 x 48."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SS = 3
P = dict(pele="E6BE9D", sombra="C99A7C", corada="CC8468", clara="EFD0B2", funda="A06A55", sobrancelha="3A2E29", cabelo_e="44372F", cabelo_c="655447", couro="D7B295", linha="3A1F1D", iris="6E4A2E", iris2="A87B48", branco="EDE3D4", nariz="A8705A", boca="8E4A44",
         pano="DCCBAA", pano_s="C3AE8B", dentes="EDE4D4", lingua="A65450", fundo="4C2022", rubor="D08E72",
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

import sys; sys.path.insert(0, HERE); import rosto_medidas as M
# ------------------------------------------------------------ rosto: pele em cima (4096 x 1536), cores e iris embaixo
C["branco_s"] = (178, 156, 144, 255)
f = Pen(4096, 2048, 1, "pele")
def at(x, z): return (2048 + x * 10.24, (1002 - z) / 280 * 1536)
def F(pts): return [at(x, z) for x, z in pts]
# cabelo raspado: da testa ate a nuca
edge = curve([(0, 936), (32, 938), (60, 934), (76, 916), (82, 890), (87, 866), (94, 852), (100, 850)], 120); back = curve([(100, 850), (94, 848), (88, 832), (78, 804), (50, 782), (0, 778)], 80)
for s in (1, -1):
    f.poly(F([(s * x, z) for x, z in edge]) + F([(s * 100, 1002), (0, 1002)]), "couro")
    f.poly([((3072 + (100 - x) * 10.24) if s > 0 else (1024 - (100 - x) * 10.24), at(0, z)[1]) for x, z in back] + [((4096 if s > 0 else 0), 0), ((3072 if s > 0 else 1024), 0)], "couro")
    f.stroke(F([(s * 5.2, 797.5), (s * 7.6, 799.6), (s * 9.0, 802)]), 3, 9, 3, "funda")                                  # narinas
f.poly(F(curve([(-8, 797), (0, 800.5), (8, 797), (4.5, 793.2), (0, 791.8), (-4.5, 793.2), (-8, 797)], 60)), "sombra")      # sombra embaixo do nariz
f.stroke(F([(-7, 770.6), (0, 769), (7, 770.6)]), 3, 10, 3, "nariz")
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
soft(face_im, "clara", .55, 90, [oval(0, 905, 40, 20), oval(0, 752, 14, 7)] + both(44, 812, 13, 9))
soft(face_im, "sombra", .60, 60, both(34, 862, 28, 9, .1) + both(15, 846, 5, 16))                        # orbita: a sombra que assenta o olho no rosto
soft(face_im, "nariz", .34, 26, both(20, 860, 13, 6, .3)); soft(face_im, "sombra", .55, 36, both(39, 826, 22, 4))
soft(face_im, "corada", .50, 85, both(50, 811, 19, 10) + [oval(0, 806, 11, 8)]); soft(face_im, "corada", .32, 40, [oval(0, 776, 17, 7)])
soft(face_im, "sombra", .70, 70, [F([(-100, 732), (-100, 800), (-88, 778), (-66, 752), (-30, 738), (30, 738), (66, 752), (88, 778), (100, 800), (100, 732), (0, 715)])] + [F([(s * 100, 720), (s * 100, 950), (s * 90, 900), (s * 90, 800)]) for s in (1, -1)])
soft(face_im, "sombra", .75, 50, [F([(-100, 960), (-88, 880), (-76, 912), (-40, 930), (0, 926), (40, 930), (76, 912), (88, 880), (100, 960)])])                                         # debaixo do cabelo
soft(face_im, "sombra", .75, 16, [F([(-9, 797.5), (0, 801), (9, 797.5), (5, 791), (0, 788.5), (-5, 791)]), F([(-11, 771), (0, 772.5), (11, 771), (5, 766), (-5, 766)])])
soft(face_im, "sombra", .55, 18, [F([(5, 842), (9, 838), (11, 815), (8, 806), (6.5, 815)]), F([(-5, 842), (-9, 838), (-11, 815), (-8, 806), (-6.5, 815)])])
pen = ImageDraw.Draw(face_im)
def scratch(x, z, l, a, w=3, c="nariz"):
    """Risco curto de pena, como nas ilustracoes: afina nas pontas."""
    for i in range(15):
        t = i / 14; r = w * math.sin(math.pi * (t * .9 + .05)) / 2; px, py = at(x + l * (t - .5) * math.cos(a), z + l * (t - .5) * math.sin(a)); pen.ellipse((px - r, py - r, px + r, py + r), fill=C[c])
for s in (1, -1):
    for i in range(5): scratch(s * (43 + i * 3.6), 812 - abs(i - 2.5) * .5 + luck.uniform(-1, 1), luck.uniform(5, 8), s * 1.05, 3.2, "corada")
    scratch(s * 7.6, 803, 5.5, s * 1.9, 4.5)
scratch(-2.8, 806, 9, 1.35, 4.5); face_im.paste(skin_only, (0, 1500))
face_im.convert("RGB").save(os.path.join(HERE, "rosto.png")); hx = M.SWATCH.index("cabelo") * 160; bx = M.SWATCH.index("sobrancelha") * 160
dyed(face_im, [((hx, 1540, hx + 160, 1710), 128), ((bx, 1540, bx + 160, 1710), 128), ((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), 0)]).save(os.path.join(HERE, "rosto_jogo.png"))

# Corpo: 256 x 256 unidades, 4 pixels cada
b = Pen(1024, 1024, 4, "pele")
b.poly([(119, 0), (241, 0), (241, 48), (119, 48)], "pano"); b.poly([(119, 48), (241, 48), (241, 88), (119, 88)], "pano")
neck = curve([(155, -1), (161, 5), (171, 9.4), (180, 10.4), (189, 9.4), (199, 5), (205, -1)], 80); b.poly(neck, "pele"); b.stroke(neck, 0.9, 0.9, 0.9, "linha")
for pts in ([(173, 5.2), (178, 6.4)], [(187, 5.2), (182, 6.4)]): b.stroke(pts, 0.3, 0.7, 0.3, "sombra")
for x0 in (120, 238): b.poly([(x0 - 1, 0), (x0 + 3, 0), (x0 + 3, 2.4), (x0 - 1, 2.4)], "pele")
for pts in ([(158, 41), (168, 38), (176, 39)], [(202, 41), (193, 37), (186, 38)], [(170, 43), (182, 41), (190, 42)], [(160, 16), (164, 19)], [(200, 16), (196, 19)], [(128, 40), (138, 37)], [(232, 40), (222, 37)], [(131, 16), (134, 22)], [(229, 16), (226, 22)]): b.stroke(pts, 0.2, 1.1, 0.2, "pano_s")
b.poly([(119, 46.4), (241, 46.4), (241, 48), (119, 48)], "pano_s"); b.poly([(119, 48), (241, 48), (241, 51), (119, 51)], "pano_s"); b.poly([(119, 86.4), (241, 86.4), (241, 88), (119, 88)], "pano_s")
for pts in ([(180, 51), (180.4, 57), (180, 62)], [(174, 61), (166, 58)], [(186, 61), (194, 58)], [(150, 60), (142, 58)], [(210, 60), (218, 58)]): b.stroke(pts, 0.3, 0.9, 0.2, "pano_s")
b.stroke([(139.5, 103), (144, 104.6), (148.5, 103)], 0.2, 0.8, 0.2, "sombra")                      # joelho
for x in (182, 186, 190): b.stroke([(x, 101.5), (x, 111.6)], 0.3, 0.7, 0.7, "sombra")             # dedos da mao
for x in (213, 216, 219, 222): b.stroke([(x, 108.4), (x, 112)], 0.3, 0.7, 0.9, "sombra")          # dedos do pe
b.dot(240, 92, 2.2, 2.0, "sombra")
# Orelha: centro (175, 180), meia largura 28, meia altura 46 (frente a esquerda)
E = lambda pts: [(175 + x * 28, 180 - y * 46) for x, y in pts]
b.poly(E(curve([(-.36, .52), (.05, .72), (.45, .66), (.66, .30), (.58, -.06), (.34, -.36), (.02, -.52), (-.26, -.40), (-.36, -.12), (-.18, .10), (-.36, .52)], 90)), "sombra")
b.poly(E(curve([(-.30, .02), (-.02, .20), (.22, .06), (.16, -.24), (-.06, -.38), (-.26, -.28), (-.30, .02)], 60)), "nariz")
b.stroke(E([(-.40, .50), (-.02, .74), (.46, .68), (.70, .30), (.60, -.10), (.36, -.40)]), 1.2, 3.0, 0.8, "boca")
b.stroke(E([(-.06, .40), (.24, .36), (.36, .08), (.26, -.18)]), 0.4, 1.7, 0.4, "pele")
b.poly([(244, 132), (256, 132), (256, 144), (244, 144)], "pano")
# ------------------------------------------------------------ roupa do Aprendiz (coluna da esquerda, 0 a 118)
def box(x, y, w, h, c): b.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)
box(0, 0, 118.8, 106, "linho")
left = curve([(36, -1), (43, 3.0), (51, 4.8), (55.4, 5.4)], 40); right = [(118 - x, y) for x, y in reversed(left)]
b.poly(left + [(59, 20)] + right, "pele"); b.stroke(left, 0.9, 0.9, 0.8, "linha"); b.stroke(right, 0.8, 0.9, 0.9, "linha"); b.stroke([(55.4, 5.4), (59, 20)], 0.7, 0.7, 0.6, "linha"); b.stroke([(62.6, 5.4), (59, 20)], 0.7, 0.7, 0.6, "linha")
for x0 in (0, 118): b.poly([(x0 - 14, 0), (x0 + 14, 0), (x0 + 14, 1.6), (x0 - 14, 1.6)], "linho_s")
for pts in ([(46, 44), (55, 47), (64, 46)], [(68, 50), (74, 47), (78, 42)], [(38, 51), (44, 48.5), (48, 48)], [(20, 50), (26, 46)], [(98, 50), (92, 46)], [(4, 40), (12, 45), (20, 44)], [(108, 47), (113, 43), (117, 41)], [(28, 21), (32, 27)], [(90, 21), (86, 27)]): b.stroke(pts, 0.2, 1.5, 0.2, "linho_s")
for pts in ([(40, 62), (44, 70)], [(50, 62), (48, 67)], [(70, 62), (68, 69)], [(80, 62), (83, 71)], [(8, 62), (6, 69)], [(20, 62), (23, 70)], [(108, 62), (106, 69)], [(72, 86), (73, 95), (71, 106)], [(30, 90), (29, 98), (31, 106)]): b.stroke(pts, 1.1, 0.8, 0.2, "linho_s")
box(0, 89.2, 118.8, 10.4, "linha"); box(0, 89.8, 118.8, 9.2, "vinho"); box(0, 105.2, 118.8, 1, "linho_s")
box(0, 106, 118.8, 12, "cinto"); box(0, 106, 118.8, 1.3, "couro_e"); box(0, 116.7, 118.8, 1.3, "couro_e")
b.dot(45, 112, 0.7, 0.8, "linha"); b.dot(41, 112, 0.7, 0.8, "linha")
box(51.6, 106.6, 11, 10.8, "linha"); box(52.3, 107.2, 9.6, 9.6, "metal"); box(54, 108.8, 6.2, 6.4, "linha"); box(54.5, 109.2, 5.2, 5.6, "cinto"); box(57, 111.3, 5.4, 1.5, "linha"); box(57.4, 111.6, 4.8, 0.9, "metal")
b.stroke([(74, 107.2), (78, 109), (79, 112), (78, 115), (74, 116.8)], 0.7, 0.7, 0.7, "linha")
box(0, 118, 60, 34, "linho"); box(0, 145.5, 60, 7, "linho_s")
for pts in ([(20, 124), (24, 133)], [(40, 124), (36, 132)], [(10, 128), (13, 136)]): b.stroke(pts, 0.2, 1.3, 0.2, "linho_s")
box(60, 118, 59, 34, "calca")
for pts in ([(82, 137), (89, 139.5), (95, 137.5)], [(84, 142), (90, 143.4)], [(64, 137), (70, 140)], [(110, 139), (115, 136)], [(98, 130), (103, 134)]): b.stroke(pts, 0.2, 1.1, 0.2, "calca_s")
box(0, 152, 119, 40, "bota"); box(0, 152, 59.4, 13.4, "bota_c"); box(0, 164.4, 59.4, 1.4, "linha")
for pts in ([(20, 178), (28, 180), (36, 178)], [(24, 182), (30, 183.4), (35, 182)], [(4, 176), (8, 179)], [(80, 165), (89, 167), (98, 165)]): b.stroke(pts, 0.2, 1.0, 0.2, "couro_e")
box(60, 181.0, 59, 0.8, "linha"); box(60, 181.8, 59, 5, "sola")
box(0, 190, 42, 46, "cabelo"); luck = random.Random(9)
for i in range(26):                                               # fios: claros no meio da mecha, escuros na raiz e na ponta
    x = luck.uniform(0, 42); y0 = luck.uniform(196, 208); b.stroke([(x, y0), (x + luck.uniform(-1, 1), y0 + 8), (x + luck.uniform(-1.5, 1.5), y0 + luck.uniform(12, 20))], .1, luck.uniform(.5, 1.9), .1, "cabelo_c")
for i in range(30):
    x = luck.uniform(0, 42); y0 = luck.choice((189, 190, luck.uniform(196, 214), luck.uniform(214, 222))); b.stroke([(x, y0), (x + luck.uniform(-.8, .8), y0 + 7), (x + luck.uniform(-1.2, 1.2), y0 + luck.uniform(12, 24))], .3, luck.uniform(.25, .8), .1, "cabelo_e")
box(44, 190, 18, 18, "bronze"); box(64, 190, 16, 16, "cinto")
body_im = b.done(); body_im.convert("RGB").save(os.path.join(HERE, "corpo.png")); dyed(body_im, [((0, 764, 168, 940), 128)]).save(os.path.join(HERE, "corpo_jogo.png"))
