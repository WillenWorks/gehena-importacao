"""Mede todos os movimentos com conta propria (rapido): -- <saida.npz> [parte partes]. Por quadro: ponto mais baixo do pe esq., do pe dir. e do corpo todo; posicao e giro dos ossos."""
import bpy,sys,numpy as np,time
A=sys.argv[sys.argv.index("--")+1:]; out=A[0]; PT,OF=map(int,A[1:3]) if len(A)>2 else (0,1); rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; BN=[b.name for b in rig.data.bones]; inv=[np.array(b.matrix_local.inverted()) for b in rig.data.bones]; t0=time.time()
V,W=[],[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    if o.name in("Pele","Roupa","Regata","Short"):
        n=len(o.data.vertices); w=np.zeros((n,len(BN))); g=[BN.index(x.name) if x.name in BN else -1 for x in o.vertex_groups]
        for v in o.data.vertices:
            for e in v.groups:
                if g[e.group]>=0: w[v.index,g[e.group]]=e.weight
        V.append(np.c_[np.array([v.co[:] for v in o.data.vertices]),np.ones(n)]); W.append(w/np.maximum(w.sum(1,keepdims=True),1e-9))
    o.hide_viewport=True
V=np.concatenate(V); W=np.concatenate(W); ix=lambda *p:[i for i,b in enumerate(BN) if b in p]
ft=[W[:,ix("foot"+s,"toes"+s)].sum(1)>.8 for s in(".l",".r")]+[W[:,ix("hips")].sum(1)>.55, W[:,ix("lowerleg.l","lowerleg.r","joelho.l","joelho.r")].sum(1)>.6, W[:,[i for i,b in enumerate(BN) if b.split(".")[0].rstrip("123") in("hand","wrist","indicador","medio","anelar","minimo","polegar")]].sum(1)>.6]; R={}
rig.animation_data_create()
for a in list(bpy.data.actions)[PT::OF]:
    rig.animation_data.action=a; rig.animation_data.action_slot=a.slots[0]; e=int(round(a.frame_range[1])); lo,M=[],[]
    for f in range(e+1):
        sc.frame_set(f); m=np.array([np.array(b.matrix) for b in rig.pose.bones]); M.append(m); S=np.array([a_@b_ for a_,b_ in zip(m,inv)])[:,2]      # so a linha da altura
        z=((V@S.T)*W).sum(1); lo.append([z[ft[0]].min(),z[ft[1]].min(),z[ft[2]].min(),z.min(),z[ft[3]].min(),z[ft[4]].min()])
    R["lo_"+a.name]=np.array(lo); R["M_"+a.name]=np.array(M,np.float32)
np.savez(out,BN=np.array(BN),rest=np.array([np.array(b.matrix_local) for b in rig.data.bones]),**R); print("MEDIU",len(R)//2,"movimentos",round(time.time()-t0),"s")
