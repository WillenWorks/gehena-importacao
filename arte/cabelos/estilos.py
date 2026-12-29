"""Os 18 cabelos: 8 masculinos (4 curtos, 2 medios, 2 compridos) e 10 femininos (3 curtos, 3 medios, 4 compridos)."""
from fio import *
CROWN = (178, 66); STRAP, GOLD = (30.0, 20.0), (30.0, 20.0)                      # cor dos lacos: linho da regata (area do pano)
EDGE = [(0, 37), (30, 36), (50, 25), (66, 6), (84, 2), (100, 2), (118, -18), (140, -38), (180, -44)]
def slerp(a, b, t): w = a.angle(b); return a if w < 1e-4 else (a * math.sin(w * (1 - t)) + b * math.sin(w * t)) / math.sin(w)
def comb(H, tip, wide, start=.1, puff=10, out=6, thick=9, bend=0.0, flick=0.0, crown=CROWN, base=5, **k):
    """Mecha penteada do redemoinho ate a ponta. bend entorta para o lado; flick levanta (ou abaixa) so a pontinha."""
    a, b = way(*crown), way(*tip); side = a.cross(b); side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0)); pts = []
    for s, o, q in ((start, base, 0), (lerp(start, 1, .33), base + puff, .8), (lerp(start, 1, .68), base + puff * .8, 1), (1, base + out, .25)): d = (slerp(a, b, s) + side * (math.radians(bend) * q)).normalized(); pts.append(MID + d * (radius(d) + o))
    k.setdefault('n', 11)
    if flick: pts[-1] += (pts[-1] - pts[-2]).normalized() * abs(flick) * .5 + H.away(pts[-1]) * flick
    H.tube(pts, wide, thick, **k)
def row(H, azs, el, wide, jitter=5, **k):
    for i, az in enumerate(azs):
        e = el(az) if callable(el) else el; q = {n: (v(az) if callable(v) else v) for n, v in k.items()}; q["tone"] = q.get("tone", 1) * H.r(.93, 1.07); comb(H, (az + H.r(-jitter, jitter), e + H.r(-jitter, jitter) * .7), wide * H.r(.88, 1.14), **q)
def around(a, b, step): n = max(round((b - a) / step), 1); return [a + (b - a) * i / n for i in range(n + 1)]
def fringe(H, items, crown, **k):
    """Franja: (graus no comeco, graus na ponta, elevacao da ponta, largura)."""
    for a, b, e, w in items: q = dict(puff=13, out=9, thick=8, base=6, start=0); q.update(k); comb(H, (b, e), w, crown=(a, crown), bend=(b - a) * .10, **q)
# ------------------------------------------------------------ abaixo da cabeca: as mechas compridas seguem ossos proprios
CHAINS = {"costas": [(0, 66, 800), (0, 66, 700), (0, 66, 600)], "lado.l": [(62, 8, 800), (66, 0, 700)], "lado.r": [(-62, 8, 800), (-66, 0, 700)], "alto": [(0, 92, 948), (0, 118, 850), (0, 112, 735)]}
def hang(chain, a=812, b=770):
    """Pesos: preso na cabeca ate a nuca, depois passa de osso em osso, aos poucos."""
    zs = [p[2] for p in CHAINS[chain]]; names = [f"cabelo_{chain.split('.')[0]}{i + 1}" + ("." + chain.split(".")[1] if "." in chain else "") for i in range(len(zs))]
    def f(t, p):
        k = soft((zs[0] + 12 - p.z) / 44)
        if k <= 0: return {"head": 1.0}
        w = [1.0] + [soft((z + 24 - p.z) / 48) for z in zs[1:]] + [0.0]; out = {"head": 1 - k}
        for i, n in enumerate(names): out[n] = k * (w[i] - w[i + 1])
        return {n: x for n, x in out.items() if x > .004}
    return f
def drop(H, az, el, low, wide, start=(178, 70), x=None, y=None, puff=9, wave=0.0, waves=2.0, phase=0.0, thick=9, n=16, chain="costas", clear=5.0, tip=0.0, s0=.15, pinch=.10, **k):
    """Mecha comprida: deita na cabeca ate (az, el) e de la cai ate a altura low, com onda se pedir. x, y: onde a ponta termina."""
    a, b = way(*start), way(az, el); pts = [MID + d.normalized() * (radius(d.normalized()) + 5 + puff * q) for s, q in ((s0, .1), (lerp(s0, 1, .28), .75), (lerp(s0, 1, .55), 1), (lerp(s0, 1, .8), 1), (1, .92)) for d in [slerp(a, b, s)]]; p = pts[-1]; ex, ey = p.x if x is None else x, p.y if y is None else y; m = max(3, round((p.z - low) / 42)); top = pts[:]
    for i in range(1, m + 1): t = i / m; z = lerp(p.z, low, t); pts.append(Vector((lerp(p.x, ex, soft(t)) * (1 - pinch * math.sin(math.pi * min(max(800 - z, 0) / max(790 - low, 60), 1))), lerp(p.y, ey, soft(t)) + tip * max(t - .7, 0) / .3, z)))
    if not wave and k.get('shape') is not BLUNT: u = H.away(pts[-1]); pts[-1] += u * H.r(-7, 9) + Vector((0, 0, 1)).cross(u) * H.r(-9, 9)
    n = (n if not H.far else max(8, round(n * .62))) + (5 if wave and not H.far else 2 if wave else 0); fine = spline(pts, 90); q = []; turn = [0.0]                                                 # aneis juntos onde a mecha faz curva
    for i in range(1, 90): u = (fine[i] - fine[i - 1]); v = (fine[min(i + 1, 89)] - fine[i]); turn.append(turn[-1] + u.length + (150 * u.angle(v) if v.length > 1e-6 and u.length > 1e-6 else 0))
    for i in range(n): w = turn[-1] * i / (n - 1); k_ = next(j for j in range(90) if turn[j] >= w - 1e-6); q.append(fine[k_])
    if wave:
        for i, c in enumerate(q):
            t = i / (len(q) - 1); s = wave * soft((t - .22) / .4) * math.sin(phase + t * waves * 2 * math.pi); d = H.away(c); side = Vector((0, 0, 1)).cross(d).normalized(); c += side * s + d * abs(wave) * .75 * soft((t - .22) / .4) * math.cos(phase + t * waves * 2 * math.pi)
    if H.body: q = [H.push(c, clear) if c.z < 800 else c for c in q]
    keep, H.far = H.far, False; H.tube(q, wide, thick, n=len(q), bones=hang(chain), **k); H.far = keep
def braid(H, path, wide, cross, bones, cloth=STRAP, tail=26):
    """Trança de tres: cada gomo e uma mecha curta que cruza o meio, uma para cada lado."""
    q = spline(path, 60); L = sum((b - a).length for a, b in zip(q, q[1:])); count = max(4, round(L / cross)); at = lambda t: q[min(max(int(t * 59), 0), 59)]
    for i in range(count):
        t0, t1 = i / count, min((i + 1.9) / count, 1); s = 1 if i % 2 else -1; w = wide * lerp(1, .62, i / count); a, b = at(t0), at(t1); up = H.away(a); go = (b - a).normalized(); side = go.cross(up).normalized()
        H.tube([a + side * s * w * .95 - up * 1, a.lerp(b, .3) + side * s * w * .85 + up * w * .42, a.lerp(b, .68) + side * s * w * .10 + up * w * .52, b - side * s * w * .55 + up * w * .02], w * .62, w * .55, shape=[(0, .5), (.35, 1), (.75, .85), (1, .3)], n=6, bones=bones, own=.62, tone=.97 + .08 * (i % 2), section=LEAN)
    e, d = q[-1], (q[-1] - q[-5]).normalized(); H.ring(e, d, wide * .42, 3.4, cloth, bones=bones(1, e))
    for k in (-1, 0, 1): H.tube([e - d * 2, e + d * tail * .45 + Vector((k * 5, 0, 0)), e + d * tail + Vector((k * 6, H.r(-3, 3), 0))], wide * .42, wide * .3, n=5, bones=bones)
def curl(H, at, r, size, turn=1.35, fat=8.0, **k):
    """Cacho: uma mecha que enrola em caracol, saindo da cabeca, cada um deitado para um lado."""
    H.up = H.r(.15, .95); d = H.away(at); a = d.orthogonal().normalized(); a = a * math.cos(r) + d.cross(a) * math.sin(r); b = d.cross(a) * (1 if H.luck.random() < .5 else -1); lift = H.r(-.75, .85); b = b * math.cos(lift) + d * math.sin(lift); n = 7 if H.far else 11; pts = []; turn = H.r(.70, 1.35); oval = H.r(.65, 1.0); size = size * H.r(.85, 1.25)
    for i in range(n): t = i / (n - 1); q = turn * 2 * math.pi * t; rad = size * lerp(1.0, .26, t); pts.append(at + (a * math.cos(q) + b * math.sin(q) * oval) * rad + d * size * H.up * t)
    k.pop("ups", None); axis = a.cross(b); keep, dist = H.extra, H.far; H.extra = H.far = False; H.tube(pts, fat * H.r(.50, .72), fat * .42, shape=[(0, .7), (.5, 1), (1, .5)], n=n, own=.2, root=.86, sway=0, span=(.05, .62), ups=lambda t, p: (axis * .8 * (1 if axis.dot(d) > 0 else -1) + (p - at).normalized() * .6 + d * .5).normalized(), **k); H.extra, H.far = keep, dist
def curls(H, count, edge, out, size, skip=None):
    """Cachos por toda a cabeca, bem distribuidos."""
    count = round(count * (1.4 if H.far else 1.55))
    for i in range(count):
        z = 1 - (i + .5) / count * 1.72; el = math.degrees(math.asin(max(z, -1))); az = (i * .618034 * 360) % 360; q = abs((az + 180) % 360 - 180); low = level_of(edge, q)
        if el < low + 1 or skip and skip(q, el): continue
        curl(H, on(az, el, out(q, el)), H.r(0, 6.3), size(q, el) * H.r(.88, 1.14), fat=size(q, el) * H.r(.70, .84), tone=H.r(.90, 1.14))

# ============================================================ masculinos
def m_curto(H):
    """Curto natural, franja jogada para o lado."""
    H.cap(EDGE, 5, .78); D = dict(thick=8)
    row(H, around(128, 232, 15), -38, 17, puff=6, out=4, start=.45, tone=.86, **D); row(H, around(98, 262, 18), -12, 21, puff=9, out=9, start=.35, tone=.93, **D); row(H, around(88, 272, 23), 16, 24, puff=12, out=13, start=.2, flick=3, **D)
    for s in (1, -1): comb(H, (s * 68, -6), 11, start=.45, puff=6, out=3, tone=.9); comb(H, (s * 82, 8), 15, start=.4, puff=8, out=8, tone=.95)
    fringe(H, [(40, -62, 14, 17), (38, -44, 12, 18), (34, -24, 16, 18), (30, -4, 14, 17), (28, 16, 18, 16), (30, 36, 16, 16), (36, 58, 12, 16)], 62); fringe(H, [(44, -56, 30, 19), (36, -20, 32, 19), (34, 26, 32, 18), (60, 66, 28, 18)], 74, base=11, out=8, puff=13)
    row(H, around(150, 330, 45), 52, 22, start=.12, puff=12, out=14, flick=3, crown=(178, 80))
def m_raspado(H):
    """Lados raspados, alto comprido penteado para tras."""
    H.cap([(0, 37), (34, 37), (48, 38), (62, 37), (90, 33), (120, 27), (150, 20), (180, 17)], 7, .80)
    for s in (1, -1):
        for a, e, b, f, w in ((46, 38, 172, 15, 13), (58, 38, 158, 12, 13), (72, 36, 145, 17, 13), (92, 33, 150, 20, 12)): H.lay([(s * a, e, 2), (s * lerp(a, b, .33), lerp(e, f, .2) + 7, 7), (s * lerp(a, b, .7), lerp(e, f, .7) + 6, 9), (s * b, f + H.r(-4, 4), 10)], w, 7, n=9, tone=H.r(.84, .96))
    for i, x in enumerate((-40, -27, -14, -1, 12, 25, 38)):
        lift = 27 - abs(x) * .18; q = [on(x, 36, 2), on(x * .95, 47, 15 + lift * .5)]; X = q[1].x
        q += [Vector((X * 1.02, -18, on(0, 84, 0).z + lift - abs(X) * .22)), Vector((X * .95, 48, on(180, 62, 0).z + lift * .8 - abs(X) * .20)), on(180 - x * .9, 32 + H.r(-6, 6), 15)]; H.tube(q, 16, 10, n=12, tone=H.r(.95, 1.09), shape=[(0, .5), (.18, 1), (.65, 1), (.88, .5), (1, .02)])
    H.lay([(16, 37, 3), (8, 47, 28), (-10, 38, 38), (-24, 22, 27)], 10, 7, n=10, tone=1.08); H.lay([(24, 37, 3), (22, 48, 26), (8, 43, 38), (-6, 30, 35)], 8, 6, n=9, tone=1.04)
def kick(H, az, el, l, w, up=.6, back=.15, crown=(180, 74), start=.12, puff=12, **k):
    """Mecha rebelde: acompanha a cabeca e, perto do fim, vira para fora e para cima, afinando."""
    a, b = way(*crown), way(az, el); q = lambda t, o: (lambda d: MID + d * (radius(d) + o))(slerp(a, b, t).normalized()); d = way(az, max(el, 0)); go = (d + Vector((0, back, up))).normalized(); e = q(1, puff + 3); flow = (e - q(.86, puff + 3)).normalized()
    c = q(.80, puff + 7); p = dict(n=12, tone=H.r(.93, 1.08), own=.34, thick=w * .55, section=LEAN if H.far else SECTION, root=.84, shape=[(0, .35), (.30, .95), (.55, 1), (.80, .58), (1, .02)]); p.update(k); th = p.pop("thick"); bend = flow.cross(go).normalized() * l * H.r(-.16, .16)
    H.tube([q(start, 5), q(lerp(start, .80, .5), puff), c, c + flow * l * .42 + go * l * .22, c + flow * l * .66 + go * l * .62 + bend * .5, c + flow * l * .74 + go * l * 1.05 + bend], w, th, **p)
def m_espetado(H):
    """Espetado: mechas largas do redemoinho para fora, com as pontas rebeldes viradas para cima e para tras."""
    H.cap(EDGE, 6, .88); j = lambda q: H.r(-q, q); z = lambda v: v * H.r(.82, 1.2)
    row(H, around(126, 234, 14), -40, 14, start=.4, puff=6, out=4, tone=.88); row(H, around(98, 262, 15), -20, 17, start=.3, puff=8, out=5, tone=.92)
    for s in (1, -1): comb(H, (s * 68, -4), 11, start=.4, puff=7, out=4, tone=.9); comb(H, (s * 80, 4), 14, start=.3, puff=9, out=6)
    for az in around(112, 248, 23): kick(H, az + j(5), -20 + j(5), z(34), 17, -.10, .3, start=.35, puff=9)
    for az in around(72, 288, 24): kick(H, az + j(6), 8 + j(6), z(48), 20, .25, .35, start=.2, puff=12)
    for az in around(56, 304, 31): kick(H, az + j(7), 32 + j(6), z(56), 22, .65, .35, start=.08, puff=14)
    for az in (28, 88, 140, 180, 222, 275, 332): kick(H, az + j(8), 56 + j(4), z(56), 21, 1.2, .35, crown=(180, 82), start=.0, puff=13)
    for a, l in ((-52, 40), (-33, 50), (-13, 58), (7, 60), (27, 53), (47, 42)):                    # topete: sobe da testa e vira para tras
        r0 = on(a, 38, 1); d = way(a, 40); t = Vector((d.x * .50 + j(.10), d.y * .42, 1)).normalized(); H.tube([r0, r0 + d * 9 + t * l * .30, r0 + d * 10 + t * l * .70 + Vector((j(3), 5, 0)), r0 + d * 4 + t * l * 1.08 + Vector((j(7), 20, 0))], 18, 10, n=10, own=.34, section=LEAN if H.far else SECTION, tone=H.r(.98, 1.10), root=.86, shape=[(0, .55), (.3, 1), (.65, .74), (1, .02)])
    fringe(H, [(-14, -34, 17, 13), (2, -12, 23, 13), (18, 20, 22, 12), (34, 44, 14, 13)], 56, puff=15, out=11)
def m_cacheado(H):
    """Cachos curtos e cheios em cima, baixos dos lados."""
    up = lambda q, el: soft((el - level_of(EDGE, q) - 2) / 30) * soft((el + 22) / 50); H.cap(EDGE, lambda az, el: lerp(6, 21, up(abs((az + 180) % 360 - 180), el)), .84)
    curls(H, 150, EDGE, lambda q, el: lerp(6, 22, up(q, el)), lambda q, el: lerp(11, 16.5, up(q, el)))
    for az, el in ((-54, 21), (-42, 27), (-29, 25), (-16, 29), (-3, 25), (10, 29), (23, 26), (36, 28), (49, 22)): curl(H, on(az, el + 9, 9), H.r(0, 6.3), 13, fat=10, tone=H.r(1, 1.12))
def m_cortina(H):
    """Medio, repartido no meio, na altura do queixo."""
    H.cap(EDGE, 6, .76)
    for az in around(112, 248, 15): drop(H, az, 4, 752 + H.r(-7, 7), 20, puff=9, n=10, tone=H.r(.84, .93), s0=.3, chain="costas")
    for az in around(92, 268, 17.6): drop(H, az, 14, 786 + H.r(-9, 9), 23, puff=15, n=10, tone=H.r(.92, 1.08), s0=.0, tip=5)
    crest(H, 0, 778, 17)
    for s in (1, -1):
        for a, x, low, w, p in ((90, 97, 768, 17, 12), (74, 92, 776, 17, 14), (60, 85, 792, 15, 17)): drop(H, s * a, 14, low + H.r(-5, 5), w, start=(s * 8, 62), x=s * x, puff=p, n=11, s0=0, tone=H.r(.96, 1.05), chain="lado.l" if s > 0 else "lado.r")
        H.lay([(s * 4, 60, 8), (s * 12, 47, 22), (s * 34, 28, 21), (s * 54, 4, 13), (s * 60, -20, 8)], 14, 8, n=11, tone=1.06); H.lay([(s * 3, 56, 7), (s * 8, 45, 17), (s * 24, 30, 18), (s * 40, 12, 12)], 8, 6, n=9, tone=1.0)
def m_meiopreso(H):
    """Medio, metade presa atras num coque pequeno."""
    H.cap(EDGE, 5, .92); tie = on(180, 34, 18)
    for az in around(122, 238, 14): drop(H, az, -8, 716 + H.r(-9, 9), 18, start=(180, 20), puff=6, n=10, tone=H.r(.84, .95), s0=.25, tip=4)
    for a, e in ((0, 58), (110, 60), (-110, 60), (7, 37), (-7, 37), (21, 37), (-21, 37), (35, 35), (-35, 35), (50, 27), (-50, 27), (66, 12), (-66, 12), (84, 5), (-84, 5)):
        s = 1 if a >= 0 else -1; H.lay([(a, e, 1), (a * 1.05, e + (13 if abs(a) < 45 else 7), 12), (s * lerp(abs(a), 180, .62), 60 if abs(a) < 45 else 38 if abs(a) < 70 else 30, 13), (s * 174, 37, 12)], 17, 8, shape=[(0, .35), (.2, .9), (.6, 1), (1, .5)], n=10, tone=H.r(.95, 1.07))
    H.ring(tie - Vector((0, 4, 0)), Vector((0, 1, .35)), 10, 3.6, STRAP)
    for i in range(7): q = i * 2 * math.pi / 7; c = tie + Vector((0, 13, 5)); d = Vector((math.cos(q), .1, math.sin(q))); H.tube([tie, c + d * 13 + Vector((0, -3, 0)), c + d * 11 + Vector((0, 9, 0)), c + Vector((0, 13, 0)) - d * 4], 9, 7, n=7, own=.6, tone=H.r(.95, 1.08))
    H.lay([(180, 34, 30), (170, 28, 38), (166, 12, 34)], 6, 5, n=6); H.lay([(180, 34, 30), (194, 30, 36), (199, 18, 34)], 5, 4, n=6)
    for s in (1, -1): H.lay([(s * 22, 38, 2), (s * 30, 40, 17), (s * 46, 20, 16), (s * 58, -8, 9), (s * 61, -26, 7)], 6.5, 5, n=10, tone=1.05)
def crest(H, x, low, wide=19, chain=True, sides=(1, -1), el=12, **k):
    for s in sides:
        for y, az in ((-44, 66), (-22, 80), (4, 95), (30, 112)): d = (Vector((x, y, on(0, 80, 0).z)) - MID).normalized(); a = math.degrees(math.atan2(d.x, -d.y)); e = math.degrees(math.asin(d.z)); q = dict(puff=15, n=13, s0=0, tone=H.r(.93, 1.09), x=s * abs(on(az, 0).x) * 1.02, clear=9); q.update(k); drop(H, s * az, el, low(s * az) if callable(low) else low + H.r(-9, 9), wide, start=(a, e), chain=("lado.l" if s > 0 else "lado.r") if az < 105 else "costas", **q)
def long_back(H, low, puff=10, step=15, wide=21, a0=84, wave=0, el=2, spread=1.0, rows=2, waves=1.6, tip=0, start=(178, 70)):
    up = lambda az: 46 * abs(math.sin(math.radians(az))) ** 2.5
    for az in around(a0 + 6, 354 - a0, step): drop(H, az, el - 6, low + H.r(-12, 10) + 6 + up(az), wide, start=start, puff=puff * .6, tone=H.r(.80, .92), s0=.12, x=math.sin(math.radians(az)) * 88 * spread, y=66, wave=wave, waves=waves, phase=az * .018 + H.r(-.4, .4), tip=tip)
    if rows > 1:
        for az in around(a0, 360 - a0, step * 1.2): drop(H, az, el + 8, low + 26 + H.r(-24, 24) + up(az), wide * 1.1, start=start, puff=puff * 1.5, tone=H.r(.93, 1.10), s0=.0, x=math.sin(math.radians(az)) * 92 * spread, y=80, wave=wave, waves=waves, phase=az * .018 + H.r(-.4, .4), clear=12, tip=tip)
def m_longo(H):
    """Comprido e solto, ate o meio das costas, sem franja."""
    H.cap(EDGE, 6, .76); long_back(H, 590); crest(H, 0, 640, 18)
    for s in (1, -1):
        for a, x, low, w in ((94, 88, 640, 17), (78, 86, 668, 15)): drop(H, s * a, 8, low + H.r(-8, 8), w, start=(s * 10, 66), x=s * x, y=8, puff=13, s0=0, n=13, tone=H.r(.95, 1.04), chain="lado.l" if s > 0 else "lado.r", clear=7)
        H.lay([(s * 5, 40, 2), (s * 10, 50, 17), (s * 48, 44, 17), (s * 84, 20, 14), (s * 104, -2, 12)], 17, 9, n=11, tone=1.05); H.lay([(s * 20, 38, 1), (s * 30, 43, 14), (s * 60, 28, 14), (s * 84, 4, 11)], 13, 8, n=10, tone=1)
    H.lay([(8, 40, 2), (0, 50, 21), (-30, 40, 20), (-54, 12, 13), (-60, -16, 9)], 8, 6, n=11, tone=1.08)
def back_comb(H, tie, out=9, wide=15, n=10, azs=None):
    """Tudo puxado para tras, ate o no (az, el)."""
    for a, e in azs or ((0, 60), (150, 60), (-150, 60), (90, 58), (-90, 58), (7, 37), (-7, 37), (20, 37), (-20, 37), (34, 35), (-34, 35), (49, 27), (-49, 27), (62, 14), (-62, 14), (80, 4), (-80, 4), (100, 2), (-100, 2), (120, -18), (-120, -18), (142, -36), (-142, -36), (165, -42), (-165, -42)):
        s = 1 if a >= 0 else -1; d = slerp(way(a, e), way(*tie), .5); m = slerp(way(a, e), way(*tie), .22); top = 10 if abs(a) < 50 else 4; q = lambda v, o: MID + v.normalized() * (radius(v.normalized()) + o)
        H.tube([on(a, e, 1), q(m + Vector((0, 0, top * .012)), out * .9), q(d + Vector((0, 0, top * .010)), out), on(tie[0] - s * 4, tie[1], out * .8)], wide * (1.2 if e > 45 else 1), 8, shape=[(0, .4), (.2, .95), (.55, 1), (1, .45)], n=n, tone=H.r(.92, 1.06), root=.95)
def tail(H, at, low, wide, chain, n=9, back=26, wave=0, y=None, spread=17, waves=1.4):
    """Rabo: mechas que saem do no, abrem e caem juntas."""
    for i in range(n):
        q = i * 2 * math.pi / n + .3; d = Vector((math.cos(q), math.sin(q) * .7, 0)); z = low + H.r(-6, 26); pts = [at, at + Vector((0, back * .75, 4)) + d * spread * .5, at + Vector((0, back, -26)) + d * spread]
        end = Vector((at.x + d.x * spread * .7, (y if y is not None else at.y + back * .6) + d.y * spread * .7, z)); m = max(2, round((pts[-1].z - z) / 45))
        for j in range(1, m + 1): t = j / m; p = pts[2].lerp(end, t); p.x += wave * math.sin(t * waves * 6.28 + 1); pts.append(p)
        if H.body: pts = [H.push(p, 9) if p.z < 800 else p for p in pts]
        H.tube(pts, wide, wide * .55, n=12, bones=hang(chain), tone=H.r(.90, 1.08), own=.5, shape=[(0, .4), (.2, .9), (.5, 1), (.8, .7), (1, .03)])
def m_rabo(H):
    """Comprido, preso num rabo baixo, com mechas soltas na frente."""
    H.cap(EDGE, 5, .93); back_comb(H, (180, -22)); at = on(180, -22, 13); H.ring(at + Vector((0, 3, -2)), Vector((0, .7, -.7)), 12, 4, STRAP); tail(H, at, 585, 13, "costas", 8, back=14, y=72, spread=13)
    fringe(H, [(10, -34, 17, 13), (14, -18, 22, 11)], 50, puff=17, out=11); H.lay([(16, 38, 2), (26, 44, 18), (46, 24, 17), (57, -4, 9), (60, -26, 7)], 8, 6, n=11, tone=1.05); H.lay([(2, 38, 2), (-22, 44, 18), (-46, 22, 17), (-58, -8, 9), (-60, -30, 7)], 9, 6, n=11, tone=1.05)
# ============================================================ femininos
def f_joaozinho(H):
    """Bem curto, franja comprida de lado e nuca batida."""
    H.cap(EDGE, 4, .78); row(H, around(132, 228, 14), -40, 14, puff=4, out=2, start=.5, tone=.86); row(H, around(98, 262, 18), -16, 19, puff=9, out=4, start=.3, tone=.93); row(H, around(92, 268, 25), 14, 23, puff=14, out=8, start=.12)
    for s in (1, -1): comb(H, (s * 66, -18), 9, start=.4, puff=6, out=2, tone=.95); comb(H, (s * 76, -4), 13, start=.35, puff=8, out=5); comb(H, (s * 70, 12), 15, start=.2, puff=11, out=7)
    fringe(H, [(46, -66, -2, 16), (42, -54, 4, 17), (38, -38, 10, 17), (34, -20, 16, 16), (34, 2, 21, 15), (42, 28, 24, 15), (48, 54, 14, 14)], 62); fringe(H, [(52, -60, 20, 18), (44, -28, 27, 18)], 74, base=11)
def f_chanel(H):
    """Chanel na altura do queixo, franja reta."""
    H.cap(EDGE, 6, .76)
    for az in around(76, 284, 11.5): drop(H, az, 4, 760 + H.r(-3, 3), 16, puff=13, n=11, tone=H.r(.88, 1.06), s0=.0, start=(180, 82), shape=BLUNT, tip=-9, x=math.sin(math.radians(az)) * 98, chain="costas" if 110 < az < 250 else "lado.l" if az < 180 else "lado.r")
    for s in (1, -1): drop(H, s * 64, 10, 752, 13, start=(0, 74), puff=14, n=11, s0=.1, shape=BLUNT, x=s * 84, tip=0, chain="lado.l" if s > 0 else "lado.r", tone=1.03)
    for s in (1, -1): drop(H, s * 54, 12, 800, 14, start=(s * 30, 82), puff=13, n=9, s0=0, x=s * 86, chain="lado.l" if s > 0 else "lado.r", tone=.92); drop(H, s * 72, 8, 758, 17, start=(s * 60, 82), puff=13, n=11, s0=0, shape=BLUNT, x=s * 94, chain="lado.l" if s > 0 else "lado.r", tone=.98)
    for i, a in enumerate((-50, -37, -24.5, -12, 0, 12, 24.5, 37, 50)): comb(H, (a, 9 + abs(a) * .03), 16, start=0, crown=(a * .8, 80), puff=13, out=9, thick=7, base=7, shape=BLUNT, tone=H.r(.96, 1.07))
def f_crespo(H):
    """Crespo cheio e redondo, com faixa de linho."""
    band = lambda q: lerp(49, -40, soft((q - 18) / 150)); rise = lambda q, el: soft((el - band(q) - 2) / 26); inside = lambda q, el: rise(q, el) if el > band(q) else 0
    H.cap(EDGE, lambda az, el: lerp(6, 44, inside(abs((az + 180) % 360 - 180), el)), .84, rows=11)
    curls(H, 170, EDGE, lambda q, el: lerp(8, 46, inside(q, el)), lambda q, el: lerp(13, 19.5, inside(q, el)), skip=lambda q, el: el < band(q) + 5)
    pts = [on(a, band(abs(a)) - 1, 9) for a in range(-180, 181, 12)]; H.tube(pts, 7.5, 3.2, shape=[(0, 1), (1, 1)], n=31, section=ROUND, cloth=STRAP, own=1, root=1)
def f_ondulado(H):
    """Medio ondulado ate o ombro, repartido de lado."""
    H.cap(EDGE, 6, .76); W = dict(wave=15, waves=1.9)
    for az in around(104, 256, 14): drop(H, az, 0, 690 + H.r(-8, 8), 18, puff=9, n=13, tone=H.r(.82, .92), s0=.3, phase=az * .018 + H.r(-.4, .4), clear=6, **W)
    for az in around(90, 270, 18): drop(H, az, 14, 712 + H.r(-14, 14), 21, puff=16, n=13, tone=H.r(.92, 1.08), s0=.0, phase=az * .018 + H.r(-.4, .4), clear=13, **W)
    crest(H, 34, 700, 17, phase=1, **W)
    for s in (1, -1):
        for a, x, low, w in ((86, 96, 690, 16), (70, 88, 700, 15)): drop(H, s * a, 12, low + H.r(-6, 6), w, start=(30, 66), x=s * x, y=-8, puff=15, s0=.05, n=13, tone=H.r(.97, 1.05), chain="lado.l" if s > 0 else "lado.r", phase=s * 1.2, clear=8, **W)
    H.lay([(30, 58, 8), (4, 52, 24), (-34, 32, 23), (-58, 6, 14), (-64, -20, 13), (-62, -36, 17)], 16, 9, n=13, tone=1.06); H.lay([(28, 54, 8), (-2, 44, 20), (-32, 24, 17), (-48, 6, 11)], 10, 7, n=10, tone=1.0); H.lay([(32, 58, 8), (44, 46, 20), (58, 18, 16), (64, -10, 12), (62, -32, 14)], 14, 8, n=12, tone=1.04)
def f_marias(H):
    """Medio, duas marias-chiquinhas baixas e franja solta."""
    H.cap(EDGE, 5, .93)
    for s in (1, -1):
        tie = (s * 122, -26); at = on(*tie, 12)
        for a, e in ((s * 62, 16), (s * 80, 4), (s * 100, 2), (s * 120, -18), (s * 146, -38), (s * 176, -42), (s * 176, -22), (s * 176, 0), (s * 176, 22), (s * 176, 44), (s * 170, 66), (s * 62, 34), (s * 60, 54), (s * 110, 74), (s * 20, 70)):
            m = slerp(way(a, e), way(*tie), .5).normalized(); H.tube([on(a, e, 3), MID + slerp(way(a, e), way(*tie), .22).normalized() * (radius(slerp(way(a, e), way(*tie), .22).normalized()) + 10), MID + m * (radius(m) + 11), on(tie[0], tie[1], 8)], 16, 8, shape=[(0, .55), (.25, 1), (.6, .95), (1, .4)], n=9, tone=H.r(.93, 1.05), root=.95)
        ch = "lado.l" if s > 0 else "lado.r"; H.ring(at, Vector((s * .5, .2, -.8)), 10, 4, STRAP, bones={"head": 1.0})
        for i in range(8):
            q = i * 2 * math.pi / 8; d = Vector((math.cos(q) * .8, math.sin(q), 0)); low = 692 + H.r(-8, 14); pts = [at, at + Vector((s * 13, -2, -14)) + d * 13, at + Vector((s * 17, -12, -50)) + d * 19, Vector((at.x + s * 12, at.y - 24, low - H.r(-14, 16))) + d * 17]; pts = [H.push(p, 8) if p.z < 780 else p for p in pts] if H.body else pts; H.tube(pts, 14, 10, n=11, bones=hang(ch), tone=H.r(.90, 1.10), own=.5)
    fringe(H, [(-6, -58, 6, 13), (-5, -42, 10, 15), (-3, -25, 13, 15), (0, -8, 10, 14), (3, 9, 13, 14), (5, 26, 11, 15), (7, 43, 9, 15), (9, 59, 5, 13)], 66, puff=12, out=9)
    for s in (1, -1): H.lay([(s * 20, 56, 8), (s * 48, 34, 18), (s * 62, 4, 11), (s * 64, -24, 9)], 10, 7, n=10, tone=1.04)
def f_rabomedio(H):
    """Medio, rabo alto curto, com franja aberta."""
    H.cap(EDGE, 5, .93); back_comb(H, (180, 42), azs=((-60, 40), (-30, 50), (0, 52), (30, 50), (60, 40), (62, 14), (-62, 14), (80, 4), (-80, 4), (100, 2), (-100, 2), (120, -18), (-120, -18), (142, -36), (-142, -36), (165, -42), (-165, -42))); at = on(180, 42, 14)
    H.ring(at + Vector((0, 2, 1)), Vector((0, .8, .5)), 12, 4.4, STRAP)
    for i in range(10): q = i * 2 * math.pi / 10; d = Vector((math.cos(q), 0, math.sin(q))); H.tube([at, at + Vector((0, 26, 14)) + d * 13, at + Vector((0, 44, -12)) + d * 21, at + Vector((0, 46, -52)) + d * 20, at + Vector((d.x * 12, 56 + d.z * 8, -88 + H.r(-14, 10)))], 14, 9, n=10, bones=hang("alto"), tone=H.r(.92, 1.08), own=.5)
    for s in (1, -1): fringe(H, [(s * 2, s * 14, 18, 11), (s * 3, s * 30, 12, 14), (s * 5, s * 46, 6, 14)], 58, puff=15, out=10); H.lay([(s * 8, 52, 8), (s * 40, 34, 19), (s * 58, 4, 12), (s * 62, -22, 8), (s * 62, -38, 9)], 10, 7, n=11, tone=1.05)
def f_liso(H):
    """Comprido liso, franja reta e mechas retas ao lado do rosto."""
    H.cap(EDGE, 6, .76); long_back(H, 520, step=13.5, wide=19, start=(180, 82))
    for s in (1, -1):
        ch = "lado.l" if s > 0 else "lado.r"; drop(H, s * 66, 10, 742, 12, start=(0, 74), puff=14, n=11, s0=.1, shape=BLUNT, x=s * 83, chain=ch, tone=1.03); drop(H, s * 80, 8, 640, 15, start=(s * 5, 74), puff=13, s0=.1, x=s * 82, y=0, chain=ch, clear=7, tone=.97); drop(H, s * 94, 8, 610, 17, start=(s * 5, 74), puff=14, s0=.1, x=s * 88, y=14, chain=ch, clear=8, tone=1)
    for s in (1, -1): drop(H, s * 72, 8, 700, 17, start=(s * 50, 82), puff=13, n=11, s0=0, x=s * 90, chain="lado.l" if s > 0 else "lado.r", tone=.96)
    for a in (-43, -31, -18, -6, 6, 18, 31, 43): comb(H, (a, 11 + abs(a) * .03), 18, start=0, crown=(180, 80), puff=9, out=6, thick=6, base=6, shape=BLUNT, tone=.92)
    for a in (-50, -37, -24.5, -12, 0, 12, 24.5, 37, 50): comb(H, (a, 9 + abs(a) * .03), 17, start=0, crown=(180, 78), puff=14, out=9, thick=7, base=9, shape=BLUNT, tone=H.r(.96, 1.07))
def f_ondas(H):
    """Comprido ondulado e cheio, repartido de lado."""
    H.cap(EDGE, 6, .76); long_back(H, 530, puff=14, wave=17, step=14, wide=19, spread=1.12, waves=2.3); crest(H, -32, 615, 17, wave=16, waves=2.3, phase=2)
    for s in (1, -1):
        for a, x, low, w in ((94, 98, 600, 17), (80, 92, 618, 16), (68, 84, 650, 14)): drop(H, s * a, 12, low + H.r(-8, 8), w, start=(-28, 66), x=s * x, y=-4, puff=16, s0=.05, n=15, tone=H.r(.96, 1.06), chain="lado.l" if s > 0 else "lado.r", phase=s * 1.2, clear=9, wave=15, waves=2.2)
    H.lay([(-28, 58, 8), (-2, 53, 25), (36, 32, 24), (58, 6, 15), (66, -18, 13), (62, -36, 18)], 16, 9, n=13, tone=1.06); H.lay([(-26, 54, 8), (4, 45, 21), (32, 26, 18), (48, 8, 11)], 10, 7, n=10, tone=1); H.lay([(-30, 58, 8), (-44, 46, 20), (-58, 18, 16), (-65, -10, 12), (-62, -32, 15)], 14, 8, n=12, tone=1.04)
def f_tranca(H):
    """Comprido, uma trança grossa que cai pela frente do ombro."""
    H.cap(EDGE, 5, .93); tie = (138, -34); back_comb(H, tie, out=10, azs=((-24, 50), (20, 56), (60, 46), (100, 54), (160, 66), (170, 40), (-178, 14), (-172, -14), (-160, 60), (-150, 34), (-140, 6), (-100, 56), (-104, 30), (-60, 42), (62, 14), (-62, 14), (80, 4), (-80, 4), (100, 2), (-100, 2), (-120, -18), (-142, -36), (-165, -42), (178, -44), (120, -18)))
    p = [on(138, -34, 12), Vector((78, 34, 756)), Vector((86, 4, 712)), Vector((80, -44, 668)), Vector((72, -58, 610)), Vector((68, -58, 540))]; p = [H.push(q, 15) if H.body and i > 1 else q for i, q in enumerate(p)]; braid(H, p, 19, 17, hang("lado.l"))
    fringe(H, [(24, -60, 4, 15), (22, -44, 9, 16), (20, -27, 14, 15), (18, -9, 17, 14), (20, 12, 20, 12), (26, 40, 12, 14), (30, 58, 4, 13)], 62, puff=14, out=10); H.lay([(20, 58, 9), (-20, 50, 23), (-50, 18, 17), (-61, -14, 10), (-62, -36, 9)], 11, 7, n=11, tone=1.05); H.lay([(24, 58, 9), (46, 38, 20), (60, 4, 12), (62, -26, 9)], 10, 7, n=10, tone=1.04)
def f_raboalto(H):
    """Comprido, rabo alto ate o meio das costas."""
    H.cap(EDGE, 5, .93); back_comb(H, (180, 48)); at = on(180, 48, 14); H.ring(at + Vector((0, 1, 2)), Vector((0, .7, .7)), 13, 5, STRAP)
    for i in range(11):
        q = i * 2 * math.pi / 11; d = Vector((math.cos(q), 0, math.sin(q))); low = 560 + H.r(-8, 34); pts = [at, at + Vector((0, 24, 24)) + d * 11, at + Vector((0, 50, -4)) + d * 19]
        for z, y in ((860, 128), (780, 124), (700, 112), (630, 104)): pts.append(Vector((d.x * 21, y + d.z * 12, z)))
        pts.append(Vector((d.x * 13 + 3, 100 + d.z * 8, low))); H.tube(pts, 15, 9, n=14, bones=hang("alto"), tone=H.r(.90, 1.08), own=.5, shape=[(0, .4), (.15, .9), (.5, 1), (.8, .75), (1, .03)])
    for s in (1, -1): fringe(H, [(s * 4, s * 34, 14, 10)], 48, puff=17, out=10); H.lay([(s * 10, 40, 3), (s * 32, 38, 20), (s * 54, 10, 14), (s * 61, -20, 9), (s * 60, -42, 10)], 9, 6, n=12, tone=1.05)
    fringe(H, [(-2, -14, 20, 9), (5, 10, 24, 8)], 48, puff=17, out=10)
MALE = [("Cabelo_M1", "Curto natural", m_curto), ("Cabelo_M2", "Lados raspados", m_raspado), ("Cabelo_M3", "Espetado", m_espetado), ("Cabelo_M4", "Cachos curtos", m_cacheado), ("Cabelo_M5", "Médio repartido", m_cortina), ("Cabelo_M6", "Meio preso", m_meiopreso), ("Cabelo_M7", "Longo solto", m_longo), ("Cabelo_M8", "Rabo baixo", m_rabo)]
FEMALE = [("Cabelo_F1", "Joãozinho", f_joaozinho), ("Cabelo_F2", "Chanel", f_chanel), ("Cabelo_F3", "Crespo com faixa", f_crespo), ("Cabelo_F4", "Médio ondulado", f_ondulado), ("Cabelo_F5", "Marias-chiquinhas", f_marias), ("Cabelo_F6", "Rabo curto alto", f_rabomedio), ("Cabelo_F7", "Longo liso", f_liso), ("Cabelo_F8", "Longo ondulado", f_ondas), ("Cabelo_F9", "Trança no ombro", f_tranca), ("Cabelo_F10", "Rabo alto longo", f_raboalto)]
