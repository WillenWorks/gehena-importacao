"""Tira as fotos de conferencia. Uso: blender --background corpo_base.blend --python fotos.py -- <pasta> <vistas|acoes>"""
import bpy, math, os, sys
from mathutils import Quaternion, Vector, Matrix
OUT, WHAT = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects["Esqueleto"]
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = False
w = bpy.data.worlds.new("Fundo"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.50, 0.47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
sun = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 2.2; sun.data.use_shadow = False
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
def shoot(name, yaw, pitch=0, size=2.0, px=(520, 620), at=(0, 0, 0.875)):
    q = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(90 - pitch), 3, "X")
    cam.rotation_euler = q.to_euler(); cam.location = Vector(at) + q @ Vector((0, 0, 6)); cam.data.ortho_scale = size
    s = Matrix.Rotation(math.radians(yaw - 28), 3, "Z") @ Matrix.Rotation(math.radians(48), 3, "X"); sun.rotation_euler = s.to_euler(); d = s @ Vector((0, 0, 1))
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
MOODS = ["neutro", "esforco", "dor", "alegria", "caido", "piscando", "bravo", "triste", "surpreso", "desconfiado", "sono", "bocejo", "grito"]
def face(i):
    for k in bpy.data.objects["Rosto"].data.shape_keys.key_blocks:
        if k.name in MOODS: k.value = 1 if k.name == MOODS[i] else 0
