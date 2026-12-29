"""Poe o modelo do VRoid no nosso esqueleto (que ganha as medidas dele), com nossa pintura, linha, regata e short.
blender -b --disable-autoexec ../corpo_medio/molde_medio.blend --python veste.py -- <m|f>   grava pessoa_<k>.blend"""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
k=HK=sys.argv[-1]; HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+"/trabalho/"; S=1.752/1.761      # escala igual para os dois: ele fica com a altura do personagem atual
rig=bpy.data.objects["Esqueleto"]
for o in list(bpy.data.objects):
    if o!=rig: bpy.data.objects.remove(o)
soft=lambda t: (lambda t:t*t*(3-2*t))(np.clip(t,0,1))
# ---- le o modelo
with bpy.data.libraries.load(T+HK+".blend") as (a,b): b.objects=[n for n in a.objects if n in("Body","Face","Hair") or n.startswith("Armature")]
src=[o for o in b.objects if o.type=="ARMATURE"][0]; J={x.name:np.array(x.head_local)*S for x in src.data.bones}
P0={}
class Piece: pass
def read(name):
    o=bpy.data.objects[name]; me=o.data; q=Piece(); n=len(me.vertices); q.v=np.array([v.co[:] for v in me.vertices])*S; g=[x.name for x in o.vertex_groups]; q.w={}
    for v in me.vertices:
        for e in v.groups:
            if e.weight>0: q.w.setdefault(g[e.group],np.zeros(n))[v.index]=e.weight
    me.calc_loop_triangles(); q.f=np.array([t.vertices[:] for t in me.loop_triangles]); lo=np.array([t.loops[:] for t in me.loop_triangles]); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get("uv",uv); q.uv=uv.reshape(-1,2)[lo]; q.mat=np.array([t.material_index for t in me.loop_triangles]); q.mats=[m.name for m in me.materials]
    cn=np.array([c.vector[:] for c in me.corner_normals]); q.n=np.zeros((n,3)); q.n[q.f.ravel()]=cn[lo.ravel()]
    q.k={s.name:np.array([x.co[:] for x in s.data])*S-q.v for s in me.shape_keys.key_blocks[1:]} if me.shape_keys else {}; return q
B,F,H=read("Body"),read("Face"),read("Hair")
# ---- pernas na abertura do nosso repouso, para os movimentos cairem certo
def turn(a,b): a,b=Vector(a),Vector(b); return np.array(a.rotation_difference(b).to_matrix())
O={x.name:np.array(x.head_local) for x in rig.data.bones}; N=dict(J); X={}
for s,t in(("L",".l"),("R",".r")):
    c=[f"J_Bip_{s}_{x}" for x in("UpperLeg","LowerLeg","Foot","ToeBase")]; m=["upperleg"+t,"lowerleg"+t,"foot"+t,"toes"+t]; at=J[c[0]].copy()
    for i in range(3): R=turn(J[c[i+1]]-J[c[i]],O[m[i+1]]-O[m[i]]); X[c[i]]=(R,at-R@J[c[i]]); at=R@J[c[i+1]]+X[c[i]][1]; N[c[i+1]]=at
    X[c[3]]=(X[c[2]][0],X[c[2]][1])
def pose(q):
    v,n=np.zeros_like(q.v),np.zeros_like(q.v); tot=np.zeros(len(q.v))
    for b,w in q.w.items(): R,t=X.get(b,(np.eye(3),np.zeros(3))); v+=w[:,None]*(q.v@R.T+t); n+=w[:,None]*(q.n@R.T); tot+=w
    q.raw=q.v; q.v=v/tot[:,None]; q.n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
for q in(B,F,H): pose(q)
low=B.v[:,2].min()
for q in(B,F,H): q.v[:,2]-=low
for j in N: N[j]=N[j]-np.array([0,0,low])
HEAD=float(os.environ.get("CABECA",1.30))      # cabeca 30% maior, em volta da junta do pescoco (escolha do usuario, 2026-12-27)
for q in(B,F,H):
    wh=sum((w for b,w in q.w.items() if b=="J_Bip_C_Head" or "Hair" in b or "FaceEye" in b),np.zeros(len(q.v)))[:,None]; q.v=q.v+wh*(HEAD-1)*(q.v-N["J_Bip_C_Head"]); q.k={a:d*(1+wh*(HEAD-1)) for a,d in q.k.items()}
# ---- nosso esqueleto com as medidas dele: as mesmas direcoes de osso, so muda onde cada junta fica
L=lambda a,b,t: a*(1-t)+b*t
hip=(N["J_Bip_L_UpperLeg"]+N["J_Bip_R_UpperLeg"])/2; sh=N["J_Bip_L_UpperArm"]; col=lambda z: np.array([0,np.interp(z,[N["J_Bip_C_"+b][2] for b in("Hips","Spine","Chest","UpperChest","Neck")],[N["J_Bip_C_"+b][1] for b in("Hips","Spine","Chest","UpperChest","Neck")]),z]); up=lambda t: hip[2]+t*(sh[2]-hip[2]); G={}
G["hips"]=np.array([0,hip[1],hip[2]+.017*S]); G["spine"]=G["cintura"]=col(up(.297)); G["chest"]=G["torax"]=col(up(.596)); G["head"]=G["pescoco"]=N["J_Bip_C_Head"]
for s,t in(("L",".l"),("R",".r")):
    q=lambda b: N[f"J_Bip_{s}_{b}"]; sg=1 if s=="L" else -1; G["clavicula"+t]=q("Shoulder"); u,e,h=q("UpperArm"),q("LowerArm"),q("Hand"); d=(q("Middle1")-h)[0]*sg/.064
    G["upperarm"+t]=G["ombro"+t]=G["giro1"+t]=u; G["giro2"+t]=L(u,e,.45); G["lowerarm"+t]=G["cotovelo"+t]=e; G["torcao"+t]=L(e,h,.34); G["torcao2"+t]=L(e,h,.60); G["torcao3"+t]=L(e,h,.835); G["wrist"+t]=h-np.array([sg*.030*d,0,0]); G["hand"+t]=h; sl_=json.load(open(HERE+f"/pega_{k}.json"))["slot"] if os.path.exists(HERE+f"/pega_{k}.json") else [8,0,-3]; G["handslot"+t]=G["wrist"+t]+np.array([sg*sl_[0],sl_[1],sl_[2]])/100      # meio do cabo na mao dele
   
    for a,b in(("indicador","Index"),("medio","Middle"),("anelar","Ring"),("minimo","Little"),("polegar","Thumb")):
        for i in"123": G[a+i+t]=q(b+i)
    G["upperleg"+t]=G["quadril"+t]=q("UpperLeg"); G["lowerleg"+t]=G["joelho"+t]=q("LowerLeg"); G["foot"+t]=G["tornozelo"+t]=q("Foot"); G["toes"+t]=q("ToeBase")
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
for b in rig.data.edit_bones: b.use_connect=False
keep={b.name:(b.tail-b.head,b.roll) for b in rig.data.edit_bones}
for b in rig.data.edit_bones:
    if b.name in G: b.head=Vector(G[b.name]); b.tail=b.head+keep[b.name][0]; b.roll=keep[b.name][1]
bpy.ops.object.mode_set(mode="OBJECT"); miss=[b.name for b in rig.data.bones if b.name not in G and b.name!="root"]; leg=G["upperleg.l"][2]/O["upperleg.l"][2]; print("SEM MEDIDA",miss,"perna",round(leg,3))
for a in bpy.data.actions:
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for c in cb.fcurves:
                    if c.data_path=='pose.bones["hips"].location':
                        for p in c.keyframe_points: p.co[1]*=leg; p.handle_left[1]*=leg; p.handle_right[1]*=leg
# ---- pesos nos nossos ossos
BN=[b.name for b in rig.data.bones]; I={b:i for i,b in enumerate(BN)}
def spread(W,w,x,nodes):
    xs=[n[0] for n in nodes]; p=np.interp(x,xs,range(len(xs))); lo=np.minimum(p.astype(int),len(xs)-1); hi=np.minimum(lo+1,len(xs)-1); t=soft(p-lo); r=np.arange(len(w))
    for idx,k_ in((lo,1-t),(hi,t)): W[r,[I[nodes[i][1]] for i in idx]]+=w*k_
def weights(q,hair=False):
    n=len(q.v); W=np.zeros((n,len(BN))); g=lambda *b: sum((q.w.get(x,np.zeros(n)) for x in b),np.zeros(n)); z=q.v[:,2]
    sz,cz=G["spine"][2],G["chest"][2]; trunk=g("J_Bip_C_Hips","J_Bip_C_Spine","J_Bip_C_Chest","J_Bip_C_UpperChest",*[b for b in q.w if"Bust"in b]); spread(W,trunk,z,[(sz-.07,"hips"),(sz,"cintura"),(sz+.055,"spine"),(cz-.055,"spine"),(cz,"torax"),(cz+.055,"chest")])
    W[:,I["pescoco"]]+=g("J_Bip_C_Neck"); W[:,I["head"]]+=g("J_Bip_C_Head",*[b for b in q.w if"Hair"in b or"FaceEye"in b])
    for s,t in(("L",".l"),("R",".r")):
        j=lambda b: f"J_Bip_{s}_{b}"; sg=1 if s=="L" else -1; x=q.v[:,0]*sg; u,e,h=[abs(G[b+t][0]) for b in("upperarm","lowerarm","hand")]
        W[:,I["clavicula"+t]]+=g(j("Shoulder")); A=np.zeros_like(W); spread(A,g(j("UpperArm")),(x-u)/(e-u),[(-.05,"ombro"+t),(.14,"giro1"+t),(.48,"giro2"+t),(.78,"upperarm"+t)]); D=np.zeros_like(W); spread(D,g(j("LowerArm")),(x-e)/(h-e),[(.12,"lowerarm"+t),(.36,"torcao"+t),(.62,"torcao2"+t),(.86,"torcao3"+t)])
        def joint(P,Q,mid):      # dobra em tres passos: metade do encontro vai para o osso do meio
            a,b=P.sum(1),Q.sum(1); m=np.minimum(a,b); P*=(1-m/2/np.maximum(a,1e-9))[:,None]; Q*=(1-m/2/np.maximum(b,1e-9))[:,None]; W[:,I[mid]]+=m
        joint(A,D,"cotovelo"+t); W+=A+D; W[:,I["hand"+t]]+=g(j("Hand"))
        for a,b in(("indicador","Index"),("medio","Middle"),("anelar","Ring"),("minimo","Little"),("polegar","Thumb")):
            for i in"123": W[:,I[a+i+t]]+=g(j(b+i))
        one=lambda b,w: (lambda Z:(Z.__setitem__((slice(None),I[b]),w),Z)[1])(np.zeros_like(W)); a,b,c=one("upperleg"+t,g(j("UpperLeg"))),one("lowerleg"+t,g(j("LowerLeg"))),one("foot"+t,g(j("Foot"))); hp=one("hips",W[:,I["hips"]].copy()); W[:,I["hips"]]=0; joint(hp,a,"quadril"+t); W+=hp; joint(a,b,"joelho"+t); joint(b,c,"tornozelo"+t); W+=a+b+c; W[:,I["toes"+t]]+=g(j("ToeBase"))
    if hair: m=soft((CHIN+.01-z)/.17)*.97; W*=(1-m)[:,None]; W[:,I["chest"]]+=m
    W[W<np.sort(W,1)[:,-4][:,None]]=0; return W/W.sum(1,keepdims=True)
fs=F.mat==[i for i,m in enumerate(F.mats) if"Face_00_SKIN"in m][0]; fv=F.v[np.unique(F.f[fs])]; CHIN=fv[(abs(fv[:,0])<.02)&(fv[:,1]<fv[:,1].min()+.045*HEAD)][:,2].min(); TOP=H.v[:,2].max(); print("ALTURA",HK,round(TOP,3),"queixo",round(CHIN,3),"cabecas",round(TOP/(TOP-CHIN),2))
# ---- roupa: recorta a pele por uma conta (campo f>0), com beirada lisa
bi=[i for i,m in enumerate(B.mats) if"SKIN"in m][0]; BW=weights(B); sk=B.mat==bi
def cut(f,v,data,uv,tri):
    """Fica com f>0. data = lista de matrizes por ponto."""
    V,Dt,out,uo=list(v),[list(d) for d in data],[],[]; F_=list(f); made={}
    def mid(a,b):
        if(a,b)not in made and(b,a)not in made:
            t=F_[a]/(F_[a]-F_[b]); made[(a,b)]=len(V); V.append(V[a]*(1-t)+V[b]*t); [d.append(d[a]*(1-t)+d[b]*t) for d in Dt]; F_.append(0.)
        return made.get((a,b),made.get((b,a)))
    for t,u in zip(tri,uv):
        p=[F_[i]>0 for i in t]
        if not any(p): continue
        poly=[];pu=[]
        for i in range(3):
            a,b=int(t[i]),int(t[(i+1)%3])
            if p[i]: poly.append(a);pu.append(u[i])
            if p[i]!=p[(i+1)%3]: r=F_[a]/(F_[a]-F_[b]); poly.append(mid(a,b)); pu.append(u[i]*(1-r)+u[(i+1)%3]*r)
        for i in range(1,len(poly)-1): out.append((poly[0],poly[i],poly[i+1])); uo.append((pu[0],pu[i],pu[i+1]))
    return np.array(V),[np.array(d) for d in Dt],np.array(out),np.array(uo)
def weld(v,f,uv,extra,tag=None):
    """Junta pontos iguais (a malha vem partida nas costuras da textura)."""
    key=np.round(v/2e-5).astype(np.int64); key=np.c_[key,tag if tag is not None else np.zeros(len(v),int)]; _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); f=inv[f]; ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); return v[first],f[ok],uv[ok],[e[first] for e in extra],ok
bv,bf,buv,(bn,bw),_=weld(B.v,B.f[sk],B.uv[sk],[B.n,BW]); used=np.unique(bf); re=np.full(len(bv),-1); re[used]=range(len(used)); bv,bn,bw,bf=bv[used],bn[used],bw[used],re[bf]
hz=G["upperleg.l"][2]; sz=G["upperarm.l"][2]; sx=G["upperarm.l"][0]; nz=N["J_Bip_C_Neck"][2]; ny=N["J_Bip_C_Neck"][1]; e=1.0644*(1 if k=="m" else .985); FULL,FUV=bf,buv
def f_shirt(p):
    x,y,z=p.T; ax=abs(x); back=soft((y-(ny-.035*e))/(.05*e)); az=(.105*(1-back)+.035*back)*e; neck=(np.sqrt((x/(.066*e))**2+((z-(nz+.012*e))/az)**2)-1)*.05
    arm=(np.interp(z,[sz-.108*e,sz-.076*e,sz-.042*e,sz-.004*e],[sx+.085*e,sx+.022*e,sx-.014*e,sx-.026*e]) if k=='f' else np.interp(z,[sz-.135*e,sz-.098*e,sz-.058*e,sz-.010*e],[sx+.085*e,sx+.012*e,.130*e,.114*e]))-ax; q=np.minimum(np.minimum(z-hz,arm),neck); q=np.where(z>nz+.03*e,-1,q); return np.where(ax>sx+.12*e,np.minimum(q,-.01),q)
def f_short(p): z=p[:,2]; return np.where(z<hz+.16*e,np.minimum((hz+.085*e)-z,z-(hz-.175*e)),-1)
shirt,short=f_shirt(bv),f_short(bv)
SKIN=BVHTree.FromPolygons(bv.tolist(),bf.tolist())
def cloth(field,gap,flare,loose,drape=False):
    f=field(bv)
    v0,n0,w0,t0,u0,f0=bv,bn,bw,FULL,FUV,f
    hot=np.zeros(len(v0),bool); hot[np.unique(t0[(f0[t0].max(1)>-.03)])]=True; t0,u0=t0[hot[t0].all(1)],u0[hot[t0].all(1)]      # malha mais fina antes do corte: curva lisa
    ed={}; A,Bb=[],[]
    def md(a,b):
        q=(min(a,b),max(a,b))
        if q not in ed: ed[q]=len(v0)+len(A); A.append(q[0]); Bb.append(q[1])
        return ed[q]
    nt,nu=[],[]
    for (a,b,c),(p,q,r_) in zip(t0.tolist(),u0): x1,y1,z1=md(a,b),md(b,c),md(c,a); pq,qr,rp=(p+q)/2,(q+r_)/2,(r_+p)/2; nt+=[(a,x1,z1),(x1,b,y1),(z1,y1,c),(x1,y1,z1)]; nu+=[(p,pq,rp),(pq,q,qr),(rp,qr,r_),(pq,qr,rp)]
    mm=(v0[A]+v0[Bb])/2; nm=n0[A]+n0[Bb]; nm/=np.linalg.norm(nm,axis=1,keepdims=True); d=((v0[Bb]-v0[A])*(n0[A]-n0[Bb])).sum(1); mm=mm+nm*(d/8)[:,None]; v1=np.r_[v0,mm]; f1=np.r_[f0,field(mm)]
    v,(n,w),t,u=cut(f1,v1,[np.r_[n0,nm],np.r_[w0,(w0[A]+w0[Bb])/2]],np.array(nu),np.array(nt)); us=np.unique(t); r=np.full(len(v),-1); r[us]=range(len(us)); v,n,w,t=v[us],n[us],w[us],r[t]; v,t,u,(n,w),_=weld(v,t,u,[n,w]); n=n/np.linalg.norm(n,axis=1,keepdims=True); skin=v.copy(); near=[set() for _ in v]; edge={}
    for a,b,c in t:
        for p,q in((a,b),(b,c),(c,a)): near[p].add(q); near[q].add(p); s_=(min(p,q),max(p,q)); edge[s_]=edge.get(s_,0)+1
    rim=np.zeros(len(v),bool); [rim.__setitem__(list(s_),True) for s_,c in edge.items() if c==1]; near=[[q for q in s_ if not rim[i] or rim[q]] for i,s_ in enumerate(near)]; GP=gap*(1-.62*soft((v[:,2]-(sz-.085*e))/(.075*e))); v=v+n*(GP+flare(v))[:,None]      # a alca deita no ombro
    nr=[sorted(x_) for x_ in near]; mean=lambda v: np.stack([v[a_].mean(0) for a_ in nr])
    if drape:      # o pano cai reto do ponto mais saliente do peito, em vez de colar embaixo dele
        fr=soft((-n[:,1]+.45)/.40)*soft((field(skin)-.012)/.06); lim=np.empty(len(v)); zz=v[:,2]
        for i_ in range(len(v)):
            m_=(abs(v[:,0]-v[i_,0])<.075*e)&(zz>=zz[i_]-.001); lim[i_]=(v[m_,1]+(zz[m_]-zz[i_])*.16).min()
        v[:,1]=v[:,1]*(1-fr)+np.minimum(v[:,1],lim)*fr
    for _ in range(loose):
        v=v*.5+mean(v)*.5
        if _%4==3 or _==loose-1:
            for i_,p_ in enumerate(v):
                at,nn,_x,_y=SKIN.find_nearest(Vector(p_)); d=(Vector(p_)-at).dot(nn)
                if d<GP[i_]: v[i_]=np.array(at+nn*GP[i_])
                elif skin[i_,2]>sz-.05*e and d>GP[i_]*1.6: v[i_]=np.array(at+nn*GP[i_]*1.6)
    a=np.zeros_like(v); c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); [np.add.at(a,t[:,i],c) for i in range(3)]; a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12)
    w1=w.copy()
    for _ in range(2): w1=.5*w1+.5*np.stack([w1[q].mean(0) for q in near])
    st_=soft((skin[:,2]-(sz-.09*e))/(.05*e))[:,None]; w=w*st_+w1*(1-st_)
    w[w<np.sort(w,1)[:,-4][:,None]]=0; w/=w.sum(1,keepdims=True); out=np.zeros_like(v); es=[]
    for tr in t:
        for q in range(3):
            p_,q_=int(tr[q]),int(tr[(q+1)%3])
            if edge[(min(p_,q_),max(p_,q_))]==1: g_=np.cross(v[q_]-v[p_],a[p_]); g_/=max(np.linalg.norm(g_),1e-9); out[p_]+=g_; out[q_]+=g_; es.append((p_,q_))
    ri=sorted({q for x_ in es for q in x_}); at={q:len(v)+i_ for i_,q in enumerate(ri)}; g_=out[ri]/np.maximum(np.linalg.norm(out[ri],axis=1,keepdims=True),1e-9); v=np.r_[v,v[ri]+g_*.0030-a[ri]*.0012]; a=np.r_[a,a[ri]]; w=np.r_[w,w[ri]]; ex_=[y_ for p_,q_ in es for y_ in((q_,p_,at[p_]),(q_,at[p_],at[q_]))]; TR=len(t); t=np.r_[t,np.array(ex_)]; u=np.r_[u,np.zeros((len(ex_),3,2))]; return v,a,w,t,u,TR
c0=lambda v:0*v[:,2]
SH=cloth(f_short,.0055,lambda v:.012*soft((hz-.02-v[:,2])/(.16*e)),24); RG=cloth(f_shirt,.0115,lambda v:.006*soft((hz+.14*e-v[:,2])/(.15*e)),24 if k=="m" else 44,k=="f")
from mathutils.kdtree import KDTree
def deep(f):      # distancia real ate a pele que a roupa deixa a mostra
    out=np.flatnonzero(f<0); t=KDTree(len(out)); [t.insert(bv[i],int(i)) for i in out]; t.balance(); return np.array([t.find(p)[2] for p in bv])
hide=(((shirt>0)[bf].all(1)&(deep(shirt)[bf].min(1)>.045))|((short>0)[bf].all(1)&(deep(short)[bf].min(1)>.032))); print("PECA pele escondida",int(hide.sum()),"de",len(bf)); bf,buv=bf[~hide],buv[~hide]
# ---- materiais
CM=HERE+"/../corpo_medio"; code=open(CM+"/corpo.py",encoding="utf-8").read(); code=code[code.index("def toon("):code.index("MAT = {")]
def toon(file,name,limit,line=False,edge=.10):
    im=bpy.data.images.get(file) or bpy.data.images.load(T+file); c=code.replace('bpy.data.images.get(name.lower() + "_" + MM.WHICH + ".png") or bpy.data.images.load(os.path.join(HERE, name.lower() + "_" + MM.WHICH + ".png"))',f'bpy.data.images["{file}"]'); env=dict(bpy=bpy,os=os,HERE=CM,MM=None); exec(c,env); return env["toon"](name,limit,line,edge)
def flat(file,name,k_=1.0):
    im=bpy.data.images.load(T+file); im.pack(); m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new("ShaderNodeTexImage"); t.image=im; em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=k_; tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); o=nt.nodes.new("ShaderNodeOutputMaterial"); l=nt.links; l.new(t.outputs[0],em.inputs[0]); l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return m
ghost=bpy.data.materials.new("Sem linha"); ghost.use_nodes=True; ghost.node_tree.nodes.clear(); g1,g2=ghost.node_tree.nodes.new("ShaderNodeBsdfTransparent"),ghost.node_tree.nodes.new("ShaderNodeOutputMaterial"); ghost.node_tree.links.new(g1.outputs[0],g2.inputs[0])
pan=bpy.data.images.new("pano.png",64,64); pan.pixels.foreach_set(np.tile(np.array([.80,.735,.60,1],np.float32),64*64)); pan.filepath_raw=T+"pano.png"; pan.file_format="PNG"; pan.save()
RAYS=[Vector((math.sqrt(1-c*c)*math.cos(i*2.39996),math.sqrt(1-c*c)*math.sin(i*2.39996),c)) for i in range(28) for c in[1-(i+.5)/28]]; allv,allf,b0=[],[],0
for v,f in((bv,bf),(F.v,F.f[fs]),(H.v,H.f),(RG[0],RG[3]),(SH[0],SH[3])): allv.append(v); allf.append(f+b0); b0+=len(v)
TREE=BVHTree.FromPolygons(np.concatenate(allv).tolist(),np.concatenate(allf).tolist())
def hollow(v,n,far=.07,amt=1.):
    o=np.ones(len(v))
    for i,(p,m) in enumerate(zip(v,n)):
        m=Vector(m); q=Vector((0,0,1)).rotation_difference(m); a=Vector(p)+m*.004; h=0.
        for r in RAYS:
            d=TREE.ray_cast(a,q@r,far)[3]
            if d is not None: h+=r.z*(1-d/far)
        o[i]=max(1-h/14*amt,.25)
    return o
def make(name,v,n,w,f,uv,mats,slot,line,ao,keys=None,thick=.0036):
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index",np.asarray(slot,np.int32)); me.polygons.foreach_set("use_smooth",[True]*len(f)); assert len(me.polygons)==len(f)
    l=me.uv_layers.new(name="UV"); l.data.foreach_set("uv",uv.astype(np.float32).ravel())
    for j in np.flatnonzero(w.sum(0)>0): g=o.vertex_groups.new(name=BN[j]); [g.add([int(i)],float(w[i,j]),"REPLACE") for i in np.flatnonzero(w[:,j]>1e-4)]
    if keys:
        o.shape_key_add(name="normal")
        for a,d in keys.items(): s=o.shape_key_add(name=a); s.value=0; s.data.foreach_set("co",(v+d).astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices((n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)).tolist()); col=np.c_[line,ao,0*ao,0*ao+.8]; a=me.color_attributes.new("Contorno","BYTE_COLOR","POINT"); a.data.foreach_set("color",col.astype(np.float32).ravel()); a=me.attributes.new("Repouso","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",v.astype(np.float32).ravel())
    o.parent=rig; m=o.modifiers.new("Esqueleto","ARMATURE"); m.object=rig; g=o.vertex_groups.new(name="contorno"); [g.add([i],float(c),"REPLACE") for i,c in enumerate(line) if c>0]; s=o.modifiers.new("Contorno","SOLIDIFY"); s.thickness=thick; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=len(mats)//2; s.vertex_group="contorno"; print("PECA",name,"tri",len(f),"pontos",len(v)); return o
c="pin_"+k+"_"; make("Pele",bv,bn,bw,bf,buv,[toon(c+"corpo.png","Corpo",0.,edge=.04),toon(c+"corpo.png","Corpo",0.,True)],np.zeros(len(bf)),np.ones(len(bv)),hollow(bv,bn))
one=lambda q: (q[0],q[1],q[2],q[3],q[4]); 
for nm,q in(("Regata",RG),("Short",SH)): make(nm,*one(q),[toon("pano.png",nm,0.,edge=.05),toon("pano.png",nm,0.,True)],(np.arange(len(q[3]))>=q[5]).astype(int),np.r_[np.ones(q[3][:q[5]].max()+1),np.zeros(len(q[0])-q[3][:q[5]].max()-1)],hollow(q[0],q[1],.07,.5 if k=='f' and nm=='Regata' else 1.))
# rosto
def teeth():
    """Dentes e lingua sao pecas soltas dentro da boca: se numa expressao furam a pele, a peca inteira recua."""
    par=list(range(len(fv_)))
    def root(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for t in ff[slot[ok]==4]: par[root(t[1])]=root(t[0]); par[root(t[2])]=root(t[0])
    isl={}; [isl.setdefault(root(i),[]).append(i) for i in np.flatnonzero(ex[2]==4)]; sk_=ff[slot[ok]==0]; rest=BVHTree.FromPolygons(fv_.tolist(),sk_.tolist())
    near_=lambda q: sum((Vector(fv_[i])-rest.find_nearest(Vector(fv_[i]))[0]).length<.0008 for i in q); isl=sorted(isl.values(),key=near_)[:-1]; mv=[]
    for a,d in zip(KN,ex[3:]):
        if not a.startswith(("Fcl_ALL","Fcl_MTH")): continue
        p=fv_+d; tr=BVHTree.FromPolygons(p.tolist(),sk_.tolist())
        for q in isl:
            for _ in range(12):
                bad=False
                for i in q:
                    at,nn,_i,_d=tr.find_nearest(Vector(p[i])); s_=(Vector(p[i])-at).dot(nn)
                    if (s_>-.0015 and nn.y<-.2 and p[i][1]<at.y+.0015) or (s_>-.0005 and nn.z<-.3): bad=True; break
                if not bad: break
                up_=.0008 if nn.z<-.3 else 0; p[q,1]+=.001; d[q,1]+=.001; p[q,2]+=up_; d[q,2]+=up_; mv.append(a)
    print("PECA dentes: ilhas",len(isl),{a:mv.count(a) for a in dict.fromkeys(mv)})
FW=weights(F); order=[("Face_00_SKIN","rosto"),("EyeWhite","branco"),("EyeIris","iris"),("EyeHighlight","brilho"),("FaceMouth","boca"),("FaceBrow","sobr"),("Eyelash","cilio2"),("Eyeline","cilio")]; idx=[[i for i,m in enumerate(F.mats) if a in m][0] for a,_ in order]; slot=np.array([idx.index(m) for m in F.mat]); tag=np.zeros(len(F.v),int); tag[F.f.ravel()]=np.repeat(slot,3); KN=list(F.k); fv_,ff,fu,ex,ok=weld(F.v,F.f,F.uv,[F.n,FW,tag]+[F.k[a] for a in KN],tag); teeth(); line=np.where(ex[2]==0,.85,0.); front=soft((fv_[:,1].min()+.055*HEAD-fv_[:,1])/(.03*HEAD)); line*=1-.75*front
sl=slot[ok]; ao=hollow(fv_,ex[0],.05,.7)
def part(name,sel,mats,sl_,line,ao):
    us=np.unique(ff[sel]); r=np.full(len(fv_),-1); r[us]=range(len(us)); return make(name,fv_[us],ex[0][us],ex[1][us],r[ff[sel]],fu[sel],mats,sl_,line[us],ao[us],{a:d[us] for a,d in zip(KN,ex[3:])})
part("Rosto",sl==0,[toon(c+"rosto.png","Rosto",-.16,edge=.05),toon(c+"rosto.png","Rosto",-.16,True)],np.zeros((sl==0).sum()),line,ao)
o=part("Olhos",sl>0,[flat(c+b+".png",b) for _,b in order[1:]],sl[sl>0]-1,line*0,ao*0+1); o.modifiers.remove(o.modifiers["Contorno"])
# cabelo e a base dele na nuca
HM=[toon(c+"cabelo.png","Cabelo",-.05,edge=.05),toon(c+"cabelo.png","Cabelo",-.05,True)]; cc=G["head"]+np.array([0,.012,.105*S*HEAD]); HC=N["J_Bip_C_Head"]
LV=[CHIN+.045,CHIN-.105,CHIN-.245,CHIN-.385]; NY=HC[1]      # alturas das juntas do cabelo comprido
if not os.environ.get("FK"):      # tres correntes de tres ossos, iguais para todos os cabelos: costas, esquerda, direita
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for t,x,y in((".t",0,NY+.095),(".l",.125,NY+.035),(".r",-.125,NY+.035)):
        for i in range(3): b=rig.data.edit_bones.new(f"mecha{i+1}{t}"); b.head=(x,y,LV[i]); b.tail=(x,y,LV[i+1]); b.roll=0; b.parent=rig.data.edit_bones["head" if i==0 else f"mecha{i}{t}"]
    bpy.ops.object.mode_set(mode="OBJECT")
    for i in"123":
        for t in(".t",".l",".r"): rig.pose.bones["mecha"+i+t].rotation_mode="QUATERNION"; BN.append("mecha"+i+t); I["mecha"+i+t]=len(BN)-1
def hair_weights(v):
    W=np.zeros((len(v),len(BN))); z=v[:,2]; a=np.degrees(np.arctan2(abs(v[:,0]),v[:,1]-NY)); back=1-soft((a-25)/60); on=soft((LV[0]+.045-z)/.13); s2,s3=soft((LV[1]+.045-z)/.09),soft((LV[2]+.045-z)/.09); W[:,I["head"]]=1-on
    if "mecha1.t" in I:
        for t,c in((".t",back),(".l",(1-back)*(v[:,0]>0)),(".r",(1-back)*(v[:,0]<=0))):
            for i,q in(("1",1-s2),("2",s2*(1-s3)),("3",s2*s3)): W[:,I["mecha"+i+t]]+=on*c*q
    else: W[:,I["head"]]=1
    W[W<np.sort(W,1)[:,-4][:,None]]=0; return W/W.sum(1,keepdims=True)
def hairdo(H,name):
    hw=hair_weights(H.v); hv,hf,hu,(hn,hw),_=weld(H.v,H.f,H.uv,[H.n,hw]); rd=hv-cc; rd[:,2]=np.maximum(rd[:,2],0); rd/=np.linalg.norm(rd,axis=1,keepdims=True); sg=np.sign((hn*rd).sum(1)); hn=hn*.32+rd*np.where(sg<0,.35,.75)[:,None]; return make(name,hv,hn,hw,hf,hu,HM,np.zeros(len(hf)),np.full(len(hv),.5),hollow(hv,hn,.04,.35))
hairdo(H,"Cabelo0"); COURO=B.raw[np.unique(B.f[B.mat!=bi])]
for i in range(1,8):
    f_=T+f"{k}_hair{i}.blend"
    if not os.path.exists(f_) or os.environ.get("FK"): continue
    with bpy.data.libraries.load(f_) as (a,b): b.objects=[n for n in a.objects if n in("Hair","Body")]
    o_,q_=sorted(b.objects,key=lambda o:o.data.materials[0].name.find("Body")>=0); o_.name="Lido"; h_=read(o_.name); q_.name="Couro"; c_=read(q_.name); bpy.data.objects.remove(o_); bpy.data.objects.remove(q_)
    # cabelo exportado de outra cabeca: encaixa pelo couro cabeludo. Se saiu deste mesmo modelo, nada muda
    a_=B.raw[np.unique(B.f[B.mat!=bi])]; k_=c_.mat!=[i_ for i_,m_ in enumerate(c_.mats) if "SKIN" in m_][0]; d_=c_.v[np.unique(c_.f[k_])] if k_.any() else COURO; COURO=d_; e_=(a_.max(0)-a_.min(0))/(d_.max(0)-d_.min(0)); print("CABELO",i,"escala",e_.round(3),"" if k_.any() else "(sem couro: usou o do cabelo anterior)"); h_.v=a_.min(0)+(h_.v-d_.min(0))*e_
    h_.v[:,2]-=low; h_.v=HC+HEAD*(h_.v-HC); hairdo(h_,f"Cabelo{i}")
nk=B.mat!=bi; NW=weights(B); v,f,u,(n,w),_=weld(B.v,B.f[nk],B.uv[nk],[B.n,NW]); us=np.unique(f); r=np.full(len(v),-1); r[us]=range(len(us)); nq=make("Nuca",v[us],n[us],w[us],r[f],u,[flat(c+"nuca.png","nuca",1.0),ghost],np.zeros(len(f)),np.zeros(len(us)),np.ones(len(us)))
nq.modifiers.remove(nq.modifiers["Contorno"])
for o in list(bpy.data.objects):
    if o.name in("Body","Face","Hair") or o==src: bpy.data.objects.remove(o)
if not os.environ.get("FK"): sys.path.insert(0,HERE); import mov; mov.aplica(rig,k); mov.dedos(rig,k)      # pes e maos nos mesmos apoios do corpo aprovado
bpy.ops.wm.save_as_mainfile(filepath=f"{HERE}/{os.environ.get('SAI','pessoa')}_{HK}.blend" if not os.environ.get("FK") else T+f"fk_{HK}.blend",compress=True); print("PRONTO",HK)
