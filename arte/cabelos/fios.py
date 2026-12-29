"""Desenha os fios: fios.png, 1024 x 1024. R = claridade (0,5 = a cor escolhida), G = numero do fio (quebra a luz e o brilho), B = tinta da linha, A = onde ha cabelo.
De cima para baixo, 768: 10 colunas de 96 (0-7 mechas de pontas abertas, 8-9 pontas cortadas) e uma de 64 (fios soltos). Embaixo, 256: cabelo cheio, emenda dos lados, com a raiz desfiada no fim."""
import os, math, random; from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); Q = 4; soft = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1))
class Sheet:
    def __init__(s, w, h, wrap=False): s.w, s.h, s.wrap = w * Q, h * Q, wrap; s.im = [Image.new("L", (s.w, s.h), c) for c in (120, 128, 0, 0)]; s.d = [ImageDraw.Draw(i) for i in s.im]
    def poly(s, left, right, value=None, noise=None, ink=None, cover=None):
        for off in ((-s.w, 0, s.w) if s.wrap else (0,)):
            pts = [(x + off, y) for x, y in left] + [(x + off, y) for x, y in right[::-1]]
            for d, v in zip(s.d, (value, noise, ink, cover)):
                if v is not None: d.polygon(pts, fill=int(min(max(v, 0), 255)))
    def stroke(s, path, fat, **k):
        n = len(path); L, R = [], []
        for i, (x, y) in enumerate(path): f = fat(i / (n - 1)) * Q / 2; L.append((x - f, y)); R.append((x + f, y))
        s.poly(L, R, **k)
    def done(s, blur=.5): return Image.merge("RGBA", [i.filter(ImageFilter.GaussianBlur(blur * Q)).resize((s.w // Q, s.h // Q), Image.BOX) for i in s.im[:3]] + [s.im[3].resize((s.w // Q, s.h // Q), Image.BOX)])
def lock(s, r, x0, x1, w0, w1, y0, y1, tone, tip=1.0, bend=0.0, power=.75, strands=9, ink=3.4):
    """Um lote de fios: nasce em x0, termina em ponta em x1, com linha de grossura viva dos lados e fios dentro."""
    N = 70; ts = [i / (N - 1) for i in range(N)]; mid = [(x0 + (x1 - x0) * soft(t) + bend * math.sin(math.pi * t * 1.15)) * Q for t in ts]; ys = [(y0 + (y1 - y0) * t) * Q for t in ts]
    half = [((w0 + (w1 - w0) * soft(t * 1.4)) * (max(1 - max(t - .30, 0) / .70, 0) ** power if tip else 1)) * Q for t in ts]; side = lambda k: [(m + h * k, y) for m, h, y in zip(mid, half, ys)]
    s.poly(side(-1), side(1), value=tone, noise=r.randint(70, 185), ink=0, cover=255)
    for i in range(strands):                                              # fios: claros e escuros, cada um com comeco e fim proprios
        k = r.uniform(-.92, .92); a, b = sorted((r.uniform(-.1, .9), r.uniform(.1, 1.0))); b = max(b, a + .25); a = int(max(a, 0) * (N - 1)); b = int(min(b, 1) * (N - 1)); light = r.random() < .5; line = side(k)[a:b + 1]; f = r.uniform(1.0, 4.6) * (1 if light else .8)
        if len(line) > 3: s.stroke(line, lambda t, f=f: f * math.sin(math.pi * min(max(t, .02), .98)) ** .8, value=tone + (r.uniform(9, 34) if light else -r.uniform(10, 36)), noise=r.randint(20, 235))
    for k in (-1, 1):                                                       # a linha engrossa e some, como pena na mao
        q, fat = r.uniform(0, 6.28), ink * r.uniform(.6, 1.15); s.stroke(side(k * .97), lambda t: fat * (.25 + .75 * soft((t - .08) / .5)) * (.72 + .28 * math.sin(q + t * 9)) + .2, value=tone * .8, ink=235, cover=255)
def clump(seed, blunt=False):
    r = random.Random(seed); s = Sheet(96, 768); H = 764; n = 4 if blunt else r.choice((2, 3, 3, 3)); order = list(range(n)); r.shuffle(order); drift = r.uniform(-9, 9)
    lock(s, r, 48, 48 + drift * .4, 40, 30 if not blunt else 41, -8, H * (.90 if not blunt else .955), 106, bend=drift * .3, power=.50 if not blunt else .06, strands=12, ink=2.6, tip=1.0)
    for i in order:
        c = 48 + (i - (n - 1) / 2) * 76 / n; main = i == n // 2; w = 76 / n * r.uniform(.62, .84)
        if blunt: lock(s, r, c, c + r.uniform(-2, 2), w, w * .95, -8, H * r.uniform(.955, 1.0), r.uniform(116, 134), bend=r.uniform(-2, 2), power=.10, strands=9, ink=2.4)
        else: lock(s, r, c, 48 + (c - 48) * r.uniform(.62, 1.0) + drift * .8, w * (1.1 if main else 1), w * r.uniform(.85, 1.1), -8, H * (r.uniform(.95, 1) if main else r.uniform(.74, .95)), r.uniform(112, 138), bend=r.uniform(-5, 5) + drift * .3, power=r.uniform(.42, .62), strands=11)
    for _ in range(1): x = r.uniform(12, 84); y = r.uniform(.45, .7) * H; lock(s, r, x, x + r.uniform(-12, 12), 1.9, 1.7, y, min(y + r.uniform(.2, .36) * H, H), r.uniform(96, 140), bend=r.uniform(-4, 4), strands=0, ink=1.0)
    return s.done()
def loose(seed):
    r = random.Random(seed); s = Sheet(64, 768)
    for i in range(3): x = 14 + i * 18; lock(s, r, x, x + r.uniform(-8, 8), 4.6 - i, 4.0 - i, -8, 764 * (1 - i * .16), r.uniform(110, 135), bend=r.uniform(-7, 7), strands=2, ink=1.5)
    return s.done()
def full(seed):
    r = random.Random(seed); s = Sheet(1024, 256, True); s.poly([(0, 0), (0, 214 * Q)], [(s.w, 0), (s.w, 214 * Q)], value=100, cover=255)
    for i in sorted(range(110), key=lambda _: r.random()): x = i * 1024 / 110 + r.uniform(-5, 5); lock(s, r, x, x + r.uniform(-6, 6), r.uniform(6, 14), r.uniform(5, 10), -20, r.uniform(224, 254), r.uniform(92, 124), bend=r.uniform(-3, 3), power=r.uniform(.5, .8), strands=5, ink=.8)
    return s.done()
if __name__ == "__main__":
    im = Image.new("RGBA", (1024, 1024), (110, 128, 0, 0))
    for i in range(10): im.paste(clump(40 + i, i > 7), (i * 96, 0))
    im.paste(loose(5), (960, 0)); im.paste(full(9), (0, 768)); im.save(os.path.join(HERE, "fios.png"))
    v = Image.new("RGB", im.size, (205, 170, 150)); g = im.getchannel("R").point(lambda x: min(x, 255)); ink = im.getchannel("B"); c = Image.composite(Image.new("RGB", im.size, (30, 18, 16)), Image.merge("RGB", [g.point(lambda x, k=k: min(int(x * k / 128), 255)) for k in (150, 104, 74)]), ink); v.paste(c, (0, 0), im.getchannel("A")); v.save(os.path.join(HERE, "x.png"))
