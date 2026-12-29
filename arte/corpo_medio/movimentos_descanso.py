"""Fora da luta: ficar parado, guardar e sacar a arma, e sentar para descansar, um jeito por classe. Rodado depois de movimentos_aprendiz.py.
Nestes movimentos a mao direita esta vazia, a nao ser em guardar e sacar."""
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
from respiracao import air, SECONDS as BREATH                    # quase tudo se ve na pele (forma "ar"); os ossos so acompanham
def heave(p, up):
    """Ombros sobem com o ar, sem o braco mudar de direcao."""
    for side, s in (("l", 1), ("r", -1)):
        c, u = "clavicula." + side, "upperarm." + side; q = p.e.get(c, Quaternion()) @ RY(-s * up); p.e[u] = q.inverted() @ p.e.get(c, Quaternion()) @ p.e[u]; p.e[c] = q

# ------------------------------------------------------------ parado
def calm(t, free=True):
    """Tres respiracoes. O corpo oscila devagar sobre os tornozelos, fora do ritmo do ar, como em quem esta de pe a toa."""
    b = air(3 * t); w = .62 * math.sin(TAU * t) + .22 * math.sin(2 * TAU * t + 1.1); p = standing(w, .10 * b, 1, free=free); p.at.z += .0006 * b; plant(p); heave(p, .9 * b); return p
bake("parado", 3 * BREATH, calm)
bake("parado_cajado", 3 * BREATH, lambda t: calm(t, False))      # quem nunca larga o que tem na mao

# ------------------------------------------------------------ sacar e guardar
HIP_AT, HIP_WAY = Vector((.205, -.120, .150)), Vector((.10, .66, -.75)).normalized()      # punho da arma guardada, a partir do quadril, e para onde ela aponta
def grip_goal(at, way, palm, firm=1.0):
    """Lugar do punho e direcoes da mao direita para o cabo ficar em "at", apontando para "way", com a palma para "palm"."""
    n = (palm - way * palm.dot(way)).normalized(); f = -way.cross(n); return at - f * .076 - n * .032, [(Vector((-1, 0, 0)), f, .8 * firm), (Vector((0, 0, -1)), n, .8 * firm), (None, way, 3.4)]
REEL = {}
def film(name, seconds, pose_at):
    """Grava o movimento quadro a quadro, para outro poder toca-lo ao contrario."""
    def at(t): p = pose_at(t); REEL.setdefault(name, {})[t * seconds] = (dict(p.e), p.at.copy(), p.slide); return p
    bake(name, seconds, at, loop=False)
def rewind(name, of, seconds, when, nod=0.0):
    """Guardar e o saque ao contrario: a arma volta exatamente ao lugar de onde saiu. when: (segundo, segundo do saque)."""
    if of not in REEL: return
    ts = sorted(REEL[of])
    def at(t):
        s = min(max(line(when, t * seconds), ts[0]), ts[-1]); i = max(k for k in range(len(ts) - 1) if ts[k] <= s + 1e-9); u = (s - ts[i]) / (ts[i + 1] - ts[i]); (a, m, c), (b, n, d) = REEL[of][ts[i]], REEL[of][ts[i + 1]]; p = Pose(); p.at = m.lerp(n, u); p.slide = c + (d - c) * u
        for k in {*a, *b}: x, y = a.get(k, Quaternion()), b.get(k, Quaternion()); p.e[k] = x.slerp(y if x.dot(y) >= 0 else -y, u)
        p.e["head"] = p.e["head"] @ turns(("X", nod * math.sin(math.pi * t))); return p
    bake(name, seconds, at, loop=False)
def waist(s, t0, t1, t2, back, left=None):
    """s = segundo. t0: a mao fecha no cabo; t1: a lamina saiu; t2: em posicao. back: o caminho ao contrario, para guardar."""
    k = line([(0, 0), (t0, 1)], s); out = line([(t0, 0), (t1, 1)], s); on = line([(t1 - .04, 0), (t2, 1)], s); look = k * (1 - on)
    p = standing(0, 0, 1 - .6 * k, look=22 * look, nod=(13 if back else 6) * look, chest=5 * look, free=True); p.set("chest", ("X", 6.5 + 4 * look), ("Y", -3), ("Z", 16 * look - 6 * on)); p.at.z -= .022 * k; plant(p)
    q, h = p.world("hips"); way = (q @ HIP_WAY); hip = h + q @ HIP_AT; free_ = hip - way * .42; ready_ = Vector((-.24, -.33, .97)); at = hip.lerp(free_, out).lerp(ready_, on) + Vector((-.07 if left else 0, -.07, .05)) * math.sin(math.pi * on)
    w = way.slerp(Vector((-.14, -.72, .68)).normalized(), on); lend(p, "r", k, lambda: reach_hand(p, "r", *grip_goal(at, w, Vector((.75, .55, -.1)).lerp(Vector((.95, -.2, 0)), on), 1 - on), Vector((-.75, .05, -.6)).lerp(Vector((-.55, .35, -.75)), on)))
    if left: left(p, s, k); return p
    lend(p, "l", k * (1 - .4 * on), lambda: reach_hand(p, "l", hip + way * .13 + Vector((.05, 0, .02)), [(Vector((1, 0, 0)), (-.1, -.75, -.6), 1.4), (Vector((0, 0, -1)), (-1, .1, -.2), 1.4)], (.9, .5, -.3))); return p
film("sacar", .56, lambda t: waist(t * .56, .17, .32, .52, False)); rewind("guardar", "sacar", .95, [(0, .56), (.36, .32), (.62, .17), (.70, .17), (.95, 0)], nod=7)
def swing_out(p, s, k):
    """O escudo sai das costas pelo lado esquerdo do corpo: a mao entra na alca atras da cintura, abre para o lado e chega na frente."""
    u = line([(.17, 0), (.50, 1)], s); q, h = p.world("chest"); spots = [(0, .150, .215, -.030), (.34, .400, .130, .020), (.66, .440, -.120, .070), (1, .165, -.285, .110)]; at = h + q @ Vector(path(spots, u)); yaw = 178 - 160 * u
    lend(p, "l", k, lambda: brace(p, at, polar(yaw, 4, "l"), Vector((.75, .45, .10)).lerp(Vector((.80, .10, -.62)), u)))
film("escudo_sacar", .60, lambda t: waist(t * .60, .17, .32, .52, False, swing_out)); rewind("escudo_guardar", "escudo_sacar", .95, [(0, .60), (.36, .32), (.62, .17), (.70, .17), (.95, 0)], nod=7)
BACK_AT = Vector((-.150, .115, .315))                             # a partir do osso do peito, atras do ombro direito
def over(s, t0, t2, left):
    """Mao por cima do ombro ate as costas. left: a esquerda, do escudo ou do arco, em vez da direita."""
    side, m = ("l", 1) if left else ("r", -1); k = line([(0, 0), (t0, 1)], s); on = line([(t0, 0), (t2, 1)], s); look = k * (1 - on)
    p = standing(0, 0, 1 - .6 * k, look=-10 * m * look, nod=5 * look, free=True); p.set("chest", ("X", 6.5 - 6 * look), ("Y", 5 * m * look), ("Z", -14 * m * look * -1)); p.at.z -= .018 * k; plant(p)
    q, h = p.world("chest"); back_ = h + q @ Vector((-m * BACK_AT.x, BACK_AT.y, BACK_AT.z)); up = Vector((m * .30, -.20, 1.50)); ready_ = Vector((m * .26, -.32, .98)); at = back_.lerp(up, min(on * 2, 1)).lerp(ready_, max(on * 2 - 1, 0))
    f = Vector((-m * .25, .45, -.85)).normalized().slerp(Vector((m * .05, -.95, .30)).normalized(), on); n = Vector((-m * .2, .85, .45)).lerp(Vector((-m, -.1, 0)), on)
    lend(p, side, k, lambda: reach_hand(p, side, at, [(Vector((m, 0, 0)), f, 1.6), (Vector((0, 0, -1)), n, 1.0)], (m * .8, -.25, .75) if on < .5 else (m * .7, .3, -.7))); return p
for k, left in (("costas", False), ("arco", True)): film("sacar_" + k, .60, lambda t: over(t * .60, .20, .54, left)); rewind("guardar_" + k, "sacar_" + k, .95, [(0, .60), (.62, .20), (.70, .20), (.95, 0)])

# Espada de duas maos: a bainha so cobre a ponta, entao basta erguer a lamina um palmo e meio e passa-la por cima do ombro. Lugar igual ao de armas.py (GREAT_AT, GREAT_WAY).
SLUNG_AT, SLUNG_WAY = Vector((-.175, .150, 1.385)), Vector((.46, .02, -.887)).normalized()
def turned(ways, u):
    """Direcao da arma passando pelas marcas: (medida, direcao)."""
    i = max(k for k in range(len(ways) - 1) if ways[k][0] <= u + 1e-9); (a, v), (b, w) = ways[i], ways[i + 1]; return Vector(v).normalized().slerp(Vector(w).normalized(), min(max((u - a) / (b - a), 0), 1))
def unsling(s, t0=.20, t1=.36, t2=.64):
    k = line([(0, 0), (t0, 1)], s); out = line([(t0, 0), (t1, 1)], s); on = line([(t1 - .05, 0), (t2, 1)], s); look = k * (1 - on)
    p = standing(0, 0, 1 - .6 * k, look=-8 * look, nod=6 * look, free=True); p.set("chest", ("X", 6.5 - 7 * look + 3 * on), ("Y", 5 * look), ("Z", -16 * look - 6 * on)); p.at.z -= .024 * k; plant(p)
    q, h = p.world("chest"); way = q @ SLUNG_WAY; back_ = h + q @ (SLUNG_AT - REST["chest"]); up = back_ - way * .31 * out + q @ Vector((-.01, .035, 0)) * out; ready_ = Vector((-.07, -.34, .98))
    over_ = Vector((-.24, -.12, 1.60)); at = up.lerp(over_, min(on * 2, 1)).lerp(ready_, max(on * 2 - 1, 0)); w = turned([(0, way), (.30, (.10, .85, -.35)), (.58, (-.05, .30, .95)), (1, (.03, -.83, .56))], on)
    if on > .5: at = at.lerp(in_front(p, at, w), min((on - .5) * 4, 1))
    to = at + q @ Vector((-.045, .030 + .040 * out, -.022)) * (1 - on)      # o punho nao dobra tudo o que a conta pede: desconta o que falta para o meio da mao cair no cabo
    lend(p, "r", k, lambda: reach_hand(p, "r", *grip_goal(to, w, Vector((.887, 0, .46)).lerp(Vector((.95, -.2, 0)), on), 1 - .7 * on), Vector((-.80, -.35, .50)).lerp(Vector((-.60, .30, -.74)), on))); swivel(p, w, k * (1 - on)); lend(p, "l", line([(t2 - .20, 0), (t2 - .01, 1)], s), lambda: second_hand(p)); return p
film("montante_sacar", .68, lambda t: unsling(t * .68)); rewind("montante_guardar", "montante_sacar", 1.0, [(0, .68), (.42, .36), (.67, .20), (.76, .20), (1.0, 0)], nod=3)

# ------------------------------------------------------------ sentar: descer, ficar e levantar
FT = {s: REST["foot." + s] for s in "lr"}
LEG_N = "x y z tip yaw free flex px py pz".split(); TOP_N = "y z hip turn tilt spine chest head side kl kr".split(); FREE_ARM = (72, 2, 24, 10, 0)
def leg_(x, y, z=.109, tip=0, yaw=10, free=0, flex=0, pole=(0, -1, 0)): return (x, y, z, tip, yaw, free, flex, *pole)
def seat(y=0, z=.74, hip=0, turn=0, tilt=0, spine=0, chest=0, head=0, side=0, kl=0, kr=0): return (y, z, hip, turn, tilt, spine, chest, head, side, kl, kr)
STAND = (*seat(z=.728, chest=4, head=-2), *leg_(.150, -.030, yaw=16), *leg_(-.147, .042, yaw=14))
def seated(v, hands, breath=0.0):
    """v: tronco, perna esquerda, perna direita. hands(p, side): leva a mao ao lugar dela, na medida kl ou kr."""
    d = dict(zip(TOP_N, v)); p = Pose(); p.at = Vector((0, d["y"] - REST["hips"].y, d["z"] - REST["hips"].z)) / LEGK
    p.set("hips", ("X", d["hip"]), ("Y", d["tilt"]), ("Z", d["turn"])); p.set("spine", ("X", d["spine"] - .15 * breath), ("Y", -d["tilt"] * .6), ("Z", d["side"] * .10)); p.set("chest", ("X", d["chest"] - .45 * breath), ("Y", -d["tilt"] * .4), ("Z", d["side"] * .16)); p.set("head", ("X", d["head"] + .45 * breath), ("Z", d["side"] * .74 - d["turn"] * .6))
    for i, side in enumerate("lr"):
        g = dict(zip(LEG_N, v[len(TOP_N) + i * len(LEG_N):])); s = 1 if side == "l" else -1; flat = turns(("X", g["tip"]), ("Z", s * g["yaw"])); foot = "foot." + side
        p.reach("upperleg." + side, "lowerleg." + side, foot, Vector((g["x"], g["y"], g["z"])), Vector((g["px"], g["py"], g["pz"])).normalized(), Vector((0, -1, 0)), flat, full=.992)
        loose = turns(("X", g["flex"])); e = p.e[foot]; p.e[foot] = e.slerp(loose if e.dot(loose) >= 0 else -loose, min(max(g["free"], 0), 1)); p.set("toes." + side, ("X", -max(g["tip"], 0) * .7 * (1 - g["free"])))
    p.seat = tuple(lerp(.5, .16, ease((math.degrees(p.e.get("upperleg." + s, Quaternion()).angle) - 45) / 60)) for s in "lr")
    for side in "lr": p.arm(side, *FREE_ARM)
    heave(p, .8 * breath)
    for side in "lr": lend(p, side, d["k" + side], lambda: hands(p, side))
    return p
def at_bone(p, bone, off):
    """Ponto preso a um osso, dito na pose de repouso."""
    q, h = p.world(bone); return h + q @ Vector(off)
def rest_on(p, side, at, fingers, palm, pole, k=1.6): s = 1 if side == "l" else -1; reach_hand(p, side, at, [(Vector((s, 0, 0)), fingers, k), (Vector((0, 0, -1)), palm, k)], pole)
# O corpo assenta no chao pela propria malha: mede onde cada parte encosta e corrige a altura.
MEASURE = [o for o in bpy.data.objects if o.name in ("Pele", "Roupa")]; SOLES = {}
def _soles():
    for o in MEASURE:
        g = {i: v.name for i, v in enumerate(o.vertex_groups)}
        for v in o.data.vertices:
            own = [w for w in v.groups if g[w.group] != "contorno"]
            if not own: continue
            b = g[max(own, key=lambda w: w.weight).group]; k = "seat" if b.startswith(("hips", "cintura", "quadril", "upperleg")) else b[-1] if b.startswith(("foot", "toes", "tornozelo")) else "shin." + b[-1] if b.startswith(("lowerleg", "joelho")) else None
            if k: SOLES.setdefault((o.name, k), []).append(v.index)
def lowest(p):
    """Altura do ponto mais baixo do quadril com as coxas, de cada perna e de cada pe."""
    if not SOLES: _soles()
    if rig.animation_data: rig.animation_data.action = None
    for b in ORDER:
        if b.split(".")[0] in SMALL: continue
        rig.pose.bones[b].rotation_quaternion = REAL[b].inverted() @ p.e.get(b, Quaternion()) @ REAL[b]; rig.pose.bones[b].scale = (1, 1, 1)
    rig.pose.bones["hips"].location = REAL["hips"].inverted() @ (p.at * LEGK); shown = [m for o in MEASURE for m in o.modifiers if m.type == "SOLIDIFY" and m.show_viewport]
    for m in shown: m.show_viewport = False
    for i, s in enumerate("lr"): rig.pose.bones["quadril." + s].constraints["metade"].influence = p.seat[i]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in MEASURE:
        e = o.evaluated_get(dg); co = np.empty(len(e.data.vertices) * 3, "f"); e.data.vertices.foreach_get("co", co); z = co[2::3]
        for (name, k), ids in SOLES.items():
            if name == o.name: out[k] = min(out.get(k, 9), float(z[ids].min()))
    for m in shown: m.show_viewport = True
    return out
_Z = {"seat": 1, **{s: len(TOP_N) + i * len(LEG_N) + 2 for i, s in enumerate("lr")}}
def bare(v): return seated([0 if n in ("kl", "kr") else x for n, x in zip([*TOP_N, *LEG_N, *LEG_N], v)], None)
def settle_down(v, seat=True):
    """A pose final: assento, pernas e pes encostam de verdade."""
    v = list(v)
    for _ in range(8):
        m = lowest(bare(v))
        if seat: v[_Z["seat"]] -= m["seat"] + .004
        for s in "lr": v[_Z[s]] -= min(m[s], m["shin." + s]) + .001
    return tuple(v)
def lifted(path_):
    """No caminho, nada passa para baixo do chao: devolve quanto subir quadril e pes em cada instante."""
    n = 24; rows = {k: [0.0] * (n + 1) for k in _Z}
    for i in range(1, n):
        v = flow(path_, i / n)
        for _ in range(4):
            m = lowest(bare(v))
            for k in _Z: d = max(-.003 - (m[k] if k == "seat" else min(m[k], m["shin." + k])), 0); v[_Z[k]] += d; rows[k][i] += d
    for k, r in rows.items():                                   # sobe por cima dos picos e alisa
        wide = [max(r[max(i - 1, 0):i + 2]) for i in range(n + 1)]; wide[0] = wide[-1] = 0; rows[k] = [(wide[max(i - 1, 0)] + 2 * wide[i] + wide[min(i + 1, n)]) / 4 for i in range(n + 1)]; rows[k][0] = rows[k][-1] = 0
    def at(t):
        v = flow(path_, t); x = min(max(t, 0), 1) * n; i = min(int(x), n - 1); u = x - i
        for k, r in rows.items(): v[_Z[k]] += r[i] * (1 - u) + r[i + 1] * u
        return v
    return at
def sitting(who, down, up, keys, hold_, hands, live, breaths=2, rise=None, floor=True):
    """keys: descida, de (instante 0 a 1, pose) sem a primeira nem a ultima; hold_: a pose sentada; live(t): o que se mexe enquanto descansa, somado a pose."""
    if ONLY is not None and not {f"{k}_{who}" for k in ("sentar", "sentado", "erguer")} & ONLY: return
    hold_ = settle_down(hold_, floor); path_ = [(0, *STAND), *[(t, *v) for t, v in keys], (1, *hold_)]; back_ = [(0, *STAND), *[(t, *v) for t, v in (rise or keys)], (1, *hold_)]
    go = lifted(path_); come = lifted(back_) if rise else go
    bake("sentar_" + who, down, lambda t: seated(go(t), hands), loop=False)
    bake("erguer_" + who, up, lambda t: seated(come(1 - t), hands), loop=False)
    def stay(t): b = air(breaths * t); return seated([a + c for a, c in zip(hold_, live(t))], hands, b)
    bake("sentado_" + who, breaths * BREATH, stay)
def more(**k): return [k.get(n, 0) for n in TOP_N] + [k.get("l_" + n, 0) for n in LEG_N] + [k.get("r_" + n, 0) for n in LEG_N]
KNEEUP = (.05, -.35, 1)

# Aprendiz: se larga no chao, pernas esparramadas, apoiado nas maos la atras; balanca o pe.
def ap_hands(p, side): s = 1 if side == "l" else -1; rest_on(p, side, Vector((s * .30, .43, .106)), (s * .55, .80, -.05), (0, .1, -1), (s * .6, .8, .2), 1.3)
AP = (*seat(y=.06, z=.135, hip=-24, spine=-6, chest=-2, head=20, kl=1, kr=1), *leg_(.24, -.50, .060, tip=-62, yaw=22, pole=(.25, -.3, 1)), *leg_(-.17, -.33, .109, yaw=16, pole=(-.25, -.35, 1)))
sitting("aprendiz", 1.05, .80, [
    (.26, (*seat(y=.10, z=.50, hip=26, spine=8, chest=10, head=-14, kl=.05, kr=.05), *leg_(.150, -.030, yaw=16), *leg_(-.147, .042, yaw=14, tip=10, z=.120))),
    (.50, (*seat(y=.13, z=.19, hip=6, spine=8, chest=8, head=4, kl=.75, kr=.75), *leg_(.17, -.16, .109, yaw=18, pole=(.2, -.6, .6)), *leg_(-.15, -.10, .109, yaw=16, pole=(-.2, -.6, .6)))),
    (.62, (*seat(y=.09, z=.128, hip=-10, spine=4, chest=10, head=16, kl=1, kr=1), *leg_(.21, -.36, .150, tip=-40, yaw=20, pole=(.25, -.4, 1)), *leg_(-.16, -.25, .135, tip=-14, yaw=16, pole=(-.25, -.4, 1)))),
    (.78, (*seat(y=.06, z=.139, hip=-27, spine=-7, chest=-4, head=10, kl=1, kr=1), *leg_(.24, -.50, .066, tip=-52, yaw=22, pole=(.25, -.3, 1)), *leg_(-.17, -.33, .109, yaw=16, pole=(-.25, -.35, 1))))],
    AP, ap_hands, lambda t: more(side=16 * math.sin(TAU * t), head=-4 * math.sin(TAU * t + 1), l_yaw=13 * math.sin(2 * TAU * t), l_tip=5 * math.sin(4 * TAU * t)))

# Espadachim: um joelho erguido, antebraco em cima dele, costas retas; pronto para levantar.
def es_hands(p, side):
    if side == "r": rest_on(p, side, at_bone(p, "lowerleg.r", (.02, -.165, .035)), (.22, -.80, -.55), (.1, -.3, -1), (-.8, .25, -.5))
    else: rest_on(p, side, at_bone(p, "lowerleg.l", (-.02, -.085, -.01)), (-.15, -.85, -.35), (-.1, .1, -1), (.9, .3, -.1))
ES = (*seat(y=.08, z=.135, hip=-7, turn=-4, spine=3, chest=5, head=0, kl=1, kr=1), *leg_(-.03, -.20, .060, free=1, flex=30, pole=(1, -.75, .34)), *leg_(-.15, -.25, .109, yaw=12, pole=(-.18, -.40, 1)))
ES_MID = [(.36, (*seat(y=.03, z=.40, hip=10, spine=5, chest=5, head=-6, kl=.1, kr=.55), *leg_(.13, .24, .150, tip=48, yaw=10), *leg_(-.147, -.10, .109, yaw=12, pole=(-.1, -1, .3)))),
    (.68, (*seat(y=.09, z=.185, hip=4, turn=-4, tilt=-3, spine=4, chest=5, head=-2, kl=.6, kr=1), *leg_(.05, -.02, .085, tip=20, free=.6, flex=30, pole=(1, -.75, .34)), *leg_(-.15, -.22, .109, yaw=12, pole=(-.18, -.6, 1))))]
sitting("espadachim", 1.15, .75, ES_MID, ES, es_hands, lambda t: more(side=11 * math.sin(TAU * t), head=-1.5 * math.sin(2 * TAU * t)))

# Mago: pernas cruzadas, maos nos joelhos com a palma para cima, olhos fechados.
def ma_hands(p, side): s = 1 if side == "l" else -1; rest_on(p, side, at_bone(p, "lowerleg." + side, (s * -.01, -.085, -.015)), (s * .15, -.95, -.10), (0, -.15, 1), (s * .8, .5, -.4))
MA = (*seat(y=.08, z=.135, hip=-4, spine=1, chest=1, head=5, kl=1, kr=1), *leg_(-.10, -.16, .062, free=1, flex=28, pole=(1, -.75, .34)), *leg_(.10, -.23, .075, free=1, flex=28, pole=(-1, -.75, .34)))
sitting("mago", 1.35, 1.0, [
    (.30, (*seat(y=.07, z=.48, hip=18, spine=8, chest=8, head=-6, kl=.2, kr=.2), *leg_(.11, -.03, .109, yaw=18), *leg_(-.06, -.12, .109, yaw=24, pole=(-.4, -1, 0)))),
    (.62, (*seat(y=.10, z=.20, hip=10, spine=6, chest=6, head=0, kl=.7, kr=.7), *leg_(.0, -.12, .085, free=.6, flex=25, yaw=24, pole=(.9, -.8, .3)), *leg_(.02, -.20, .095, free=.6, flex=25, yaw=30, pole=(-.9, -.8, .3))))],
    MA, ma_hands, lambda t: more(hip=.8 * math.sin(TAU * t)), breaths=3)

# Clerigo: ajoelha um joelho de cada vez e senta sobre os calcanhares, maos juntas no colo, cabeca baixa.
def cl_hands(p, side): s = 1 if side == "l" else -1; rest_on(p, side, at_bone(p, "hips", (s * .075, -.185 - (.0 if s > 0 else .03), .045)), (-s * .93, -.30, -.12), (s * .05, .35, .9) if s > 0 else (0, .85, -.45), (s * .9, .45, -.3))
CL = (*seat(y=.100, z=.222, hip=3, spine=4, chest=5, head=13, kl=1, kr=1), *leg_(.085, .125, .070, free=1, flex=62, pole=(.22, -1, -.35)), *leg_(-.085, .125, .070, free=1, flex=62, pole=(-.22, -1, -.35)))
sitting("clerigo", 1.45, 1.05, [
    (.30, (*seat(y=.0, z=.47, hip=4, spine=4, chest=6, head=2, kl=.25, kr=.25), *leg_(.12, -.20, .109, yaw=10), *leg_(-.11, .26, .150, tip=52, yaw=6))),
    (.55, (*seat(y=-.02, z=.395, hip=6, spine=4, chest=6, head=5, kl=.5, kr=.5), *leg_(.11, .12, .120, tip=50, yaw=6, free=.4, flex=60, pole=(.1, -1, -.1)), *leg_(-.09, .20, .100, tip=60, free=.6, flex=62, pole=(-.15, -1, -.2)))),
    (.80, (*seat(y=.03, z=.325, hip=9, spine=5, chest=7, head=8, kl=.95, kr=.95), *leg_(.085, .135, .070, free=1, flex=62, pole=(.22, -1, -.35)), *leg_(-.085, .135, .070, free=1, flex=62, pole=(-.22, -1, -.35))))],
    CL, cl_hands, lambda t: more(head=2 * math.sin(TAU * t)), breaths=3, floor=False)

# Arqueiro: joelhos erguidos e juntos, bracos em cima deles; nao para de vigiar em volta.
def ar_hands(p, side):
    s = 1 if side == "l" else -1; rest_on(p, side, at_bone(p, "lowerleg." + side, (-s * .045, -.120, .050 if s > 0 else .022)), (-s * .75, -.55, -.35), (0, -.1, -1) if s > 0 else (.1, .2, -1), (s * .95, .1, -.15))
AR = (*seat(y=.15, z=.095, hip=-6, spine=8, chest=8, head=-4, kl=1, kr=1), *leg_(.115, -.21, .109, yaw=6, pole=(.02, -.35, 1)), *leg_(-.115, -.23, .109, yaw=6, pole=(-.02, -.35, 1)))
def scan(t): return line([(0, 0), (.10, 40), (.32, 40), (.48, -6), (.60, -46), (.82, -46), (1, 0)], t)
sitting("arqueiro", .95, .65, [
    (.38, (*seat(y=.10, z=.38, hip=28, spine=8, chest=8, head=-26, kl=.25, kr=.25), *leg_(.13, -.12, .115, tip=8, yaw=10, pole=(.05, -1, .3)), *leg_(-.13, -.08, .118, tip=10, yaw=10, pole=(-.05, -1, .3)))),
    (.70, (*seat(y=.15, z=.160, hip=14, spine=9, chest=10, head=-18, kl=.85, kr=.85), *leg_(.12, -.19, .109, yaw=6, pole=(.02, -.45, 1)), *leg_(-.12, -.21, .109, yaw=6, pole=(-.02, -.45, 1))))],
    AR, ar_hands, lambda t: more(side=scan(t), head=-3 * abs(scan(t)) / 46))
