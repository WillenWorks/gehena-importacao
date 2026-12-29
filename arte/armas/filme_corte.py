"""Filme dos golpes do Espadachim cortando um alvo de palha, partido no plano por onde a lamina passa no contato.
Uso: blender --background <arquivo.blend> --python filme_corte.py -- <pasta> <parte> <partes> [so estes quadros, separados por virgula]"""
import sys, os, json, runpy, bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix
OUT, PART, OF, *JUST = sys.argv[sys.argv.index("--") + 1:][:4]; JUST = {int(k) for k in JUST[0].split(",")} if JUST else None; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps; ARMS = {k: armas.hang(rig, k) for k in ("gladio", "punhal", "machado", "montante")}
ARMS.update(escudo=armas.shield(rig), vembrassa=armas.bracer(rig), cinto=armas.belt(rig), costas=armas.slung(rig, False), bainha_montante=armas.slung(rig, True)); ARMS.update({"bainha_" + k: armas.stowed(rig, k, True) for k in ("gladio", "punhal", "machado")})
def pose(name, s):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = min(s * FPS, a.frame_range[1]); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}, {b.name: b.value for b in keys}
def join(before, s0, name, s, k):
    pose(before, s0); q, m = snap(); pose(name, s); now, n = snap(); rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + n[b.name] * k
    bpy.context.view_layer.update()
def long_(n): return bpy.data.actions[n].frame_range[1] / FPS

# ------------------------------------------------------------ o alvo
def paint(name, light, dark):
    """Cor chapada em dois tons, como o resto do desenho."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; geo, dot, ramp, emit, out = N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = Vector((.55, -.45, .70)).normalized(); ramp.color_ramp.interpolation = "CONSTANT"; e = ramp.color_ramp.elements; e[0].color = (*dark, 1); e[1].position = .18; e[1].color = (*light, 1)
    t.links.new(geo.outputs["Normal"], dot.inputs[0]); t.links.new(dot.outputs["Value"], ramp.inputs[0]); t.links.new(ramp.outputs[0], emit.inputs[0]); t.links.new(emit.outputs[0], out.inputs[0]); return m
STRAW, CORE, ROPE = paint("Palha", (.46, .33, .13), (.27, .18, .07)), paint("Miolo", (.80, .66, .38), (.62, .48, .25)), paint("Corda", (.20, .11, .05), (.11, .06, .03))
def post(x, y, top, r):
    """Rolo de palha em pe, amarrado com corda."""
    bm = bmesh.new(); rings = []; levels = [0.0]
    while levels[-1] < top - .02: levels.append(min(levels[-1] + .02, top))
    for i, z in enumerate(levels):
        tie = i % 8 in (5, 6); k = r * (.93 if tie else 1); rings.append([bm.verts.new((x + k * math.cos(a), y + k * math.sin(a), z)) for a in (2 * math.pi * j / 24 for j in range(24))])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(24): f = bm.faces.new((a[j], a[(j + 1) % 24], b[(j + 1) % 24], b[j])); f.material_index = 2 if i % 8 == 5 else 0; f.smooth = True
    bm.faces.new(rings[-1]).material_index = 1; bm.faces.new(rings[0][::-1]); bm.normal_update(); return bm
def solid(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in (STRAW, CORE, ROPE)]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.hide_render = True; return o
def half(bm, at, n):
    """A parte do rolo do lado de n, com o corte fechado."""
    b = bm.copy(); r = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=at, plane_no=-n, clear_outer=True); e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
    for f in bmesh.ops.holes_fill(b, edges=e, sides=0)["faces"]: f.material_index = 1; f.smooth = False
    bmesh.ops.recalc_face_normals(b, faces=b.faces); return b
def blade(L):
    b = rig.pose.bones["handslot.r"]; q = b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted(); w = (q @ Vector((0, -1, 0))).normalized(); return b.matrix.translation + w * L, w
class Target:
    """Um golpe e o alvo dele. hit: segundo do contato; L: ponto da lamina que encosta, em metros a partir da mao; how: corta, racha ou fura."""
    def __init__(self, act, hit, L, how, r=.075):
        pose(act, hit - .012); a, _ = blade(L); pose(act, hit + .012); b, _ = blade(L); pose(act, hit); at, w = blade(L); v = (b - a) / .024; v = v - w * v.dot(w); n = w.cross(v).normalized(); self.act, self.hit, self.how = act, hit, how
        if how == "fura": self.parts = [solid(post(at.x, at.y + .02, 1.42, r), act)]; return
        if how == "racha":                                      # a lamina entra por cima e abre o rolo em dois
            n = (n if n.x > 0 else -n); n = Vector((n.x, n.y, 0)).normalized(); bm = post(at.x, at.y, at.z - .01, .105); self.move = [(Vector((at.x, at.y, 0)) + s * n * .105, s * n) for s in (1, -1)]; self.parts = [solid(half(bm, at, s * n), act + str(s)) for s in (1, -1)] + [solid(bm, act)]; return
        n = n if n.z > 0 else -n; bm = post(at.x, at.y, 1.50, r); self.at, self.v = at.copy(), Vector((v.x, v.y, 0)) * .055; self.parts = [solid(half(bm, at, n), act + "+"), solid(half(bm, at, -n), act + "-"), solid(bm, act)]
        self.n = n
    def show(self, s):
        t = s - self.hit
        if self.how == "fura": self.parts[0].hide_render = False; return
        a, b, whole = self.parts; whole.hide_render = t >= 0; a.hide_render = b.hide_render = t < 0; t = max(t, 0)
        if self.how == "racha":
            for o, (foot, n) in zip((a, b), self.move): ang = min(1.5, 1.2 * t + 16 * t * t); axis = Vector((0, 0, 1)).cross(n); o.matrix_world = Matrix.Translation(foot) @ Quaternion(axis, ang).to_matrix().to_4x4() @ Matrix.Translation(-foot)
            return
        c = Vector((self.at.x, self.at.y, (1.50 + self.at.z) / 2)); slide = self.v * min(t, .6) + self.n * .02 * min(t / .05, 1); fall = 4.9 * max(t - .05, 0) ** 2; ang = 5.0 * max(t - .03, 0); axis = Vector((0, 0, 1)).cross(self.v)
        z = max(c.z - fall, .09); ang = min(ang, 1.55); a.matrix_world = Matrix.Translation(Vector((c.x, c.y, z)) + slide) @ Quaternion(axis.normalized() if axis.length > .01 else Vector((1, 0, 0)), ang).to_matrix().to_4x4() @ Matrix.Translation(-c)
    def hide(self):
        for o in self.parts: o.hide_render = True
G, P, M, T = "gladio", "punhal", "machado", "montante"
HITS = {k: Target(k, *v) for k, v in {"lamina_talho": (.35, .38, "corta"), "lamina_reves": (.37, .38, "corta"), "lamina_fundo": (.32, .40, "fura"), "faca_estocada": (.27, .17, "fura"), "faca_corte": (.29, .20, "corta"), "faca_abre": (.40, .20, "fura"),
    "machado_ceifa": (.46, .34, "corta"), "machado_gancho": (.46, .34, "corta"), "machado_fenda": (.44, .34, "racha"), "escudo_estocada": (.32, .39, "fura"), "escudo_talho": (.38, .38, "corta"), "escudo_investida": (.47, .38, "corta"),
    "montante_estocada": (.42, .72, "fura"), "montante_varre": (.50, .66, "corta"), "montante_talho": (.50, .62, "racha")}.items()}
L, F, X, E, D = (["lamina_talho", "lamina_reves", "lamina_fundo"], ["faca_estocada", "faca_corte", "faca_abre"], ["machado_ceifa", "machado_gancho", "machado_fenda"], ["escudo_estocada", "escudo_talho", "escudo_investida"], ["montante_estocada", "montante_varre", "montante_talho"])
NEAR = (0, -.62, .84)
SHOTS = [("Espada curta", G, "", "lamina_guarda", L, 1, -48, 16, 3.0), ("Espada curta, câmera lenta", G, "", None, L, .33, -78, 14, 2.7), ("Machado", M, "", "machado_guarda", X, 1, -48, 16, 3.0), ("Machado, câmera lenta", M, "", None, X, .33, -78, 14, 2.7),
    ("Espada de duas mãos", T, "", "montante_guarda", D, 1, -48, 16, 3.3), ("Duas mãos, câmera lenta", T, "", None, D, .33, -78, 14, 3.1), ("Faca", P, "", "faca_guarda", F, 1, -48, 16, 2.8), ("Faca, câmera lenta", P, "", None, F, .33, -78, 14, 2.5),
    ("Espada e escudo", G, "escudo", "escudo_guarda", E, 1, -48, 16, 3.0), ("Espada e escudo, câmera lenta", G, "escudo", None, E, .33, -78, 14, 2.7)]
n = 0; cuts = []; marks = []
for title, arm, left, ready, acts, speed, yaw, pitch, size in SHOTS:
    seq = ([(ready, 0, .5)] if ready else []) + [(a, 0 if ready else .10, long_(a) if ready else min(HITS[a].hit + .42, long_(a))) for a in acts]; cuts.append((n, title))
    for j, (a, s0, s1) in enumerate(seq):
        v = 1 if a == ready else speed; count = round((s1 - s0) / v * FPS); marks += [(a, title, n + round((HITS[a].hit - s0 + d) / v * FPS)) for d in (-.03, 0, .04, .12)] if a in HITS else []
        for i in range(count):
            if (n in JUST) if JUST else n % OF == PART:
                s = s0 + i / FPS * v
                if ready and j and i < 10: b, b0, b1 = seq[j - 1]; u = (i + 1) / 11; join(b, b1, a, s, u * u * (3 - 2 * u))
                else: pose(a, s)
                for q, o in ARMS.items(): o.hide_render = not (q == arm or q == "bainha_" + arm or q == "cinto" or q == left)
                for t in HITS.values(): t.hide()
                (HITS[a] if a in HITS else HITS[acts[0]]).show(s if a in HITS else 0)
                shoot(f"f_{n:04d}", yaw, pitch, size, (640, 720), NEAR)
            n += 1
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w")); json.dump(marks, open(os.path.join(OUT, "contatos.json"), "w"))
