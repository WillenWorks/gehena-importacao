"""Abre o VRM (glb) no Blender, mede e grava trabalho/<k>.blend. blender -b --python abre.py -- m"""
import bpy, sys, os
k=sys.argv[-1]; D=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"{D}/trabalho/{k}.glb", bone_heuristic="TEMPERANCE")
arm=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
for o in bpy.data.objects:
    if o.type=="MESH":
        P=[o.matrix_world@v.co for v in o.data.vertices]; print("MALHA",o.name,len(P),"min",[round(min(p[i] for p in P),3) for i in range(3)],"max",[round(max(p[i] for p in P),3) for i in range(3)],[m.name for m in o.data.materials])
for b in arm.data.bones:
    if not b.name.startswith("J_Sec") or "Bust" in b.name: h=arm.matrix_world@b.head_local; print("OSSO",k,b.name,b.parent.name if b.parent else "-",*[round(x,3) for x in h])
bpy.ops.wm.save_as_mainfile(filepath=f"{D}/trabalho/{k}.blend")
