"""Pegada: fecha cada dedo ate encostar no cabo, junta por junta, em vez de fechar o punho e por a arma por cima.
Contas em centimetros na mao esquerda aberta: x para a ponta dos dedos, -y para o polegar, -z para fora da palma. A tabela pega.json tem a mao pronta para cada inclinacao da arma. Usado por maos.py."""
import math, os, sys, json
import numpy as np
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE_)
import regioes as RG
CM = RG.HK * .175; SOFT = .12                                    # a carne cede pouco mais de 1 mm
def cm(q): return np.array([(q[0] - RG.W0) * CM, q[1] * CM, q[2] * CM]), q[3] * CM
CHAIN = {f: [cm(q) for q in (p[1], p[3], p[5], p[6])] for f, p in RG.FINGERS.items()}
THUMB = [cm(RG.THUMB[i]) for i in (1, 2, 4, 6)]
LIMIT = {"indicador": (88, 105, 62), "medio": (92, 108, 66), "anelar": (96, 108, 66), "minimo": (98, 104, 66)}
SIDE = {f: [0., 0., 0.] for f in CHAIN}                        # quanto cada parte do dedo se inclina para o vizinho; achado por together()
def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({"X": [[1, 0, 0], [0, c, -s], [0, s, c]], "Y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "Z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])
def handle(at, tilt): a = math.radians(tilt); return np.array(at, float), np.array([math.sin(a), -math.cos(a), 0])
def gap_line(a, b, ra, rb, line, r, n=9):
    """Menor folga entre um pedaco de dedo e o cabo."""
    p, d = line; t = np.linspace(0, 1, n)[:, None]; q = a + (b - a) * t - p; far = np.linalg.norm(q - (q @ d)[:, None] * d, axis=1); return float(np.min(far - (ra + (rb - ra) * t[:, 0]) - r))
def gap_seg(a, b, ra, c, d, rc, n=9):
    t = np.linspace(0, 1, n)[:, None]; p, q = a + (b - a) * t, c + (d - c) * t; return float(np.min(np.linalg.norm(p[:, None] - q[None], axis=2)) - ra - rc)
def chain(f, turns):
    """Lugares das juntas com a dobra dada (graus em cada junta). O dedo primeiro se inclina para o vizinho, ainda esticado, e so depois dobra: assim a inclinacao vale mesmo com o punho fechado."""
    q = CHAIN[f]; m = np.eye(3); p = [q[0][0]]
    for i in range(3): m = m @ rot("Y", turns[i]) @ rot("Z", SIDE[f][i]); p.append(p[-1] + m @ (q[i + 1][0] - q[i][0]))
    return p
def close(f, line, r):
    q = CHAIN[f]; turns = [0., 0., 0.]
    for i in range(3):
        best = 0.
        def stop(deg):
            turns[i] = deg; p = chain(f, turns); return deg > 0 and gap_line(p[i], p[i + 1], q[i][1], q[i + 1][1], line, r) < -SOFT or i > 0 and p[3][2] > -2.3 and deg > 40      # encostou, ou a ponta chegou na palma
        for step in (6., .5):                                   # de seis em seis graus, e depois fino
            while best + step <= LIMIT[f][i] and not stop(best + step): best += step
        turns[i] = best
        if i < 2:                                               # se a proxima parte ja nasce dentro do cabo, esta junta abre um pouco
            while turns[i] > 0:
                p = chain(f, turns)
                if gap_line(p[i + 1], p[i + 1] + (p[i + 2] - p[i + 1]) * .3, q[i + 1][1], q[i + 1][1], line, r) > -SOFT * 1.5: break
                turns[i] -= 1
    p = chain(f, turns); return turns, [gap_line(p[i], p[i + 1], q[i][1], q[i + 1][1], line, r) for i in range(3)], p
def between(f, g, i):
    """Folga entre a parte i de dois dedos vizinhos, medida nas duas pontas dela."""
    a, b = DONE[f][2], DONE[g][2]; out = []
    for k in (i, i + 1):
        q = a[k + 1] if k < 3 else a[3]; q = a[k]; rq = CHAIN[f][k][1]; best = 9.
        for j in range(3):
            d = b[j + 1] - b[j]; t = min(max(float((q - b[j]) @ d / (d @ d)), 0), 1); best = min(best, float(np.linalg.norm(q - b[j] - d * t)) - rq - (CHAIN[g][j][1] * (1 - t) + CHAIN[g][j + 1][1] * t))
        out.append(best)
    return out[1]
DONE = {}
REACH_ = {0: 16., 1: 8., 2: 6.}; WIDER = {"minimo": 1.7}                                # quanto cada junta aceita ir para o lado
def grip(at, tilt, r):
    """Fecha o medio, encosta o indicador e o anelar nele, e o minimo no anelar."""
    line = handle(at, tilt); SIDE["medio"][:] = [2.5, 0, 0]; DONE["medio"] = close("medio", line, r)
    for f, g, s in (("indicador", "medio", 1), ("anelar", "medio", -1), ("minimo", "anelar", -1)):
        SIDE[f][:] = [0., 0., 0.]
        for i in range(3):
            lo, hi = -4., REACH_[i] * WIDER.get(f, 1)
            for _ in range(9):
                mid = (lo + hi) / 2; SIDE[f][i] = s * mid; DONE[f] = close(f, line, r)
                if between(f, g, i) > -.16: lo = mid
                else: hi = mid
            SIDE[f][i] = s * lo
        DONE[f] = close(f, line, r)
    return {f: (*DONE[f], list(SIDE[f])) for f in CHAIN}
# Polegar: 7 giros. Vai para o outro lado do cabo e deita por cima do indicador e do medio.
def thumb_chain(x):
    m = rot("Z", x[2]) @ rot("Y", x[1]) @ rot("X", x[0]); p = [THUMB[0][0]]; ms = [m]; p.append(p[0] + m @ (THUMB[1][0] - THUMB[0][0]))
    m = m @ rot("Z", x[4]) @ rot("Y", x[3]); ms.append(m); p.append(p[1] + m @ (THUMB[2][0] - THUMB[1][0])); m = m @ rot("Z", x[6]) @ rot("Y", x[5]); ms.append(m); p.append(p[2] + m @ (THUMB[3][0] - THUMB[2][0])); return p, ms
T_EASY = np.array([0, 15, 10, 10, 8, 15, 10.]); T_SOFT = np.array([30, 35, 30, 25, 30, 30, 35.])
def thumb_cost(x, line, r, fingers):
    p, _ = thumb_chain(x); c = float(np.sum(((x - T_EASY) / T_SOFT) ** 2)) * .10; rr = [q[1] for q in THUMB]
    for i in range(3):
        g = gap_line(p[i], p[i + 1], rr[i], rr[i + 1], line, r); c += 30 * max(0, -g - SOFT) ** 2
        if i > 0: c += .5 * max(0, g) ** 2 if i == 1 else 0
        for f in ("indicador", "medio"):
            q = fingers[f][2]
            for k in range(3): h = gap_seg(p[i], p[i + 1], (rr[i] + rr[i + 1]) / 2, q[k], q[k + 1], (CHAIN[f][k][1] + CHAIN[f][k + 1][1]) / 2); c += 30 * max(0, -h - .1) ** 2 if i > 0 else 0
    solid = [(fingers[f][2][k], fingers[f][2][k + 1], (CHAIN[f][k][1] + CHAIN[f][k + 1][1]) / 2) for f in ("indicador", "medio") for k in range(3)]
    for u, w in ((.25, .6), (.6, 1.), (1., 1.4)):              # a polpa e a ponta deitam nos dedos ou no cabo, sem sobrar para fora
        q = p[2] + (p[3] - p[2]) * u; far = min([gap_seg(q, q, rr[2] + (rr[3] - rr[2]) * u, *k) for k in solid] + [gap_line(q, q, rr[2], rr[3], line, r)]); c += w * max(0, far) ** 2
    p0, d = line                                                # nao passa da guarda, e fica do lado de fora do cabo, por cima dos dedos
    for k, w in ((2, 1.), (3, 2.)): c += w * max(0, float((p[k] - p0) @ d) + rr[k] - 6.2) ** 2
    return c + .8 * max(0, p[3][2] + 5.6) ** 2
def thumb_solve(line, r, fingers, start=None, seed=1):
    rng = np.random.default_rng(seed); best = (1e9, None)
    for x0 in ([start] if start is not None else [T_EASY, np.array([20, 40, 40, 0, 20, 0, 20.]), np.array([-20, 60, 30, 20, 0, 20, 30.]), np.array([40, 30, 60, 10, 30, 20, 20.])]):
        x = np.array(x0, float); c = thumb_cost(x, line, r, fingers); step = 14. if start is None else 5.
        while step > .3:
            hit = 0
            for _ in range(60):
                y = np.clip(x + rng.normal(size=7) * step * (rng.random(7) < .5), [-60, -30, -50, -20, -30, -20, -20], [60, 90, 80, 50, 60, 60, 80]); d = thumb_cost(y, line, r, fingers)
                if d < c: x, c = y, d; hit += 1
            if hit < 6: step *= .6
        if c < best[0]: best = (c, x)
    return best
AT, RADIUS = (7.6, 0, -3.15), 1.2                              # centro do cabo na mao e meia grossura: todo cabo de uma mao usa a mesma medida
def thumb_job(q): tilt, x, seed = q; return thumb_solve(handle(AT, tilt), RADIUS, grip(AT, tilt, RADIUS), start=x, seed=seed)
def walk(tilts, x):
    out = {}
    for t in tilts: c, x = thumb_job((t, x, 1)); out[t] = ({f: q[0] + q[3] for f, q in grip(AT, t, RADIUS).items()}, c, x)
    return out
def GAPS(t): grip(AT, t, RADIUS); return {f[:3] + "-" + g[:3]: [round(between(f, g, i), 2) for i in range(3)] for f, g in (("indicador", "medio"), ("anelar", "medio"), ("minimo", "anelar"))}
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    def show(tilt, g, c, x): p, _ = thumb_chain(x); print(tilt, "polegar", [round(float(v)) for v in x], "custo", round(c, 2), "ponta", [round(float(v), 1) for v in p[3]])
    tilts = list(range(0, 40, 3)); start = thumb_job((24, None, 1)); out = {}
    with ProcessPoolExecutor(4) as pool:                        # sai do meio da tabela para os dois lados, para a mao mudar aos poucos
        up, down = pool.submit(walk, tilts[8:], start[1]), pool.submit(walk, tilts[:8][::-1], start[1]); done = {**up.result(), **down.result()}
    for t in tilts: g, c, x = done[t]; show(t, g, c, x); print("   ", {f[:3]: [round(v) for v in q] for f, q in g.items()}, "folga entre dedos", GAPS(t)); out[t] = {**g, "polegar": [round(float(v), 2) for v in x]}
    json.dump(out, open(os.path.join(HERE_, "pega.json"), "w"))
