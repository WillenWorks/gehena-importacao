"""Respiracao calma, pela anatomia: o diafragma empurra a barriga para a frente, as costelas de baixo abrem para os lados e o esterno sobe um pouco.
Costas, quadril e ombros quase nao se mexem; ombro que sobe e corpo que balanca sao de quem esta sem ar.
Vai na pele e na roupa como uma forma ("ar"), que o jogo enche e esvazia. O mesmo ritmo esta em PersonBody.cs."""
import math
SECONDS = 4.2                                                   # 14 por minuto, um adulto em repouso
DEEP = 2.2                                                      # a forma cheia e o bocejo; a respiracao comum usa 1 / DEEP dela
def _soft(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def _bell(z, at, low, high): return math.exp(-((z - at) / (low if z < at else high)) ** 2)
def air(t):
    """Quanto ar ha no instante t de 0 a 1: entra em 1,6 s, sai um pouco mais devagar e descansa vazio."""
    t %= 1; return _soft(t / .38) if t < .38 else 1 - _soft((t - .40) / .46)
def move(p):
    """Para onde um ponto do tronco vai numa respiracao comum, em metros."""
    x, y, z = p; a = abs(x); body = (1 - _soft((a - .165) / .03)) * _soft((z - .862) / .05) * (1 - _soft((z - 1.23) / .05)); front = _soft((.035 - y) / .11); middle = max(1 - (a / .20) ** 2, 0); s = 1 if x > 0 else -1
    belly, ribs, chest = _bell(z, .940, .05, .065), _bell(z, 1.035, .06, .06), _bell(z, 1.13, .08, .07)
    return (s * .0036 * ribs * _soft(a / .13) * body, -(.0085 * belly * middle + .0040 * ribs + .0042 * chest) * front * body, .0024 * chest * front * body)
def shape(ob):
    if not ob.data.shape_keys: ob.shape_key_add(name="normal")
    k = ob.shape_key_add(name="ar"); k.value = 0; far = 0
    for v, d in zip(ob.data.vertices, k.data): m = move(v.co); d.co = [c + DEEP * g for c, g in zip(v.co, m)]; far = max(far, math.dist((0, 0, 0), m))
    return far
