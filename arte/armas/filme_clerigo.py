"""Filme do Clerigo: cetro (seta branca), martelo e martelo com escudo (golpes fisicos), conjurar e disparar. Feito a partir de filme_varinha.py e filme_escudo.py.
Uso: blender --background <arquivo.blend> --python filme_clerigo.py -- <pasta> <parte> <partes> [so estes quadros: 12,40-90]"""
import sys, os, json, runpy, bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix
OUT, PART, OF, *JUST = sys.argv[sys.argv.index("--") + 1:][:4]; JUST = {n for k in JUST[0].split(",") for a, _, b in [k.partition("-")] for n in range(int(a), int(b or a) + 1)} if JUST else None; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.150, .142, .148, 1)
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps; KITS = {}
for k in ("cetro", "martelo"): KITS[k] = (armas.hang(rig, k), armas.stowed(rig, k, False), armas.stowed(rig, k, True))
armas.belt(rig); BRACER_ = armas.bracer(rig); SHIELD = armas.shield(rig); SHIELD.modifiers.remove(SHIELD.modifiers["Esqueleto"]); C = armas.SHIELD_CENTER
TURN = Matrix.Translation(armas.BACK_CENTER) @ Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4() @ Matrix.Translation(-C)
def moved(b): b = rig.pose.bones[b]; return rig.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def carry(name, s):
    """O escudo vai das costas para o braco, como no jogo."""
    k = ease((s - .17) / .20) if name == "escudo_sacar" else 1 - ease((s - .67) / .20) if name == "escudo_guardar" else 1
    a, b = moved("chest") @ TURN, moved(armas.SHIELD_BONE); q, r = a.to_quaternion(), b.to_quaternion(); q = q.slerp(r if q.dot(r) >= 0 else -r, k); SHIELD.matrix_world = Matrix.Translation((a @ C).lerp(b @ C, k)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-C)
def pose(name, s):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; n = a.frame_range[1]; f = (s * FPS) % n if name in LOOPS else min(s * FPS, n); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
LOOPS = {a + b for a in ("cetro_", "martelo_", "escudo_martelo_") for b in ("guarda", "conjurar", "andar", "correr")} | {"escudo_andar", "escudo_correr"}; TIPS = {"cetro": .525, "martelo": .376}; NOW = {"arma": "cetro"}
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}, {b.name: b.value for b in keys}
def join(before, s0, name, s, k):
    pose(before, s0); q, m = snap(); pose(name, s); now, n = snap(); rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + n[b.name] * k
    bpy.context.view_layer.update()
def long_(n): return bpy.data.actions[n].frame_range[1] / FPS
def stone():
    """A ponta da arma e para onde ela aponta."""
    b = rig.pose.bones["handslot.r"]; m = b.matrix @ b.bone.matrix_local.inverted(); return m @ (b.bone.head_local + Vector((0, -1, 0)) * (TIPS[NOW["arma"]] + armas.GUARD)), (m.to_3x3() @ Vector((0, -1, 0))).normalized()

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

# ------------------------------------------------------------ seta branca: ponta afiada, duas farpas viradas para tras e um risco que some atras
def dart(k, mat):
    bm = bmesh.new(); P = lambda x, y, z: bm.verts.new((x * k, y * k, z * k))
    for turn in (0, 1):                                         # duas laminas cruzadas, para se ler de qualquer lado
        A = (lambda a, z: P(a, 0, z)) if turn == 0 else (lambda a, z: P(0, a, z)); q = 1 if turn == 0 else .55; tip, l, r, back, ls, rs, end = A(0, .13), A(-.050 * q, -.045), A(.050 * q, -.045), A(0, -.010), A(-.008, -.02), A(.008, -.02), A(0, -.34)
        bm.faces.new((tip, l, back)); bm.faces.new((tip, back, r)); bm.faces.new((ls, end, rs))
    return solid(bm, "seta", mat)
DART, AURA = dart(1.0, WHITE), dart(1.55, HALO); SMALL = .66; TRAIL = [dart(1.0 - .16 * i, HALO) for i in range(1, 4)]
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); [setattr(f, "smooth", True) for f in bm.faces]; ORB = solid(bm, "Luz", GLOW)
bm = bmesh.new()
for j in range(8): a = 2 * math.pi * j / 8; u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); bm.faces.new([bm.verts.new(p) for p in (u * .35 + v * .05, u * (1.0 if j % 2 else .7), u * .35 - v * .05)])
BURST = solid(bm, "Choque", WHITE)
bm = bmesh.new(); n = 48; rs = [[bm.verts.new((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), .006)) for j in range(n)] for r in (.90, 1)]
for j in range(n): bm.faces.new((rs[0][j], rs[0][(j + 1) % n], rs[1][(j + 1) % n], rs[1][j]))
WAVE = solid(bm, "Onda", RING); FX = [DART, AURA, *TRAIL, ORB, BURST, WAVE]
def aim(o, at, way, size=1.0): o.matrix_world = Matrix.Translation(at) @ Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4() @ Matrix.Scale(size, 4); o.hide_render = False
HITS = {"cetro_desce": .46, "cetro_abre": .46, "cetro_ergue": .46, "cetro_disparar": .30, "martelo_disparar": .30, "escudo_martelo_disparar": .30, "martelo_marreta": .51, "martelo_roda": .50, "martelo_sobe": .48, "escudo_martelo_marreta": .51, "escudo_martelo_roda": .50, "escudo_martelo_sobe": .48}; FROM = {}
BLOW = {a for a in HITS if "martelo" in a and not a.endswith("disparar")}      # fisicos: sem seta, o ferro encosta no alvo
for a, t in HITS.items(): NOW["arma"] = "martelo" if "martelo" in a else "cetro"; pose(a, t); FROM[a] = stone()
for a, t in HITS.items(): pose(a, t); FROM[a] = stone()
SPEED = 13.0
def fly(act, s, target):
    """Seta no segundo s do golpe. target(s): centro do alvo naquela hora. A seta mira sempre onde ele esta agora."""
    p0, way = FROM[act]; t = s - HITS[act]
    if act in BLOW:
        if 0 <= t < .11: k = t / .13; BURST.matrix_world = Matrix.Translation(p0 + Vector((0, -.09, 0))) @ Matrix.Rotation(.4 + k * .5, 4, "Y") @ Matrix.Scale(.9 * (.10 + .22 * (1 - (1 - k) ** 2)), 4); BURST.hide_render = False
        return t if t >= 0 else None
    far = (target(HITS[act]) - p0).length; T = max(far / SPEED, .07)
    if t < 0: return None
    push = (way * .55 + Vector((0, -.55, 0))) * min(far * .55, 1.0); curve = lambda u, end: p0 * (1 - u) ** 2 + (p0 + push) * 2 * u * (1 - u) + end * u * u; end = target(s) + Vector((0, .16, 0)); u = t / T
    if u < 1:
        ease = u ** 1.25; at = curve(ease, end); d = (curve(min(ease + .02, 1.02), end) - curve(ease - .02, end)).normalized(); grow = min(1, .35 + u * 3) * (1.05 if act.endswith("disparar") else SMALL); aim(DART, at, d, grow); aim(AURA, at - d * .015, d, grow)
        for i, o in enumerate(TRAIL):
            w = ease - (i + 1) * .055 / max(T / .22, .5)
            if w > 0: e = (curve(w + .02, end) - curve(w - .02, end)).normalized(); aim(o, curve(w, end), e, grow * (.8 - .18 * i))
        return None
    k = (t - T) / .13
    if k < 1: BURST.matrix_world = Matrix.Translation(end + Vector((0, .05, 0))) @ Matrix.Rotation(.4 + k * .5, 4, "Y") @ Matrix.Scale((1 if act.endswith("disparar") else .7) * (.10 + .24 * (1 - (1 - k) ** 2)), 4); BURST.hide_render = k > .85
    return t - T
def light(size, force): at, _ = stone(); ORB.matrix_world = Matrix.Translation(at) @ Matrix.Scale(size, 4); GLOW.node_tree.nodes["Luz"].inputs[1].default_value = force * 1.9; ORB.hide_render = False

# ------------------------------------------------------------ cenas: titulo, movimentos (nome, de, ate), velocidade, camera de/ate, inclinacao, tamanho, onde, distancia do alvo, alvo anda
full = lambda a: (a, 0, long_(a)); slow = lambda a: (a, .08, HITS[a] + .42); W_, H_ = 1120, 680
C3, M3, E3 = ["cetro_desce", "cetro_abre", "cetro_ergue"], ["martelo_marreta", "martelo_roda", "martelo_sobe"], ["escudo_martelo_marreta", "escudo_martelo_roda", "escudo_martelo_sobe"]; NEAR = 1.43
SHOTS = [("Cetro: sacar, guarda e guardar", [("sacar", 0, long_("sacar")), ("cetro_guarda", 0, 1.4), full("guardar")], 1, 32, 32, 10, 3.6, (0, -.2, 1.0), None, 0),
    ("Cetro: três golpes, cada um solta a seta branca", [("cetro_guarda", 0, .5), *map(full, C3)], 1, -58, -58, 20, 4.9, (0, -1.2, 1.0), 2.8, 0), ("Cetro: câmera lenta", [slow(a) for a in C3], .36, -72, -72, 12, 4.6, (0, -1.1, 1.08), 2.8, 0), ("Cetro: de frente", [slow(a) for a in C3], .5, 26, 26, 10, 3.7, (0, -.35, 1.1), None, 0),
    ("Conjurar e disparar", [("cetro_conjurar", 0, 2.1), full("cetro_disparar")], 1, -48, -48, 16, 5.0, (0, -1.05, 1.15), 2.8, 0), ("Conjurar e disparar, de frente", [("cetro_conjurar", .6, 1.2), ("cetro_disparar", 0, .85)], .4, 36, 16, 10, 4.2, (0, -.45, 1.2), 2.8, 0),
    ("Martelo: sacar, guarda e guardar", [("sacar", 0, long_("sacar")), ("martelo_guarda", 0, 1.7), full("guardar")], 1, 32, 32, 10, 3.6, (0, -.2, 1.0), None, 0),
    ("Martelo: três golpes físicos", [("martelo_guarda", 0, .5), *map(full, M3)], 1, -58, -58, 18, 4.2, (0, -.6, 1.0), NEAR, 0), ("Martelo: câmera lenta, o ferro puxa ele", [(a, .08, HITS[a] + .50) for a in M3], .38, -70, -70, 11, 4.0, (0, -.55, 1.05), NEAR, 0), ("Martelo: de frente", [(a, .08, HITS[a] + .50) for a in M3], .5, 26, 26, 10, 4.3, (0, -.3, 1.2), None, 0),
    ("Martelo com escudo: sacar e guardar", [full("escudo_sacar"), ("escudo_martelo_guarda", 0, 1.4), full("escudo_guardar")], 1, 32, 32, 10, 3.6, (0, -.2, 1.0), None, 0), ("Martelo com escudo: os mesmos golpes, coberto", [("escudo_martelo_guarda", 0, .5), *map(full, E3)], 1, 48, 48, 18, 4.2, (0, -.6, 1.0), NEAR, 0),
    ("Magia com martelo e escudo: o mesmo gesto", [("escudo_martelo_conjurar", 0, 1.4), full("escudo_martelo_disparar")], 1, 40, 40, 14, 4.8, (0, -.9, 1.15), 2.8, 0),
    ("Aparar: cetro", [full("cetro_aparar"), full("cetro_aparar_alto")], .7, -35, -35, 10, 3.4, (0, -.1, 1.0), None, 0), ("Aparar: martelo", [full("martelo_aparar"), full("martelo_aparar_alto")], .7, -35, -35, 10, 3.4, (0, -.1, 1.0), None, 0),
    ("Andar e correr: cetro", [("cetro_andar", 0, 1.68), ("cetro_correr", 0, 1.8)], 1, -60, -20, 12, 3.2, (0, -.05, .95), None, 0), ("Andar e correr: martelo", [("martelo_andar", 0, 1.68), ("martelo_correr", 0, 1.8)], 1, -60, -20, 12, 3.2, (0, -.05, .95), None, 0), ("Andar e correr: martelo e escudo", [("escudo_andar", 0, 1.68), ("escudo_correr", 0, 1.8)], 1, 60, 20, 12, 3.2, (0, -.05, .95), None, 0)]
n = 0; cuts = []; marks = []
for title, seq, speed, y0, y1, pitch, size, where, far, walks in SHOTS:
    arm = NOW["arma"] = "martelo" if "artelo" in title or "scudo" in title else "cetro"; covered = "escudo" in title
    cuts.append((n, title)); clock = 0.0; total = sum(round((b - a) / speed * FPS) for _, a, b in seq); shown = 0; hits = []
    for j, (a, s0, s1) in enumerate(seq):
        count = round((s1 - s0) / speed * FPS)
        if a in HITS: marks += [(a, title, n + round((HITS[a] - s0 + d) / speed * FPS)) for d in (0, .08, .18, .32)]; hits.append((a, clock + HITS[a] - s0))
        for i in range(count):
            if n % OF == PART and (JUST is None or n in JUST):
                s = s0 + i / FPS * speed; now = clock + s - s0
                if j and i < 9 and seq[j - 1][0] != a: b, _, b1 = seq[j - 1]; u = (i + 1) / 10; join(b, b1, a, s, u * u * (3 - 2 * u))
                else: pose(a, s)
                away = a.endswith("sacar") and s < .17 or a.endswith("guardar") and s >= .67; BRACER_.hide_render = True; SHIELD.hide_render = not covered; carry(a, s)
                for k, (held, back, case) in KITS.items(): held.hide_render, back.hide_render, case.hide_render = k != arm or away, k != arm or not away, k != arm
                for o in FX: o.hide_render = True
                DUMMY.hide_render = far is None
                if far is not None:
                    side = lambda c: math.sin(c * 2.6 + .4) * 1.0 * walks; here = lambda c: Vector((side(c), -far, 1.0)); tilt = 0
                    for act, when in hits:
                        since = fly(act, HITS[act] + now - when, lambda q: here(q - HITS[act] + when)) if now >= when and now - when < 1.0 else None
                        if since is not None and since > 0: tilt = .40 * (1 - math.exp(-34 * since)) * math.exp(-2.6 * since) + .05 * math.exp(-4 * since) * math.sin(19 * since) if act in BLOW else .30 * math.exp(-5 * since) * math.sin(19 * since)
                    DUMMY.matrix_world = Matrix.Translation((side(now), -far, 0)) @ Matrix.Rotation(tilt, 4, "X")
                if a.endswith("conjurar"): k = min(now / .8, 1); light(.07 + .035 * k + .006 * math.sin(now * 9), .20 + .35 * k)
                if a in HITS and a not in BLOW:
                    t = s - HITS[a]; big = a.endswith("disparar")
                    if t < 0 and big: light(.105 + .03 * max(0, 1 + t / .3), .55)
                    elif 0 <= t < .16: light((.10 if big else .05) + (.9 if big else .4) * t, (.8 if big else .5) * (1 - t / .16))
                shoot(f"f_{n:04d}", y0 + (y1 - y0) * shown / total, pitch, size, (W_, H_), where)
            n += 1; shown += 1
        clock += s1 - s0
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w")); json.dump(marks, open(os.path.join(OUT, "contatos.json"), "w"))
print("QUADROS", n, "alcance da ponta", {a: round(-v[0].y, 2) for a, v in FROM.items()})
