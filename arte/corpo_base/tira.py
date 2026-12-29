"""Tira de quadros. blender --background X.blend --python tira.py -- <saida.png> <yaw> <pitch> anim:n[:expr] ..."""
import sys, os, runpy, tempfile
A = sys.argv[sys.argv.index("--")+1:]; OUT, yaw, pitch, specs = A[0], float(A[1]), float(A[2]), A[3:]
tmp = tempfile.mkdtemp(); sys.argv = sys.argv[:sys.argv.index("--")+1] + [tmp, "nada"]
g = runpy.run_path("C:/WillenWorks/Gehena-Arte/corpo_base/fotos.py"); bpy, sc, rig = g["bpy"], g["sc"], g["rig"]
import numpy as np
PERTO = os.environ.get("PERTO") == "1"
rig.animation_data_create(); rows = []
from mathutils import Matrix, Vector
stick = {}
for side, long in (("r", float(os.environ.get("ARMA", "0.6"))), ("l", float(os.environ.get("ARCO", "0")))):
    if not long: continue
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; m = bpy.data.materials.new("pau"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.08, .05, .035, 1); u = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], u.inputs[0]); o.data.materials.append(m)
    a, b = (0.12, long) if side == "r" else (long, long)
    for v in o.data.vertices: v.co = (v.co.x * .035, a if v.co.y > 0 else -b, v.co.z * .035)
    stick[side] = o
for sp in specs:
    p = sp.split(":"); a = bpy.data.actions[p[0]]; n = int(p[1]); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s, e = a.frame_range; row = []
    if len(p) > 2: g["face"](int(p[2]))
    for i in range(n):
        if len(p) > 3: g["face"](int(p[3 - 1 + i]))
        f = s + (e - s) * i / n; sc.frame_set(int(f), subframe=f - int(f)); [setattr(o, "matrix_world", rig.pose.bones["handslot." + k].matrix @ rig.data.bones["handslot." + k].matrix_local.inverted() @ Matrix.Translation(rig.data.bones["handslot." + k].head_local)) for k, o in stick.items()]; g["shoot"]("q", yaw, pitch, 1.05 if PERTO else 2.15, (300, 330), (0, 0, 1.33 if PERTO else 0.9))
        im = bpy.data.images.load(os.path.join(tmp, "q.png")); row.append(np.array(im.pixels[:]).reshape(330, 300, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
w = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]; o = np.concatenate(rows[::-1], 0)
im = bpy.data.images.new("o", o.shape[1], o.shape[0]); im.pixels = o.ravel().tolist(); im.filepath_raw = OUT; im.file_format = "PNG"; im.save()
