"""Equipamento e expressoes para fotos e filme. Kit(rig,nome).em(acao,segundo); rosto(acao,segundo)."""
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+"/../armas",H+"/../corpo_medio"]
for n in("Corpo","Corpo linha"):      # as armas copiam o desenho do material do corpo
    if n not in bpy.data.materials and n+".001" in bpy.data.materials: bpy.data.materials[n+".001"].name=n
import armas; from expressoes import mood_at
FCL={"bravo":{"BRW_Angry":1,"EYE_Angry":.8,"MTH_Angry":.5},"desconfiado":{"BRW_Angry":.7,"EYE_Angry":.6,"MTH_Down":.4},"esforco":{"BRW_Angry":1,"EYE_Angry":.7,"EYE_Close":.12,"MTH_I":.65},"grito":{"BRW_Angry":1,"EYE_Angry":.6,"MTH_A":.85},"piscando":{"EYE_Close":1},"surpreso":{"BRW_Surprised":1,"EYE_Surprised":.8,"MTH_O":.45},"dor":{"BRW_Sorrow":1,"EYE_Close":.65,"MTH_I":.6},"alegria":{"ALL_Joy":.9},"sono":{"BRW_Sorrow":.5,"EYE_Close":.55},"bocejo":{"BRW_Sorrow":.8,"EYE_Close":.9,"MTH_O":1},"caido":{"BRW_Sorrow":.6,"EYE_Close":1,"MTH_Small":.4}}
def rosto(a,s,fixo=None):
    v={}
    for m,q in ({fixo:1} if fixo else mood_at(a,s)).items():
        for f,k in FCL.get(m,{}).items(): v["Fcl_"+f]=min(v.get("Fcl_"+f,0)+q*k,1)
    if v.get("Fcl_EYE_Close",0)+v.get("Fcl_EYE_Angry",0)>1: v["Fcl_EYE_Angry"]=1-v["Fcl_EYE_Close"]
    for n in("Rosto","Olhos"):
        for k in bpy.data.objects[n].data.shape_keys.key_blocks[1:]: k.value=v.get(k.name,0)
class Kit:
    def __init__(s,rig,nome):
        s.rig,s.nome,s.arco=rig,nome,None; A=armas; p=nome.split("+"); s.objs=[]
        for k in p:
            if k in("gladio","faca","espada","cetro","martelo","machado","mateira","adaga","varinha"):
                if k in("machado",): s.objs+=[A.hang(rig,k)]
                else: s.objs+=[A.hang(rig,k),A.stowed(rig,k,True)]
            elif k in("montante","cajado"): s.objs.append(A.hang(rig,k))
            elif k=="escudo": s.objs.append(A.shield(rig))
            elif k=="vembrassa": s.objs.append(A.bracer(rig))
            elif k=="arco": s.arco=A.bow(rig); s.flecha=A.arrow(rig); s.objs+=[s.arco,s.flecha,A.quiver(rig),A.baldric(rig)]
            elif k=="costas_montante": s.objs+=[A.slung(rig,False),A.slung(rig,True)]
            elif k=="costas_escudo": s.objs.append(A.on_back(rig))
            elif k=="costas_cajado": s.objs.append(A.staff_back(rig))
            elif k=="costas_arco": s.objs+=[A.bow_back(rig),A.quiver(rig),A.baldric(rig)]
            elif k=="cintura": s.objs+=[A.stowed(rig,"gladio",False),A.stowed(rig,"gladio",True)]
        if p!=["nada"]: s.objs.append(A.belt(rig))
        s.ver(True)
    def ver(s,on):
        for o in s.objs: o.hide_render=not on
    def em(s,a,t):
        if s.arco: armas.string_to_hand(s.rig,s.arco,a,t); s.flecha.hide_render=not armas.within(armas.HELD,a,t)
