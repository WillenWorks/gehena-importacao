"""Tira as fotos de conferencia. Uso: blender --background corpo_base.blend --python fotos.py -- <pasta> <vistas|acoes>"""
import bpy, math, os, sys
from mathutils import Quaternion, Vector, Matrix
OUT, WHAT = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects["Esqueleto"]
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = False
w = bpy.data.worlds.new("Fundo"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.50, 0.47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
sun = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 2.2; sun.data.use_shadow = False
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
HIDE = ("RoupaDeBaixo", "Pernas", "Pes") if os.environ.get("VESTIR", "1") == "1" else ("Tunica", "Cinto", "Calca", "Botas", "Cabelo")
for n in HIDE: bpy.data.objects[n].hide_render = True
def shoot(name, yaw, pitch=0, size=2.0, px=(520, 620), at=(0, 0, 0.875)):
    q = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(90 - pitch), 3, "X")
    cam.rotation_euler = q.to_euler(); cam.location = Vector(at) + q @ Vector((0, 0, 6)); cam.data.ortho_scale = size
    s = Matrix.Rotation(math.radians(yaw - 35), 3, "Z") @ Matrix.Rotation(math.radians(48), 3, "X"); sun.rotation_euler = s.to_euler(); d = s @ Vector((0, 0, 1))
    for m in bpy.data.materials:
        if m.use_nodes and "Sol" in m.node_tree.nodes: [setattr(m.node_tree.nodes["Sol"].inputs[k], "default_value", d[k]) for k in range(3)]
    sc.render.resolution_x, sc.render.resolution_y = px; sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
def pixels(name, yaw, pitch, size, n, at):
    """Mesma foto em baixa resolucao, sem suavizar: a versao "personagem inteiro em pixel"."""
    r, t = sc.render.filter_size, sc.eevee.taa_render_samples
    sc.render.filter_size, sc.eevee.taa_render_samples = 0.01, 1
    mods = [bpy.data.objects[o].modifiers["Contorno"] for o in [m.name for m in bpy.data.objects if m.type == "MESH"]]; thin = mods[0].thickness
    for m in mods: m.thickness = 1.15 * size / n      # contorno de um pixel inteiro
    shoot(name, yaw, pitch, size, (n, n), at); sc.render.filter_size, sc.eevee.taa_render_samples = r, t
    for m in mods: m.thickness = thin
MOODS = ["neutro", "esforco", "dor", "alegria", "caido", "piscando", "bravo", "triste", "surpreso", "desconfiado", "sono", "bocejo"]
def face(i):
    for k in bpy.data.objects["Rosto"].data.shape_keys.key_blocks:
        if k.name in MOODS: k.value = 1 if k.name == MOODS[i] else 0
if WHAT == "vistas":
    rig.animation_data_clear() if rig.animation_data else None
    for side, s in (("l", 1), ("r", -1)):
        b = rig.pose.bones["upperarm." + side]; m = b.bone.matrix_local.to_3x3()
        b.rotation_quaternion = (m.inverted() @ Matrix.Rotation(math.radians(52 * s), 3, "Y") @ m).to_quaternion()
    for n, yaw in (("frente", 0), ("perfil", 90), ("costas", 180), ("canto", 35)): shoot(n, yaw)
    shoot("jogo", 45, 47, 2.0)
    at = (0, 0, 0.875); shoot("ng", 40, 20, 2.0, (600, 600), at); pixels("pg", 40, 20, 2.0, 150, at); shoot("nj", 45, 47, 2.0, (600, 600), at); pixels("pj", 45, 47, 2.0, 100, at)
    for i, f in enumerate(("neutro", "esforco", "dor", "alegria", "caido", "piscando")): face(i); shoot("rosto_" + f, 12, 5, 0.56, (300, 300), (0, 0, 1.53))
elif WHAT == "acoes":
    rig.animation_data_create()
    for name, frames in (("parado", (0,)), ("andar", (0.1, 0.35, 0.6)), ("golpe", (0.15, 0.4, 0.55)), ("apanhar", (0.3,)), ("cair", (0.5, 1)), ("defender", (0.5,)), ("vitoria", (0.45,)), ("conjurar", (0.5,)), ("interagir", (0.45,))):
        a = bpy.data.actions[name]; rig.animation_data.action = a
        if a.slots: rig.animation_data.action_slot = a.slots[0]
        s, e = a.frame_range
        face({"golpe": 1, "apanhar": 2, "cair": 4, "vitoria": 3}.get(name, 0))
        for k, f in enumerate(frames): sc.frame_set(int(s + (e - s) * f)); shoot(f"a_{name}_{k}", 35, 25, 2.6, (360, 360), (0, 0, 0.85))
