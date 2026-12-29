"""Fotos de perto da cabeca: 5 lados com cabelo e 5 sem. Uso: blender --background corpo_base.blend --python cabeca.py -- <pasta>"""
import sys, os, runpy
OUT = sys.argv[sys.argv.index("--") + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]
g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, shoot, face, rig = g["bpy"], g["shoot"], g["face"], g["rig"]
rig.animation_data_create(); a = bpy.data.actions["parado"]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; g["sc"].frame_set(1)
rig.pose.bones["head"].rotation_quaternion = (1, 0, 0, 0); face(0)
for h in (0, 1):
    bpy.data.objects["Cabelo"].hide_render = bool(h)
    for i, (yaw, pitch) in enumerate(((0, 2), (35, 6), (90, 2), (145, 6), (180, 2))): shoot(f"c{h}_{i}", yaw, pitch, 0.66, (520, 520), (0, -0.01, 1.54))
bpy.data.objects["Cabelo"].hide_render = False
for k, m in enumerate((0, 1, 3, 5, 6, 8, 11, 7)): face(m); shoot(f"p{k}", 14, 3, 0.40, (640, 640), (0, -0.05, 1.475))
face(0); shoot("p8", 62, 3, 0.46, (640, 640), (0.02, -0.03, 1.49)); face(3); shoot("p9", 90, 3, 0.46, (640, 640), (0.02, -0.03, 1.49))
face(0); shoot("topo0", 30, 47, 0.62, (640, 640), (0, 0, 1.54)); shoot("topo1", 160, 47, 0.62, (640, 640), (0, 0, 1.54))
a = bpy.data.actions["bocejar"]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; g["sc"].frame_set(int(a.frame_range[0] + 1.95 * 24)); face(11); shoot("topo2", 25, 8, 0.8, (640, 640), (0, -.05, 1.45)); shoot("topo3", 80, 8, 0.8, (640, 640), (0, -.05, 1.45))
