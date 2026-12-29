"""Filme do Arqueiro: arco e flecha, arco sem flechas (bate com ele) e faca de mateiro. Feito a partir de filme_clerigo.py.
Uso: blender --background <arquivo.blend> --python filme_arqueiro.py -- <pasta> <parte> <partes> [so estes quadros: 12,40-90]"""
import sys, os, json, runpy, bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix
OUT, PART, OF, *JUST = sys.argv[sys.argv.index("--") + 1:][:4]; JUST = {n for k in JUST[0].split(",") for a, _, b in [k.partition("-")] for n in range(int(a), int(b or a) + 1)} if JUST else None; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.150, .142, .148, 1)
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps; KITS = {}
KITS["mateira"] = (armas.hang(rig, "mateira"), armas.stowed(rig, "mateira", False), armas.stowed(rig, "mateira", True))
armas.belt(rig); BRACER_ = armas.bracer(rig); BOW, STAVE_, ARROW_, FULL, NONE_ = armas.bow(rig), armas.bow(rig, "r"), armas.arrow(rig), armas.quiver(rig), armas.quiver(rig, 0); armas.baldric(rig)
armas.bow_turn(rig); BOW.modifiers.clear()
def moved(b): b = rig.pose.bones[b]; return rig.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
def pose(name, s):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; n = a.frame_range[1]; f = (s * FPS) % n if name in LOOPS else min(s * FPS, n); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
LOOPS = {a + b for a in ("arco_", "arcada_", "mateira_") for b in ("guarda", "andar", "correr")}
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}, {b.name: b.value for b in keys}
def join(before, s0, name, s, k):
    pose(before, s0); q, m = snap(); pose(name, s); now, n = snap(); rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + n[b.name] * k
    bpy.context.view_layer.update()
def long_(n): return bpy.data.actions[n].frame_range[1] / FPS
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
WHITE = flat("Choque", (1, 1, 1))
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=14); FLOOR = solid(bm, "Chao", flat("Terra", (.100, .092, .092))); FLOOR.location.z = -.002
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


bm = bmesh.new()
for j in range(8): a = 2 * math.pi * j / 8; u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); bm.faces.new([bm.verts.new(p) for p in (u * .35 + v * .05, u * (1.0 if j % 2 else .7), u * .35 - v * .05)])
BURST = solid(bm, "Choque", WHITE)
# ------------------------------------------------------------ a flecha solta voa de verdade: sai de onde a mao largou, na direcao dela, e fica cravada
def way_of(b="handslot.r"): m = moved(b); return m @ rig.pose.bones[b].bone.head_local, (m.to_3x3() @ Vector((0, -1, 0))).normalized()
pose("arco_atirar", .4999); bpy.context.view_layer.update(); START, AIM = way_of(); ev = ARROW_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); me.transform(Matrix.Translation(-START) @ ev.matrix_world); TIP = max((v.co.dot(AIM) for v in me.vertices)); SPEED = 26.0
SHAFTS = []
for i in range(3): o = bpy.data.objects.new(f"voando{i}", me); sc.collection.objects.link(o); SHAFTS.append(o)
AIMS = [Vector((0, 0, 0)), Vector((.012, 0, -.016)), Vector((-.014, 0, .012))]
print("SOLTA", tuple(round(x, 3) for x in START), tuple(round(x, 3) for x in AIM), "ponta", round(TIP, 3))
HITS = {"arco_atirar": .50, "arcada_desce": .38, "arcada_volta": .38, "arcada_ponta": .36, "mateira_talho": .30, "mateira_lasca": .30, "mateira_bote": .32}; LEN = {"arcada": .55, "mateira": .235}; FROM = {}
for a, t in HITS.items():
    if a != "arco_atirar": pose(a, t); at, d = way_of(); FROM[a] = at + d * (LEN[a.split("_")[0]] + armas.GUARD)
def loose(i, since, far, tilt_):
    """Flecha i, "since" segundos depois de solta. Devolve ha quanto tempo cravou."""
    d = (AIM + AIMS[i]).normalized(); turn = AIM.rotation_difference(d).to_matrix().to_4x4(); o = SHAFTS[i]; need = max((-(far - .19) - START.y) / d.y - TIP + .11, 0); T = need / SPEED; go = min(since * SPEED, need); o.matrix_world = Matrix.Translation(START + d * go) @ turn; o.hide_render = since < 0
    if since >= T: o.matrix_world = tilt_ @ o.matrix_world
    return since - T

full = lambda a: (a, 0, long_(a)); slow = lambda a, b=.50: (a, .06, HITS[a] + b); W_, H_ = 1120, 680; T_ = "arco_atirar"; TAKE = (T_, .64, 1.26)
A3, M3 = ["arcada_desce", "arcada_volta", "arcada_ponta"], ["mateira_talho", "mateira_lasca", "mateira_bote"]; FAR, NEAR, CLOSE = 4.0, 1.40, 1.34
# titulo, movimentos (nome, de, ate), velocidade, camera de/ate, inclinacao, tamanho, onde, distancia do alvo
SHOTS = [("Arco: sacar, pegar uma flecha e guardar", [("parado", 0, .5), full("sacar_arco"), TAKE, ("arco_guarda", 0, 1.3), full("guardar_arco")], 1, -38, -38, 10, 3.6, (0, -.2, 1.0), None),
    ("Arco: visto de trás, a mão busca a flecha na aljava", [("arco_guarda", 0, .4), full(T_), full(T_)], 1, 148, 148, 14, 3.4, (0, -.1, 1.0), None),
    ("Arco: três flechas no alvo", [("arco_guarda", 0, .6), full(T_), full(T_), full(T_)], 1, -56, -56, 18, 5.6, (0, -1.75, 1.0), FAR), ("Arco: câmera lenta", [(T_, 0, 1.26)], .33, -76, -76, 9, 3.3, (0, -.35, 1.1), None), ("Arco: de frente, câmera lenta", [(T_, 0, 1.26)], .5, 24, 24, 10, 3.3, (0, -.2, 1.1), None),
    ("Sem flechas: três golpes com o arco", [("arcada_guarda", 0, .6), *map(full, A3)], 1, -58, -58, 18, 4.2, (0, -.6, 1.0), NEAR), ("Sem flechas: câmera lenta", [slow(a) for a in A3], .38, -72, -72, 11, 4.0, (0, -.55, 1.05), NEAR), ("Sem flechas: de frente", [slow(a) for a in A3], .5, 26, 26, 10, 4.2, (0, -.3, 1.15), None),
    ("Faca de mateiro: sacar, guarda e guardar", [("parado", 0, .3), full("sacar"), ("mateira_guarda", 0, 2.4), full("guardar")], 1, 32, 32, 10, 3.6, (0, -.2, 1.0), None),
    ("Faca de mateiro: três golpes, entra e sai", [("mateira_guarda", 0, .6), *map(full, M3)], 1, -58, -58, 18, 4.0, (0, -.55, 1.0), CLOSE), ("Faca de mateiro: câmera lenta", [slow(a) for a in M3], .38, -72, -72, 11, 3.8, (0, -.5, .95), CLOSE), ("Faca de mateiro: de frente", [slow(a) for a in M3], .5, 26, 26, 10, 3.7, (0, -.3, 1.0), None),
    ("Aparar: arco", [full("arco_aparar"), full("arco_aparar_alto")], .7, -35, -35, 10, 3.4, (0, -.1, 1.0), None), ("Aparar: arco sem flechas", [full("arcada_aparar"), full("arcada_aparar_alto")], .7, -35, -35, 10, 3.4, (0, -.1, 1.0), None), ("Aparar: faca, com o braço da vembrassa", [full("mateira_aparar"), full("mateira_aparar_alto")], .7, 35, 35, 10, 3.4, (0, -.1, 1.0), None),
    ("Andar e correr: arco e flecha", [("arco_andar", 0, 1.68), ("arco_correr", 0, 1.8)], 1, 60, 20, 12, 3.2, (0, -.05, .95), None), ("Andar e correr: arco sem flechas", [("arcada_andar", 0, 1.68), ("arcada_correr", 0, 1.8)], 1, -60, -20, 12, 3.2, (0, -.05, .95), None), ("Andar e correr: faca", [("mateira_andar", 0, 1.68), ("mateira_correr", 0, 1.8)], 1, -60, -20, 12, 3.2, (0, -.05, .95), None)]
if os.environ.get("SO"): SHOTS = [x for x in SHOTS if any(k in x[0] for k in os.environ["SO"].split("|"))]      # so algumas cenas
n = 0; cuts = []; marks = []
for title, seq, speed, y0, y1, pitch, size, where, far in SHOTS:
    kind = "mateira" if "faca" in title.lower() else "arcada" if "em flechas" in title else "arco"
    cuts.append((n, title)); clock = 0.0; total = sum(round((b - a) / speed * FPS) for _, a, b in seq); shown = 0; hits = []
    for j, (a, s0, s1) in enumerate(seq):
        count = round((s1 - s0) / speed * FPS)
        if a in HITS and s0 < HITS[a]: marks += [(a, title, n + round((HITS[a] - s0 + d) / speed * FPS)) for d in (0, .08, .18, .32)]; hits.append((a, clock + HITS[a] - s0))
        for i in range(count):
            if n % OF == PART and (JUST is None or n in JUST):
                s = s0 + i / FPS * speed; now = clock + s - s0
                if j and i < 9 and (seq[j - 1][0] != a or abs(seq[j - 1][2] - long_(a)) > .02): b, _, b1 = seq[j - 1]; u = (i + 1) / 10; join(b, b1, a, s, u * u * (3 - 2 * u))
                else: pose(a, s)
                drawn = a.startswith("arco_"); away = a == "parado" or a == "sacar" and s < .17 or a == "guardar" and s >= .67
                for k, (held, back, case) in KITS.items(): held.hide_render, back.hide_render, case.hide_render = kind != k or away, kind == k and not away, False
                BRACER_.hide_render = kind != "mateira" or "sacar" in title; armas.bow_carry(rig, BOW, a, s, 1 if drawn else 0); BOW.hide_render = kind == "arcada"; STAVE_.hide_render = kind != "arcada"; FULL.hide_render = kind == "arcada"; NONE_.hide_render = kind != "arcada"
                if drawn: armas.string_to_hand(rig, BOW, a, s)
                else: BOW.data.shape_keys.key_blocks["Puxado"].value = 0
                ARROW_.hide_render = not (drawn and armas.within(armas.HELD, a, s)); BURST.hide_render = True
                for o in SHAFTS: o.hide_render = True
                DUMMY.hide_render = far is None; tilt = 0; side = START.x + AIM.x * (far - .19) if kind == "arco" and far else 0; pin = lambda x: Matrix.Translation((side, -(far or 0), 0)) @ Matrix.Rotation(x, 4, "X")
                shots = [w for h, w in hits if h == T_ and now >= w]; swings_ = [(h, w) for h, w in hits if h != T_ and now >= w]
                if far is None:
                    for i_, w in enumerate(shots[-1:]):
                        if now - w < .5: loose(0, now - w, 14.0, Matrix.Identity(4))
                else:
                    for i_, w in enumerate(shots):
                        stuck = loose(i_ % 3, now - w, far, Matrix.Identity(4))
                        if stuck > 0: tilt += .16 * math.exp(-5 * stuck) * math.sin(19 * stuck)
                    for i_, w in enumerate(shots): loose(i_ % 3, now - w, far, pin(tilt) @ pin(0).inverted())
                    for act, w in swings_:
                        since = now - w; tilt = (.40 if kind == "arcada" else .24) * (1 - math.exp(-34 * since)) * math.exp(-2.6 * since) + .05 * math.exp(-4 * since) * math.sin(19 * since)
                        if since < .11: k = since / .13; BURST.matrix_world = Matrix.Translation(FROM[act] + Vector((0, -.06, 0))) @ Matrix.Rotation(.4 + k * .5, 4, "Y") @ Matrix.Scale(.8 * (.10 + .22 * (1 - (1 - k) ** 2)), 4); BURST.hide_render = False
                DUMMY.matrix_world = pin(tilt); shoot(f"f_{n:04d}", y0 + (y1 - y0) * shown / total, pitch, size, (W_, H_), where)
            n += 1; shown += 1
        clock += s1 - s0
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w")); json.dump(marks, open(os.path.join(OUT, "contatos.json"), "w"))
print("QUADROS", n, "alcance da ponta", {a: (round(-v.y, 2), round(v.x, 2), round(v.z, 2)) for a, v in FROM.items()})
