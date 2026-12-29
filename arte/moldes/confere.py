"""Fotos no mesmo enquadramento do desenho. Uso: MOLDE=6 blender --background molde_6.blend --python confere.py -- <pasta>"""
import sys, os, runpy, math
OUT = sys.argv[sys.argv.index("--") + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import medidas_molde as MM
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, shoot, face, rig, Matrix = (g[k] for k in ("bpy", "shoot", "face", "rig", "Matrix")); W = MM.WHICH; face(0)
rig.animation_data_clear()
def bend(bone, axis, deg): b = rig.pose.bones[bone]; m = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (m.inverted() @ Matrix.Rotation(math.radians(deg), 3, axis) @ m).to_quaternion()
one, two = MM.D["hang"]
for side, s in (("l", 1), ("r", -1)): bend("upperarm." + side, "Y", s * one); bend("lowerarm." + side, "Y", -s * two)
size = 1.75 * 600 / 939 * (939 / (MM.D["floor"] - MM.D["top"])) * 1000 / 600
for n, yaw in (("frente", 0), ("lado", 90), ("costas", 180), ("canto", 35)): shoot(f"m{W}_{n}", yaw, 0, 1.96, (1000, 1000), (0, 0, .875))
h = MM.CHIN + 265 * MM.HS * .48
for n, yaw in (("frente", 0), ("lado", 90), ("canto", 32)): shoot(f"m{W}_r{n}", yaw, 2, 1.75 * 300 * MM.HS / 1000, (800, 800), (0, -.02, h * 1.75 / 1000))
