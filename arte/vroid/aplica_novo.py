"""Escreve trabalho/novo/nv_<k>.npz nas acoes. blender -b leve_<k>.blend --python aplica_novo.py -- <k> <saida.blend>. Confere que nenhuma malha, peso ou expressao mudou."""
import bpy,sys,os,numpy as np,hashlib
k,SAI=sys.argv[-2:]; HERE=os.path.dirname(os.path.abspath(__file__)); D=np.load(HERE+f"/trabalho/novo/nv_{k}.npz")
def marca():
    h=hashlib.sha256()
    for o in sorted((o for o in bpy.data.objects if o.type=="MESH"),key=lambda o:o.name):
        me=o.data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",a); h.update(o.name.encode()+a.tobytes()+repr([(g.group,round(g.weight,5)) for v in me.vertices for g in v.groups]).encode())
        for s in (me.shape_keys.key_blocks if me.shape_keys else ()): s.data.foreach_get("co",a); h.update(a.tobytes())
    for b in bpy.data.objects["Esqueleto"].data.bones: h.update(np.array(b.matrix_local,np.float32).tobytes())
    return h.hexdigest()
antes=marca(); by={}
for f in D.files: a,b=f.split("|"); by.setdefault(a,{})[b]=D[f]
tempo=by.pop("tempo",{}); mapa=by.pop("mapa",{}); by.pop("firme",None)
for a,bs in by.items():
    bag=bpy.data.actions[a].layers[0].strips[0].channelbags[0]; have={(c.data_path,c.array_index):c for c in bag.fcurves}
    if a in tempo or a in mapa:      # dedos e lugar da arma acompanham a duracao nova
        ff=list(mapa[a]) if a in mapa else [j*int(tempo[a][0])/int(tempo[a][1]) for j in range(int(tempo[a][1])+1)]; n=len(ff)-1
        for (p,i),c in have.items():
            v=[c.evaluate(j) for j in ff]; c.keyframe_points.clear(); c.keyframe_points.add(n+1); c.keyframe_points.foreach_set("co",np.c_[np.arange(n+1),v].astype(np.float32).ravel()); c.keyframe_points.foreach_set("interpolation",[1]*(n+1)); c.update()
    for b,v in bs.items():
        p='pose.bones["hips"].location' if b=="hips_loc" else 'pose.bones["handslot.r"].location' if b=="slot_loc" else f'pose.bones["{b}"].rotation_quaternion'
        for i in range(v.shape[1]): c=have.get((p,i)) or bag.fcurves.new(p,index=i); c.keyframe_points.clear(); c.keyframe_points.add(len(v)); c.keyframe_points.foreach_set("co",np.c_[np.arange(len(v)),v[:,i]].astype(np.float32).ravel()); c.keyframe_points.foreach_set("interpolation",[1]*len(v)); c.update()
assert marca()==antes,"a malha mudou"; print("APLICADO",k,len(by),"movimentos; malha, pesos, expressoes e ossos iguais"); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI),compress=True)
