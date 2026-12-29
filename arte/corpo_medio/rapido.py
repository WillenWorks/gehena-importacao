"""Refaz so alguns movimentos, sem esculpir o corpo de novo. Uso: blender --background molde_medio.blend --python rapido.py -- <arquivo .blend de saida> <movimentos separados por virgula, ou todos>"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); TO, WHICH_ = sys.argv[sys.argv.index("--") + 1:][:2]
import medidas_molde as MM, regioes as RG
from regioes import *
K = 1.75 / 1000; PX = MM.S; lerp = lambda a, b, t: a + (b - a) * t
def soft(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
J = {k: Vector((x * PX, my(s), mz(y))) for k, (x, y, s) in D["joints"].items()}; U = {"upperleg.l": tuple(J["upperleg"])}; SH = D["shirt"]; rig = bpy.data.objects["Esqueleto"]
BONES = {f: [f"{f}{i + 1}" for i in range(3)] for f in [*FINGERS, "polegar"]}; HELP = {"cotovelo.", "joelho.", "quadril.", "tornozelo."}; HELPC = {"cintura", "torax", "pescoco"}
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for s, side in ((1, "l"), (-1, "r")): b = rig.data.edit_bones["handslot." + side]; x, y, z = hand(W0 + 7.6 / (HK * .175), 0, -3.15 / (HK * .175)); b.tail += Vector((s * x, y, z)) * K - b.head; b.head = Vector((s * x, y, z)) * K
bpy.ops.object.mode_set(mode="OBJECT")
src = open(os.path.join(HERE, "corpo.py"), encoding="utf8").read(); a = src.index("def world(bone, *turns)"); b = src.index("exec(compile(open(os.path.join(HERE, \"movimentos.py\")"); c = src.index("def curves(action)"); exec(src[c:src.index("for a in list(bpy.data.actions)", c)]); exec(src[a:b])
ONLY = None if WHICH_ == "todos" else set(WHICH_.split(","))
for f in ("movimentos.py", "golpes.py", "movimentos_aprendiz.py", "movimentos_espadachim.py", "movimentos_armas.py", "movimentos_descanso.py", "movimentos_mago.py", "movimentos_varinha.py", "movimentos_adaga.py", "movimentos_clerigo.py", "movimentos_arqueiro.py", "maos.py", "roupa_junto.py"): exec(compile(open(os.environ.get("ARQ") if f == "movimentos_arqueiro.py" and os.environ.get("ARQ") else os.path.join(HERE, f), encoding="utf8").read(), f, "exec"))
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = Quaternion(); b.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=TO); print("PRONTO", sorted(a.name for a in bpy.data.actions))
