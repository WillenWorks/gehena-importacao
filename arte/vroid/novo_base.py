"""Contas comuns dos movimentos novos (ver novo.py).
Movimentos feitos para os corpos do VRoid (padrao anime). python novo.py <m|f> [regex]  le trabalho/novo/at_<k>.npz, grava trabalho/novo/nv_<k>.npz
So calcula giros de osso e o lugar do quadril: nenhuma malha entra aqui. aplica_novo.py escreve nas acoes. Eixos: frente -Y, esquerda da pessoa +X, cima +Z."""
import numpy as np,os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+"/trabalho/novo/"; sys.path.insert(0,HERE); from mov import ease,swing,quat,soft
import numpy as np
FPS=60; TAU=2*np.pi; nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); dot=lambda a,b:(a*b).sum(-1,keepdims=True)
ap=lambda R,v:np.einsum("...ij,...j->...i",R,v); tr=lambda R:np.swapaxes(R,-1,-2)
def rot(ax,deg):      # giro em torno de um eixo do corpo; deg pode ser uma lista (um por quadro)
    a=np.radians(np.asarray(deg,float)); c,s=np.cos(a),np.sin(a); o,z=np.ones_like(a),np.zeros_like(a); m={"X":[[o,z,z],[z,c,-s],[z,s,c]],"Y":[[c,z,s],[z,o,z],[-s,z,c]],"Z":[[c,-s,z],[s,c,z],[z,z,o]]}[ax]; return np.stack([np.stack(r,-1) for r in m],-2)
def eu(*t):      # como Pose.set: cada giro por cima do anterior
    R=np.eye(3)
    for ax,d in t: R=rot(ax,d)@R
    return R
def q2(q): w,x,y,z=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def mix(A,B,w):      # do giro A ao B, w por quadro
    A,B=np.broadcast_arrays(A,B); a,b=quat(np.array(A).reshape(-1,3,3)),quat(np.array(B).reshape(-1,3,3)); s=(a*b).sum(1,keepdims=True); b=np.where(s<0,-b,b); c=np.clip(abs(s),0,1); th=np.arccos(c); w=np.broadcast_to(np.asarray(w,float).reshape(-1,1),(len(a),1)); sn=np.sin(th); far=sn>1e-5; sn=np.where(far,sn,1); q=np.where(far,np.sin((1-w)*th)/sn,1-w)*a+np.where(far,np.sin(w*th)/sn,w)*b; return q2(q)
def ang(A,B): return np.degrees(np.arccos(np.clip((np.einsum("...ij,...ij->...",A,B)-1)/2,-1,1)))
def media(R): u,_,v=np.linalg.svd(R.sum(0)); return u@np.diag([1,1,np.linalg.det(u@v)])@v
def suave(R,s,loop): return q2(ease(quat(R),s,loop)) if len(R)>4 else R
def curva(ts,ys,t):      # passa por todos os pontos sem sobrar para fora (Fritsch-Carlson), parada nas pontas
    ts=np.asarray(ts,float); ys=np.asarray(ys,float); sh=ys.shape[1:]; y=ys.reshape(len(ts),-1); h=np.diff(ts)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y)
    for i in range(1,len(ts)-1): a,b=d[i-1],d[i]; w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=a*b>0; m[i]=np.where(ok,(w1+w2)/np.where(ok,w1/np.where(ok,a,1)+w2/np.where(ok,b,1),1),0)
    t=np.clip(np.asarray(t,float),ts[0],ts[-1]); i=np.clip(np.searchsorted(ts,t,side="right")-1,0,len(ts)-2); H=h[i]; u=((t-ts[i])/H[:,0])[:,None]
    return ((2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*H*m[i]+(3*u**2-2*u**3)*y[i+1]+(u**3-u**2)*H*m[i+1]).reshape((len(t),)+sh)
def giros(ts,Rs,t):
    q=quat(np.stack([np.asarray(R,float) for R in Rs])); return q2(curva(ts,q,t))
def quadro(d,h): x=nz(d); y=nz(h-x*dot(h,x)); return np.stack([x,y,np.cross(x,y)],-1)
OSSOS=["hips","spine","chest","head"]+[b+s for s in(".l",".r") for b in("clavicula","upperarm","lowerarm","wrist","hand","upperleg","lowerleg","foot","toes")]
PAI={"spine":"hips","chest":"spine","head":"chest"}
for s in(".l",".r"): PAI.update({"clavicula"+s:"chest","upperarm"+s:"clavicula"+s,"lowerarm"+s:"upperarm"+s,"wrist"+s:"lowerarm"+s,"hand"+s:"wrist"+s,"upperleg"+s:"hips","lowerleg"+s:"upperleg"+s,"foot"+s:"lowerleg"+s,"toes"+s:"foot"+s})
BRACO=("clavicula","upperarm","lowerarm","wrist","hand"); TRONCO=("spine","chest","head"); LR=((".l",1),(".r",-1))
class Mov:
    """Um movimento: E = giro de cada osso em relacao ao pai, h = lugar do quadril."""
    def __init__(s,C,E,h): s.C,s.E,s.h=C,{b:np.array(v) for b,v in E.items()},np.array(h)
    n=property(lambda s:len(s.h))
    def copia(s): return Mov(s.C,s.E,s.h)
    def copia_tudo(s):
        m=s.copia(); m.__dict__.update({k:v for k,v in s.__dict__.items() if k not in("E","h")}); return m
    def D(s,b):
        r=s.E[b]
        while b in PAI: b=PAI[b]; r=s.E[b]@r
        return r
    def P(s,b):      # lugar da cabeca do osso
        if b=="hips": return s.h
        p=PAI[b]; return s.P(p)+ap(s.D(p),s.C.R[b]-s.C.R[p])
    def palma(s,t): return s.P("hand"+t)+ap(s.D("hand"+t),s.C.R["handslot"+t]-s.C.R["hand"+t])
    def amostra(s,f):      # quadros quebrados
        f=np.asarray(f,float); i=np.clip(np.floor(f).astype(int),0,s.n-1); j=np.minimum(i+1,s.n-1); u=f-i; return Mov(s.C,{b:mix(v[i],v[j],u) for b,v in s.E.items()},s.h[i]*(1-u[:,None])+s.h[j]*u[:,None])
    def perna(s,t,alvo,giro,polo,cheia=.992):
        """Pe no alvo, com o giro dado; o joelho aponta para o polo. Um polo so, bem definido: a perna nunca da volta. A frente da coxa vem da dobra do joelho, que vale mesmo com a perna toda dobrada (foi ali que ela girava 180 graus)."""
        C=s.C; Dh=s.D("hips"); a=s.P("upperleg"+t); d=alvo-a; L=np.linalg.norm(d,axis=1,keepdims=True); q_=.285*C.L; L=q_+.012*np.logaddexp(0,(L-q_)/.012); L=np.minimum(L,cheia*C.L); u=nz(d); p=nz(polo-u*dot(polo,u)); k=(C.l1**2-C.l2**2+L*L)/(2*L); h_=np.sqrt(np.maximum(C.l1**2-k*k,0)); m=a+u*k+p*h_; e=a+u*L; f0=np.array([0,-1.,0]); A=quadro(m-a,p*k-u*h_)@tr(quadro(C.R["lowerleg"+t]-C.R["upperleg"+t],f0)); B=quadro(e-m,p*(L-k)+u*h_)@tr(quadro(C.R["foot"+t]-C.R["lowerleg"+t],f0))
        s.E["upperleg"+t]=tr(Dh)@A; s.E["lowerleg"+t]=tr(A)@B; s.E["foot"+t]=tr(B)@giro
    def braco(s,t,alvo,giro,polo=None,w=1.,cheia=.990):
        """Punho no alvo (w: quanto). Mantem o jeito do braco: so gira o que falta. giro: do punho no mundo, ou None."""
        C=s.C; S,El,W=s.P("upperarm"+t),s.P("lowerarm"+t),s.P("wrist"+t); w=np.broadcast_to(np.asarray(w,float).reshape(-1,1),(s.n,1)); g=W*(1-w)+alvo*w; l1,l2=C.a1,C.a2; d=g-S; L=np.clip(np.linalg.norm(d,axis=1,keepdims=True),.36*(l1+l2),np.maximum(cheia*(l1+l2),np.linalg.norm(W-S,axis=1,keepdims=True)*0+cheia*(l1+l2))); u=nz(d); b=El-S; uo=nz(W-S); b=nz(b-uo*dot(b,uo))
        if polo is not None: b=nz(b*(1-w)+nz(polo-u*dot(polo,u))*w)
        p=nz(b-u*dot(b,u)); k=(l1*l1-l2*l2+L*L)/(2*L); m=S+u*k+p*np.sqrt(np.maximum(l1*l1-k*k,0)); e=S+u*L; DW=s.D("wrist"+t); DH=s.D("hand"+t); A0,B0=s.D("upperarm"+t),s.D("lowerarm"+t); A=swing(El-S,m-S)@A0; B=swing(W-El,e-m)@B0; Dc=s.D("clavicula"+t); s.E["upperarm"+t]=tr(Dc)@A; s.E["lowerarm"+t]=tr(A)@B; W2=DW if giro is None else mix(DW,np.broadcast_to(giro,DW.shape),w); s.E["wrist"+t]=tr(B)@W2; s.E["hand"+t]=tr(W2)@(DH if giro is None else W2@tr(DW)@DH)
class Corpo:
    def __init__(s,k):
        X=np.load(T+f"at_{k}.npz"); s.k,s.X=k,X; BN=[str(b) for b in X["BN"]]; s.I={b:i for i,b in enumerate(BN)}; s.rest=X["rest"].astype(float); s.R={b:s.rest[i][:3,3] for b,i in s.I.items()}; ds=lambda a,b:float(np.linalg.norm(s.R[a]-s.R[b])); s.l1,s.l2=ds("upperleg.l","lowerleg.l"),ds("lowerleg.l","foot.l"); s.L=s.l1+s.l2; s.a1,s.a2=ds("upperarm.l","lowerarm.l"),ds("lowerarm.l","wrist.l"); s.feito={}; s.F=k=="f"
        s.nomes=[f[2:] for f in X.files if f.startswith("M_")]
    def le(s,a,cru=False):
        if a=="andar" and os.path.exists(HERE+f"/andar_{s.k}.npz"):      # o andar solto, de andar.py
            X=np.load(HERE+f"/andar_{s.k}.npz"); m=Mov(s,{b:X[b].astype(float) for b in OSSOS},X["h"].astype(float)); m.lo=np.zeros((m.n,6)); return m
        from instantes import RELOGIO
        M=s.X["M_"+a].astype(float); D={b:M[:,s.I[b]][:,:3,:3]@s.rest[s.I[b]][:3,:3].T for b in OSSOS}; m=Mov(s,{b:(tr(D[PAI[b]])@D[b] if b in PAI else D[b]) for b in OSSOS},M[:,s.I["hips"]][:,:3,3]); m.lo=s.X["lo_"+a].astype(float)
        if a in RELOGIO and not cru: k=np.array(RELOGIO[a],float); f=np.interp(np.arange(int(k[-1,0])+1),k[:,0],k[:,1]); lo=m.lo; m=m.amostra(f); m.mapa=f; m.lo=np.stack([np.interp(f,np.arange(len(lo)),lo[:,i]) for i in range(lo.shape[1])],1)
        return m
# ------------------------------------------------------------ pernas
def frente(D): v=ap(D,np.array([0,-1.,0])); v=v*np.array([1,1,.15]); return nz(v)
def polo_de(m,Dpe): return nz(.62*frente(Dpe)+.38*frente(m.D("hips"))+np.array([0,0,.10]))
ESTICA=([0,.5,.71,.85,.907,.95,1.],[0,.53,.775,.918,.962,.978,.99])      # quanto a perna estica: guarda alta, joelho macio
def firma(m,o,pes,giros_,loop,ar=0):
    """Altura do quadril pela perna de apoio e os dois pes no lugar. o: o movimento de antes, que diz quanto cada perna dobrava."""
    C=m.C; zs=[]; w=[]
    for i,(t,_) in enumerate(LR):
        r=np.linalg.norm(o.P("upperleg"+t)-o.P("foot"+t),axis=1)/C.L; r=np.interp(r,*ESTICA)*C.L; hj=m.P("upperleg"+t); dx=((hj-pes[i])[:,:2]**2).sum(1); z=pes[i][:,2]+np.sqrt(np.maximum(r*r-dx,(.25*C.L)**2))-(hj-m.h)[:,2]; zs.append(z); w.append(np.maximum(o.lo[:,i],0) if o.lo.shape[0]==m.n else np.zeros(m.n))
    c=[np.exp(-x/.02)+1e-3 for x in w]; a,b=zs; k=60.; za=-np.log((c[0]*np.exp(-k*(a-a.mean()))+c[1]*np.exp(-k*(b-a.mean())))/(c[0]+c[1]))/k+a.mean(); air=soft((np.minimum(*w)-.02)/.05); za=za*(1-air)+(o.h[:,2]+.05)*air; m.h[:,2]=ease(za,3,loop)+.009*(np.asarray(ar)-.5)*(1. if np.ndim(ar) else 0.)
    for i,(t,_) in enumerate(LR): m.perna(t,pes[i],giros_[i],polo_de(m,giros_[i]))
def respira(m,ar,q=1.,quadril=True):
    """O ar entrando se ve: o peito enche e vai a frente, os ombros sobem e abrem, o corpo cresce um pouco; a cabeca compensa e continua olhando para o mesmo lugar."""
    ar=np.asarray(ar,float)*q; m.E["chest"]=m.E["chest"]@rot("X",-4.6*ar); m.E["spine"]=m.E["spine"]@rot("X",1.5*ar); m.E["head"]=m.E["head"]@rot("X",2.6*ar)
    for t,g in LR: m.E["clavicula"+t]=rot("Y",-g*7.0*ar)@m.E["clavicula"+t]; m.E["upperarm"+t]=rot("Y",g*4.2*ar)@m.E["upperarm"+t]
    if quadril: m.h[:,2]+=.004*ar
def polo_em_volta(kA,kB,u,d):
    """Do joelho em kA ao joelho em kB girando em volta da perna (d: direcao do quadril ao pe, por quadro): nunca passa por dentro dela nem da a volta. vale: quando o alvo aponta ao longo da perna, ele nao diz nada."""
    n=len(d); u=np.asarray(u,float); d=nz(d); A,B=(np.broadcast_to(np.asarray(k,float),(n,3)) for k in(kA,kB)); a=nz(A-d*dot(A,d)); b=B-d*dot(B,d); vale=soft((np.linalg.norm(b,axis=1)-.12)/.45); b=nz(b); th=np.arctan2((np.cross(a,b)*d).sum(1),(a*b).sum(1))*vale; w=ease(th*u,1.5,False)[:,None]; return a*np.cos(w)+np.cross(d,a)*np.sin(w)
def onda(n,volta=1,fase=0.): return np.sin(TAU*(volta*np.arange(n)/(n-1)-fase))
def folego(n,volta=1): t=(volta*np.arange(n)/(n-1))%1; return np.where(t<.42,soft(t/.42),1-soft((t-.46)/.50))      # entra mais rapido, sai devagar
