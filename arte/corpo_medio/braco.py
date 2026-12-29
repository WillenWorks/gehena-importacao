"""Braco humano. Em vez de so apontar a arma, procura a posicao mais confortavel do cotovelo, do antebraco e do punho que leva a mao ao alvo,
dentro do que uma pessoa consegue. Angulos em graus, como na medicina, com zero na posicao de descanso:
    giro    antebraco, + palma para baixo (pronacao)      dobra   punho, + para o lado da palma (flexao)
    ombro   giro do braco no proprio eixo, ate 90 para cada lado
    desvio  punho, + para o lado do polegar (radial)      pegada  quanto a arma inclina dentro da mao, para a frente
Limites um pouco abaixo da media medida em pessoas (giro 80 a 90; dobra 74 e -67; desvio 20 a 29 e -30 a -39). Rodado por movimentos.py."""
import numpy as np
#            cotovelo  giro  dobra  desvio  pegada
EASY = np.array([0., 0., -10., -6., 12.])                       # onde o braco gosta de ficar
SOFT_ = np.array([48., 62., 42., 22., 20.])                     # quanto custa sair dali
LOW_, HIGH_ = np.array([-75., -78., -55., -30., 0.]), np.array([75., 78., 55., 18., 32.])
PACE = np.array([16., 24., 20., 13., 12.])                      # quanto muda de um quadro para o outro sem parecer salto
TURN_ = np.array([2.6, 1.3, 1., 1., 1.])                       # no corte, com o braco esticado, quem vira o fio e o ombro
TRACK, NOW, LAST = {}, {"mode": "solve", "frame": 0, "count": {}}, {}
RX, RY, RZ = (lambda d: Quaternion((1, 0, 0), math.radians(d))), (lambda d: Quaternion((0, 1, 0), math.radians(d))), (lambda d: Quaternion((0, 0, 1), math.radians(d)))
def hand_turn(s, x): return RX(x[1]) @ RZ(-s * x[3]) @ RY(s * x[2])
def grip_way(s, tilt): a = math.radians(tilt); return Vector((s * math.sin(a), -math.cos(a), 0))
def shoulder(p, side):
    """A clavicula acompanha o braco: sobe quando ele sobe, avanca quando ele vai para a frente. O braco nao muda de direcao."""
    s = 1 if side == "l" else -1; c = "clavicula." + side; up, _ = p.world("upperarm." + side); q, _ = p.world("chest"); u = q.inverted() @ up @ Vector((s, 0, 0))
    high = math.degrees(math.asin(max(min(u.z, 1), -1))); front = math.degrees(math.atan2(-u.y, max(s * u.x, .15))) * math.sqrt(max(1 - u.z * u.z, 0))
    lift = high / 90 * (24 if high > 0 else 5); go = max(min(front, 90), -70) / 90 * (17 if front > 0 else 12); p.e[c] = RZ(-s * go) @ RY(-s * lift); p.e["upperarm." + side] = (q @ p.e[c]).inverted() @ up
def arm_roll(p, side):
    """Giro do braco no ombro, em graus (uma pessoa vai ate uns 90 para cada lado)."""
    q = p.e["upperarm." + side]; return (math.degrees(2 * math.atan2(q.x, q.w)) + 180) % 360 - 180
def solve(p, side, place, goals, edge, free):
    """place(giro do cotovelo) poe o braco e devolve (giro do antebraco, folga do cotovelo); goals = [(vetor na mao ou None para a arma, direcao, peso)]."""
    s = 1 if side == "l" else -1; n = NOW["count"][side] = NOW["count"].get(side, -1) + 1; key = (side, n); f = NOW["frame"]
    if NOW["mode"] == "play": x = track_at(TRACK[key], f); place(x[0]); return x
    last = LAST.get(key); seen = {}
    def arm(phi):
        k = round(phi, 4)
        if k not in seen: seen[k] = place(phi)
        return seen[k]
    def cost(x):
        two, gap, *roll = arm(x[0]); q = two @ hand_turn(s, x); r = []
        for v, way, w in goals: r.extend((q @ (grip_way(s, x[4]) if v is None else v) - way) * w)
        r.extend((x - EASY) / (SOFT_ * TURN_ if edge else SOFT_)); r.extend(np.maximum(0, LOW_ - x) / 4); r.extend(np.maximum(0, x - HIGH_) / 4); r.append(max(0, 1.04 - gap) * 9); r.append(max(0, abs(roll[0]) - (80 if edge else 62)) / 9 if roll else 0)
        if edge: t = q @ RZ(s * x[4]); w = t @ Vector((0, -1, 0)); e = edge[0] - w * edge[0].dot(w); r.extend((t @ Vector((s, 0, 0)) - e.normalized()) * edge[1] if e.length > .05 else (0, 0, 0))      # o fio vai na frente
        if last is not None: r.extend((x - last) / (PACE * TURN_ if edge else PACE) * .55 * FPS / (24 * STEP_))
        return np.array(r)
    def walk_(x, turns_):
        r = cost(x); best = float(r @ r); lam = .01
        for _ in range(turns_):
            J_ = np.zeros((len(r), 5))
            for i in range(0 if free else 1, 5): y = x.copy(); y[i] += 1.5; J_[:, i] = (cost(y) - r) / 1.5
            A, g = J_.T @ J_, J_.T @ r
            for _ in range(5):
                step = -np.linalg.solve(A + np.diag(lam * (np.diag(A) + 1e-6)) + np.eye(5) * 1e-9, g); y = x + np.clip(step, -30, 30); q = cost(y); c = float(q @ q)
                if c < best: gain = best - c; x, r, best, lam = y, q, c, lam * .3; break
                lam *= 6
            else: break
            if gain < 1e-5: break
        return best, x
    if last is not None: x = walk_(last.copy(), 10)[1]
    else: x = min((walk_(np.array([a, b, -8., c, 14.]), 14) for a in ((-35., 0., 35.) if free else (0.,)) for b in (-55., 0., 55.) for c in (-20., 5.)), key=lambda q: q[0])[1]
    place(x[0]); LAST[key] = x; TRACK.setdefault(key, {})[f] = x; return x
def set_hand(p, side, x):
    s = 1 if side == "l" else -1; p.e["wrist." + side] = hand_turn(s, x); p.e["handslot." + side] = RZ(s * x[4])
def smooth_tracks(frames, loop):
    """Tira o tremor que sobrar entre um quadro e outro."""
    last = frames[-1]
    for t in TRACK.values():
        if loop and 0 in t: t[last] = t[0]
        for _ in range(3):
            old = dict(t); fs = sorted(old)
            for i, f in enumerate(fs):
                a, b = (old[fs[i - 1]] if i else None), (old[fs[i + 1]] if i + 1 < len(fs) else None)
                if loop and len(fs) == len(frames) and f in (0, last): a, b = old[fs[-2]], old[fs[1]]
                if a is not None and b is not None: t[f] = (a + 2 * old[f] + b) / 4
def track_at(t, f):
    """Angulos no quadro f; entre dois resolvidos, passa por uma curva."""
    if f in t: return t[f]
    fs = sorted(t); i = next((i for i, g in enumerate(fs) if g > f), len(fs))
    if i == 0 or i == len(fs): return t[fs[0 if i == 0 else -1]]
    a, b = fs[i - 1], fs[i]; u = (f - a) / (b - a); m, n = t[fs[max(i - 2, 0)]], t[fs[min(i + 1, len(fs) - 1)]]
    return .5 * (2 * t[a] + (t[b] - m) * u + (2 * m - 5 * t[a] + 4 * t[b] - n) * u * u + (3 * t[a] - m - 3 * t[b] + n) * u ** 3)
