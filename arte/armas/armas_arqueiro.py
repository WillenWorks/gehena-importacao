"""Arco, flecha e aljava. Rodado no fim de armas.py. O arco tem uma forma a mais, "Puxado" (0 = corda em repouso, 1 = 54 cm puxada): a corda quebra no meio e as pontas cedem."""
from formas import BOW, BRACE, DRAW, NOCK_Z, REST_Y, STRING_Z, FLEX, ARROW, BOW_AT, BOW_PPC, SHAFT_AT, QUIVER, QUIVER_BOX, CORD_AT
def flexed(x, z, k):
    """A lamina gira a partir do cabo, cada vez mais para a ponta."""
    s = 1 if z >= 0 else -1; z = abs(z); u = min(max((z - 8) / (STRING_Z - 8), 0), 1.1); a = math.radians(FLEX * k * u); dx, dz = x, z - 8
    if z <= 8: return x, s * z
    return dx * math.cos(a) - dz * math.sin(a), s * (8 + dz * math.cos(a) + dx * math.sin(a))
def tex(at, z, a, ppc=BOW_PPC): return (at[0] + z * ppc) / ATLAS, 1 - (at[1] + a * ppc) / TALL
def built(name, m, uv, key=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(c * CM for c in v) for v in m.v], [], m.f); lay = me.uv_layers.new(name="UV")
    for l in me.loops: lay.data[l.index].uv = uv[l.vertex_index]
    sharp = {frozenset(e) for e in m.sharp}; bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges: e.smooth = frozenset(v.index for v in e.verts) not in sharp
    if name != "flecha": bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); png = os.path.join(HERE_A, "armas_aprendiz.png"); me.materials.append(toon_from("Corpo", "Armas", png)); me.materials.append(toon_from("Corpo linha", "Armas linha", png)); c = me.color_attributes.new("Contorno", "BYTE_COLOR", "POINT"); thin = set(getattr(m, "thin", ()))
    for i, x in enumerate(c.data): x.color = (.16 if i in thin else .5, 1, 0, 1 / 1.25)
    me.attributes.new("Repouso", "FLOAT_VECTOR", "POINT"); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if key:
        ob.shape_key_add(name="Base"); k = ob.shape_key_add(name="Puxado"); k.value = 0
        for d, v in zip(k.data, key): d.co = Vector(v) * CM
    return ob
def bow_mesh():
    half = dense(BOW, 26); rows = [(-z, x, w, t) for z, x, w, t in half[:0:-1]] + [tuple(r) for r in half]; m, pull, uv = Mesh(), [], []; n = 10
    def ring(k):
        out = []
        for i, (z, x, w, t) in enumerate(rows):
            (za, xa, *_), (zb, xb, *_) = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]; a, b, c = flexed(x, z, k), flexed(xa, za, k), flexed(xb, zb, k); tx, tz = c[0] - b[0], c[1] - b[1]; L = math.hypot(tx, tz); tx, tz = tx / L, tz / L
            out.append([(a[0] + tz * t * math.cos(q), w * math.sin(q), a[1] - tx * t * math.cos(q)) for q in [2 * math.pi * j / n for j in range(n)]])
        return out
    m.loft(ring(0)); pull += [p for r in ring(1) for p in r]; uv += [tex(BOW_AT, abs(z), math.cos(2 * math.pi * j / n) * 2.2 + math.sin(2 * math.pi * j / n) * .5) for z, *_ in rows for j in range(n)]
    b = len(m.v); half = [0, .02, .3, .6, .97, 1]                # corda: do entalhe de cima ao de baixo; no meio, o reforco onde a flecha encaixa
    def cord(k):
        top, low, mid = (flexed(-BRACE - .1, s * STRING_Z, k) for s in (1, -1, 0)); mid = (-BRACE - DRAW * k, NOCK_Z); pts = [(top, .24), (tuple(top[i] + (mid[i] - top[i]) * .5 for i in (0, 1)), .20), (tuple(top[i] + (mid[i] - top[i]) * .88 for i in (0, 1)), .20), (tuple(top[i] + (mid[i] - top[i]) * .89 for i in (0, 1)), .30), (mid, .32), (tuple(low[i] + (mid[i] - low[i]) * .89 for i in (0, 1)), .30), (tuple(low[i] + (mid[i] - low[i]) * .88 for i in (0, 1)), .20), (tuple(low[i] + (mid[i] - low[i]) * .5 for i in (0, 1)), .20), (low, .24)]
        return [[(x + r * math.cos(q), r * math.sin(q), z) for q in [2 * math.pi * j / 6 for j in range(6)]] for (x, z), r in pts]
    m.loft(cord(0)); pull += [p for r in cord(1) for p in r]; uv += [((CORD_AT[0] + (j - 3) * 6) / ATLAS, 1 - (CORD_AT[1] + (i % 2) * 8) / TALL) for i in range(9) for j in range(6)]; m.thin = range(b, len(m.v)); return m, uv, pull
def arrow_into(m, uv, frame=lambda p: p, start=0.0, to=ARROW):
    """Flecha: encaixe em z = 0, ponta em z = ARROW. frame: leva cada ponto ao lugar (as da aljava)."""
    def loft(rings, us, **k): b = len(m.v); m.loft([[frame(p) for p in r] for r in rings], **k); uv.extend(us); m.thin = [*getattr(m, "thin", []), *range(b, len(m.v))]
    rows = [(0, .30), (1.0, .36), (1.6, .34), (14, .34), (34, .36), (min(to, ARROW - 5.4), .34)]; loft([[(r * math.cos(q), r * math.sin(q), z) for q in [2 * math.pi * j / 6 for j in range(6)]] for z, r in rows], [tex(SHAFT_AT, z if z < 40 else min(z, 49), math.sin(2 * math.pi * j / 6) * .6) for z, _ in rows for j in range(6)])
    if to >= ARROW: rows = [(ARROW - 6.6, .55, .55), (ARROW - 5.4, .50, .50), (ARROW - 4.6, 1.05, .30), (ARROW - 2.8, .72, .26), (ARROW, .05, .05)]; loft([[(a * math.cos(q), b * math.sin(q), z) for q in [2 * math.pi * j / 4 for j in range(4)]] for z, a, b in rows], [tex(SHAFT_AT, z - ARROW + 57, .8 * math.cos(2 * math.pi * j / 4)) for z, *_ in rows for j in range(4)], sharp=range(4))
    for turn in (90, 210, 330):                                  # tres penas; a de cor olha para fora do arco
        q = math.radians(turn); c, s = math.cos(q), math.sin(q); rows = [(2.0, .3, .55), (2.6, .3, 1.75), (4.5, .3, 1.80), (8, .3, 1.35), (11.4, .3, .55), (12.0, .3, .34)]
        loft([[(c * a - s * t, s * a + c * t, z) for a, t in ((lo, .07), (hi, .04), (hi, -.04), (lo, -.07))] for z, lo, hi in rows], [tex(SHAFT_AT, z, .85 + (a - .3) * .95) for z, lo, hi in rows for a in (lo, hi, hi, lo)])
HAND_L = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))              # colunas: x (alvo), y, z (para cima) do arco na mao esquerda em repouso
def in_hand(ob, rig, side, lift=GUARD):
    s = 1 if side == "l" else -1; b = rig.data.bones["handslot." + side]; ob.data.transform(Matrix.Translation(b.head_local) @ Matrix(((s, 0, 0), (0, 0, -1), (0, s, 0))).to_4x4() @ Matrix.Translation((0, 0, lift)), shape_keys=True); return finish(ob, rig, b.name)
def bow(rig, side="l"): m, uv, pull = bow_mesh(); ob = in_hand(built("arco", m, uv, pull), rig, side); ob.name = "arco" if side == "l" else "arco_direita"; return ob
def arrow(rig):
    """Presa ao lugar da arma na mao direita, que nestes movimentos segue os dedos: encaixe no lugar da mao, ponta para onde a arma apontaria."""
    m, uv = Mesh(), []; arrow_into(m, uv); return in_hand(built("flecha", m, uv), rig, "r", 0)
QUIVER_TOP, QUIVER_WAY = Vector((-.165, .180, 1.290)), Vector((.40, .03, -.916)).normalized()      # boca da aljava e para onde ela desce, na pose de repouso
def quiver_frame(): z = -QUIVER_WAY; y = (Vector((0, 1, 0)) - z * z.y).normalized(); x = y.cross(z); return Matrix.Translation(QUIVER_TOP) @ Matrix((x, y, z)).transposed().to_4x4()
def quiver(rig, arrows=5):
    m, uv = Mesh(), []; n = 14; x0, y0, x1, y1 = QUIVER_BOX; m.loft([oval(z, a, b, n, 0, 2.3) for z, a, b in QUIVER]); uv += [((x0 + (x1 - x0) * (i if i <= n / 2 else n - i) / (n / 2)) / ATLAS, 1 - (y0 + (y1 - y0) * min(-z / 38, 1)) / TALL) for z, *_ in QUIVER for i in range(n)]
    b = len(m.v); m.v.extend(oval(-1.2, 4.6, 3.3, n)); m.f.append(tuple(range(b, b + n))); uv += [((x0 + 4) / ATLAS, 1 - (y0 + 134) / TALL)] * n      # fundo escuro dentro da boca
    for i in range(arrows):
        a = 2.399 * i; at = Vector((math.cos(a) * 2.6, math.sin(a) * 1.7, 12.4 + 1.1 * math.sin(i * 2.1))); lean = Matrix.Rotation(math.radians(5 * math.cos(a)), 3, "Y") @ Matrix.Rotation(math.radians(-4 * math.sin(a)), 3, "X") @ Matrix.Rotation(math.pi, 3, "X") @ Matrix.Rotation(i * 1.3, 3, "Z"); arrow_into(m, uv, lambda p, at=at, lean=lean: tuple(at + lean @ Vector(p)), to=15)
    ob = built("aljava", m, uv); ob.data.transform(quiver_frame()); return finish(ob, rig, "chest")
CHEST_MID = Vector((.020, .006, 1.180))
def baldric(rig):
    """Correia da aljava: passa por cima do ombro direito, cruza o peito e volta por baixo do braco esquerdo, por cima da roupa."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in (bpy.data.objects["Pele"],)]; trees.insert(0, cloth_tree()); mid = CHEST_MID; u = Vector((-.70, 0, .714)).normalized(); w = Vector((0, -1, 0)); side = u.cross(w); n = 64; half = 1.5 * CM; rows, run = [], [0.0]
    def out(way, off):
        for t in trees:                                         # a pele so conta onde nao ha roupa (senao o braco aberto do repouso empurra a correia)
            hit = t.ray_cast(mid + side * off + way * .34, -way)[0]
            if hit: return (hit - mid - side * off).dot(way)
        return 0
    way_ = [(u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) for i in range(n)]; far = [max(out(v, o) for o in (-half, 0, half)) for v in way_]; far = [max(min(f, .30), .05) for f in far]
    for _ in range(4): far = [max(far[i], (far[i - 1] + far[(i + 1) % n]) / 2) for i in range(n)]      # couro esticado: por cima dos vales
    for i in range(n + 1): v = way_[i % n]; rows.append([mid + side * o + v * (far[i % n] + t) for o, t in ((-half, .001), (-half * .85, .0065), (half * .85, .0065), (half, .001))]); run.append(run[-1] + ((rows[-1][1] - rows[-2][1]).length if i else 0))
    vs = [v for r in rows for v in r]; fs = [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + k + 1, i * 4 + k + 1) for i in range(n) for k in range(3)]; m = Mesh(); m.v, m.f = [tuple(v / CM) for v in vs], fs; uv = [((BELT_X + (-13, -10, 10, 13)[k]) / ATLAS, 1 - (20 + run[i + 1] / CM * 4 % 460) / TALL) for i in range(n + 1) for k in range(4)]
    return finish(built("correia", m, uv), rig, "chest")
BOW_BACK, BOW_UP = Vector((.066, .188, 1.240)), Vector((.24, .02, .97)).normalized()      # o arco guardado, na pose de repouso: meio do cabo e para onde sobe
def back_frame(): z = BOW_UP; y = -(Vector((0, 1, 0)) - z * z.y).normalized(); x = y.cross(z); return Matrix.Translation(BOW_BACK) @ Matrix((x, y, z)).transposed().to_4x4()
def bow_back(rig):
    """O arco guardado: chapado nas costas, ao lado da aljava, com a corda para o lado esquerdo."""
    m, uv, pull = bow_mesh(); ob = built("arco_costas", m, uv, pull); ob.data.transform(back_frame() @ Matrix.Translation((0, 0, GUARD)), shape_keys=True); return finish(ob, rig, "chest")
# Quando a flecha esta na mao e quando a corda esta presa aos dedos: (de, ate), em segundos. Fora disso a flecha esta na aljava, ou voando.
HELD = {"arco_atirar": ((0, .50), (.74, 9))}; ON_CORD = {"arco_atirar": ((0, .50), (1.11, 9)), "arco_correr": ()}
def within(table, name, s): return name.startswith("arco_") and any(a <= s < b for a, b in table.get(name, ((0, 9),)))
def string_to_hand(rig, ob, name, s):
    """A corda vai ate os dedos: a medida sai da distancia real entre as duas maos. Devolve quanto ficou fora do lugar, em cm."""
    l, r = (rig.pose.bones["handslot." + k] for k in "lr"); spot = (l.matrix @ l.bone.matrix_local.inverted()).inverted() @ r.matrix.translation; local = HAND_L.transposed() @ (spot - l.bone.head_local) / CM; k = min(max((-local.x - BRACE) / DRAW, 0), 1) if within(ON_CORD, name, s) else 0
    if name == "arco_atirar" and .50 <= s < .68: k = .05 * math.exp(-(s - .50) * 26) * abs(math.sin((s - .50) * 150))      # a corda vibra
    ob.data.shape_keys.key_blocks["Puxado"].value = k; return math.hypot(local.y, local.z - .8 - NOCK_Z), -local.x - BRACE
# ------------------------------------------------------------ das costas para a mao e de volta: o arco gira por fora da cabeca e do ombro (achado por busca, conferido com confere_arco.py)
# (de, ate) em segundos; duas posicoes do meio do caminho, medidas a partir do peito; e quanto o cabo se afasta (m). O jogo usa os mesmos numeros.
BOW_SWING = {"sacar_arco": (.20, .54, (.0460, .0867, -.9952, .0041), (-.2148, -.1752, -.8249, .4926), (.0604, -.0300, .0058)), "guardar_arco": (.10, .66, (.0427, -.0263, -.9927, -.1095), (-.5953, -.3020, -.7446, -.0097), (.0820, -.0300, 0))}
from mathutils import Quaternion
TURNS = {}
def bow_turn(rig):
    """Do lugar do arco na mao para o lugar dele nas costas, os dois na pose de repouso: (giro, cabo na mao, cabo nas costas)."""
    if rig.name not in TURNS:
        import numpy as np
        a, b = bow(rig), bow_back(rig); P, Q = (np.array([tuple(v.co) for v in o.data.vertices]) for o in (a, b)); p, q = P.mean(0), Q.mean(0); u, _, vt = np.linalg.svd((P - p).T @ (Q - q)); r = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
        g = rig.data.bones["handslot.l"].head_local; TURNS[rig.name] = Matrix(r.tolist()).to_quaternion(), Vector(g), Vector(r @ (np.array(g) - p) + q)
        for o in (a, b): bpy.data.objects.remove(o)
    return TURNS[rig.name]
def bow_carry(rig, ob, name, s, drawn):
    """Poe o arco (sem o modificador do esqueleto) no lugar certo: na mao, nas costas ou no caminho."""
    turn, grip, back = bow_turn(rig); at = lambda b: rig.matrix_world @ rig.pose.bones[b].matrix @ rig.pose.bones[b].bone.matrix_local.inverted(); chest, hand = at("chest"), at("handslot.l"); c, h = chest.to_quaternion(), hand.to_quaternion(); k, qa, qb, push = drawn, (1, 0, 0, 0), (1, 0, 0, 0), (0, 0, 0)
    if name in BOW_SWING: t0, t1, qa, qb, push = BOW_SWING[name]; k = min(max((s - t0) / (t1 - t0), 0), 1); k = k if name == "sacar_arco" else 1 - k
    if k <= 0: q = c @ turn
    elif k >= 1: q = h
    else:
        g = [c @ turn]
        for v in (c @ Quaternion(qa), c @ Quaternion(qb), h): g.append(v if g[-1].dot(v) >= 0 else -v)
        i = min(int(k * 3), 2); f = k * 3 - i; P = lambda j: g[min(max(j, 0), 3)]; q = Quaternion([.5 * (2 * P(i)[m] + (P(i + 1)[m] - P(i - 1)[m]) * f + (2 * P(i - 1)[m] - 5 * P(i)[m] + 4 * P(i + 1)[m] - P(i + 2)[m]) * f * f + (3 * P(i)[m] - P(i - 1)[m] - 3 * P(i + 1)[m] + P(i + 2)[m]) * f ** 3) for m in range(4)]).normalized()
    go = min(max(k * 3.2, 0), 1); go = go * go * (3 - 2 * go); spot = (chest @ back).lerp(hand @ grip, go) + c @ Vector(push) * math.sin(math.pi * min(max(k, 0), 1)); ob.matrix_world = Matrix.Translation(spot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-grip)
