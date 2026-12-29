"""Ultima passada em todo movimento: braco nao entra no corpo, ninguem entra no chao, pescoco nao vira demais. Mede na pele de verdade (corpo.py) e corrige so o que passou, espalhado no tempo."""
from novo_base import *
from corpo import Pele,braco_no_corpo
FOLGA=.004
def pescoco(m,lim=48.):
    e=m.E["head"]; a=ang(e,np.eye(3)); x=np.maximum(a-lim,0)
    if x.max()>0: alvo=np.where(a>lim,lim+12*(1-np.exp(-x/12)),a); m.E["head"]=mix(np.broadcast_to(np.eye(3),e.shape),e,np.where(a>1e-3,alvo/np.maximum(a,1e-3),1))
def espalha(v,loop,sig=3.0):      # o pico fica inteiro, o resto entra e sai macio
    n=len(v); k=5; mx=np.stack([np.roll(v,d) if loop else v[np.clip(np.arange(n)+d,0,n-1)] for d in range(-k,k+1)]).max(0); return ease(mx,sig,loop,True) if n>8 else mx
def afasta(S,m,loop=False,livre=(True,True),rodadas=4,depois=None,preso=None):
    """livre: se a mao (esquerda, direita) pode sair do lugar; se nao, so o cotovelo se afasta. preso: por quadro, 1 onde a mao direita nao pode mexer."""
    pior=0
    for r in range(rodadas):
        R=braco_no_corpo(S,m,10 if m.n>200 else 2 if m.n>16 else 1); fez=False
        for t,g in LR:
            fr,d,pu,u=R[t]; e=np.maximum(d-FOLGA,0); x=e.max(1)
            if r==0: pior=max(pior,float(d.max()))
            if x.max()<.003: continue
            fez=True; W=e**2+1e-12*(e>0); s=np.maximum(W.sum(1,keepdims=True),1e-15); dr=nz((pu*W[...,None]).sum(1)); uu=(u*W).sum(1)/s[:,0]; f=np.arange(m.n); dir_=np.stack([np.interp(f,fr,dr[:,i]*np.where(x>0,1,0)) for i in range(3)],1); dir_=nz(ease(dir_,2.5,loop)+1e-9); mg=espalha(np.interp(f,fr,x),loop)*1.15; uq=np.interp(f,fr[x>0],uu[x>0]) if (x>0).any() else np.zeros(m.n); uq=ease(uq,2.5,loop)
            pode=livre[0 if t==".l" else 1]; El,Wr,Sh=m.P("lowerarm"+t),m.P("wrist"+t),m.P("upperarm"+t); den=(1-uq)**2+uq**2; a,b=(mg*(1-uq)/den),(mg*uq/den)*(1. if pode else 0.)
            if t==".r" and preso is not None: b=b*(1-preso)
            a=np.maximum(a,mg*.35); E1=El+dir_*np.minimum(a,.06)[:,None]*(1.6 if not pode else 1.); W1=Wr+dir_*np.minimum(b,.06)[:,None]; m.braco(t,W1,m.D("wrist"+t).copy(),E1-(Sh+W1)/2,1.,.995)
        if not fez: break
        if depois: depois(m)
    return pior
def nivela(S,m,vezes=3):
    """Pe que passa pelo chao com a ponta virada para baixo: endireita o pe, em vez de erguer a perna inteira."""
    from chao import joelho_de
    n=m.n; fr=np.arange(0,n,2)
    for v_ in range(vezes):
        fez=False
        for t,_ in LR:
            z=S.malha(m.amostra(fr),np.where(S.pe[t])[0])[0][...,2].min(1); x=np.interp(np.arange(n),fr,np.maximum(-z,0))
            if x.max()<.018: continue
            P,G=m.P("foot"+t).copy(),m.D("foot"+t).copy(); y=ap(G,np.array([0,1.,0])); y[:,2]=0; h=np.linalg.norm(y,axis=1); y=nz(y+1e-9); up=np.array([0,0,1.]); L=np.stack([np.cross(y,np.broadcast_to(up,y.shape)),y,np.broadcast_to(up,y.shape)],-1); torto=ang(G,L); w=soft((x-.010)/.035)*(1-soft((torto-65)/25))*soft((h-.2)/.2)*soft((G[:,2,2]-.30)/.35)      # ajoelhado, com a sola para cima, fica como esta
            if w.max()<.05: continue
            fez=True; w=espalha(w,False,2.5)*.75; k=np.array([joelho_de(m,t,i) for i in range(n)]); m.perna(t,P,mix(G,L,np.clip(w,0,1)),k,.998)
        if not fez: break
def piso(S,m,rodadas=3):
    """Pe, canela, mao e cabeca nao passam do chao."""
    from chao import joelho_de
    ix=np.where(np.logical_or.reduce([S.pe[".l"],S.pe[".r"],S.canela[".l"],S.canela[".r"],S.mao[".l"],S.mao[".r"],S.cabeca,S.quadril]))[0]; pos=lambda q:q[ix]; up=np.array([0,0,1.])
    for r in range(rodadas):
        ps=10 if m.n>200 else 2; fr=np.arange(0,m.n,ps); z=S.malha(m.amostra(fr),ix)[0][...,2]; f=lambda q:np.interp(np.arange(m.n),fr,np.maximum(-z[:,pos(q)].min(1)-.002,0)); a={t:f(S.pe[t]) for t in(".l",".r")}; c={t:f(S.canela[t]) for t in(".l",".r")}; h={t:f(S.mao[t]) for t in(".l",".r")}; q=f(S.quadril); k=f(S.cabeca)
        if max(x.max() for x in(*a.values(),*c.values(),*h.values(),q,k))<.002: break
        E=lambda v:espalha(v,False,2.5) if v.max()>.001 else v*0
        pes=[(m.P("foot"+t).copy(),m.D("foot"+t).copy(),np.array([joelho_de(m,t,i) for i in range(m.n)])) for t,_ in LR]; mao=[(m.P("wrist"+t).copy(),m.D("wrist"+t).copy()) for t,_ in LR]; cc=np.maximum(E(c[".l"]),E(c[".r"])); m.h=m.h+np.maximum(E(q),cc)[:,None]*up; m.E["head"]=m.E["head"]@rot("X",np.degrees(E(k)/.13))
        for i,(t,_) in enumerate(LR): P,G,j=pes[i]; m.perna(t,P+np.maximum(E(a[t]),.6*E(c[t]))[:,None]*up,G,j,.998); W,G=mao[i]; m.braco(t,W+E(h[t])[:,None]*up,G)
    return float(z.min())
def macio(v,lim,sobra=6.):      # passa do limite so um pouco, e sem quina
    x=np.maximum(v-lim,0); return np.where(v>lim,lim+sobra*(1-np.exp(-x/sobra)),v)
def pernas_de(m):
    from chao import joelho_de
    return [(m.P("foot"+t).copy(),m.D("foot"+t).copy(),np.array([joelho_de(m,t,i) for i in range(m.n)])) for t,_ in LR]
def bacia(m,lim=122.):
    """Joelho perto do peito: quem dobra e a bacia, que enrola para tras, e a lombar; o peito fica onde estava."""
    H=m.D("hips"); f=[]
    for t,_ in LR: k=ap(tr(H),ap(m.D("upperleg"+t),np.array([0,0,-1.]))); a=np.degrees(np.arctan2(-k[:,1],-k[:,2])); a=np.where(a<-90,a+360,a); f.append(np.where(np.hypot(k[:,1],k[:,2])>.35,a,0))
    e=np.minimum(np.maximum(np.maximum(*f)-lim,0),34.)
    if e.max()<1: return
    e=espalha(e,False,4.); P=pernas_de(m); DC=m.D("chest"); DS=m.D("spine"); Hj=[m.P("upperleg"+t) for t,_ in LR]; meio=(Hj[0]+Hj[1])/2; H2=H@rot("X",-e); m.E["hips"]=H2; m.h=m.h+meio-(m.P("upperleg.l")+m.P("upperleg.r"))/2; S2=mix(H2,DC,.5); m.E["spine"]=tr(H2)@S2; m.E["chest"]=tr(S2)@DC
    for i,(t,_) in enumerate(LR): m.perna(t,*P[i],.998)
def tornozelos(m,cima=32.,baixo=58.):
    """O calcanhar sobe quando a canela deita demais para a frente; o peito do pe nao estica alem do que estica."""
    for i,(t,_) in enumerate(LR):
        P,G,k=pernas_de(m)[i]; c=ap(tr(m.D("lowerleg"+t)),ap(G,np.array([0,-1.,0]))); a=np.degrees(np.arctan2(c[:,2],-c[:,1])); s=espalha(np.maximum(a-cima,0),False,2.); d=espalha(np.maximum(-a-baixo,0),False,2.); q=np.clip(s,0,60)-np.clip(d,0,40)
        if abs(q).max()<1: continue
        G=G@rot("X",q); r=np.radians(np.clip(s,0,60)); perto=1-soft((P[:,2]-m.C.R["foot"+t][2]-.06)/.08); P=P+np.stack([0*r,-.10*(1-np.cos(r))*perto,.13*np.sin(r)*perto],1); m.perna(t,P,G,k,.998)
def punhos(m,dobra=62.,gira=88.):
    for t,g in LR:
        x=np.array([g,0,0.]); F=ap(m.D("lowerarm"+t),x); Dw,Dh=m.D("wrist"+t),m.D("hand"+t); q=quat(m.E["wrist"+t]); q=np.where(q[:,:1]<0,-q,q); tw=np.degrees(2*np.arctan2(q[:,1],q[:,0])); tw=np.where(tw>180,tw-360,tw); tw=np.degrees(np.unwrap(np.radians(tw))); tw=tw-360*np.round(np.median(tw)/360); ex=np.sign(tw)*(abs(tw)-macio(abs(tw),gira,8.)); ex=ease(ex,1.5,False)
        H=ap(Dh,x); a=np.degrees(np.arccos(np.clip((F*H).sum(1),-1,1))); alvo=macio(a,dobra); w=ease(np.where(a>1,(a-alvo)/np.maximum(a,1),0),1.5,False)
        if abs(ex).max()<1 and w.max()<.01: continue
        B=m.D("lowerarm"+t); R=B@rot("X",-ex)@tr(B); Dh2=R@Dh; H=ap(Dh2,x); S=swing(H,nz(H+(F-H)*1.0)); Dh2=mix(np.broadcast_to(np.eye(3),S.shape),S,w)@Dh2; Eh=m.E["hand"+t]; W2=Dh2@tr(Eh); m.E["wrist"+t]=tr(B)@W2
_d=[(0,0,1),(1,0,0),(0,-1,0),(0,1,0),(1,0,1),(0,-1,1),(1,-1,0),(1,1,0),(0,1,1),(1,-1,1),(1,1,1),(-.5,-1,1)]
_cand=sorted([(.10*sw+.03*sp,nz(np.array(v,float)),sw,sp) for v in _d for sw,sp in((0,.05),(0,.12),(0,.20),(.025,.03),(.05,.05),(.05,.12),(.085,.08),(.12,.12))],key=lambda c:c[0])
def _poe(m,t,g,W0,G0,El0,Sh0,dW,dP):
    W=W0+dW; W[:,2]=np.maximum(W[:,2],np.minimum(W0[:,2],.075)); m.braco(t,W,G0,(El0+dP)-(Sh0+W)/2,1.,.995)
def desvia(S,m,loop=False,lim=.008,vezes=3,prende=None,so_cotovelo=(False,False)):
    """O braco que atravessa uma coxa ou o tronco inteiro: em vez de seguir a pele (que empurra para os dois lados), experimenta desvios inteiros e fica com o menor que livra."""
    n=m.n
    for vez in range(vezes):
        R=braco_no_corpo(S,m,4 if n>200 else 2); fez=False
        for t,g in LR:
            fr,d,_,_=R[t]; x=d.max(1); mau=x>lim
            if not mau.any(): continue
            fez=True; ev=[]; i=0
            while i<len(fr):
                if mau[i]:
                    j=i
                    while j+1<len(fr) and mau[j+1:j+4].any(): j+=1
                    ev.append((i,j)); i=j+1
                else: i+=1
            DW=np.zeros((n,3)); DP=np.zeros((n,3))
            fi=np.where(prende>.5)[0] if prende is not None and t==".r" else []; solto=soft((np.abs(np.arange(n)[:,None]-np.asarray(fi)[None]).min(1)-.5)/9) if len(fi) else np.ones(n)
            for i,j in ev:
                q=np.unique(np.linspace(i,j,min(j-i+1,5)).round().astype(int)); s0=m.amostra(fr[q]); W0,G0,El0,Sh0=s0.P("wrist"+t).copy(),s0.D("wrist"+t).copy(),s0.P("lowerarm"+t).copy(),s0.P("upperarm"+t).copy(); melhor=(x[q].max()+x[q].mean(),None)
                for piso_,v,sw,sp in _cand:      # do menor desvio para o maior: para assim que nenhum outro pode ser melhor
                    if piso_>=melhor[0]: break
                    if sw>0 and (so_cotovelo[0 if t==".l" else 1] or solto[fr[i]:fr[j]+1].min()<.3): continue
                    v=v*np.array([g,1,1]); c=s0.copia(); _poe(c,t,g,W0,G0,El0,Sh0,v*sw,v*sp); p=np.maximum(braco_no_corpo(S,c,1,(t,))[t][1].max(1)-.005,0); k=p.max()+p.mean()+piso_
                    if k<melhor[0]: melhor=(k,(v*sw,v*sp))
                if melhor[1] is None: continue
                a,b=fr[i],fr[j]; f=np.arange(n); r=10
                w=np.ones(n) if loop and b-a>.6*n else soft((f-a+r+2)/r)*soft((b+r+2-f)/r)
                if not loop: w=w*soft(f/5)*soft((n-1-f)/5)
                DW+=(w*solto if t==".r" else w)[:,None]*melhor[1][0]; DP+=w[:,None]*melhor[1][1]      # com a mao presa ao cabo so o cotovelo se afasta
            _poe(m,t,g,m.P("wrist"+t).copy(),m.D("wrist"+t).copy(),m.P("lowerarm"+t).copy(),m.P("upperarm"+t).copy(),DW,DP)
        if not fez: break
def _tranco(m,t):
    x=np.zeros(m.n)
    for b in("upperarm","lowerarm","wrist","hand"):
        for R in(m.D(b+t),m.E[b+t]): q=np.einsum("nji,njk->nik",R[:-1],R[1:]); x[1:-1]=np.maximum(x[1:-1],ang(q[1:],q[:-1]))
    return x
def sem_tranco(m,loop=False,lim=8.,vezes=10,prende=None):
    """So onde o braco muda de rumo de um quadro para o outro: espalha a mudanca pelos quadros vizinhos."""
    n=m.n
    if n<9: return
    for t,_ in LR:
        for v in range(vezes):
            x=_tranco(m,t); mau=x>lim
            if not mau.any(): break
            f=np.arange(n); w=np.zeros(n)
            for i in np.where(mau)[0]: w=np.maximum(w,1-soft((abs(f-i)-4)/6))
            if not loop: w=w*np.clip(np.minimum(f,n-1-f)/2,0,1)
            if prende is not None and t==".r":      # perto de onde a mao esta presa, alisa cada vez menos
                fi=np.where(prende>.5)[0]
                if len(fi): w=w*soft((np.abs(f[:,None]-fi[None]).min(1)-.5)/7)
            for b in BRACO: m.E[b+t]=mix(m.E[b+t],suave(m.E[b+t],2.2,loop),w)
def joelho_firme(m,zk=.066,zp=.074):
    """Perna que passa dobrada rente ao chao: o joelho fica no chao como eixo e a canela gira em volta dele; o corpo nao pula para dar passagem."""
    for i,(t,_) in enumerate(LR):
        H,K,F=m.P("upperleg"+t),m.P("lowerleg"+t),m.P("foot"+t); G=m.D("foot"+t).copy(); ex=np.maximum(zk-K[:,2],0); ef=np.maximum(zp-F[:,2],0)
        if max(ex.max(),ef.max())<.003: continue
        ex=espalha(ex,False,2.5); ef=espalha(ef,False,2.5) if ef.max()>.003 else ef*0; l1,l2=m.C.l1,m.C.l2; K1=K.copy(); K1[:,2]+=ex; az=K1[:,:2]-H[:,:2]; r=np.sqrt(np.maximum(l1**2-(K1[:,2]-H[:,2])**2,1e-4)); K1[:,:2]=H[:,:2]+nz(az+1e-6)*r[:,None]; F1=F.copy(); F1[:,2]+=ef; L=np.linalg.norm(F1-H,axis=1); F1=np.where((ex>.0015)[:,None]|(ef>.0015)[:,None],F1,F); m.perna(t,F1,G,K1-(H+F1)/2,.998)
