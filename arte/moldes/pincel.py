"""Textura de pincel que se repete: R = manchas de tinta, G = tracos finos de pena, B = manchas grandes. Uso: python pincel.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
N = 512; HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(11)
def tiled(draw_one, count, blur):
    im = Image.new("L", (N * 3, N * 3), 128)
    for _ in range(count):
        one = draw_one()
        for ox in (0, N, 2 * N):
            for oy in (0, N, 2 * N): one(im, ox, oy)
    return im.filter(ImageFilter.GaussianBlur(blur)).crop((N, N, 2 * N, 2 * N))
def dab(size, spread):
    def make():
        x, y, a, w, h, v = R.random() * N, R.random() * N, R.gauss(-0.9, .5), size * R.uniform(.6, 1.6), size * R.uniform(.18, .4), int(128 + R.uniform(-1, 1) * spread)
        pts = [(math.cos(t) * w * (1 + .12 * math.sin(3 * t + v)), math.sin(t) * h) for t in [i * math.pi / 10 for i in range(20)]]; pts = [(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a)) for p, q in pts]
        return lambda im, ox, oy: ImageDraw.Draw(im).polygon([(p + ox, q + oy) for p, q in pts], fill=v)
    return make
def pen():
    x, y, a, l, w = R.random() * N, R.random() * N, -0.95 + R.gauss(0, .06), R.uniform(60, 170), R.choice((1, 1, 2)); v = int(R.uniform(20, 90))
    return lambda im, ox, oy: ImageDraw.Draw(im).line([(x + ox, y + oy), (x + ox + l * math.cos(a) / 2 + 3, y + oy + l * math.sin(a) / 2), (x + ox + l * math.cos(a), y + oy + l * math.sin(a))], fill=v, width=w)
Image.merge("RGB", (tiled(dab(46, 110), 900, 1.6), tiled(pen, 420, .7), tiled(dab(120, 110), 220, 14))).save(os.path.join(HERE, "pincel.png"))
