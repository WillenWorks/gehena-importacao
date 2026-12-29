"""Fotos de perto das maos. Uso: blender --background corpo_base.blend --python maos.py -- <pasta>"""
import sys, os, runpy
OUT = sys.argv[sys.argv.index("--") + 1]; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos.py")); bpy, sc, rig, shoot = (g[k] for k in ("bpy", "sc", "rig", "shoot"))
rig.animation_data_create()
for name, f in (("parado", 0.4), ("parado_armado", 0.3), ("conjurar", 0.5)):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s, e = a.frame_range; sc.frame_set(int(s + (e - s) * f))
    at = rig.matrix_world @ rig.pose.bones["dedos.l"].matrix.translation
    for i, (yaw, pitch) in enumerate(((0, 5), (75, 10), (200, 10))): shoot(f"m_{name}_{i}", yaw, pitch, 0.42, (320, 320), at)
    shoot(f"m_{name}_3", 38, 20, 2.0, (320, 320), (0, 0, 0.87))
