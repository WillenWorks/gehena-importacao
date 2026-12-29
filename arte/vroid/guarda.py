"""Guardar e sacar: a lamina entra e sai pelo eixo da bainha, e a mao vai exatamente aonde a arma esta presa. Usado por novo.py."""
import json
from novo_base import *; import instantes
Z=lambda *v:np.array(v,float)
COSTAS={"m":dict(ga=(-.1482,.1079,1.5086),gw=(.4603,.02,-.8875),sa=(.0254,.1419,1.3106),sw=(.4602,.03,.8873)),"f":dict(ga=(-.128,.0977,1.5122),gw=(.4603,.02,-.8875),sa=(.0219,.1317,1.31),sw=(.4602,.03,.8873))}      # de costas.py
def pega(C):
    M=C.X["M_parado"].astype(float); g=lambda b:M[0,C.I[b],:3,:3]@C.rest[C.I[b]][:3,:3].T; return g("hand.r").T@g("handslot.r")
def mao_em(C,th,f):
    """Giro da mao direita com o polegar (e a lamina) apontando para th e os dedos para f."""
    th=nz(Z(*th)); f=Z(*f); f=nz(f-th*(f@th)); N=np.stack([f,th,np.cross(f,th)],-1); O=np.stack([Z(-1,0,0),Z(0,-1,0),Z(0,0,1)],-1); return N@O.T@pega(C).T
def leva(C,m,osso,p,R,w,polo,t=".r"):
    """A palma em p com o giro R da mao, dados no repouso do osso (o tronco ou o quadril leva junto)."""
    D=m.D(osso); o=m.P(osso); P=o+ap(D,p-C.R[osso]); G=D@R; pul=C.pulso if t==".r" else np.eye(3); Dw=G@pul.T; alvo=P-ap(G,C.R["handslot"+t]-C.R["hand"+t])-ap(Dw,C.R["hand"+t]-C.R["wrist"+t]); m.braco(t,alvo,Dw,ap(D,np.broadcast_to(np.asarray(polo,float),(m.n,3))),w); m.E["hand"+t]=mix(m.E["hand"+t],np.broadcast_to(pul,m.E["hand"+t].shape),w); return P,G
def tempo(m): return np.arange(m.n)/FPS
def gira_tronco(m,q,z=0,x=0,y=0,cl=0,sobe=0):
    """O corpo ajuda a mao a chegar: tronco e ombro direito vao junto; a cabeca fica olhando para onde olhava."""
    q=np.asarray(q); D0=m.D("head"); m.E["spine"]=m.E["spine"]@rot("Z",.35*z*q)@rot("X",.4*x*q)@rot("Y",.4*y*q); m.E["chest"]=m.E["chest"]@rot("Z",.65*z*q)@rot("X",.6*x*q)@rot("Y",.6*y*q); m.E["head"]=mix(m.E["head"],tr(m.D("chest"))@D0,.7); m.E["clavicula.r"]=rot("Z",cl*q)@rot("Y",sobe*q)@m.E["clavicula.r"]
def cintura(C,m,o,a,quadril):
    ad=a.startswith("adaga"); saca="sacar" in a; TI,PO=instantes.CINTURA; n=m.n; s=tempo(m); ref=C.le("adaga_sacar" if ad else "sacar"); f=int(round(TI*FPS)); Dh=ref.D("hips")[f]; al=ap(Dh.T,ref.palma(".r")[f]-ref.h[f])+Z(*(quadril.get("adaga" if ad else "cintura") or (0,0,0))); gi=Dh.T@ref.D("hand.r")[f]; u=gi@pega(C)@Z(0,1. if ad else -1.,0); L=.27 if ad else .50
    if saca: fora=curva([0,TI,TI+(.17 if ad else .25),s[-1]],[0,0,L,L*1.12],s); w=np.where(s<=TI+(.17 if ad else .25),1.,1-soft((s-TI-(.17 if ad else .25))/.24)); ajuda=soft((s-.06)/.2)*(1-soft((s-TI-.25)/.28))
    else: a0=PO-(.36 if ad else .50); fora=curva([0,a0,PO-.03,PO,s[-1]],[L*1.15,L,.0,0,0],s); w=soft((s-.04)/(a0-.06))*(1-soft((s-PO-.03)/.22)); ajuda=soft((s-.04)/(a0-.04))*(1-soft((s-PO+.05)/.3))
    q=ajuda*np.clip(.35+fora/L,0,1)
    gira_tronco(m,q,*((4,3) if ad else (20,7)),cl=5 if ad else 16)
    p=C.R["hips"]+al-u*fora[:,None]; polo=(-.75,.55,-.35) if ad else (-.80,-.15,-.40); w=np.where((s>=(TI-.001 if saca else a0))&(s<=(TI+(.17 if ad else .25) if saca else PO+.02)),1.,w)
    if saca:      # do repouso ate o cabo num gesto so: sai devagar, chega devagar
        k=np.arange(n)<=f; x=np.clip(s/TI,0,1); u_=.35*x+.65*soft(x); g=m.copia(); leva(C,g,"hips",p,gi,1.,polo)
        for b in BRACO: ini=m.E[b+".r"][:1].copy(); m.E[b+".r"][k]=mix(np.broadcast_to(ini,(n,3,3)),np.broadcast_to(g.E[b+".r"][f:f+1],(n,3,3)),u_)[k]
        arco=np.sin(np.pi*x)**2*(s<TI); m.E["upperarm.r"]=rot("X",-14*arco)@m.E["upperarm.r"]; m.E["lowerarm.r"]=m.E["lowerarm.r"]@rot("Z",8*arco); w=np.where(k,0,w); w[f]=1
    if not saca: p=p+(np.sin(np.pi*np.clip((s-PO-.02)/.24,0,1))**2)[:,None]*Z(-.01,-.075,.01)      # solta o cabo para a frente, com o cotovelo livre da barriga
    leva(C,m,"hips",p,gi,w,polo); d_=.17 if ad else .25; m.firme=(((s>=TI-.02)&(s<=TI+d_)) if saca else ((s>=a0-.01)&(s<=PO+.02))).astype(float)      # com a lamina na bainha a mao nao sai do eixo
    if not ad and not a.startswith("escudo"):      # a esquerda firma a bainha perto da boca enquanto a lamina corre
        dedos=nz(np.cross(u,Z(-1,0,0))); dedos=dedos if dedos[2]<0 else -dedos; dedos=nz(dedos+Z(0,0,-.25)); z=Z(1,0,.12); z=nz(z-dedos*(z@dedos)); G=np.stack([dedos,np.cross(z,dedos),z],-1); w2=(soft((s-.01)/.15)*(1-soft((s-.44)/.24)) if saca else soft((s-.05)/.30)*(1-soft((s-PO-.06)/.24)))
        leva(C,m,"hips",C.R["hips"]+al+u*.155+Z(.030,0,0),G,w2,(.75,.55,-.1),".l")
def eixo(u,g):
    g=np.radians(np.asarray(g,float))[:,None,None]; K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(g)*K+(1-np.cos(g))*(K@K)
AJ=dict(  # procurado por acha_guarda.py: caminho com o punho o menos dobrado possivel e a haste longe do corpo
 mont=dict(polo0=(-.77,.575,.013),polo1=(-.907,-2.198,-2.572),z=16.,x=14.,y=-10.,cl=(.6,30.),cz=(17.9,11.2),L=.322,rol=(-15.7,-35.)),
 caj=dict(P1=(0.02, 0.082, 0.125),P2=(-0.267, 0.033, 1.189),P3=(-0.364, -0.165, 1.142),R1=(0.449, 0.321, 0.914, 1.433, -0.113, -0.302),R2=(0.195, 0.104, 1.187, 0.703, -0.887, -0.062),R3=(0.06, -0.024, 1.092, -0.445, -1.057, -0.257),polo=(-1.844, 0.668, -0.217),polo2=(-1.308, 0.783, -0.748),z=-11.571,x=-4.189,T=0.358))
def montante(C,m,o,a):
    J=AJ["mont"]; saca="sacar" in a; TI,PO=instantes.MONTANTE; s=tempo(m); K=COSTAS[C.k]; way=nz(Z(*K["gw"])); p0=Z(*K["ga"])-way*.008; R=mao_em(C,way,(.887,0,.46)); L=J["L"]
    if saca: t1=TI+.26; fora=curva([0,TI,t1,s[-1]],[0,0,L,L*1.05],s); w=soft((s-.02)/(TI-.04))*(1-soft((s-t1)/.24)); w=np.where((s>=TI-.002)&(s<=t1),1,w); q=soft(s/TI)*(1-soft((s-t1)/.26))
    else: a0=PO-.40; fora=curva([0,a0,PO-.03,PO,s[-1]],[L*1.05,L,0,0,0],s); w=soft((s-a0+.36)/.34)*(1-soft((s-PO-.02)/.38)); w=np.where((s>=a0)&(s<=PO+.01),1,w); q=soft((s-a0+.36)/.34)*(1-soft((s-PO)/.4))
    x=np.clip(fora/L,0,1); gira_tronco(m,q,z=J["z"],x=J["x"],y=J["y"]); m.E["clavicula.r"]=rot("Z",q*(J["cz"][0]*(1-x)+J["cz"][1]*x))@rot("Y",q*(J["cl"][0]+J["cl"][1]*x))@m.E["clavicula.r"]
    m.E["head"]=m.E["head"]@rot("X",9*q)@rot("Y",5*q); D=m.D("chest")
    polo=nz(Z(*J["polo0"])*(1-x[:,None])+Z(*J["polo1"])*x[:,None]); ro=J["rol"][0]*(1-x)+J["rol"][1]*x; Rr=eixo(way,ro)@R; g=m.copia(); leva(C,g,"chest",p0-way*fora[:,None],Rr,1.,polo)      # a mao roda um pouco em volta do cabo; a espada nao
    if saca:      # do repouso ate o cabo num gesto so
        f=int(round(TI*FPS)); k=np.arange(m.n)<=f; y=np.clip(s/TI,0,1); y=.3*y+.7*soft(y); c=lambda v:np.broadcast_to(v,(m.n,3,3))
        for b in BRACO: v=mix(c(m.E[b+".r"][:1]),c(g.E[b+".r"][f:f+1]),y); m.E[b+".r"]=np.where(k[:,None,None],v,mix(m.E[b+".r"],g.E[b+".r"],w))
    else:
        f=int(round(PO*FPS)); k=np.arange(m.n)>f; y=np.clip((s-PO)/.42,0,1); y=.2*y+.8*soft(y); c=lambda v:np.broadcast_to(v,(m.n,3,3))      # solta o cabo e desce num gesto so
        for b in BRACO: v=mix(c(g.E[b+".r"][f:f+1]),c(m.E[b+".r"][-1:]),y); m.E[b+".r"]=np.where(k[:,None,None],v,mix(m.E[b+".r"],g.E[b+".r"],w))
    m.firme=(((s>=TI-.02)&(s<=TI+.26)) if saca else ((s>=a0-.01)&(s<=PO+.02))).astype(float)
    m.giroslot=R.T@eixo(way,-ro*w)@R@pega(C); return w
def cajado(C,m,o,a,v0):
    """v0: onde a haste estava na mao, por quadro."""
    J=AJ["caj"]; saca="sacar" in a; TI,PO=instantes.CAJADO; s=tempo(m); K=COSTAS[C.k]; way=nz(Z(*K["sw"])); e=J.get("e",.44); pega_=Z(*K["sa"])-way*(.80-e+.008); fio=pega(C)@Z(0,-1.,0); T_=J["T"]; ts=[0,T_*.36,T_*.70,T_]; P=[pega_,pega_+Z(*J["P1"]),Z(*J["P2"]),Z(*J["P3"])]; Rs=[eixo(way,np.array([J.get("g0",25.)]))[0]@mao_em(C,way,(.89,0,-.45))]+[mao_em(C,J[r][:3],J[r][3:]) for r in("R1","R2","R3")]
    if C.F: P=[P[0]]+[x+Z(.015,-.008,0) for x in P[1:]]
    c=T_*.8
    if saca: u=np.clip(s-TI,0,None); w=soft((s-.02)/(TI-.04))*(1-soft((s-TI-c)/.26)); w=np.where((s>=TI-.002)&(s<=TI+c),1,w)
    else: u=np.clip(PO-s,0,None); w=soft((s-PO+c+.26)/.26)*(1-soft((s-PO-.02)/.24)); w=np.where((s>=PO-c)&(s<=PO+.01),1,w)
    f=np.clip(u,0,T_); p=curva(ts,P,f); R=giros(ts,Rs,f); q=w*(1-soft(u/T_)); gira_tronco(m,q,z=J["z"],x=J["x"]); y=soft(u/T_)[:,None]
    lado=np.sin(np.pi*np.clip(s/TI,0,1))**2 if saca else np.sin(np.pi*np.clip((s-PO)/.26,0,1))**2; p=p+lado[:,None]*Z(-.055,0,0)      # a mao contorna o quadril para chegar atras e para voltar
    leva(C,m,"chest",p,R,w,nz(Z(*J["polo"])*(1-y)+Z(*J["polo2"])*y)); m.firme=(((s>=TI-.02)&(s<=TI+c)) if saca else ((s>=PO-c)&(s<=PO+.02))).astype(float); m.slot=v0*(1-w[:,None])+(fio*(.80-e))*w[:,None]; return w
