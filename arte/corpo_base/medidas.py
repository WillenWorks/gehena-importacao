"""Folha de medidas do modelo padrao. Uso: blender --background corpo_base.blend --python medidas.py -- <pasta>"""
import sys, os, runpy, json
OUT = sys.argv[sys.argv.index("--") + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "vistas"]
g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, rig, shoot = g["bpy"], g["rig"], g["shoot"]
g["face"](0)
for n, yaw in (("m0", 0), ("m1", 90), ("m2", 180)): shoot(n, yaw, 0, 2.0, (900, 1000), (0, 0, 0.875))
def wide(name, z, tol=0.012):
    xs = [v.co.x for v in bpy.data.objects[name].data.vertices if abs(v.co.z - z) < tol]; return max(xs) - min(xs)
z = lambda b: rig.data.bones[b].head_local.z; hair = max(v.co.z for v in bpy.data.objects["Cabelo"].data.vertices); face = [v.co.z for v in bpy.data.objects["Rosto"].data.vertices]
json.dump(dict(cabelo=hair, topo=max(face), queixo=min(face), ombro=z("upperarm.l"), cintura=z("spine") + 0.03, quadril=z("upperleg.l"), joelho=z("lowerleg.l"), tornozelo=z("foot.l"), l_cabeca=wide("Rosto", max(face) * .5 + min(face) * .5), l_ombros=2 * rig.data.bones["upperarm.l"].head_local.x, l_peito=wide("Tunica", 1.26), l_cintura=wide("Cinto", z("spine") + 0.05, 0.03), l_barra=wide("Tunica", min(v.co.z for v in bpy.data.objects["Tunica"].data.vertices), 0.03), braco=(rig.data.bones["wrist.l"].head_local - rig.data.bones["upperarm.l"].head_local).length), open(os.path.join(OUT, "m.json"), "w"))
