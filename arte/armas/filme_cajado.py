"""Filme do Mago com o cajado: golpes, seta branca que persegue o alvo, conjurar e cravar.
Uso: blender --background <arquivo.blend> --python filme_cajado.py -- <pasta> <parte> <partes> [so estes quadros: 12,40-90]"""
import sys, os, json, runpy, bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix
OUT, PART, OF, *JUST = sys.argv[sys.argv.index("--") + 1:][:4]; JUST = {n for k in JUST[0].split(",") for a, _, b in [k.partition("-")] for n in range(int(a), int(b or a) + 1)} if JUST else None; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.105, .098, .105, 1)
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps; HELD, BACK = armas.hang(rig, "cajado"), armas.staff_back(rig)
def pose(name, s):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; n = a.frame_range[1]; f = (s * FPS) % n if name in LOOPS else min(s * FPS, n); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
LOOPS = {"cajado_guarda", "cajado_conjurar", "cajado_andar", "cajado_correr"}
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}, {b.name: b.value for b in keys}
def join(before, s0, name, s, k):
    pose(before, s0); q, m = snap(); pose(name, s); now, n = snap(); rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + n[b.name] * k
    bpy.context.view_layer.update()
def long_(n): return bpy.data.actions[n].frame_range[1] / FPS
def stone():
    """Centro da pedra e para onde o cajado aponta."""
    b = rig.pose.bones["handslot.r"]; m = b.matrix @ b.bone.matrix_local.inverted(); return m @ (b.bone.head_local + Vector((0, -1, 0)) * (.845 + armas.GUARD)), (m.to_3x3() @ Vector((0, -1, 0))).normalized()

# ------------------------------------------------------------ alvo, chao e luz
def flat(name, light, dark=None, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; emit, out = N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial"); emit.inputs[0].default_value = (*light, 1)
    if dark:
        geo, dot, ramp = N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath"), N("ShaderNodeValToRGB"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = Vector((.55, -.45, .70)).normalized(); ramp.color_ramp.interpolation = "CONSTANT"; e = ramp.color_ramp.elements; e[0].color = (*dark, 1); e[1].position = .18; e[1].color = (*light, 1)
        t.links.new(geo.outputs["Normal"], dot.inputs[0]); t.links.new(dot.outputs["Value"], ramp.inputs[0]); t.links.new(ramp.outputs[0], emit.inputs[0])
    if alpha < 1: mix, clear = N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"); mix.inputs[0].default_value = alpha; mix.name = "Forca"; t.links.new(clear.outputs[0], mix.inputs[1]); t.links.new(emit.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], out.inputs[0]); m.surface_render_method = "BLENDED"
    else: t.links.new(emit.outputs[0], out.inputs[0])
    return m
def solid(bm, name, *mats): me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
STRAW, ROPE, WOOD = flat("Palha", (.42, .30, .13), (.23, .15, .06)), flat("Corda", (.18, .10, .05), (.10, .055, .03)), flat("Pau", (.15, .095, .06), (.08, .05, .035))
WHITE, HALO = flat("Seta", (1, 1, 1)), flat("Halo", (.62, .80, 1), None, .30); GLOW = flat("Brilho", (.70, .86, 1), None, .35); RING = flat("Anel", (.75, .88, 1), None, .5)
t = GLOW.node_tree; soft, mul, fall = t.nodes.new("ShaderNodeLayerWeight"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMath"); mix = t.nodes["Forca"]; fall.operation, mul.operation = "POWER", "MULTIPLY"; inv = t.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; soft.inputs[0].default_value = .5      # luz que some para a beirada
t.links.new(soft.outputs["Facing"], inv.inputs[1]); t.links.new(inv.outputs[0], fall.inputs[0]); fall.inputs[1].default_value = 2.4; t.links.new(fall.outputs[0], mul.inputs[0]); mul.name = "Luz"; t.links.new(mul.outputs[0], mix.inputs[0])
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=14); FLOOR = solid(bm, "Chao", flat("Terra", (.070, .063, .064))); FLOOR.location.z = -.002
def lathe(bm, rows, mat, n=20, at=(0, 0)):
    rings = [[bm.verts.new((at[0] + r * math.cos(2 * math.pi * j / n), at[1] + r * math.sin(2 * math.pi * j / n), z)) for j in range(n)] for z, r in rows]
    for a, b in zip(rings, rings[1:]):
        for j in range(n): f = bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])); f.material_index = mat; f.smooth = True
    bm.faces.new(rings[-1]).material_index = mat; bm.faces.new(rings[0][::-1]).material_index = mat
bm = bmesh.new(); lathe(bm, [(0, .035), (.62, .035)], 2, 10); lathe(bm, [(.55, .10), (.60, .16), (.78, .19), (1.0, .19), (1.15, .15), (1.20, .08)], 0); lathe(bm, [(1.19, .07), (1.24, .12), (1.34, .14), (1.44, .11), (1.49, .04)], 0)
for z, r in ((.70, .185), (1.02, .196), (1.195, .085)): lathe(bm, [(z - .015, r + .006), (z, r + .014), (z + .015, r + .006)], 1)
for s in (1, -1):                                               # bracos do espantalho
    n = 12; rings = [[bm.verts.new((s * x, r * math.cos(2 * math.pi * j / n), 1.07 + r * math.sin(2 * math.pi * j / n))) for j in range(n)] for x, r in ((.10, .06), (.30, .06), (.42, .075), (.46, .03))]
    for a, b in zip(rings, rings[1:]):
        for j in range(n): f = bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])); f.smooth = True
    bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); DUMMY = solid(bm, "Espantalho", STRAW, ROPE, WOOD)

# ------------------------------------------------------------ seta branca: ponta afiada, duas farpas viradas para tras e um risco que some atras
def dart(k, mat):
    bm = bmesh.new(); P = lambda x, y, z: bm.verts.new((x * k, y * k, z * k))
    for turn in (0, 1):                                         # duas laminas cruzadas, para se ler de qualquer lado
        A = (lambda a, z: P(a, 0, z)) if turn == 0 else (lambda a, z: P(0, a, z)); q = 1 if turn == 0 else .55; tip, l, r, back, ls, rs, end = A(0, .13), A(-.050 * q, -.045), A(.050 * q, -.045), A(0, -.010), A(-.008, -.02), A(.008, -.02), A(0, -.34)
        bm.faces.new((tip, l, back)); bm.faces.new((tip, back, r)); bm.faces.new((ls, end, rs))
    return solid(bm, "seta", mat)
DART, AURA = dart(1.0, WHITE), dart(1.55, HALO); TRAIL = [dart(1.0 - .16 * i, HALO) for i in range(1, 4)]
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); [setattr(f, "smooth", True) for f in bm.faces]; ORB = solid(bm, "Luz", GLOW)
bm = bmesh.new()
for j in range(8): a = 2 * math.pi * j / 8; u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); bm.faces.new([bm.verts.new(p) for p in (u * .35 + v * .05, u * (1.0 if j % 2 else .7), u * .35 - v * .05)])
BURST = solid(bm, "Choque", WHITE)
bm = bmesh.new(); n = 48; rs = [[bm.verts.new((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), .006)) for j in range(n)] for r in (.90, 1)]
for j in range(n): bm.faces.new((rs[0][j], rs[0][(j + 1) % n], rs[1][(j + 1) % n], rs[1][j]))
WAVE = solid(bm, "Onda", RING); FX = [DART, AURA, *TRAIL, ORB, BURST, WAVE]
def aim(o, at, way, size=1.0): o.matrix_world = Matrix.Translation(at) @ Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4() @ Matrix.Scale(size, 4); o.hide_render = False
HITS = {"cajado_pancada": .53, "cajado_varrida": .49, "cajado_estocada": .46, "cajado_cravar": .36}; FROM = {}
for a, t in HITS.items(): pose(a, t); FROM[a] = stone()
SPEED = 13.0
def fly(act, s, target):
    """Seta no segundo s do golpe. target(s): centro do alvo naquela hora. A seta mira sempre onde ele esta agora."""
    p0, way = FROM[act]; t = s - HITS[act]; far = (target(HITS[act]) - p0).length; T = max(far / SPEED, .07)
    if t < 0: return None
    push = (way * .55 + Vector((0, -.55, 0))) * min(far * .55, 1.0); curve = lambda u, end: p0 * (1 - u) ** 2 + (p0 + push) * 2 * u * (1 - u) + end * u * u; end = target(s) + Vector((0, .16, 0)); u = t / T
    if u < 1:
        ease = u ** 1.25; at = curve(ease, end); d = (curve(min(ease + .02, 1.02), end) - curve(ease - .02, end)).normalized(); grow = min(1, .35 + u * 3) * (1.25 if act == "cajado_cravar" else 1); aim(DART, at, d, grow); aim(AURA, at - d * .015, d, grow)
        for i, o in enumerate(TRAIL):
            w = ease - (i + 1) * .055 / max(T / .22, .5)
            if w > 0: e = (curve(w + .02, end) - curve(w - .02, end)).normalized(); aim(o, curve(w, end), e, grow * (.8 - .18 * i))
        return None
    k = (t - T) / .13
    if k < 1: BURST.matrix_world = Matrix.Translation(end + Vector((0, .05, 0))) @ Matrix.Rotation(.4 + k * .5, 4, "Y") @ Matrix.Scale((.10 + .24 * (1 - (1 - k) ** 2)), 4); BURST.hide_render = k > .85
    return t - T
def light(size, force): at, _ = stone(); ORB.matrix_world = Matrix.Translation(at) @ Matrix.Scale(size, 4); GLOW.node_tree.nodes["Luz"].inputs[1].default_value = force * 1.9; ORB.hide_render = False

# ------------------------------------------------------------ cenas: titulo, movimentos (nome, de, ate), velocidade, camera de/ate, inclinacao, tamanho, onde, distancia do alvo, alvo anda
P3 = ["cajado_pancada", "cajado_varrida", "cajado_estocada"]; full = lambda a: (a, 0, long_(a)); slow = lambda a: (a, .08, HITS[a] + .42); W_, H_ = 1120, 680
SHOTS = [("Sacar das costas, guarda e guardar", [("cajado_sacar", 0, long_("cajado_sacar")), ("cajado_guarda", 0, 1.2), full("cajado_guardar")], 1, 30, 30, 12, 4.3, (0, -.1, 1.22), None, 0), ("Sacar e guardar, por trás", [("cajado_sacar", 0, long_("cajado_sacar")), ("cajado_guarda", 0, .5), full("cajado_guardar")], 1, 150, 150, 12, 4.3, (0, -.1, 1.22), None, 0),
    ("Três golpes: pancada, varrida e estocada", [("cajado_guarda", 0, .7), *map(full, P3)], 1, -58, -58, 24, 6.4, (0, -1.75, 1.15), 3.6, 0), ("Câmera lenta", [slow(a) for a in P3], .33, -74, -74, 15, 6.0, (0, -1.70, 1.28), 3.6, 0),
    ("A seta persegue o alvo", [("cajado_guarda", 0, .3), full("cajado_varrida"), full("cajado_estocada")], .5, -40, -40, 34, 6.2, (0, -1.75, .80), 3.6, 1), ("Alvo colado: mesma pancada, seta curta", [full("cajado_pancada"), full("cajado_varrida")], .6, -66, -66, 18, 5.4, (0, -1.15, 1.22), 2.45, 0),
    ("Conjurar e cravar", [("cajado_conjurar", 0, 2.1), full("cajado_cravar")], 1, -48, -48, 20, 6.0, (0, -1.60, 1.05), 3.6, 0), ("Conjurar e cravar, câmera lenta", [("cajado_conjurar", 1.0, 1.4), ("cajado_cravar", 0, .95)], .35, 34, 14, 12, 5.2, (0, -.80, 1.32), 3.6, 0),
    ("Aparar", [full("cajado_aparar"), full("cajado_aparar_alto")], .7, -35, -35, 12, 4.0, (0, -.1, 1.15), None, 0), ("Andar em guarda", [("cajado_andar", 0, 2.52)], 1, -60, -20, 14, 3.4, (0, -.05, 1.0), None, 0), ("Correr em guarda", [("cajado_correr", 0, 2.4)], 1, -60, -20, 14, 3.4, (0, -.05, .95), None, 0)]
n = 0; cuts = []; marks = []
for title, seq, speed, y0, y1, pitch, size, where, far, walks in SHOTS:
    cuts.append((n, title)); clock = 0.0; total = sum(round((b - a) / speed * FPS) for _, a, b in seq); shown = 0; hits = []
    for j, (a, s0, s1) in enumerate(seq):
        count = round((s1 - s0) / speed * FPS)
        if a in HITS: marks += [(a, title, n + round((HITS[a] - s0 + d) / speed * FPS)) for d in (0, .08, .18, .32)]; hits.append((a, clock + HITS[a] - s0))
        for i in range(count):
            if n % OF == PART and (JUST is None or n in JUST):
                s = s0 + i / FPS * speed; now = clock + s - s0
                if j and i < 9 and seq[j - 1][0] != a: b, _, b1 = seq[j - 1]; u = (i + 1) / 10; join(b, b1, a, s, u * u * (3 - 2 * u))
                else: pose(a, s)
                on_back = a == "cajado_sacar" and s < .20 or a == "cajado_guardar" and s >= .71; HELD.hide_render, BACK.hide_render = on_back, not on_back
                for o in FX: o.hide_render = True
                DUMMY.hide_render = far is None
                if far is not None:
                    side = lambda c: math.sin(c * 2.6 + .4) * 1.0 * walks; here = lambda c: Vector((side(c), -far, 1.0)); tilt = 0
                    for act, when in hits:
                        since = fly(act, HITS[act] + now - when, lambda q: here(q - HITS[act] + when)) if now >= when and now - when < 1.0 else None
                        if since is not None and since > 0: tilt = .30 * math.exp(-5 * since) * math.sin(19 * since)
                    DUMMY.matrix_world = Matrix.Translation((side(now), -far, 0)) @ Matrix.Rotation(tilt, 4, "X")
                if a == "cajado_conjurar": k = min(now / .9, 1); light(.17 + .07 * k + .012 * math.sin(now * 9), .12 + .25 * k)
                if a == "cajado_cravar":
                    t = s - HITS[a]
                    if t < 0: light(.25 + .05 * max(0, 1 + t / .3), .40)
                    elif t < .30: light(.32 + .7 * t, .55 * (1 - t / .30))
                    if 0 <= t < .35: b = rig.pose.bones["handslot.r"]; p, w = stone(); foot = p - w * (.845 + .80); WAVE.matrix_world = Matrix.Translation((foot.x, foot.y, 0)) @ Matrix.Scale(.08 + .75 * (1 - (1 - t / .35) ** 2), 4); RING.node_tree.nodes["Forca"].inputs[0].default_value = .5 * (1 - t / .35); WAVE.hide_render = False
                shoot(f"f_{n:04d}", y0 + (y1 - y0) * shown / total, pitch, size, (W_, H_), where)
            n += 1; shown += 1
        clock += s1 - s0
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w")); json.dump(marks, open(os.path.join(OUT, "contatos.json"), "w"))
print("QUADROS", n, "alcance da pedra", {a: round(-v[0].y, 2) for a, v in FROM.items()})
