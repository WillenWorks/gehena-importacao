"""O corpo inteiro em conta propria: pele e roupa seguem os ossos sem abrir o Blender. Mede braco dentro do corpo, chao e limites das juntas, quadro a quadro.
python corpo.py <k> [regex]   (usa trabalho/novo/pele_<k>.npz, feito por pele_npz.py)"""
import numpy as np,sys
from novo_base import *
I3=np.eye(3)
class Pele:
    def __init__(s,C):
        X=np.load(T+f"pele_{C.k}.npz"); s.C=C; s.BN=[str(b) for b in X["BN"]]; s.PAI=dict(zip(s.BN,map(str,X["PAI"]))); s.V=X["V"].astype(np.float32); s.N=X["N"].astype(np.float32); s.W=X["W"]; s.O=X["O"]; s.copia={str(a):(str(b),float(i)) for a,b,i in zip(X["cb"],X["ct"],X["ci"])}
        M=C.X['M_parado'].astype(float); g=lambda b:M[0,C.I[b],:3,:3]@C.rest[C.I[b]][:3,:3].T; s.pega={'handslot'+t:np.broadcast_to(g('hand'+t).T@g('handslot'+t),(1,3,3)) for t in('.l','.r')}
        w=lambda *p:s.W[:,[i for i,b in enumerate(s.BN) if b in p]].sum(1); ded=[b for b in s.BN if b.split(".")[0].rstrip("123") in("indicador","medio","anelar","minimo","polegar")]; f=lambda t:[b for b in ded if b.endswith(t)]
        s.mao={t:w("wrist"+t,"hand"+t,*f(t))>.6 for t in(".l",".r")}; s.ante={t:(w("lowerarm"+t,"torcao"+t,"torcao2"+t,"torcao3"+t,"cotovelo"+t,"wrist"+t,"hand"+t,"giro2"+t,*f(t))>.93)&(s.O==0) for t in(".l",".r")}
        s.bracos=w(*[b for b in s.BN if b.split(".")[0].rstrip("123") in("clavicula","upperarm","lowerarm","wrist","hand","torcao","giro","cotovelo","ombro","indicador","medio","anelar","minimo","polegar")]); s.tronco=s.bracos<.15
        s.pe={t:w("foot"+t,"toes"+t)>.8 for t in(".l",".r")}; s.canela={t:w("lowerleg"+t,"joelho"+t)>.6 for t in(".l",".r")}; s.cabeca=w("head")>.8; s.quadril=w("hips","quadril.l","quadril.r")>.55
    def ossos(s,m):
        """Giro (desde o repouso) e lugar de cada osso, por quadro."""
        C=s.C; n=m.n; E={}; D={"root":np.broadcast_to(I3,(n,3,3))}; P={"root":np.zeros((n,3))+C.R["root"]}; I_=np.broadcast_to(I3,(n,3,3))
        for t,_ in LR:
            q=quat(m.E["wrist"+t]); q=np.c_[q[:,:2],np.zeros((n,2))]; W=q2(q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6))
            for b,w in(("torcao",.36),("torcao2",.70),("torcao3",1.)): E[b+t]=mix(I_,W,w)
            q=quat(m.E["upperarm"+t]); q=np.c_[q[:,:2],np.zeros((n,2))]; W=q2(q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)); E["ombro"+t]=mix(I_,m.E["upperarm"+t]@tr(W),.5)
            for b,w in(("giro1",.12),("giro2",.55)): E[b+t]=tr(W)@mix(I_,W,w)
        for b in s.BN:
            if b=="root": continue
            p=s.PAI[b]; e=m.E.get(b,E.get(b))
            if b in s.copia: a,i=s.copia[b]; ra,rb=C.rest[C.I[a]][:3,:3],C.rest[C.I[b]][:3,:3]; e=rb@mix(I_,ra.T@m.E[a]@ra,i)@rb.T      # copia nos eixos do proprio osso, como o Blender
            if b.startswith('handslot') and e is None: e=s.pega[b]
            if e is None: e=I_
            D[b]=D[p]@e; P[b]=m.h if b=="hips" else P[p]+ap(D[p],C.R[b]-C.R[p])
        return D,P
    def malha(s,m,ix=None):
        ix=np.arange(len(s.V)) if ix is None else ix; D,P=s.ossos(m); A=np.stack([D[b] for b in s.BN],1).astype(np.float32); B=np.stack([P[b]-ap(D[b],s.C.R[b]) for b in s.BN],1).astype(np.float32); W=s.W[ix]; R=np.einsum("vb,nbij->nvij",W,A,optimize=True); return np.einsum("nvij,vj->nvi",R,s.V[ix])+np.einsum("vb,nbi->nvi",W,B),np.einsum("nvij,vj->nvi",R,s.N[ix])
def braco_no_corpo(S,m,passo=2,lados=(".l",".r")):
    """Por braco e quadro: quanto entra (m), empurrao para fora e onde no braco (0 cotovelo, 1 punho). Contra tronco, pernas e cabeca."""
    fr=np.arange(0,m.n,passo); q=m.amostra(fr) if passo>1 else m; T_=np.where(S.tronco)[0]; r={}; V,N=S.malha(q,T_)
    for t in lados:
        a=np.where(S.ante[t])[0][::2]; X,_n=S.malha(q,a); El,Wr=q.P("lowerarm"+t),q.P("wrist"+t); eixo=Wr-El; dd=np.zeros((len(fr),len(a))); pu=np.zeros((len(fr),len(a),3))
        for i in range(len(fr)):
            lo,hi=X[i].min(0)-.05,X[i].max(0)+.05; c=np.where(((V[i]>lo)&(V[i]<hi)).all(1))[0]
            if not len(c): continue
            v=V[i][c]; G=((X[i][:,None]-v[None])**2).sum(2); j=G.argmin(1); d=((v[j]-X[i])*N[i][c][j]).sum(1); ok=(G[np.arange(len(a)),j]<.06**2)&(d>0); dd[i]=np.where(ok,d,0); pu[i]=N[i][c][j]
        u=np.clip(((X-El[:,None])*eixo[:,None]).sum(2)/(eixo**2).sum(1)[:,None],0,1); r[t]=(fr,dd,pu,u)
    return r
def limites(m):
    """Angulos das juntas contra o que o corpo alcanca. Devolve {junta:(pior excesso em graus, valor, quadro)}"""
    r={}
    def poe(n,v,lo,hi):
        e=np.maximum(v-hi,lo-v); i=int(e.argmax()); 
        if e[i]>r.get(n,(0,))[0]: r[n]=(float(e[i]),float(v[i]),i)
    def tg(R):      # torcao no eixo x e desvio do eixo
        q=quat(R); q=np.where(q[:,:1]<0,-q,q); return np.degrees(2*np.arctan2(q[:,1],q[:,0]))
    for t,g in LR:
        a,b=m.D("upperarm"+t),m.D("lowerarm"+t); x=np.array([g,0,0.]); U,F,H=ap(a,x),ap(b,x),ap(m.D("hand"+t)@tr(m.C.pulso if t==".r" else np.eye(3))*1.,x) if False else ap(m.D("wrist"+t),x)
        poe("cotovelo",np.degrees(np.arccos(np.clip((U*F).sum(1),-1,1))),0,150); e=ap(tr(a),F); poe("cotovelo_lado",np.degrees(np.arctan2(e[:,2],np.hypot(e[:,0],e[:,1]))),-25,25) if False else None
        poe("punho",np.degrees(np.arccos(np.clip((F*ap(m.D("hand"+t),x)).sum(1),-1,1))),0,75); poe("antebraco_gira",tg(m.E["wrist"+t]),-100,100)
        DC=m.D("chest"); l=ap(tr(DC),U); poe("braco_atras",np.degrees(np.arctan2(l[:,1],np.hypot(l[:,2],l[:,0]*.0+1e-6)))*(l[:,2]<-.2),-181,62)      # braco para tras do tronco
        poe("braco_cruza",np.degrees(np.arcsin(np.clip(-g*l[:,0],-1,1))),-91,50)
        h=m.D("hips"); k=ap(tr(h),ap(m.D("upperleg"+t),np.array([0,0,-1.]))); fx=np.degrees(np.arctan2(-k[:,1],-k[:,2])); poe("coxa_frente",np.where(np.hypot(k[:,1],k[:,2])>.35,np.where(fx<-90,fx+360,fx),0),-32,135); poe("coxa_abre",np.degrees(np.arcsin(np.clip(g*k[:,0],-1,1))),-25,62)
        poe("joelho",np.degrees(np.arccos(np.clip((ap(m.D("upperleg"+t),np.array([0,0,-1.]))*ap(m.D("lowerleg"+t),np.array([0,0,-1.]))).sum(1),-1,1))),0,158)
        c=ap(tr(m.D("lowerleg"+t)),ap(m.D("foot"+t),np.array([0,-1.,0]))); poe("tornozelo",np.degrees(np.arctan2(c[:,2],-c[:,1])),-62,35)
    poe("cabeca",ang(m.E["head"],np.eye(3)),0,55); poe("lombar",ang(m.E["spine"],np.eye(3)),0,35); poe("peito",ang(m.E["chest"],np.eye(3)),0,40); return r
def gravado(C,N,a):
    """O movimento como ficou gravado em nv_<k>.npz."""
    RL={b:C.rest[C.I[b]][:3,:3] for b in OSSOS}; m=Mov(C,{b:RL[b]@q2(N[f"{a}|{b}"].astype(float))@RL[b].T for b in OSSOS},N[a+"|hips_loc"].astype(float)@RL["hips"].T+C.R["hips"]); m.slot=N[a+"|slot_loc"].astype(float)@C.rest[C.I["handslot.r"]][:3,:3].T if a+"|slot_loc" in N.files else np.zeros((m.n,3)); return m
if __name__=="__main__":
    import re,time; k=sys.argv[1]; rx=sys.argv[2] if len(sys.argv)>2 else "."; t0=time.time(); P_,OF=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1); C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); N=np.load(T+f"nv_{k}.npz")
    nomes=[a for a in C.nomes if re.search(rx,a) and a+"|hips" in N.files][P_::OF]; pe=np.where(S.pe[".l"]|S.pe[".r"]|S.mao[".l"]|S.mao[".r"]|S.canela[".l"]|S.canela[".r"]|S.cabeca|S.quadril)[0]
    for a in nomes:
        m=gravado(C,N,a); r=braco_no_corpo(S,m,3 if m.n>200 else 2); o=[]
        for t in(".l",".r"): fr,d,_,u=r[t]; q=d.max(1); i=int(q.argmax()); o.append((round(q[i]*1000),int(fr[i]),round(float(u[i,d[i].argmax()]),2),int((q>.012).sum()*2)))
        z=S.malha(m.amostra(np.arange(0,m.n,2)),pe)[0][...,2].min()*1000; L={j:(round(v[1]),v[2]) for j,v in limites(m).items() if v[0]>0}; print("CORPO",k,f"{a:24s}",*[f"{t}:{x[0]:3d}mm q{x[1]:<3d}u{x[2]:<4} n{x[3]:<3d}" for t,x in zip("ED",o)],f"chao{z:5.0f}",L,flush=True)
    print("TEMPO",k,round(time.time()-t0))
