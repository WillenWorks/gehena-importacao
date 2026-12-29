"""Fotos dos portes e das expressoes. Uso: blender --background corpo_base.blend --python portes.py -- <pasta>"""
import sys, os, runpy, math
OUT = sys.argv[sys.argv.index("--") + 1]; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos.py")); bpy, sc, rig, shoot, pixels, face = (g[k] for k in ("bpy", "sc", "rig", "shoot", "pixels", "face"))
rig.animation_data_create(); at = (0, 0, 0.86)
def body(kind):
    for o in [m.name for m in bpy.data.objects if m.type == "MESH"]:
        for k in [k for k in bpy.data.objects[o].data.shape_keys.key_blocks[1:] if k.name in ("musculoso", "gordinho", "magrinho")]: k.value = 1 if k.name == kind else 0
def pose(name, f):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s, e = a.frame_range; sc.frame_set(int(s + (e - s) * f))
for i, kind in enumerate(("normal", "musculoso", "gordinho", "magrinho")):
    body(kind); pose("parado", 0.3); shoot(f"b{i}_frente", 0, 4, 2.1, (480, 480), at); shoot(f"b{i}_lado", 90, 4, 2.1, (480, 480), at)
    shoot(f"b{i}_pixel", 38, 22, 2.1, (480, 480), at); pose("correr", 0.2); shoot(f"b{i}_corre", 60, 22, 2.1, (480, 480), at)
body("normal"); pose("parado", 0.3)
for i in range(12): face(i); shoot(f"f{i}", 0, 4, 0.60, (384, 384), (0, 0, 1.53))
