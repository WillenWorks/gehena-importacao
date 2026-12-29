"""Procura o caminho da mao entre as costas e a guarda. python acha_guarda.py <mont|caj> <semente> <segundos>"""
import sys,time,json,copy; import novo; from novo import *; import guarda
q,sem,dur=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); rg=np.random.default_rng(sem); casos=[]
for k in "mf":
    C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]
    for a in (("montante_sacar","montante_guardar") if q=="mont" else ("cajado_sacar","cajado_guardar")): m,o=sobre(C,a); casos.append((C,a,m,o))
def seg(p,a,b): d=b-a; t=np.clip(((p-a)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-9),0,1); return np.linalg.norm(p-a-d*t[...,None],axis=-1)
def custo(ver=False):
    tot=0; inf=[]
    for C,a,m0,o in casos:
        m=m0.copia(); m.lo=getattr(m0,"lo",None); m.__dict__.update({k_:v for k_,v in m0.__dict__.items() if k_ not in("E","h","C")})
        w=guarda.montante(C,m,o,a) if q=="mont" else costas_cajado(C,m,o,a)
        x=np.array([-1.,0,0]); Dl,Dh=m.D("lowerarm.r"),m.D("hand.r"); F,H=ap(Dl,x),ap(Dh,x); dv=np.degrees(np.arccos(np.clip((F*H).sum(1),-1,1))); Q=quat(m.E["wrist.r"]); Q=np.where(Q[:,:1]<0,-Q,Q); tw=np.abs(np.degrees(2*np.arctan2(Q[:,1],Q[:,0]))); tw=np.where(tw>180,360-tw,tw)
        W=m.P("wrist.r"); El=m.P("lowerarm.r"); ac=lambda v:np.linalg.norm(np.diff(v,2,axis=0),axis=1)*3600; giro=ang(Dh[1:],Dh[:-1]); qg=int(giro.argmax()); qd=int(dv.argmax()); err=np.linalg.norm(m.palma(".r")-0,axis=1)*0
        c=(np.maximum(dv-58,0)**2).mean()*1.+dv.max()*.6+(np.maximum(tw-85,0)**2).mean()*.4+np.maximum(ac(W)-45,0).max()*.8+np.maximum(ac(El)-45,0).max()*.8+np.maximum(giro-13,0).max()*6
        Dc=m.D("chest"); eo=ap(tr(Dc),El-m.P("upperarm.r")); c+=np.maximum(eo[:,1]-.13,0).max()*900+np.maximum(eo[:,0]-.02,0).max()*900      # cotovelo muito para tras ou cruzando o peito
        perto=9.
        if q=="caj":
            fio=guarda.pega(C)@np.array([0,-1.,0]); cen=m.palma(".r")+ap(Dh,m.slot); u=ap(Dh,fio); t=np.linspace(-.8,.85,34); p=cen[:,None]+u[:,None]*t[None,:,None]; pc=lambda b,v:(m.P(b)+ap(m.D(b),np.asarray(v,float)-C.R[b]))[:,None]
            hd=C.R["head"]; d=np.minimum.reduce([seg(p,pc("hips",(0,.01,.95)),pc("chest",(0,.02,1.36)))-.105,seg(p,pc("chest",(-.14,.03,1.39)),pc("chest",(.14,.03,1.39)))-.05,seg(p,pc("head",hd+[0,-.01,.12]),pc("head",hd+[0,.01,.16]))-.155,seg(p,m.P("upperleg.r")[:,None],m.P("lowerleg.r")[:,None])-.08,seg(p,m.P("lowerleg.r")[:,None],m.P("foot.r")[:,None])-.05]).min(1); T0=instantes.CAJADO; s=np.arange(m.n)/FPS; ok=(s>T0[0]+.07) if "sacar" in a else (s<T0[1]-.07); perto=d[ok].min(); c+=np.maximum(.015-d[ok],0).max()*4000
            c+=np.maximum(.72-u[ok][:,2],0).max()*300; cen2=cen[ok]; c+=np.maximum(ac(cen2)-60,0).max()*.5
        tot+=c; inf.append(f"{C.k} {a}: punho {dv.max():.0f} giro {tw.max():.0f} ac {ac(W).max():.0f}/{ac(El).max():.0f} (q{qd}) giro/q {giro.max():.0f} (q{qg}) haste a {perto*100:.1f} cm")
    return (tot,inf) if ver else tot
import instantes
J=guarda.AJ[q]; best=custo(); t0=time.time(); print("inicio",*custo(True)[1],sep="\n  "); amp=1.; n=0
esc={"P1":.05,"P2":.05,"P3":.05,"R1":.3,"R2":.3,"R3":.3,"polo":.4,"polo2":.4,"polo0":.4,"polo1":.4,"z":4,"x":3,"y":3,"cl":6,"cz":6,"T":.03,"L":.004,"rol":10}; lim={"z":(-16,16),"x":(-6,14),"y":(-10,10),"cl":(-8,30),"cz":(-18,18),"T":(.32,.46),"L":(.322,.335),"rol":(-35,35)}
while time.time()-t0<dur:
    n+=1; f=1-(time.time()-t0)/dur; k_=rg.choice(list(J),size=rg.integers(1,4),replace=False); velho={x:J[x] for x in k_}
    for x in k_:
        v=np.atleast_1d(np.array(J[x],float)); v=v+rg.normal(size=v.shape)*esc[x]*(.1+.9*f)*rg.choice([.3,1.]); v=np.clip(v,*lim[x]) if x in lim else v; J[x]=tuple(float(i) for i in v) if isinstance(velho[x],tuple) else float(v[0])
    c=custo()
    if c<best or rg.random()<np.exp(-(c-best)/max(best*.01*f,1e-6)) and False: best=c
    else: J.update(velho)
print("fim",n,round(best,1),*custo(True)[1],sep="\n  "); json.dump(dict(custo=best,**J),open(T+f"acha_{q}_{sem}.json","w")); print({x:(tuple(round(i,3) for i in v) if isinstance(v,tuple) else round(v,3)) for x,v in J.items()})
