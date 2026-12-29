"""Depois de anime.py: tira os movimentos *_antigo e grava por cima de pessoa_<k>.blend. -- <k>"""
import bpy,sys,os
k=sys.argv[-1]
for a in [a for a in bpy.data.actions if a.name.endswith("_antigo")]: bpy.data.actions.remove(a)
for n in("Corpo","Corpo linha","Rosto","Rosto linha"):      # as armas procuram o material pelo nome sem numero
    if n not in bpy.data.materials and n+".001" in bpy.data.materials: bpy.data.materials[n+".001"].name=n
print("MOVIMENTOS",k,len(bpy.data.actions)); bpy.ops.wm.save_as_mainfile(filepath=os.path.dirname(os.path.abspath(__file__))+f"/pessoa_{k}.blend",compress=True)
