"""Leva o corpo pronto para a Unity. blender -b leve_<k>.blend --python exporta.py -- <k> <pasta> [so_malha]
Grava pessoa_<k>.fbx (pecas perto e longe, cabelos, armas, movimentos) e pessoa_<k>_medidas.txt."""
import bpy,sys,os,time,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+"/../armas",HERE+"/../corpo_medio"]; k,OUT,*MORE=sys.argv[sys.argv.index("--")+1:]; os.makedirs(OUT,exist_ok=True); T0=time.time()
import cena,armas,atlas,fisica,respiracao; from junta import junta
rig=bpy.data.objects["Esqueleto"]; B=rig.data.bones; rig.animation_data_create(); rig.animation_data.action=None
for b in rig.pose.bones: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
def get(c,n,q,t=np.float32): a=np.empty(len(c)*n,t); c.foreach_get(q,a); return a.reshape(-1,n) if n>1 else a
# ---- pecas do corpo: expressoes do jogo, folha unica e o tipo de pintura na cor do ponto (B: 0 como esta, .25 pele, .5 cabelo, .75 iris, 1 rosto)
FCL=dict(cena.FCL,triste={"BRW_Sorrow":1,"EYE_Sorrow":.8,"MTH_Sorrow":.8}); MOODS=("esforco","dor","alegria","caido","piscando","bravo","triste","surpreso","desconfiado","sono","bocejo","grito")
FAR={"Rosto":1500,"Olhos":900,"Pele":2200,"Regata":1100,"Short":600,"Nuca":150}; HAIR_FAR=2200; KIND={"Pele":.25,"Rosto":1.,"Nuca":.5,"Regata":0.,"Short":0.}
ORDER=["boca","branco","iris","brilho","sobr","cilio"]; base={}
def peca(name,V,F,UV,N,C,W,shapes):
    me=bpy.data.meshes.new(name); us=np.unique(F); r=np.full(len(V),-1); r[us]=np.arange(len(us)); F=r[F]; me.from_pydata(V[us].tolist(),[],F.tolist()); assert len(me.polygons)==len(F),name; me.polygons.foreach_set("use_smooth",[True]*len(F)); me.uv_layers.new(name="UV").data.foreach_set("uv",UV.astype(np.float32).ravel())
    me.color_attributes.new("Contorno","BYTE_COLOR","POINT").data.foreach_set("color",C[us].astype(np.float32).ravel()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=rig
    G={}
    for i,j in enumerate(us.tolist()):
        for b,w in W[j]: G.setdefault(b,[]).append((i,w))
    for b,l in G.items(): g=o.vertex_groups.new(name=b); [g.add([i],w,"REPLACE") for i,w in l]
    if shapes:
        o.shape_key_add(name="normal")
        for a,d in shapes.items(): s=o.shape_key_add(name=a); s.value=0; s.data.foreach_set("co",(V[us]+d[us]).astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(N[us].tolist()); o.modifiers.new("Esqueleto","ARMATURE").object=rig; return o
h=lambda n:B[n].head_local; tall=(h("lowerarm.l").z-h("hips").z)/.4979; wide=(h("upperarm.l").x+.06)/.2482
def ar(V):
    d=np.array([respiracao.move((x/wide,y,.7507+(z-h("hips").z)/tall)) for x,y,z in V.tolist()])*respiracao.DEEP; return d*[wide,1,tall]
made=[]
for o in sorted([o for o in bpy.data.objects if o.type=="MESH"],key=lambda o:o.name):
    n=o.name; me=o.data; me.calc_loop_triangles(); T=get(me.loop_triangles,3,"vertices",np.int32); TL=get(me.loop_triangles,3,"loops",np.int32); S=get(me.loop_triangles,1,"material_index",np.int32); V=get(me.vertices,3,"co").astype(float); uv=get(me.uv_layers[0].data,2,"uv")[TL].astype(float); C=get(me.color_attributes["Contorno"].data,4,"color").copy()
    N=np.zeros_like(V); np.add.at(N,get(me.loops,1,"vertex_index",np.int32),get(me.corner_normals,3,"vector")); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); names=[g.name for g in o.vertex_groups]
    W=[]
    for v in me.vertices:
        g=sorted(((x.weight,names[x.group]) for x in v.groups if names[x.group] in B and x.weight>1e-4),reverse=True)[:4]; t=sum(w for w,_ in g) or 1; W.append([(b,w/t) for w,b in g])
    assert all(W),n; mats=[m.name.split(".")[0] for m in me.materials]
    if n=="Olhos":
        kinds=[ORDER.index(mats[s]) if mats[s] in ORDER else -1 for s in S]; keep=np.array(sorted([i for i in range(len(T)) if kinds[i]>=0],key=lambda i:kinds[i])); T,uv,S=T[keep],uv[keep],S[keep]; where=[mats[s] for s in S]; C[:,2]=0
        for f,w in zip(T,where): C[f,2]={"iris":.75,"sobr":.5}.get(w,0.)
    elif n.startswith("Cabelo"): where=["cabelo"]*len(T); C[:,2]=.5
    else: where=[{"Pele":"corpo","Rosto":"rosto","Nuca":"nuca"}.get(n,"pano" if s==0 else "linha") for s in S]; C[:,2]=KIND[n]
    if n in("Regata","Short"): uv[:]=.5
    uv=np.array([[atlas.leva(w,*c) for c in t] for w,t in zip(where,uv.tolist())]); shapes={}
    if me.shape_keys:
        K=me.shape_keys.key_blocks; b0=get(K[0].data,3,"co").astype(float)
        for m in MOODS: shapes[m]=sum(q*(get(K["Fcl_"+f].data,3,"co")-b0) for f,q in FCL[m].items())
    if n in("Pele","Regata","Short"): shapes["ar"]=ar(V); print("AR",n,round(1000*np.linalg.norm(shapes["ar"],axis=1).max(),1),"mm")
    goal=HAIR_FAR if n.startswith("Cabelo") else FAR[n]; made.append(peca(n+"_",V,T,uv,N,C,W,shapes)); f,u,src=junta(V,T,uv,goal); made.append(peca(n+"Longe",V,f,u,N,C,W,shapes)); print("PECA",n,len(T),"->",len(f),round(time.time()-T0),"s")
# ---- armas, no lugar deste corpo
P=lambda n:n.capitalize(); L=[]
def add(o,n): o.name=n; o.parent=rig; L.append(o); return o
for p in("faca","espada","gladio","punhal","machado","montante","cajado","varinha","adaga","cetro","martelo","mateira"): add(armas.hang(rig,p),P(p))
for p in("faca","espada","gladio","punhal","machado","varinha","adaga","cetro","martelo","mateira"): add(armas.stowed(rig,p,True),P(p)+"Bainha")
add(armas.slung(rig,True),"MontanteBainha"); add(armas.bracer(rig),"Vembrassa"); add(armas.belt(rig),"Cinto"); add(armas.shield(rig),"Escudo")
for n,o in(("Arco",armas.bow(rig)),("Flecha",armas.arrow(rig)),("Aljava",armas.quiver(rig)),("AljavaVazia",armas.quiver(rig,0)),("Correia",armas.baldric(rig))): add(o,n)
for o in L:
    if "Contorno" in o.modifiers: o.modifiers.remove(o.modifiers["Contorno"])
    while len(o.data.materials)>1: o.data.materials.pop(index=len(o.data.materials)-1)
    if "contorno" in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups["contorno"])
    a=o.data.color_attributes["Contorno"]; c=get(a.data,4,"color"); c[:,2]=0; a.data.foreach_set("color",c.ravel())
for o in list(bpy.data.objects):      # fica so o que vai para o jogo
    if o.type=="MESH" and o not in made and o not in L: bpy.data.objects.remove(o)
for o in made: 
    if o.name.endswith("_"): o.name=o.name[:-1]
# ---- medidas que o codigo do jogo usa, ja nos eixos da Unity
U=lambda v:"%.4f %.4f %.4f"%(-v[0],v[2],-v[1]); PACE={"m":(1.30,4.92),"f":(1.29,5.04)}[k]; top=max(v.co.z for o in made if o.name=="Rosto" for v in o.data.vertices)
with open(f"{OUT}/pessoa_{k}_medidas.txt","w",newline="\n") as f:
    w=lambda *a:f.write(" ".join(map(str,a))+"\n"); w("altura","%.3f"%top); w("andar",PACE[0]); w("correr",PACE[1]); w("escudo_costas",U(armas.BACK_CENTER)); w("montante_costas",U(armas.GREAT_AT)); w("cajado_costas",U(armas.STAFF_BACK)); w("arco_costas",U(armas.BOW_BACK))
    for t in(".t",".l",".r"):
        for i in(1,2,3): w("mecha",f"mecha{i}{t}",U(B[f"mecha{i}{t}"].tail_local))
    for b,c,r in fisica.spheres(rig): w("esfera",b,U(c),"%.4f"%r)
print("MEDIDAS",open(f"{OUT}/pessoa_{k}_medidas.txt").read().replace("\n"," | "))
if MORE: bpy.ops.wm.save_as_mainfile(filepath=HERE+f"/trabalho/exp_{k}.blend"); sys.exit()
# ---- so os canais que algum movimento usa: o resto e a pose de repouso, e gravar isso em cada movimento triplica o arquivo
from io_scene_fbx import export_fbx_bin as X
KIND_OF={"location":"LCL_TRANSLATION","rotation_quaternion":"LCL_ROTATION","scale":"LCL_SCALING"}; REST={"location":(0,0,0),"rotation_quaternion":(1,0,0,0),"scale":(1,1,1)}; used=set(); preso=[b.name for b in rig.pose.bones if b.constraints]; print("PRESOS",[(b.name,[c.type for c in b.constraints]) for b in rig.pose.bones if b.constraints][:4],len(preso)); used|={(b,w) for b in preso for w in KIND_OF}
for a in bpy.data.actions:
    for q in (c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves):
        if not q.data_path.startswith('pose.bones["') or "constraints" in q.data_path: continue
        bone,what=q.data_path.split('"')[1],q.data_path.split(".")[-1]; assert what in KIND_OF,what
        if (bone,what) not in used and np.abs(get(q.keyframe_points,2,"co")[:,1]-REST[what][q.array_index]).max()>1e-5: used.add((bone,what))
print("CANAIS",{w:sum(1 for b,x in used if x==w) for w in KIND_OF},"mechas",[b for b,_ in used if b.startswith("mecha")][:3]); keep={(b,KIND_OF[w]) for b,w in used}; old=X.fbx_animations_do; Curve=X.AnimationCurveNodeWrapper; bone_of={}
class Leve(Curve):
    __slots__=("fora",)
    def __init__(self,key,kind,*a,**n): super().__init__(key,kind,*a,**n); self.fora=kind=="SHAPE_KEY" or (kind.startswith("LCL") and (bone_of.get(key),kind) not in keep)
    def __bool__(self): return not self.fora and super().__bool__()
def fazer(data,*a,**n):
    for o in data.objects:
        if o.is_bone: bone_of[o.key]=o.bdata.name
    X.AnimationCurveNodeWrapper=Leve
    try: return old(data,*a,**n)
    finally: X.AnimationCurveNodeWrapper=Curve
X.fbx_animations_do=fazer
bpy.ops.export_scene.fbx(filepath=f"{OUT}/pessoa_{k}.fbx",object_types={"ARMATURE","MESH"},use_mesh_modifiers=False,mesh_smooth_type="OFF",add_leaf_bones=False,apply_scale_options="FBX_SCALE_UNITS",colors_type="LINEAR",axis_forward="-Z",axis_up="Y",bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=.1,path_mode="STRIP")
print("EXPORTADO",k,os.path.getsize(f"{OUT}/pessoa_{k}.fbx")//1024,"KB",round(time.time()-T0),"s")
