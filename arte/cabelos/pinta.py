"""Poe os fios de cabelo na pintura do corpo e marca no alfa o que muda de cor: 255 nada, 191 pele, 128 cabelo, 0 iris.
Tambem pinta uma pessoa inteira com as cores escolhidas, para as fotos no Blender. Uso: python pinta.py"""
import os, sys, random
import math
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path.insert(0, BODY); import rosto_medidas as M
STRIP = (124, 172, 126, 22); REF = dict(cabelo="54463D", olhos="6E4A2E", pele="EBC3A2")
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lin(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def back(c): return c * 12.92 if c <= .0031308 else 1.055 * min(c, 1) ** (1 / 2.4) - .055
def body():
    im = Image.open(os.path.join(BODY, "corpo_pronto.png")).convert("RGB"); s = im.width / 256; x, y, w, h = [round(v * s) for v in STRIP]; k = 3; p = Image.new("RGB", (w * k, h * k), rgb(REF["cabelo"])); d = ImageDraw.Draw(p); luck = random.Random(4); W, H = p.size
    mixc = lambda a, b, t: tuple(round(i + (j - i) * t) for i, j in zip(a, b)); base, dark, clear = rgb("54463D"), rgb("352B27"), rgb("6E5D50")
    for n, color, lo, hi in ((26, clear, .25, .75), (34, dark, .3, .9)):                     # fios compridos, cada um afinando nas pontas
        for _ in range(n):
            v = luck.uniform(0, H); a = luck.uniform(-.1, .7) * W; l = luck.uniform(.25, .7) * W; fat = luck.uniform(1.5, 7) * k / 2; amp = luck.uniform(-6, 6) * k; c = mixc(base, color, luck.uniform(lo, hi))
            for i in range(int(l / 2)):
                t = i / (l / 2); r = fat * math.sin(math.pi * t) ** .7 / 2; px, py = a + l * t, v + amp * math.sin(t * 2.4)
                for q in (py - H, py, py + H): d.ellipse((px - r, q - r, px + r, q + r), fill=c)      # emenda em cima e embaixo
    im.paste(p.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)), (x, y)); a = Image.new("L", im.size, 191); a.paste(255, (0, 0, round(121 * s), round(129.4 * s))); a.paste(128, (x - 6, y - 6, x + w + 6, y + h + 6)); im.putalpha(a); return im
def face():
    im = Image.open(os.path.join(BODY, "rosto_jogo_medio.png")); a = im.getchannel("A"); skin = Image.new("L", im.size, 0); skin.paste(255, (0, 0, 4096, 1536))
    for n in ("sombra", "nariz", "rubor", "pele", "boca"): i = M.SWATCH.index(n); skin.paste(255, (i * 160, 1536, i * 160 + 160, 1712))
    a.paste(191, (0, 0), Image.composite(skin, Image.new("L", im.size, 0), a.point(lambda v: 255 if v == 255 else 0))); im.putalpha(a); return im
def dye(im, cabelo, olhos, pele):
    """Troca as cores na mesma conta do jogo: a cor pintada vezes (cor nova / cor de partida), em luz de verdade."""
    k = im.getchannel("A"); base = im.convert("RGB"); out = base.copy()
    for n, c, lo, hi in (("pele", pele, 160, 223), ("cabelo", cabelo, 64, 159), ("olhos", olhos, 0, 63)):
        table = [round(255 * back(lin(v / 255) * lin(x / 255) / lin(y / 255))) for x, y in zip(rgb(c), rgb(REF[n])) for v in range(256)]; out.paste(base.point(table), (0, 0), k.point(lambda v: 255 if lo <= v <= hi else 0))
    return out
if __name__ == "__main__":
    body().save(os.path.join(HERE, "corpo_cores.png")); face().save(os.path.join(HERE, "rosto_cores.png"))
