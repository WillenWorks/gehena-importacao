"""Na hora em que a arma troca de lugar (mao <-> bainha/costas), quanto ela pula? blender -b x.blend --python mede_troca.py -- <k>"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); k=sys.argv[-1]; s=open(H+"/filme_tudo.py",encoding="utf8").read(); __file__=H+"/filme_tudo.py"; sys.argv=[*sys.argv[:sys.argv.index("--")+1],k,H,"0","1"]; exec(s[:s.index("# o ar entrando")])
import numpy as np
def pts(o): d=bpy.context.evaluated_depsgraph_get(); mods=[(m,m.show_viewport) for m in o.modifiers]; [setattr(m,"show_viewport",m.type=="ARMATURE") for m in o.modifiers]; bpy.context.view_layer.update(); d.update(); e=o.evaluated_get(d); v=np.array([o.matrix_world@x.co for x in e.data.vertices]); return v
POE_=globals().get("POE",.67)
for kit,a,t in(("montante","montante_sacar",instantes.MONTANTE[0]),("montante","montante_guardar",instantes.MONTANTE[1]),("cajado","cajado_sacar",.20),("cajado","cajado_guardar",instantes.CAJADO[1]),("gladio","sacar",.17),("gladio","guardar",instantes.CINTURA[1]),("adaga","adaga_sacar",.17),("adaga","adaga_guardar",instantes.CINTURA[1])):
    K=Kit(kit); pose(a,t); h=pts(K.held[0]); b=pts(K.back[0]); d=np.linalg.norm(h-b,axis=1); i,j=b[:,2].argmax(),b[:,2].argmin(); e=lambda v:(v[j]-v[i])/np.linalg.norm(v[j]-v[i]); print("TROCA",k,a,"pula mm",round(d.min()*1000),"a",round(d.max()*1000),"angulo",round(float(np.degrees(np.arccos(np.clip(e(h)@e(b),-1,1)))),1))
    P_=rig.pose.bones["chest"]; Mi=(P_.matrix@P_.bone.matrix_local.inverted()).inverted(); 
    if kit in("montante","cajado"):
        o=K.back[0]; ob=np.array([Mi@Vector(x) for x in b]); print("   costas (no peito, repouso): topo",ob[i].round(3),"base",ob[j].round(3))
        S=P["handslot.r"]; m=(Mi@S.matrix@S.bone.matrix_local.inverted()); print("   mao: ",[round(x,3) for x in (Mi@S.matrix).translation])
