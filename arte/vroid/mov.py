"""Movimentos nas medidas de cada corpo. calcula(k): le trabalho/mv_x.npz (corpo aprovado) e mv_fk_<k>.npz (angulos copiados) e grava trabalho/mov_<k>.npz. aplica(rig,k): escreve nas acoes."""
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+"/trabalho/"
soft=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); dot=lambda a,b:(a*b).sum(-1,keepdims=True); mv=lambda R,v:np.einsum("nij,...j->ni",R,v) if np.ndim(v)==1 else np.einsum("nij,nj->ni",R,v)
def swing(a,b):      # menor giro que leva a em b
    a,b=nz(a),nz(b); c=dot(a,b)[...,None]; v=np.cross(a,b); K=np.zeros((len(a),3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]; return np.eye(3)+K+K@K/(1+c)
def quat(R):
    n=len(R); m=R; t=np.stack([1+m[:,0,0]+m[:,1,1]+m[:,2,2],1+m[:,0,0]-m[:,1,1]-m[:,2,2],1-m[:,0,0]+m[:,1,1]-m[:,2,2],1-m[:,0,0]-m[:,1,1]+m[:,2,2]],1); b=t.argmax(1); q=np.zeros((n,4)); s=np.sqrt(np.maximum(t[np.arange(n),b],1e-12))*2; d=(m[:,2,1]-m[:,1,2],m[:,0,2]-m[:,2,0],m[:,1,0]-m[:,0,1]); e=(m[:,0,1]+m[:,1,0],m[:,0,2]+m[:,2,0],m[:,1,2]+m[:,2,1])
    T_=np.array([[s/4,d[0]/s,d[1]/s,d[2]/s],[d[0]/s,s/4,e[0]/s,e[1]/s],[d[1]/s,e[0]/s,s/4,e[2]/s],[d[2]/s,e[1]/s,e[2]/s,s/4]]).transpose(2,0,1); q=T_[np.arange(n),b]
    for i in range(1,n):
        if (q[i]*q[i-1]).sum()<0: q[i]*=-1
    return q
def ease(x,sig,loop,most=False):      # alisa no tempo; most: nunca fica abaixo do original
    x=np.asarray(x,float); sh=x.shape; x=x.reshape(len(x),-1); n=len(x)
    if n<4: return x.reshape(sh)
    h=min(int(3*sig)+1,n-1); y=np.concatenate([x[-h-1:-1],x,x[1:h+1]]) if loop else np.concatenate([np.repeat(x[:1],h,0),x,np.repeat(x[-1:],h,0)])
    if most: g=int(1.5*sig)+1; y=np.stack([y[max(i-g,0):i+g+1].max(0) for i in range(len(y))])
    k=np.exp(-.5*(np.arange(-h,h+1)/sig)**2); k/=k.sum(); return np.stack([np.convolve(y[:,j],k,"valid") for j in range(y.shape[1])],1).reshape(sh)
def two(a,t,l1,l2,pole):      # duas partes: devolve o meio e a ponta
    d=t-a; D=np.linalg.norm(d,axis=1,keepdims=True); u=d/np.maximum(D,1e-9); D=np.clip(D,abs(l1-l2)*1.02,(l1+l2)*.9995); p=nz(pole-u*dot(pole,u)); c=np.clip((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1); return a+u*l1*c+p*l1*np.sqrt(1-c*c),a+u*D
AFASTA={f:{".r":(.050,.0),".l":(.025,.0)} for f in("lamina","aprendiz","machado","cetro","faca","mateira","adaga","varinha")}      # (para fora, para a frente), em metros
AFASTA["escudo"]={".r":(.050,.0),".l":(.050,.015)}; AFASTA["martelo"]={".r":(.075,.0),".l":(.025,.0)}; AFASTA["montante"]={".r":(.020,.040)}; AFASTA["cajado"]={".r":(.020,.035)}; AFASTA["arco"]={".r":(.055,.01),".l":(.050,.065)}; AFASTA["arcada"]={".r":(.035,.02),".l":(.055,.02)}; AFASTA["arco_atirar"]={".l":(.010,.060),".r":(.030,.0)}; COTOVELO={"arco":.10}      # quanto o cotovelo direito dela abre
AFASTA["cajado_estocada"]={".r":(.045,.075)}; AFASTA["machado_gancho"]={".r":(.085,.03),".l":(.025,.0)}; AFASTA_M={"escudo":{".r":(0.022,0.0),".l":(0.022,0.01)},"arco_correr":{".l":(0.02,0.015),".r":(0.02,0.015)},"cajado_estocada":{".r":(.030,.050)},"machado_gancho":{".r":(.035,.02)}}; BRACO={"arco":.07,"montante":.06,"cajado":.05,"machado":.03}; GIRO={"erguer_espadachim":(14,30),"sentar_espadachim":(26,46)}; FOLGA=.004      # folga de extensao da perna sobre a do corpo aprovado
def calcula(k):
    X,N=np.load(T+"mv_x.npz"),np.load(T+f"mv_fk_{k}.npz"); BN=list(X["BN"]); I={b:i for i,b in enumerate(BN)}; ro,rn=X["rest"],N["rest"]; dist=lambda r,a,b:float(np.linalg.norm(r[I[a]][:3,3]-r[I[b]][:3,3])); leg=lambda r:(dist(r,"upperleg.l","lowerleg.l"),dist(r,"lowerleg.l","foot.l")); arm=lambda r:(dist(r,"upperarm.l","lowerarm.l"),dist(r,"lowerarm.l","wrist.l")); l1,l2=leg(rn); s=(l1+l2)/sum(leg(ro)); a1,a2=arm(rn); sa=sum(arm(rn))/sum(arm(ro)); out={}; log=[]
    PAR={"upperleg":"hips","lowerleg":"upperleg","foot":"lowerleg","upperarm":"clavicula","lowerarm":"upperarm","wrist":"lowerarm"}
    for a in [f[2:] for f in X.files if f.startswith("M_")]:
        Mo,M=X["M_"+a].astype(float),N["M_"+a].astype(float).copy(); lo,ln=X["lo_"+a],N["lo_"+a]; po=lambda b:Mo[:,I[b]][:,:3,3]; p=lambda b:M[:,I[b]][:,:3,3]; new={}; loop=abs(Mo[0]-Mo[-1]).max()<.004
        tgt,cw,zs,cap=[],[],[],[]; hipmid=(p("upperleg.l")+p("upperleg.r"))/2; off=p("hips")-hipmid
        for i,t in enumerate((".l",".r")):
            c=lo[:,i]; dn=p("foot"+t)[:,2]-ln[:,i]; g=po("foot"+t)*s; g[:,2]=dn+np.where(c>0,c*s,c); tgt.append(g); cw.append(np.exp(-np.maximum(c,0)/.045)+1e-4); hz=p("upperleg"+t)[:,2]-hipmid[:,2]; zs.append(g[:,2]+s*(po("upperleg"+t)[:,2]-po("foot"+t)[:,2])-hz)
        w=cw[0]/(cw[0]+cw[1]); mid=(po("upperleg.l")+po("upperleg.r"))/2*s; sz=mid[:,2].copy(); mid[:,2]=sz+ease(w*zs[0]+(1-w)*zs[1]-sz,4,loop)
        ws=ease(1-soft((lo[:,2]-.03)/.22),3,loop); mid[:,2]=mid[:,2]*(1-ws)+(lo[:,2]+hipmid[:,2]-ln[:,2])*ws
        rat=[ease(np.clip(np.linalg.norm(po("upperleg"+t)-po("foot"+t),axis=1)/sum(leg(ro))+FOLGA,.5,.996),1.2,loop) for t in(".l",".r")]      # quanto a perna do corpo aprovado estica neste instante
        for i,t in enumerate((".l",".r")):      # perna no chao que nao alcanca (ou estica mais que a aprovada, e o joelho estala): o quadril desce
            h=mid+(p("upperleg"+t)-hipmid); dx=((h-tgt[i])[:,:2]**2).sum(1); top=tgt[i][:,2]+np.sqrt(np.maximum(((l1+l2)*rat[i])**2-dx,.01)); ex=np.maximum(h[:,2]-top,0)*np.minimum(cw[i]*1.5,1)*(1-ws); ex=ease(ex,4,loop,True); mid[:,2]-=ex; cap.append(ex.max())
        mv_=mid-hipmid; M[:,:,:3,3]+=mv_[:,None]*(np.array(BN)!="root")[None,:,None]
        def limb(A,B,C,t,goal,pole,w=None):
            R=lambda b:M[:,I[b+t]][:,:3,:3]; la,lb=dist(rn,A+t,B+t),dist(rn,B+t,C+t); m,e=two(p(A+t),goal,la,lb,pole); Q1=swing(p(B+t)-p(A+t),m-p(A+t)); Q2=swing(p(C+t)-p(B+t),e-m); RA,RB,RC=Q1@R(A),Q2@R(B),R(C).copy(); d=e-p(C+t)
            kids={"upperleg":["foot","toes"],"upperarm":["wrist","hand","handslot"]}[A]
            for b in kids: M[:,I[b+t]][:,:3,3]+=d
            M[:,I[A+t],:3,:3],M[:,I[B+t],:3,:3]=RA,RB; M[:,I[B+t],:3,3]=m; [new.__setitem__(b+t,1) for b in(A,B,C)]
            if A=="upperarm":
                for f in("indicador","medio","anelar","minimo","polegar"):
                    for i in"123": M[:,I[f+i+t],:3,3]+=d
            return d
        for i,t in enumerate((".l",".r")):
            h,kn,an=po("upperleg"+t),po("lowerleg"+t),po("foot"+t); u=nz(an-h); bend=kn-h-u*dot(kn-h,u); fr=Mo[:,I["upperleg"+t]][:,:3,:3]@ro[I["upperleg"+t]][:3,:3].T@np.array([0,-1.,0]); g=tgt[i]; hn=p("upperleg"+t); air=1-np.minimum(cw[i]*1.5,1)[:,None]; dl=np.linalg.norm(g-hn,axis=1,keepdims=True); g=g+(hn-g)*np.maximum(1-(l1+l2)*rat[i][:,None]/dl,0)*air; limb("upperleg","lowerleg","foot",t,g,bend+.03*fr)
        palm_o=lambda t:po("hand"+t)+mv(Mo[:,I["hand"+t]][:,:3,:3]@ro[I["hand"+t]][:3,:3].T,ro[I["handslot"+t]][:3,3]-ro[I["hand"+t]][:3,3]); palm=lambda t:p("hand"+t)+mv(M[:,I["hand"+t]][:,:3,:3]@rn[I["hand"+t]][:3,:3].T,rn[I["handslot"+t]][:3,3]-rn[I["hand"+t]][:3,3])
        def pole_arm(t): h,e,n=po("upperarm"+t),po("lowerarm"+t),po("wrist"+t); u=nz(n-h); b=e-h-u*dot(e-h,u); return b+.004*(Mo[:,I["upperarm"+t]][:,:3,:3]@ro[I["upperarm"+t]][:3,:3].T@np.array([0,1.,0]))
        fam=a.split("_")[0]
        AF=AFASTA if k=="f" else AFASTA_M
        if a in AF or fam in AF:      # nela, ombros estreitos: com arma as maos vao um pouco para fora, a mesma medida o tempo todo
            Rc=M[:,I["chest"]][:,:3,:3]@rn[I["chest"]][:3,:3].T; side,front=np.array([1.,0,0]),np.array([0,-1.,0])
            for t,sg in((".r",-1),(".l",1)):
                o_=AF.get(a,AF.get(fam,{})).get(t)
                if o_:
                    sh=p("upperarm"+t); g=p("wrist"+t)+mv(Rc,side*sg*o_[0]+front*o_[1]); ra=ease(np.clip(np.linalg.norm(po("wrist"+t)-po("upperarm"+t),axis=1)/sum(arm(ro))+BRACO.get(fam,.004),.3,.996),1.2,loop)[:,None]; dl=np.linalg.norm(g-sh,axis=1,keepdims=True); g=sh+(g-sh)*np.minimum(1,(a1+a2)*ra/dl)      # nem o cotovelo estica mais que o do corpo aprovado
                    limb("upperarm","lowerarm","wrist",t,g,pole_arm(t))
        if fam in("montante","cajado") or a=="parado_cajado":
            ax=Mo[:,I["handslot.r"]][:,:3,:3]@ro[I["handslot.r"]][:3,:3].T@np.array([0,-1.,0]); rel=palm_o(".l")-palm_o(".r"); al=dot(rel,ax); perp=np.linalg.norm(rel-ax*al,axis=1,keepdims=True); w=ease(1-soft((perp-.035)/.12),4,loop); g=palm(".r")+rel; wr=p("wrist.l")-palm(".l"); S=p("upperarm.l"); q=g+wr-S; L=(a1+a2)*.985
            b=dot(q,ax); c=dot(q,q)-L*L; disc=b*b-c; far=c>0; t1=np.where(disc>0,-b+np.sqrt(np.maximum(disc,0)),-b); t2=np.where(disc>0,-b-np.sqrt(np.maximum(disc,0)),-b); sl=np.where(abs(t1)<abs(t2),t1,t2)*far; sl=ease(sl,3,loop); g=g+ax*sl; goal=p("wrist.l")*(1-w)+(g+wr)*w; limb("upperarm","lowerarm","wrist",".l",goal,pole_arm(".l")); err=np.linalg.norm((palm(".l")-g)*w,axis=1).max(); log.append((a,"mao fora do cabo mm",round(err*1000),"escorrega cm",round(float(abs(sl*w).max()*100),1)))
        if a in("arco_atirar","arco_guarda","arco_andar","arco_aparar","arco_aparar_alto"):      # dedos na corda: ate ela a distancia e a do arco (que nao encolhe); so a puxada acompanha o braco
            rel=palm_o(".r")-palm_o(".l"); Do=Mo[:,I["handslot.l"]][:,:3,:3]@ro[I["handslot.l"]][:3,:3].T; Dn=M[:,I["handslot.l"]][:,:3,:3]@rn[I["handslot.l"]][:3,:3].T; loc=np.einsum("nji,nj->ni",Do,rel)-np.array([0,-.054,0]); u=np.array([[-1.,0,0]]); al=dot(loc,u); perp=np.linalg.norm(loc-u*al,axis=1,keepdims=True)
            w=ease(np.clip((1-soft((perp-.03)/.15))*(al>0),0,1),2,loop,True); a_=np.where(al>.154,.154+(al-.154)*sa,al); rl=np.einsum("nij,nj->ni",Dn,loc+u*(a_-al)+np.array([0,-.054,0])); goal=p("wrist.r")*(1-w)+(palm(".l")+rl+p("wrist.r")-palm(".r"))*w; limb("upperarm","lowerarm","wrist",".r",goal,pole_arm(".r")+(0 if k!="f" else COTOVELO["arco"]*mv(M[:,I["chest"]][:,:3,:3]@rn[I["chest"]][:3,:3].T,np.array([-1.,0,0])))); log.append((a,"puxada cm",round(float(np.linalg.norm(palm(".r")-palm(".l"),axis=1).max()*100)),"antes",round(float(np.linalg.norm(rel,axis=1).max()*100)),"fora da corda mm",round(float((np.linalg.norm(palm(".r")-palm(".l")-rl,axis=1,keepdims=True)*(perp<.01)).max()*1000))))
        for b in new:
            par=PAR[b[:-2]]; par=par+(b[-2:] if par!="hips" else ""); rel=ro_=np.linalg.inv(rn[I[par]][:3,:3])@rn[I[b]][:3,:3]; out[f"{a}|{b}"]=quat(rel.T@np.einsum("nji,njk->nik",M[:,I[par]][:,:3,:3],M[:,I[b]][:,:3,:3]))
        if a in GIRO:      # o joelho trocava de lado por baixo do chao (ja vinha do corpo antigo): a perna vai direto de uma pose boa a outra
            i0,i1=GIRO[a]
            for b in("upperleg.l","lowerleg.l","foot.l"):
                q=out[f"{a}|{b}"]; q0,q1=q[i0].copy(),q[i1].copy(); q1=q1 if q0@q1>=0 else -q1; th=np.arccos(min(q0@q1,1)); f_=np.arange(i0+1,i1); u_=soft((f_-i0)/(i1-i0))[:,None]; q[i0+1:i1]=(np.sin((1-u_)*th)*q0+np.sin(u_*th)*q1)/np.sin(th) if th>1e-4 else q0
                for j in range(i0+1,len(q)):
                    if q[j]@q[j-1]<0: q[j]*=-1
        base=M[:,I["root"]]@np.linalg.inv(rn[I["root"]])@rn[I["hips"]]; out[f"{a}|hips"]=np.einsum("nij,nj->ni",np.linalg.inv(base),np.c_[p("hips"),np.ones(len(M))])[:,:3]
        if max(cap)>.012: log.append((a,"quadril desceu mm",round(max(cap)*1000)))
    np.savez(T+f"mov_{k}.npz",**out); print("MOV",k,"perna",round(s,3),"braco",round(sa,3)); [print("MOV",k,*l) for l in log]
def aplica(rig,k):
    import bpy; D=np.load(T+f"mov_{k}.npz"); by={}
    for f in D.files: a,b=f.split("|"); by.setdefault(a,{})[b]=D[f]
    for a,bs in by.items():
        for l in bpy.data.actions[a].layers:
            for st in l.strips:
                for cb in st.channelbags:
                    have={(c.data_path,c.array_index):c for c in cb.fcurves}
                    for b,v in bs.items():
                        pt=f'pose.bones["{b}"].'+("location" if b=="hips" else "rotation_quaternion")
                        for i in range(v.shape[1]):
                            c=have.get((pt,i)) or cb.fcurves.new(pt,index=i); c.keyframe_points.clear(); c.keyframe_points.add(len(v)); co=np.c_[np.arange(len(v)),v[:,i]].astype(np.float32); c.keyframe_points.foreach_set("co",co.ravel()); c.keyframe_points.foreach_set("interpolation",[1]*len(v)); c.update()
def dedos(rig,k):
    """Refaz os dedos de quem segura arma, com a pegada desta mao (pega_<k>.json) e as regras de corpo_medio/maos.py."""
    import bpy,json,math; from mathutils import Quaternion,Vector
    CM=HERE+"/../corpo_medio/"; src=open(CM+"maos.py",encoding="utf8").read(); mo=open(CM+"movimentos.py",encoding="utf8").read(); co=open(CM+"corpo.py",encoding="utf8").read(); fs=("indicador","medio","anelar","minimo","polegar"); buf={}
    env=dict(bpy=bpy,os=os,math=math,Quaternion=Quaternion,Vector=Vector,rig=rig,HERE=CM,ONLY=set(),FPS=bpy.context.scene.render.fps,TAU=2*math.pi,BONES={f:[f+str(i) for i in(1,2,3)] for f in fs},REAL={b.name:b.matrix_local.to_3x3().to_quaternion() for b in rig.data.bones},lerp=lambda a,b,t:a+(b-a)*t)
    exec(co[co.index("def curves(action)"):co.index("for a in list(bpy.data.actions)")],env); exec(co[co.index("def world(bone, *turns)"):co.index("def key(bone, frame")],env); exec(mo[mo.index("def line(keys, t)"):mo.index("TAU = 2")],env); env["key"]=lambda b,f,q=None,up=None:buf.setdefault(b,{}).__setitem__(f,q.copy()); env["use"]=lambda a:None
    exec(src[:src.index("for a in [a for a in bpy.data.actions if ONLY")],env); g=json.load(open(HERE+f"/pega_{k}.json")); env["GRASP"].clear(); env["GRASP"].update({int(a):v for a,v in g.items() if a!="slot"}); n=0
    def flush(a):
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    have={(c.data_path,c.array_index):c for c in cb.fcurves}
                    for b,ks in buf.items():
                        fr=sorted(ks); v=np.array([ks[f][:] for f in fr])
                        for i in range(1,len(v)):
                            if (v[i]*v[i-1]).sum()<0: v[i]*=-1
                        for i in range(4): c=have.get((f'pose.bones["{b}"].rotation_quaternion',i)) or cb.fcurves.new(f'pose.bones["{b}"].rotation_quaternion',index=i); c.keyframe_points.clear(); c.keyframe_points.add(len(fr)); c.keyframe_points.foreach_set("co",np.c_[fr,v[:,i]].astype(np.float32).ravel()); c.keyframe_points.foreach_set("interpolation",[1]*len(fr)); c.update()
        buf.clear()
    for a in bpy.data.actions:
        for side in "lr":
            if not env["holds"](a.name,side): continue
            env["grasp"](a,side); flush(a); n+=1
            if a.name in env["CLOSE"] or side=="l" and a.name in env["CLOSE_L"]: env["let_go"](a,side); flush(a)
    print("DEDOS",k,n,"maos")
if __name__=="__main__":
    import sys; [calcula(k) for k in sys.argv[1:]]
