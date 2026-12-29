"""Guarda pele e roupa (pontos, normais, pesos) para corpo.py medir sem abrir o Blender: -- <saida.npz>"""
import bpy,sys,numpy as np
rig=bpy.data.objects["Esqueleto"]; BN=[b.name for b in rig.data.bones]; V,N,W,O=[],[],[],[]; out=sys.argv[-1]
for q,n in enumerate(("Pele","Regata","Short")):
    o=bpy.data.objects[n]; me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); nn=np.empty_like(v); me.vertices.foreach_get("normal",nn); w=np.zeros((len(me.vertices),len(BN)),np.float32); g=[BN.index(x.name) if x.name in BN else -1 for x in o.vertex_groups]
    for p in me.vertices:
        for e in p.groups:
            if g[e.group]>=0: w[p.index,g[e.group]]=e.weight
    V.append(v.reshape(-1,3)); N.append(nn.reshape(-1,3)); W.append(w/np.maximum(w.sum(1,keepdims=True),1e-9)); O.append(np.full(len(w),q))
inf={b.name:(b.constraints[0].subtarget,b.constraints[0].influence) for b in rig.pose.bones if b.constraints}
np.savez(out,V=np.concatenate(V),N=np.concatenate(N),W=np.concatenate(W),O=np.concatenate(O),BN=np.array(BN),PAI=np.array([b.parent.name if b.parent else "" for b in rig.data.bones]),cb=np.array(list(inf)),ct=np.array([i[0] for i in inf.values()]),ci=np.array([i[1] for i in inf.values()])); print("PELE",out,[len(v) for v in V])
