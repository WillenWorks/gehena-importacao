"""Medidas do rosto, sem Blender: usadas pelo modelo (rosto.py) e pela pintura (textura.py). x = lado, z = altura (735 = queixo, 1000 = topo), frente = -y."""
import math
# altura: meia largura, onde e mais largo (y), frente, costas, quina da frente, quina de tras (2 = redondo, mais = mais quadrado)
SKULL = [(1000, 14, 10, 4, 26, 2, 2), (993, 48, 10, 42, 60, 2, 2), (978, 74, 10, 70, 87, 2.1, 2.1), (955, 90, 10, 89, 105, 2.15, 2.15), (925, 97, 10, 99, 115, 2.2, 2.2), (890, 98, 12, 102, 118, 2.3, 2.2),
         (858, 95, 14, 99, 114, 2.35, 2.2), (836, 94.5, 12, 100, 106, 2.3, 2.2), (812, 93, 6, 101, 93, 2.2, 2.2), (790, 87, -2, 100, 75, 2.1, 2.2), (770, 75, -10, 98, 57, 2.0, 2.1), (752, 57, -24, 93, 35, 1.95, 2), (740, 36, -40, 87, 8, 1.95, 2), (732, 13, -58, 79, -34, 2, 2)]
def level(z):
    """Medidas na altura z, com curva suave entre as linhas da tabela."""
    k = SKULL; z = min(max(z, k[-1][0]), k[0][0]); i = next(i for i in range(len(k) - 1) if k[i + 1][0] <= z)
    a, b = k[i], k[i + 1]; h = b[0] - a[0]; t = (z - a[0]) / h; out = []
    for j in range(1, 7):
        s = (b[j] - a[j]) / h; m0 = s if i == 0 else ((a[j] - k[i - 1][j]) / (a[0] - k[i - 1][0]) + s) / 2; m1 = s if i == len(k) - 2 else ((k[i + 2][j] - b[j]) / (k[i + 2][0] - b[0]) + s) / 2
        out.append((2 * t ** 3 - 3 * t * t + 1) * a[j] + (t ** 3 - 2 * t * t + t) * h * m0 + (3 * t * t - 2 * t ** 3) * b[j] + (t ** 3 - t * t) * h * m1)
    return out
def power(v, n): return math.copysign(abs(v) ** (2 / n), v)
def surf(t, z):
    """Cranio liso. t = volta ao redor da cabeca: 0 na frente, +90 graus do lado esquerdo dele, 180 atras."""
    rx, cy, f, b, ef, eb = level(z); c = math.cos(t)
    return (rx * power(math.sin(t), ef), cy - (f + cy) * power(c, ef), z) if c >= 0 else (rx * power(math.sin(t), eb), cy - (b - cy) * power(c, eb), z)
def turn_of(x, z): rx, _, _, _, ef, _ = level(z); return math.copysign(math.asin(min(abs(x) / rx, 1) ** (ef / 2)), x)
def g(v, at, wide): return math.exp(-((v - at) / wide) ** 2)
def along(points, v):
    if v <= points[0][0] or v >= points[-1][0]: return 0
    for (a, p), (b, q) in zip(points, points[1:]):
        if v <= b: t = (v - a) / (b - a); t = t * t * (3 - 2 * t) if p * q == 0 else t; return p + (q - p) * t
NOSE = [(787, 0), (793, 3), (798, 11), (804, 17.5), (810, 17), (820, 13.5), (832, 10), (846, 7.5), (860, 6), (880, 0)]
def sculpt(x, z):
    """Quanto a pele sai (ou entra) em cada ponto da frente: orbita, ponte do nariz, macas, labios, queixo."""
    a = abs(x)
    return (along(NOSE, z) * math.exp(-(x / (6.5 + 4.5 * g(z, 803, 14))) ** 2) + 3.5 * g(a, 9.5, 4.5) * g(z, 803, 6) + 3.5 * g(a, 34, 28) * g(z, 884, 11)
            - 7 * g(a, 36, 24) * g(z, 850, 17) + 4.5 * g(a, 50, 20) * g(z, 812, 18)
            + 4.5 * g(x, 0, 21) * g(z, 783, 11) - 3 * g(x, 0, 15) * g(z, 768, 5.5) + 5 * g(x, 0, 17) * g(z, 747, 11))
def skin(t, z, out=0.0):
    x, y, z = surf(t, z); c = max(math.cos(t), 0)
    if c > 0: k = min(c * 2.2, 1); y -= sculpt(x, z) * k + out
    return (x, y, z + min(max((800 - z) / 60, 0), 1) * max(y + 72, 0) * 0.30)       # por baixo, o maxilar sobe ate o pescoco
def behind(x, z, depth):
    """Ponto atras dos labios, sem o relevo do nariz e da boca."""
    a = surf(turn_of(x, z), z); return (a[0], a[1] + depth - 3 * g(x, 0, 21), z + min(max((800 - z) / 60, 0), 1) * max(a[1] + 72, 0) * 0.30)
def at(x, z, out=0.0): return skin(turn_of(x, z), z, out)
# ------------------------------------------------------------ lugar na pintura: 4096 x 2048
def flat_x(t, z):
    """Lugar no mapa plano da pele: -100 a 100 na frente, ate 200 atras."""
    x = surf(t, z)[0] / level(z)[0] * 100; return x if math.cos(t) >= 0 else math.copysign(200, t) - x
def uv_of(t, z, front=None):
    x = surf(t, z)[0]; u = 0.5 + x / 400 if (math.cos(t) >= 0 if front is None else front) else 1 - x / 400 if t > 0 else -x / 400
    return (min(max(u, 0.001), 0.999), 1 - min(max((1002 - z) / 280, 0), 0.998) * 0.75)
SWATCH = ["linha", "branco", "branco_s", "sombra", "nariz", "fundo", "dentes", "lingua", "rubor", "cabelo", "pele", "boca", "sobrancelha"]
def swatch(name): i = SWATCH.index(name); return ((i * 160 + 80) / 4096, 1 - (1536 + 90) / 2048)
IRIS = (3600, 1792, 236)                                          # centro e raio, em pixels
# ------------------------------------------------------------ olhos: canto de dentro, canto de fora, e quanto as palpebras se afastam da linha entre eles
IN, OUT = (16.5, 839.0), (61.0, 847.0); TOP, LOW = 17.0, 12.5
def ease(points, t):
    i = min(next((i for i in range(len(points) - 1) if t <= points[i + 1][0]), len(points) - 2), len(points) - 2); p = [points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]]
    h = p[2][0] - p[1][0]; s = (t - p[1][0]) / h; m0 = (p[2][1] - p[0][1]) / (p[2][0] - p[0][0]) * h; m1 = (p[3][1] - p[1][1]) / (p[3][0] - p[1][0]) * h
    return (2 * s ** 3 - 3 * s * s + 1) * p[1][1] + (s ** 3 - 2 * s * s + s) * m0 + (3 * s * s - 2 * s ** 3) * p[2][1] + (s ** 3 - s * s) * m1
UPPER = [(0, 0), (.09, .50), (.27, .93), (.48, 1), (.74, .80), (.91, .42), (1, 0)]; LOWER = [(0, 0), (.18, .36), (.45, .86), (.70, 1), (.90, .60), (1, 0)]
# Expressao: olho (abertura de cima, de baixo, inclinacao: + bravo, - triste) ou fechado (curva, inclinacao); iris; sobrancelha (dentro, meio, fora, grossura);
# boca (meia largura, cantos, sobe, desce, quadrada, torta); queixo desce; dentes de cima e de baixo (None = escondidos, "junta" = cerrados); lingua
FACES = {
    "neutro": dict(eye=(.92, 1, .30), brow=(869, 881, 879, 1.05), mouth=(14, 1.2, .9, .9, 2, 0)),
    "esforco": dict(eye=(.70, .72, .75), brow=(864, 880, 890, 1.12), mouth=(19, -1, 6.5, 9, 4, 0), teeth=("junta", "junta"), frown=1),
    "dor": dict(shut=(2, 11), brow=(864, 876, 878, 1.05), mouth=(17, -4.5, 7.5, 7, 3.4, 0), teeth=("junta", "junta"), frown=1),
    "alegria": dict(shut=(14, 0), brow=(886, 898, 889, .95), mouth=(22, 7.5, 1.5, 18, 2.2, 0), teeth=(7, None), tongue=1, blush=1, jaw=2),
    "caido": dict(shut=(-9, -5), brow=(886, 885, 873, .95), mouth=(7, 0, 4, 5, 2, 0), tongue=.6, jaw=1),
    "piscando": dict(shut=(-11, 0), brow=(868, 880, 878, 1.05), mouth=(14, 1.2, .9, .9, 2, 0)),
    "bravo": dict(eye=(.62, .78, .95), brow=(861, 878, 892, 1.2), mouth=(16, -6, 1.6, 1.4, 2, 0), frown=1),
    "triste": dict(eye=(.80, .95, -.75), brow=(893, 889, 873, .95), mouth=(12, -5, 1.2, 1.2, 2, 0), tear=1),
    "surpreso": dict(eye=(1.24, 1.22, 0), iris=.74, brow=(894, 906, 896, .95), mouth=(9, 0, 9, 11, 2, 0), tongue=.7, jaw=4),
    "desconfiado": dict(eye=(.52, .55, .25), other=(.72, .70, .1), look=(4.5, 0), brow=(868, 877, 877, 1.05), lift=17, mouth=(15, 0, 1, 1, 2, 3.2)),
    "sono": dict(eye=(.26, .85, -.35), look=(0, -3), brow=(883, 887, 877, .95), mouth=(11, -1.5, .9, .9, 2, 0)),
    "bocejo": dict(shut=(7, -5), brow=(888, 892, 874, 1), mouth=(16, 0, 10, 22, 2.3, 0), teeth=(5, None), tongue=1, jaw=7, tears=1, frown=1)}
def lids(face, right, t):
    """Beiradas de cima e de baixo do olho em t (0 = canto de dentro, 1 = de fora)."""
    e = FACES[face]; z = IN[1] + (OUT[1] - IN[1]) * t; x = IN[0] + (OUT[0] - IN[0]) * t
    if "shut" in e: k, s = e["shut"]; m = z + k * 4 * t * (1 - t) + s * (t - .5) - 2; gap = .3 * min(4 * t * (1 - t) * 1.6, 1); return (x, m + gap), (x, m - gap)
    a, b, s = e["other"] if right and "other" in e else e["eye"]
    return (x, z + a * TOP * ease(UPPER, t) * (1 + s * (t - .5) * 1.5)), (x, z - b * LOW * ease(LOWER, t))
MOUTH = 781
def lips(face, u):
    w, c, up, dn, p, slant = FACES[face]["mouth"]; w *= 1.14; m = MOUTH + c * u * u + slant * u; k = 1 - abs(u) ** p; return (w * u, m + up * k), (w * u, m - dn * k)
