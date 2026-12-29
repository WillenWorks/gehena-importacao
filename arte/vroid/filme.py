"""Filme dos dois corpos. blender -b leve_<k>.blend --python filme.py -- <k> <pasta> <parte> <partes> [um quadro por cena: amostra]"""
import bpy,sys,os,math,json
from mathutils import Matrix,Vector
k,OUT,PART,OF,*S=sys.argv[sys.argv.index("--")+1:]; PART,OF=int(PART),int(OF); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cena,fisica,cores
from roteiro import CENAS,STEP,LOOPS
rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=10; sc.view_settings.view_transform="Standard"; sc.render.resolution_x,sc.render.resolution_y=560,680; FPS=60
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.27,.26,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; rig.animation_data_create(); P=rig.pose.bones
def flat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e,o=t.nodes.new("ShaderNodeEmission"),t.nodes.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value=(*c,1); t.links.new(e.outputs[0],o.inputs[0]); return m
def disc(n,r0,r1,z,m,N=72):
    v=[(r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),z) for r in(r0,r1) for i in range(N)]; me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
disc("chao",0.0001,1.25,-.004,flat("chao",(.235,.21,.205))); disc("aro",1.25,1.28,-.004,flat("aro",(.36,.32,.30)))
spots={p:[n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image and f"_{p}." in n.image.name] for p in("cabelo","nuca","sobr","iris")}
def cor(p,i):
    im=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+f"/trabalho/cor/{k}_{i}_{p}.png",check_existing=True)
    for n in spots[p]: n.image=im
def long_(a): return bpy.data.actions[a].frame_range[1]/FPS
def pose(a,s): ac=bpy.data.actions[a]; rig.animation_data.action=ac; rig.animation_data.action_slot=ac.slots[0]; n=ac.frame_range[1]; f=(s*FPS)%n if a in LOOPS or a.split("_")[-1] in LOOPS else min(s*FPS,n); sc.frame_set(int(f),subframe=f-int(f))
def snap(): return {b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in P if not b.name.startswith("mecha")}
def join(b,b1,a,s,u):
    pose(b,b1); q=snap(); pose(a,s); now=snap(); rig.animation_data.action=None
    for n,(x,l) in q.items(): y,m=now[n]; P[n].rotation_quaternion=x.slerp(y if x.dot(y)>=0 else -y,u); P[n].location=l.lerp(m,u)
KITS={}; n=0; cuts=[]
for ci,c in enumerate(CENAS):
    kit=c["kit"]; seq=[(a,s0,(long_(a) if s1 is None else s1)) for a,s0,s1 in c["seq"]]; total=sum(round((b-a)*FPS) for _,a,b in seq); shots=[i for i in range(0,total,STEP)]; cuts.append((n,c["titulo"],len(shots))); base=n; n+=len(shots)
    if ci%OF!=PART: continue
    if kit not in KITS: KITS[kit]=cena.Kit(rig,kit)
    for a,b in KITS.items(): b.ver(a==kit)
    hair=c["cabelo"][k=="f"]; tint=c["cor"][k=="f"]; [cor(p,tint) for p in("cabelo","nuca","sobr")]; cor("iris",c["olho"][k=="f"])
    for o in bpy.data.objects:
        if o.name.startswith("Cabelo"): o.hide_render=o.name!=f"Cabelo{hair}"
    mola=fisica.Mola(rig); i=0; marks=[]; t0=0
    for j,(a,s0,s1) in enumerate(seq): marks.append((t0,j)); t0+=round((s1-s0)*FPS)
    def at(i):
        j=max(j for t,j in marks if t<=i); t=marks[j][0]; a,s0,s1=seq[j]; return j,a,s0+(i-t)/FPS,i-t
    for i in range(-50,total):
        j,a,s,own=at(max(i,0))
        if i<0: s=s0_=seq[0][1]; pose(a,s) if i==-50 else None
        elif j and own<9 and (seq[j-1][0]!=a or a not in LOOPS): u=(own+1)/10; join(seq[j-1][0],seq[j-1][2],a,s,u*u*(3-2*u))
        else: pose(a,s)
        bpy.context.view_layer.update(); mola.passo()
        if i<0 or i%STEP: continue
        q=i//STEP
        if S and q not in(len(shots)//3,2*len(shots)//3): continue
        bpy.context.view_layer.update(); KITS[kit].em(a,s); m=c.get("rosto"); cena.rosto(a,s,m[min(i*len(m)//total,len(m)-1)] if m else None)
        y0,y1,pitch,size,z,*bone=c["cam"]; yaw=math.radians(y0+(y1-y0)*i/total); lens=cam.data.lens=85; foc=P[bone[0]].matrix.translation.copy() if bone else Vector((0,0,0)); foc.z=foc.z+z if bone else z*(1.82 if k=="m" else 1.656)/1.75
        cam.matrix_world=Matrix.Translation(foc)@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-math.radians(pitch),4,"X")@Matrix.Translation((0,0,size*85/36)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
        for m_ in bpy.data.materials:
            z_=m_.node_tree.nodes.get("Sol") if m_.node_tree else None
            if z_: [setattr(z_.inputs[e],"default_value",v) for e,v in enumerate(sun)]
        sc.render.filepath=f"{OUT}/{k}_{base+q:04d}.png"; bpy.ops.render.render(write_still=True)
if PART==0 and k=="m": json.dump([n,cuts],open(OUT+"/cortes.json","w"))
print("FILME",k,PART,"quadros",n)
