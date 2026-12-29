"""Fotos de conferencia do corpo: inteiro, pescoco, maos, pulso e pe. Uso: blender --background molde_medio.blend --python confere.py -- <pasta>"""
import sys, os, runpy, math
OUT = sys.argv[sys.argv.index("--") + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import medidas_molde as MM
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, shoot, face, rig, Matrix, Vector = (g[k] for k in ("bpy", "shoot", "face", "rig", "Matrix", "Vector")); sc = bpy.context.scene; sc.eevee.taa_render_samples = 16; face(0); K = 1.75 / 1000
def bend(bone, axis, deg): b = rig.pose.bones[bone]; m = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (m.inverted() @ Matrix.Rotation(math.radians(deg), 3, axis) @ m).to_quaternion()
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
one, two = MM.D["hang"]
for side, s in (("l", 1), ("r", -1)): bend("upperarm." + side, "Y", s * one); bend("lowerarm." + side, "Y", -s * two)
for n, yaw in (("frente", 0), ("lado", 90), ("costas", 180), ("canto", 35)): shoot("c_" + n, yaw, 0, 1.96, (900, 1000), (0, 0, .875))
bpy.context.view_layer.update(); neck = (0, 0, MM.CHIN * K - .03)
for n, yaw in (("frente", 0), ("canto", 40), ("lado", 90), ("costas", 180)): shoot("p_" + n, yaw, 4, .62, (700, 700), neck)
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0)
at = rig.data.bones["medio1.l"].head_local
for n, yaw, pitch in (("cima", 0, 88), ("baixo", 0, -88), ("frente", 0, 10), ("ponta", 60, 25)): shoot("m_" + n, yaw, pitch, .30, (700, 700), at + Vector((-.02, .01, 0)))
def pose(name, t):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s, e = a.frame_range; f = s + (e - s) * t; sc.frame_set(int(f), subframe=f - int(f))
def hand_at(side): b = rig.pose.bones["medio1." + side]; return rig.matrix_world @ b.head
for n, act, t, side, yaw, pitch in (("solta", "parado", 0, "l", 60, 10), ("solta2", "parado", 0, "l", -10, 10), ("punho", "correr", .3, "r", -30, 10), ("punho2", "correr", .3, "l", 40, 10), ("aberta", "conjurar", .4, "l", 20, 10), ("arma", "parado", 0, "r", -40, 10), ("pulso", "bocejar", .5, "l", 10, 5), ("golpe", "golpe", .42, "r", 40, 8)): pose(act, t); shoot("m_" + n, yaw, pitch, .34, (700, 700), hand_at(side))
pose("parado", 0)
for n, yaw, pitch in (("canto", 40, 20), ("dentro", -60, 12)): shoot("e_" + n, yaw, pitch, .40, (700, 700), rig.matrix_world @ rig.pose.bones["foot.l"].head + Vector((0, -.06, .02)))
