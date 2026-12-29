"""Fotos e quadros da mostra. Uso: MOLDE=6 blender --background molde_6.blend --python mostra.py -- <pasta> <fotos|filme> <parte> <partes>"""
import sys, os, runpy, math
OUT, WHAT, PART, OF = sys.argv[sys.argv.index("--") + 1:][:4]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import medidas_molde as MM
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, sc, shoot, face, rig, MOODS = (g[k] for k in ("bpy", "sc", "shoot", "face", "rig", "MOODS")); W = MM.WHICH
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; sc.eevee.taa_render_samples = 12; rig.animation_data_create()
def mood(d):
    for k in keys:
        if k.name in MOODS: k.value = d.get(k.name, 0)
def pose(name, t):
    a = bpy.data.actions[name]; rig.animation_data.action = a
    if a.slots: rig.animation_data.action_slot = a.slots[0]
    s, e = a.frame_range; f = s + (e - s) * t; sc.frame_set(int(f), subframe=f - int(f)); return (e - s) / sc.render.fps
HEAD_Z = (MM.CHIN + 128 * MM.HS) * 1.75 / 1000; ZOOM = 1.75 * 330 * MM.HS / 1000
def head_at():
    b = rig.pose.bones["head"]; m = b.matrix @ b.bone.matrix_local.inverted(); from mathutils import Vector; return rig.matrix_world @ (m @ Vector((0, 0, HEAD_Z)))
if WHAT == "fotos":
    for i, m in enumerate(MOODS):
        if i % int(OF) != int(PART): continue
        pose("parado", 0); mood({m: 1}); shoot(f"x{W}_{m}", 20, 3, ZOOM, (560, 560), head_at())
    if PART == "0":
        for n, act, t, yaw, pitch, m in (("a_parado", "parado", 0, 32, 8, {}), ("b_corre", "correr", .3, 55, 8, {"esforco": .5}), ("c_golpe", "golpe", .42, 40, 8, {"esforco": 1}), ("d_conjura", "conjurar", .4, 32, 8, {"bravo": .8}), ("e_apanha", "apanhar", .4, 40, 8, {"dor": 1}), ("f_caido", "cair", 1, 40, 25, {"caido": 1})):
            pose(act, t); mood(m); shoot(f"p{W}_{n}", yaw, pitch, 2.25, (640, 720), (0, 0, .92) if act != "cair" else (0, .78, .2))
        for n, act, t, yaw in (("a", "parado", 0, 30), ("b", "andar", .2, 80), ("c", "golpe", .42, -30), ("d", "parado", 0, 200)): pose(act, t); mood({}); shoot(f"j{W}_{n}", yaw, 47, 2.3, (640, 640), (0, 0, .85))
    sys.exit()
# filme: (movimento, voltas, camera de, camera ate, inclinacao, expressao em funcao do tempo, perto do rosto)
def ease(t, a, b): t = min(max((t - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def blink(t, d={}): k = max(0, 1 - abs(t - .5) / .03); return {**d, "piscando": k} if k else d
def moods(t):
    n = ["neutro", "alegria", "bravo", "surpreso", "triste", "desconfiado", "esforco", "dor", "caido"]; q = t * (len(n) - .001); i = int(q); k = ease(q - i, 0, .28); return {n[i]: k, n[max(i - 1, 0)]: 1 - k} if i else {}
SHOTS = [("parado", 1.5, 20, 380, 8, lambda t: blink(t), 0), ("parado", 2.0, 18, 18, 3, moods, 1), ("bocejar", 1, 15, 25, 5, lambda t: {"bocejo": ease(t, .16, .34) * (1 - ease(t, .66, .82)), "sono": ease(t, 0, .16) * (1 - ease(t, .16, .34)) + ease(t, .66, .82) * (1 - ease(t, .92, 1))}, 0),
    ("andar", 4, 60, 30, 10, lambda t: blink(t), 0), ("correr", 5, 90, 35, 10, lambda t: {"esforco": .35}, 0), ("golpe", 3, 40, 40, 10, lambda t: {"esforco": min(1, 1.3 * math.sin(math.pi * (t * 3 % 1)))}, 0), ("conjurar", 2, 25, 40, 8, lambda t: {"bravo": .8}, 0),
    ("apanhar", 3, 35, 35, 10, lambda t: {"dor": 1 - ease(t * 3 % 1, .6, 1)}, 0), ("cair", 1, 40, 40, 22, lambda t: {"dor": ease(t, 0, .1) * (1 - ease(t, .5, .8)), "caido": ease(t, .5, .8)}, 0), ("cair", 0, 25, 40, 35, lambda t: {"caido": 1}, 2)]
n = 0; cuts = []
for act, loops, y0, y1, pitch, how, near in SHOTS:
    long_ = pose(act, 0); total = round(24 * (long_ * loops if loops else 1.6)); cuts.append((n, act, near))
    for i in range(total):
        if n % int(OF) == int(PART):
            t = i / total; pose(act, (t * loops % 1 if loops != 1 else i / (total - 1)) if loops else 1); mood(how(t)); at = head_at() if near else (0, 0, .90) if act != "cair" else (0, .78 * ease(t, .1, .9), .9 - .55 * ease(t, .1, .9))
            shoot(f"f{W}_{n:04d}", y0 + (y1 - y0) * t, pitch, ZOOM if near == 1 else ZOOM * 1.5 if near else 2.3, (640, 720), at)
        n += 1
print("CORTES", n, cuts)
