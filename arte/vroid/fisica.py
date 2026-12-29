"""Balanco do cabelo: a mesma conta que vai para a Unity (mola de VRM: firmeza, freio, peso e esferas que empurram). simula(rig,quadros) devolve o giro de cada osso mecha*."""
import bpy,math
from mathutils import Vector,Quaternion,Matrix
FIRM,DRAG,WEIGHT,FAT=1.5,.42,.55,.022      # firmeza (volta ao lugar), freio, peso, grossura da mecha
CARRY,BEND=.70,(38,26,26)      # quanto a mecha acompanha o deslocamento do corpo; dobra maxima de cada osso, em graus
def spheres(rig):      # (osso, centro no repouso, raio)
    b=rig.data.bones; ch,sp=b["chest"].head_local,b["spine"].head_local; w=b["upperarm.l"].head_local; top=w.z; y=w.y; out=[("chest",Vector((0,y-.005,top-.02)),.095),("chest",Vector((0,y-.01,top-.12)),.110),("spine",Vector((0,y-.01,(sp.z+ch.z)/2+.02)),.105),("hips",Vector((0,y-.005,b["hips"].head_local.z+.04)),.115)]
    for s,t in((1,".l"),(-1,".r")):
        u,e=b["upperarm"+t].head_local,b["lowerarm"+t].head_local; out+=[("chest",Vector((s*.07,y-.005,top-.09)),.095),("clavicula"+t,Vector((s*(w.x*.62),y,top+.005)),.062),("upperarm"+t,u.copy(),.055),("upperarm"+t,u.lerp(e,.45),.046),("upperarm"+t,u.lerp(e,.9),.040)]
    return out
def simula(rig,action,frames,warm=90,loop=True,sub=2):
    sc=bpy.context.scene; P=rig.pose.bones; B=rig.data.bones; ch=[[f"mecha{i}{t}" for i in(1,2,3)] for t in(".t",".l",".r")]; balls=spheres(rig); inv={b.name:b.matrix_local.inverted() for b in B}; last=int(action.frame_range[1]); dt=1/60/sub; st={}; out={}
    rest={n:(B[n].parent.matrix_local.inverted()@B[n].matrix_local) for c in ch for n in c}; seq=[(f%last if loop else 0) for f in range(-warm,0)]+list(frames); prev=None; last_H=Matrix()
    for k,f in enumerate(seq):
        sc.frame_set(f); hm=P["head"].matrix.copy(); bp=[(P[b].matrix@inv[b]@c,r) for b,c,r in balls]; pv=prev or (hm,bp); prev=(hm,bp)
        for q in range(1,sub+1):
            u=q/sub; H=pv[0].lerp(hm,u); C=[(a.lerp(b,u),r) for (a,r),(b,_) in zip(pv[1],bp)]
            go=(H.translation-last_H.translation)*CARRY if k or q>1 else Vector(); last_H=H.copy()
            for c in ch:
                M=H
                for j,n in enumerate(c):
                    base=M@rest[n]; L=B[n].length; at=base.translation; way=(base.to_3x3()@Vector((0,1,0))).normalized()
                    if n not in st: st[n]=[at+way*L,at+way*L]
                    now,old=st[n][0]+go,st[n][1]+go; nx=now+(now-old)*(1-DRAG)**(1/sub)+way*(FIRM*dt*L*2)+Vector((0,0,-WEIGHT*dt*L*2)); nx=at+(nx-at).normalized()*L
                    for _ in range(2):
                        for o,r in C:
                            d=nx-o
                            if d.length<r+FAT: nx=o+d.normalized()*(r+FAT); nx=at+(nx-at).normalized()*L
                    dv=(nx-at).normalized(); g=way.angle(dv,0); mx=math.radians(BEND[j])
                    if g>mx*.6: dv=(way.rotation_difference(dv).to_matrix()@way) if False else Quaternion(way.cross(dv).normalized(),mx*(.6+.4*math.tanh((g/mx-.6)/.4)))@way; nx=at+dv*L
                    st[n]=[nx,now]; rot=way.rotation_difference((nx-at).normalized()); M=Matrix.Translation(at)@(rot.to_matrix()@base.to_3x3().normalized()).to_4x4()
                    if q==sub and k>=warm: out.setdefault(n,{})[f]=(base.to_3x3().normalized().inverted()@M.to_3x3()).to_quaternion()
    return out
def grava(rig,action,out):
    rig.animation_data.action=action; rig.animation_data.action_slot=action.slots[0]
    for n,fs in out.items():
        last=None
        for f,q in fs.items():
            if last and last.dot(q)<0: q=-q
            last=q; rig.pose.bones[n].rotation_quaternion=q; rig.pose.bones[n].keyframe_insert("rotation_quaternion",frame=f)
class Mola:
    """A mesma conta, quadro a quadro, para o filme (e igual a que vai para a Unity)."""
    def __init__(s,rig,sub=2):
        s.rig,s.sub=rig,sub; B=rig.data.bones; s.ch=[[f"mecha{i}{t}" for i in(1,2,3)] for t in(".t",".l",".r")]; s.balls=spheres(rig); s.inv={b.name:b.matrix_local.inverted() for b in B}; s.rest={n:(B[n].parent.matrix_local.inverted()@B[n].matrix_local) for c in s.ch for n in c}; s.st={}; s.prev=s.last=None
    def passo(s,n_=1):
        P,B=s.rig.pose.bones,s.rig.data.bones; dt=1/60/s.sub; hm=P["head"].matrix.copy(); bp=[(P[b].matrix@s.inv[b]@c,r) for b,c,r in s.balls]; pv=s.prev or (hm,bp); s.prev=(hm,bp); out={}
        for q in range(1,s.sub*n_+1):
            u=q/(s.sub*n_); H=pv[0].lerp(hm,u); C=[(a.lerp(b,u),r) for (a,r),(b,_) in zip(pv[1],bp)]; go=(H.translation-s.last)*CARRY if s.last else Vector(); s.last=H.translation.copy()
            for c in s.ch:
                M=H
                for j,n in enumerate(c):
                    base=M@s.rest[n]; L=B[n].length; at=base.translation; way=(base.to_3x3()@Vector((0,1,0))).normalized()
                    if n not in s.st: s.st[n]=[at+way*L,at+way*L]
                    now,old=s.st[n][0]+go,s.st[n][1]+go; nx=now+(now-old)*(1-DRAG)**(1/s.sub)+way*(FIRM*dt*L*2)+Vector((0,0,-WEIGHT*dt*L*2)); nx=at+(nx-at).normalized()*L
                    for _ in range(2):
                        for o,r in C:
                            d=nx-o
                            if d.length<r+FAT: nx=o+d.normalized()*(r+FAT); nx=at+(nx-at).normalized()*L
                    dv=(nx-at).normalized(); g=way.angle(dv,0); mx=math.radians(BEND[j])
                    if g>mx*.6: dv=Quaternion(way.cross(dv).normalized(),mx*(.6+.4*math.tanh((g/mx-.6)/.4)))@way; nx=at+dv*L
                    s.st[n]=[nx,now]; rot=way.rotation_difference((nx-at).normalized()); R=base.to_3x3().normalized(); M=Matrix.Translation(at)@(rot.to_matrix()@R).to_4x4(); out[n]=(R.inverted()@M.to_3x3()).to_quaternion()
        for n,q in out.items(): P[n].rotation_quaternion=q
