"""Medidas do rosto, sem Blender: usadas pelo modelo (rosto.py) e pela pintura (textura.py). x = lado, z = altura (735 = queixo, 1000 = topo), frente = -y."""
import math
# altura: meia largura, onde e mais largo (y), frente, costas, quina da frente, quina de tras (2 = redondo, mais = mais quadrado)
import medidas_molde as MM
LEVELS = [1000, 999, 997, 994, 990, 985, 979, 972, 964, 955, 945, 934, 922, 910, 892, 876, 862, 848, 834, 820, 808, 798, 788, 778, 768, 758, 749, 741, 735]
SKULL = [(z, MM.smooth(MM.HEAD_W, z), 10 if z > 850 else MM.smooth([(735, -58), (752, -40), (775, -20), (800, 0), (850, 10)], z), MM.smooth(MM.HEAD_F, z), MM.smooth(MM.HEAD_B, z), MM.smooth([(735, 2), (790, 2.05), (850, 2.25), (900, 2.2), (1000, 2)], z), MM.smooth([(735, 2), (850, 2.15), (1000, 2)], z)) for z in LEVELS]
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
def sculpt(x, z):
    """Quanto a pele sai (ou entra) em cada ponto da frente. No meio, segue o perfil do desenho; a largura muda da ponte ao queixo."""
    a = abs(x); top = MM.PROFILE[0][0]; mid = MM.smooth(MM.PROFILE, z) - MM.smooth(MM.HEAD_F, z) if z < top else 0
    w = MM.smooth([(735, 26), (757, 27), (772, 30), (781, 31), (790, 24), (799, 14), (805, 11.5), (813, 10), (826, 7), (845, 6.5), (858, 9), (875, 24)], z)
    return (mid * math.exp(-(a / w) ** 2) + 2.6 * g(a, 9.5, 4.5) * g(z, 806, 6) + 3 * g(a, 44, 26) * g(z, 886, 9)
            - 5.5 * g(a, 46, 24) * g(z, 858, 15) + 3 * g(a, 56, 20) * g(z, 820, 18))
def skin(t, z, out=0.0):
    x, y, z = surf(t, z); c = max(math.cos(t), 0)
    if c > 0: k = min(c * 2.2, 1); y -= sculpt(x, z) * k + out
    return (x, y, z + min(max((800 - z) / 60, 0), 1) * 0)       # por baixo, o maxilar sobe ate o pescoco
def behind(x, z, depth):
    """Ponto atras dos labios, sem o relevo do nariz e da boca."""
    a = surf(turn_of(x, z), z); return (a[0], a[1] + depth - 1, z + min(max((800 - z) / 60, 0), 1) * 0)
def at(x, z, out=0.0): return skin(turn_of(x, z), z, out)
# ------------------------------------------------------------ lugar na pintura: 4096 x 2048
def flat_x(t, z):
    """Lugar no mapa plano da pele: -100 a 100 na frente, ate 200 atras."""
    x = surf(t, z)[0] / level(z)[0] * 100; return x if math.cos(t) >= 0 else math.copysign(200, t) - x
def uv_of(t, z, front=None):
    x = surf(t, z)[0]; ahead = math.cos(t) >= 0; side = ahead if front is None else front; x = x if side == ahead else math.copysign(2 * level(z)[0], x) - x; u = 0.5 + x / 400 if side else 1 - x / 400 if t > 0 else -x / 400
    return (min(max(u, 0.001), 0.999), 1 - min(max((1002 - z) / 280, 0), 0.998) * 0.75)
SWATCH = ["linha", "branco", "branco_s", "sombra", "nariz", "fundo", "dentes", "lingua", "rubor", "cabelo", "pele", "boca", "sobrancelha"]
def swatch(name): i = SWATCH.index(name); return ((i * 160 + 80) / 4096, 1 - (1536 + 90) / 2048)
IRIS = (3600, 1792, 236)                                          # centro e raio, em pixels
# ------------------------------------------------------------ olhos: canto de dentro, canto de fora, e quanto as palpebras se afastam da linha entre eles
IN, OUT = (25.0, 850.5), (69.0, 857.5); TOP, LOW = 11.8, 12.0
GAZE = 47.6                                                       # centro da iris: no meio do olho; mais para dentro, fica vesgo
def ease(points, t):
    i = min(next((i for i in range(len(points) - 1) if t <= points[i + 1][0]), len(points) - 2), len(points) - 2); p = [points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]]
    h = p[2][0] - p[1][0]; s = (t - p[1][0]) / h; m0 = (p[2][1] - p[0][1]) / (p[2][0] - p[0][0]) * h; m1 = (p[3][1] - p[1][1]) / (p[3][0] - p[1][0]) * h
    return (2 * s ** 3 - 3 * s * s + 1) * p[1][1] + (s ** 3 - 2 * s * s + s) * m0 + (3 * s * s - 2 * s ** 3) * p[2][1] + (s ** 3 - s * s) * m1
UPPER = [(0, 0), (.08, .46), (.26, .94), (.50, 1), (.76, .74), (.92, .32), (1, 0)]; LOWER = [(0, 0), (.18, .36), (.45, .86), (.70, 1), (.90, .60), (1, 0)]
# Expressao: olho (abertura de cima, de baixo, inclinacao: + bravo, - triste) ou fechado (curva, inclinacao); iris; sobrancelha (dentro, meio, fora, grossura);
# boca (meia largura, cantos, sobe, desce, quadrada, torta); queixo desce; dentes de cima e de baixo (None = escondidos, "junta" = cerrados); lingua
FACES = {
    "neutro": dict(eye=(1, 1, .10), brow=(873, 883.5, 877, 1), mouth=(15.5, .3, .8, .8, 2, 0)),
    "esforco": dict(eye=(.74, .74, .70), brow=(865, 879, 888, 1.12), mouth=(20, -1, 6.5, 9, 4, 0), teeth=("junta", "junta"), frown=1, sweat=1),
    "dor": dict(shut=(1.5, 8), brow=(864, 877, 879, 1.05), mouth=(18, -3.5, 6.5, 6.5, 3.6, 0), teeth=("junta", "junta"), frown=1, sweat=.5),
    "alegria": dict(shut=(9, 0), brow=(882, 893, 885, .95), mouth=(24, 7, 1.5, 17, 2.2, 0), teeth=(7, None), tongue=1, blush=1, jaw=2),
    "caido": dict(eye=(.10, .52, -.75), look=(0, -4.5), brow=(886, 884, 870, .95), mouth=(9, -1.5, 3.6, 4.6, 2.2, 1.5), tongue=.5, jaw=1, frown=.6),
    "piscando": dict(shut=(-9, 0), brow=(872, 882, 876, 1), mouth=(15.5, .3, .8, .8, 2, 0)),
    "bravo": dict(eye=(.66, .80, .90), brow=(863, 878, 889, 1.18), mouth=(16, -3.6, 1.2, 1.1, 2, 0), frown=1),
    "triste": dict(eye=(.76, .95, -.75), brow=(890, 887, 872, .95), mouth=(13, -4.5, 1.1, 1.1, 2, 0), tear=1),
    "surpreso": dict(eye=(1.28, 1.25, 0), iris=.80, brow=(890, 901, 892, .95), mouth=(8, 0, 9, 11, 2, 0), tongue=.7, jaw=4),
    "desconfiado": dict(eye=(.58, .60, .25), other=(.76, .74, .1), look=(4.5, 0), brow=(868, 878, 876, 1.05), lift=13, mouth=(15, 0, .9, .9, 2, 2.8)),
    "sono": dict(eye=(.24, .85, -.35), look=(0, -2.5), brow=(880, 885, 875, .95), mouth=(12, -1.2, .8, .8, 2, 0)),
    "bocejo": dict(shut=(5.5, -4), brow=(885, 889, 873, 1), mouth=(14.5, 0, 10, 22, 2.3, 0), teeth=(5, None), tongue=1, jaw=7, tears=1, frown=1),
    "grito": dict(eye=(.84, .86, .85), brow=(862, 880, 893, 1.2), mouth=(17.5, 1, 9, 20, 2.7, 0), teeth=(6, 4), tongue=.8, jaw=6, frown=1)}
def lids(face, right, t):
    """Beiradas de cima e de baixo do olho em t (0 = canto de dentro, 1 = de fora)."""
    e = FACES[face]; z = IN[1] + (OUT[1] - IN[1]) * t; x = IN[0] + (OUT[0] - IN[0]) * t
    if "shut" in e: k, s = e["shut"]; m = z + k * 4 * t * (1 - t) + s * (t - .5) - 2; gap = .3 * min(4 * t * (1 - t) * 1.6, 1); return (x, m + gap), (x, m - gap)
    a, b, s = e["other"] if right and "other" in e else e["eye"]
    return (x, z + a * TOP * ease(UPPER, t) * (1 + s * (t - .5) * 1.5)), (x, z - b * LOW * ease(LOWER, t))
MOUTH = 781
def lips(face, u):
    w, c, up, dn, p, slant = FACES[face]["mouth"]; w *= 1.46; m = MOUTH + c * u * u + slant * u; k = 1 - abs(u) ** p; return (w * u, m + up * k), (w * u, m - dn * k)
