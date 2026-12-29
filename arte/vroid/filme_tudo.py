"""Todos os movimentos de um corpo, com dois angulos por quadro. blender -b leve_<k>.blend --python filme_tudo.py -- <k> <pasta> <parte> <partes> [amostra]
Le leve_<k>.blend e nao grava nada nele. A primeira parte grava plano_<k>.json, que monta_tudo.py usa."""
import bpy,sys,os,math,json,time
from mathutils import Matrix,Vector
k,OUT,PART,OF,*S=sys.argv[sys.argv.index("--")+1:]; PART,OF=int(PART),int(OF); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cena,fisica,armas,instantes
from roteiro_tudo import CENAS,STEP,FPS,HOLD,loop
rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=6; sc.view_settings.view_transform="Standard"; sc.render.resolution_x,sc.render.resolution_y=600,720; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True; sc.eevee.use_raytracing=False; sc.eevee.use_shadows=False
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.27,.26,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; rig.animation_data_create(); P=rig.pose.bones
def flat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e,o=t.nodes.new("ShaderNodeEmission"),t.nodes.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value=(*c,1); t.links.new(e.outputs[0],o.inputs[0]); return m
def disc(n,r0,r1,z,m,N=72):
    v=[(r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),z) for r in(r0,r1) for i in range(N)]; me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(n,me))
disc("chao",.0001,1.25,-.004,flat("chao",(.235,.21,.205))); disc("aro",1.25,1.28,-.004,flat("aro",(.36,.32,.30)))
def long_(a): return bpy.data.actions[a].frame_range[1]/FPS
def pose(a,s): ac=bpy.data.actions[a]; rig.animation_data.action=ac; rig.animation_data.action_slot=ac.slots[0]; n=ac.frame_range[1]; f=(s*FPS)%n if loop(a) else min(s*FPS,n); sc.frame_set(int(f),subframe=f-int(f))
def snap(): return {b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in P if not b.name.startswith("mecha")}
def join(b,b1,a,s,u):
    pose(b,b1); q=snap(); pose(a,s); now=snap(); rig.animation_data.action=None
    for n,(x,l) in q.items(): y,m=now[n]; P[n].rotation_quaternion=x.slerp(y if x.dot(y)>=0 else -y,u); P[n].location=l.lerp(m,u)
def moved(b): b=P[b]; return rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
class Kit:      # a arma troca de lugar (mao, cintura, costas) nos mesmos instantes do jogo
    def __init__(s,nome):
        A=armas; s.p=nome.split("+"); s.on=[]; s.held=[]; s.back=[]; s.sh=s.arco=None
        for q in s.p:
            if q in("gladio","faca","espada","punhal","cetro","martelo","mateira","adaga","varinha"): s.held.append(A.hang(rig,q)); s.back.append(A.stowed(rig,q,False)); s.on.append(A.stowed(rig,q,True))
            elif q=="machado": s.held.append(A.hang(rig,q)); s.on.append(A.stowed(rig,q,True))
            elif q=="montante": s.held.append(A.hang(rig,q)); s.back.append(A.slung(rig,False)); s.on.append(A.slung(rig,True))
            elif q=="cajado": s.held.append(A.hang(rig,q)); s.back.append(A.staff_back(rig))
            elif q=="escudo": s.sh=A.shield(rig); s.sh.modifiers.clear(); s.on.append(s.sh)
            elif q=="vembrassa": s.on.append(A.bracer(rig))
            elif q=="arco": A.bow_turn(rig); s.arco=A.bow(rig); s.arco.modifiers.clear(); s.flecha=A.arrow(rig); s.on+=[s.arco,A.quiver(rig),A.baldric(rig)]
            elif q=="arcada": s.on+=[A.bow(rig,"r"),A.quiver(rig,0),A.baldric(rig)]
        if s.p!=["nada"]: s.on.append(A.belt(rig))
        s.objs=s.on+s.held+s.back+([s.flecha] if s.arco else [])
    def ver(s,on):
        for o in s.objs: o.hide_render=not on
    def em(s,a,t):
        tira,poe=instantes.de(s.p[0]) if not a.endswith("_costas") else (.20,.70); away=a=="parado" or a.endswith(("sacar","sacar_costas")) and t<tira or a.endswith(("guardar","guardar_costas")) and t>=poe
        for o in s.held: o.hide_render=away
        for o in s.back: o.hide_render=not away
        if s.sh:
            C=armas.SHIELD_CENTER; T=Matrix.Translation(armas.BACK_CENTER)@Matrix(((-1,0,0),(0,0,1),(0,1,0))).to_4x4()@Matrix.Translation(-C); u=0 if a=="parado" else ease((t-.17)/.20) if a=="escudo_sacar" else 1-ease((t-poe)/.20) if a=="escudo_guardar" else 1
            x,y=moved("chest")@T,moved(armas.SHIELD_BONE); q,r=x.to_quaternion(),y.to_quaternion(); s.sh.matrix_world=Matrix.Translation((x@C).lerp(y@C,u))@q.slerp(r if q.dot(r)>=0 else -r,u).to_matrix().to_4x4()@Matrix.Translation(-C)
        if s.arco:
            d=a.startswith("arco_"); armas.bow_carry(rig,s.arco,a,t,1 if d or a=="atirar" else 0)
            if d: armas.string_to_hand(rig,s.arco,a,t)
            else: s.arco.data.shape_keys.key_blocks["Puxado"].value=0
            s.flecha.hide_render=not(d and armas.within(armas.HELD,a,t))
# o ar entrando no peito e na barriga, no mesmo ritmo do jogo (PersonBody.Breathe); so na memoria, a malha gravada nao muda
import respiracao
H_=lambda n:rig.data.bones[n].head_local; TALL_=(H_("lowerarm.l").z-H_("hips").z)/.4979; WIDE_=(H_("upperarm.l").x+.06)/.2482; AR=[]
for o in bpy.data.objects:
    if o.name in("Pele","Regata","Short"):
        if not o.data.shape_keys: o.shape_key_add(name="normal")
        K_=o.shape_key_add(name="ar",from_mix=False); AR.append(K_)
        for v,d in zip(o.data.vertices,K_.data): x,y,z=v.co; a,b,c=respiracao.move((x/WIDE_,y,.7507+(z-H_("hips").z)/TALL_)); d.co=(x+a*respiracao.DEEP*WIDE_,y+b*respiracao.DEEP,z+c*respiracao.DEEP*TALL_)
def sopra(a,t):
    e=lambda x:min(max(x,0),1)**2*(3-2*min(max(x,0),1)); v=0 if a=="cair" else e((t-.15)/1.2)-e((t-1.9)/.75) if a=="bocejar" else respiracao.air(t/respiracao.SECONDS)/respiracao.DEEP
    for x in AR: x.value=v
plano=[]; n=0; vistos=[]
for ci,c in enumerate(CENAS):
    seq=[]; t=0
    for mv in c["m"]:
        a,leg=mv[:2]; d=mv[2] if len(mv)>2 else long_(a)+(.55 if a=="cair" else HOLD); q=round(d*FPS/STEP)*STEP; seq.append((a,t,q)); 
        if a not in vistos: vistos.append(a)
        plano.append(dict(ini=n+t//STEP,n=q//STEP,titulo=c["titulo"],legenda=leg,acao=a,ordem=vistos.index(a)+1)); t+=q
    c["seq"],c["tot"],c["base"]=seq,t,n; n+=t//STEP
falta=sorted({a.name for a in bpy.data.actions}-set(vistos)); print("PLANO",k,"quadros",n,"segundos",round(n/30,1),"movimentos",len(vistos),"de",len(bpy.data.actions),"faltam",falta)
if PART==0: json.dump(dict(n=n,total=len(vistos),plano=plano),open(f"{OUT}/plano_{k}.json","w",encoding="utf8"),ensure_ascii=False)
carga=[0]*OF; dono={}
for ci in sorted(range(len(CENAS)),key=lambda i:-CENAS[i]["tot"]): p=carga.index(min(carga)); dono[ci]=p; carga[p]+=CENAS[ci]["tot"]
MALHAS=[o for o in bpy.data.objects if o.type=="MESH"]
def malhas(on):
    for o in bpy.data.objects:
        if o.type=="MESH" and o.hide_viewport==on: o.hide_viewport=not on
KITS={}; sols=[m.node_tree.nodes.get("Sol") for m in bpy.data.materials if m.node_tree]; feitos=0; t0=time.time(); alt=1.02
SOL=[]
def tira(path,yaw,pitch,size,foc):
    yaw=math.radians(yaw); cam.matrix_world=Matrix.Translation(foc)@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-math.radians(pitch),4,"X")@Matrix.Translation((0,0,size*85/36)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
    if (path[-11]=="a" or "_a" in path) and SOL!=[round(v,4) for v in sun]:      # a luz muda so quando a camera de perto gira: mexer nos materiais a cada foto custa caro
        SOL[:]=[round(v,4) for v in sun]
        for m in bpy.data.materials:
            z=m.node_tree.nodes.get("Sol") if m.node_tree else None
            if z: [setattr(z.inputs[e],"default_value",v) for e,v in enumerate(sun)]
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
for ci,c in enumerate(CENAS):
    if dono[ci]!=PART: continue
    kit=c["kit"]; seq,total,base=c["seq"],c["tot"],c["base"]
    if S and (feitos>=99): break
    if kit not in KITS: KITS[kit]=Kit(kit)
    for a,b in KITS.items(): b.ver(a==kit)
    mola=fisica.Mola(rig); meio={(t+q//2)//STEP*STEP for _,t,q in seq}
    malhas(False); tt=[0,0,0]
    for i in range(-50,total):
        j=max(j for j,(_,t,_) in enumerate(seq) if t<=max(i,0)); a,t,q=seq[j]; own=max(i,0)-t; s=own/FPS
        if i<0: pose(a,s) if i==-50 else None
        elif j and own<9 and not(a==seq[j-1][0] and loop(a)): b,_,bq=seq[j-1]; u=(own+1)/10; join(b,bq/FPS,a,s,u*u*(3-2*u))
        else: pose(a,s)
        bpy.context.view_layer.update(); mola.passo()
        if i<0 or i%STEP: continue
        if S and i not in meio: continue
        if not S and all(os.path.exists(f"{OUT}/{k}{v}_{base+i//STEP:05d}.jpg") for v in "ab"): continue      # ja pronta: retoma de onde parou
        sopra(a,s); bpy.context.view_layer.update(); KITS[kit].em(a,s); m=c.get("rosto"); cena.rosto(a,s,m[min(i*len(m)//total,len(m)-1)] if m else None); h=min(i*8//total,7) if c.get("cabelos") else 0
        for o in bpy.data.objects:
            if o.name.startswith("Cabelo"): o.hide_render=o.name!=f"Cabelo{h}"
        y0,y1=c["yaw"]; yaw=y0+(y1-y0)*i/total; q_=base+i//STEP
        if c.get("perto"): foc=P["head"].matrix.translation.copy(); foc.z+=c["z"]; tira(f"{OUT}/{k}a_{q_:05d}.jpg",yaw,6,c["size"],foc); tira(f"{OUT}/{k}b_{q_:05d}.jpg",yaw+(180 if c.get("cabelos") else 75),14,c["size"],foc)
        else: foc=Vector((0,0,c["z"]*alt)); tira(f"{OUT}/{k}a_{q_:05d}.jpg",yaw,12,c["size"]*alt,foc); tira(f"{OUT}/{k}b_{q_:05d}.jpg",yaw-85,47,c["size"]*alt*1.04,Vector((0,0,c["z"]*.92)))
        feitos+=1
print("FILME",k,PART,"quadros",feitos,"tempo",round(time.time()-t0,1))
