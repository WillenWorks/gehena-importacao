"""Movimentos feitos para os corpos do VRoid (padrao anime). python novo.py <m|f> [regex]  le trabalho/novo/at_<k>.npz, grava trabalho/novo/nv_<k>.npz
So calcula giros de osso e o lugar do quadril: nenhuma malha entra aqui. aplica_novo.py escreve nas acoes. Eixos: frente -Y, esquerda da pessoa +X, cima +Z."""
import numpy as np,os,sys,re
from novo_base import *
import guarda
# ------------------------------------------------------------ luta: guardas, golpes, aparar, conjurar
DUAS={"montante","cajado","arco"}; ESCUDO={"escudo"}
FAM=[("escudo_martelo",)*2,("aprendiz",)*2,("escudo",)*2,("lamina",)*2,("faca",)*2,("machado",)*2,("montante",)*2,("cajado",)*2,("varinha",)*2,("adaga",)*2,("cetro",)*2,("martelo",)*2,("arco",)*2,("arcada",)*2,("mateira",)*2]
def familia(a): return next((g for p,g in FAM if a.startswith(p+"_")),"armado")
def guarda_de(f): return "parado_armado" if f=="armado" else f+"_guarda"
LIVRE={"aprendiz","lamina","faca","machado","varinha","cetro","martelo","mateira","armado","arcada"}      # a mao esquerda nao segura nada
PESADA={"montante":1.,"martelo":.8,"escudo_martelo":.7,"machado":.7,"cajado":.7,"cetro":.5}
def base(C,G):      # onde cada pe da guarda antiga fica agora
    return (.36 if C.F else .43),.80
def pico(R): q=np.einsum("nji,njk->nik",R[:-1],R[1:]); return float(ang(q[1:],q[:-1]).max())      # tranco: quanto o giro por quadro muda de um quadro para o outro
def amacia(m):
    """Tira trancos dos bracos: a mao e a arma aceleram e freiam em alguns quadros, nunca em um. So alisa quem precisa, e so o que precisa."""
    for t,_ in LR:
        base_={b:m.E[b+t].copy() for b in BRACO}
        for sig in(0,.8,1.1,1.4,1.7,2.0,2.4):
            if sig:
                for b in BRACO: m.E[b+t]=suave(base_[b],sig,False)
            if max(pico(m.D(b+t)) for b in("upperarm","lowerarm","hand"))<12: break
def calma(o):      # a guarda parada de antes tremia um pouco fora de fase com o folego: fica so a pose
    r=Mov(o.C,{b:np.broadcast_to(media(v[:-1]),v.shape) for b,v in o.E.items()},np.broadcast_to(o.h[:-1].mean(0),o.h.shape)); r.lo=np.broadcast_to(o.lo.mean(0),o.lo.shape); return r
def luta(C,a,loop):
    o=C.le(a); o=calma(o) if a.endswith("_guarda") or a=="parado_armado" else o; m=o.copia(); f=familia(a); g=calma(C.le(guarda_de(f))); S=np.array(base(C,g)); K=np.array([.72,.90]); n=m.n
    G=[g.P("foot"+t)[0] for t,_ in LR]; pes=[]; gp=[]
    for i,(t,s) in enumerate(LR):
        F=o.P("foot"+t).copy(); F[:,:2]=S*G[i][:2]+K*(F[:,:2]-G[i][:2]); F[:,0]=s*np.maximum(s*F[:,0],.045); pes.append(F); gp.append(o.D("foot"+t))
    m.h[:,:2]=S*g.h[0,:2]+K*(o.h[:,:2]-g.h[0,:2])
    # o pe nunca escorrega pisado: enquanto encosta no chao fica onde pisou
    if f in LIVRE and not loop and a.split("_")[-1] not in("aparar","alto","conjurar","disparar") and not a.startswith(("lancar","conjurar","apanhar","defender")):
        for b in BRACO[1:]: m.E[b+".l"]=mix(np.broadcast_to(g.E[b+".l"][:1],m.E[b+".l"].shape),o.E[b+".l"],.42 if a.endswith(("estocada","fundo","bote","ponta")) else .55)      # o braco livre acompanha o golpe, sem abrir reto
    if f in("varinha","martelo"):      # estas duas guardas abriam o braco livre em cruz: cotovelo dobrado, mao perto do corpo
        z=C.le("parado_armado")
        for b in BRACO[1:]: m.E[b+".l"]=mix(m.E[b+".l"],np.broadcast_to(z.E[b+".l"][:1],m.E[b+".l"].shape),.60)
    ar=0
    if loop:
        ar=folego(n); respira(m,ar,1.15); w=onda(n,1,.10); p=PESADA.get(f,.35); m.h[:,0]+=.007*w; m.h[:,1]+=.006*onda(n,1,.32); m.E["hips"]=m.E["hips"]@rot("Y",.9*w); m.E["chest"]=m.E["chest"]@rot("Z",1.3*onda(n,1,.18))@rot("Y",-.7*w); m.E["head"]=m.E["head"]@rot("Z",-1.1*onda(n,1,.24))
        if f not in DUAS:      # a arma pesa e balanca um tempo depois do corpo
            m.E["upperarm.r"]=rot("X",(1.2+p)*onda(n,1,.30))@m.E["upperarm.r"]; m.E["wrist.r"]=m.E["wrist.r"]@rot("Y",(1.6+1.6*p)*onda(n,1,.40))
            if f not in("adaga",): m.E["lowerarm.l"]=m.E["lowerarm.l"]@rot("Z",-2.0*onda(n,1,.36))
    else: vida(m,o,g,f)
    firma(m,o,pes,gp,loop,ar)
    if not loop and a!="arco_atirar": amacia(m)
    if f=="cajado": agarra_se(m,o)      # ao cravar, a esquerda solta a haste
    elif f in DUAS: agarra(m,o)
    return m
def vida(m,o,g,f):
    """Golpe com corpo: o quadril puxa, a cabeca chega depois, e ao voltar para a guarda o peso assenta."""
    n=m.n; j=np.arange(n); jan=np.minimum(soft(j/8),soft((n-1-j)/10)); DC=m.D("chest"); DH=m.D("hips"); DK=m.D("head"); i=lambda d:np.clip(j+d*jan,0,n-1)
    def passo(D,d): f_=i(d); a=np.floor(f_).astype(int); return mix(D[a],D[np.minimum(a+1,n-1)],f_-a)
    H=passo(DH,2.0); m.E["hips"]=H; S=mix(H,DC,.5); m.E["spine"]=tr(H)@S; m.E["chest"]=tr(S)@DC; m.E["head"]=tr(DC)@passo(DK,-1.6)
    d=ease(ang(o.D("chest"),np.broadcast_to(g.D("chest")[:1],DC.shape)),1.5,False); top=int(d.argmax()); q=np.where((j>top)&(d<.18*max(d.max(),1)))[0]
    if len(q) and d.max()>8:
        x=(j-q[0])/FPS; am=(.007+.006*PESADA.get(f,.2)); m.h[:,1]+=0; y=np.where(x>0,np.exp(-7*np.maximum(x,0))*np.sin(TAU*2.6*np.maximum(x,0)),0)*jan; m.assenta=-am*y; m.E["chest"]=m.E["chest"]@rot("X",140*am*y); m.E["head"]=m.E["head"]@rot("X",-110*am*y)
def agarra(m,o):
    """A esquerda continua no mesmo lugar do cabo (ou do arco) em relacao a direita."""
    for A,B in(((".r",".l"),) if True else ()):
        Ro,Rn=o.D("hand"+A),m.D("hand"+A); rel=ap(tr(Ro),o.P("wrist"+B)-o.palma(A)); m.braco(B,m.palma(A)+ap(Rn,rel),Rn@tr(Ro)@o.D("wrist"+B))
# ------------------------------------------------------------ gestos, sacar e guardar: por cima do parado novo
PARADO={}
def parado(C):
    if C.k not in PARADO:
        o=C.le("parado"); m=o.copia(); n=m.n; t=np.arange(n)/(n-1); ar=folego(n,3); velho=.5-.5*np.cos(TAU*3*t)
        m.E["chest"]=m.E["chest"]@rot("X",(1.4 if C.F else 1.6)*velho); respira(m,ar,1.1); m.E["head"]=m.E["head"]@rot("X",-1.2*velho)
        pes=[o.P("foot"+t_) for t_,_ in LR]; gp=[o.D("foot"+t_) for t_,_ in LR]
        for i,(t_,_) in enumerate(LR): m.perna(t_,pes[i],gp[i],polo_de(m,gp[i]),.996)
        m.lo=o.lo; PARADO[C.k]=m
    return PARADO[C.k]
def sobre(C,a,volta=False):
    """volta: comeca na guarda e acaba parado; senao comeca parado."""
    o=C.le(a); m=o.copia(); n=m.n; NP=parado(C); N=NP.amostra(np.arange(n)%(NP.n-1)); bo=C.le("olhar"); B={b:v[:1] for b,v in bo.E.items()}; bh=bo.h[:1]; G=bo; j=np.arange(n)
    DB={b:G.D(b)[:1] for b in("hips","chest","spine","head")}; Dn={}
    for b in("hips","spine","chest","head"): Dn[b]=(o.D(b)@tr(np.broadcast_to(DB[b],(n,3,3))))@N.D(b)
    m.E["hips"]=Dn["hips"]; m.E["spine"]=tr(Dn["hips"])@Dn["spine"]; m.E["chest"]=tr(Dn["spine"])@Dn["chest"]; m.E["head"]=tr(Dn["chest"])@Dn["head"]; m.h=N.h+(o.h-bh)*np.array([.85,.85,.9])
    arma=a in("ajeitar","vitoria","parado_cajado")
    for t,_ in LR:
        d=np.max([ang(o.E[b+t],np.broadcast_to(B[b+t],(n,3,3))) for b in("upperarm","lowerarm")],0); w=ease(soft((d-5)/24),3.5,False) if not(arma and t==".r") else np.ones(n)
        for b in BRACO: m.E[b+t]=mix(N.E[b+t],o.E[b+t],w)
    pes=[]; gp=[]
    for t,_ in LR: F0=G.P("foot"+t)[:1]; pes.append(N.P("foot"+t)+(o.P("foot"+t)-F0)*np.array([.6,.8,1])); gp.append((o.D("foot"+t)@tr(np.broadcast_to(G.D("foot"+t)[:1],(n,3,3))))@N.D("foot"+t))
    for i,(t,_) in enumerate(LR):      # a perna alcanca: se nao, o quadril desce
        hj=m.P("upperleg"+t); dx=((hj-pes[i])[:,:2]**2).sum(1); top=pes[i][:,2]+np.sqrt(np.maximum((.990*C.L)**2-dx,.01)); m.h[:,2]-=ease(np.maximum(hj[:,2]-top,0),3,False,True)
    for i,(t,_) in enumerate(LR): m.perna(t,pes[i],gp[i],polo_de(m,gp[i]),.996)
    amacia(m); m.lo=o.lo; return m,o
QUADRIL={}      # ajuste do lugar onde a mao encontra o cabo na cintura, em metros (medido na pele do short): {corpo:{movimento:(x,y,z)}}
try: import json; QUADRIL=json.load(open(HERE+"/bainha.json"))
except Exception: pass
def costas_cajado(C,m,o,a):      # onde a haste estava na mao direita, por quadro
    M=C.X["M_"+a].astype(float); h,j=C.I["hand.r"],C.I["handslot.r"]; Dh=M[:,h,:3,:3]@C.rest[h][:3,:3].T; v=np.einsum("nji,nj->ni",Dh,M[:,j,:3,3]-M[:,h,:3,3])-(C.R["handslot.r"]-C.R["hand.r"]); f=o.mapa; v=np.stack([np.interp(f,np.arange(len(v)),v[:,i]) for i in range(3)],1); return guarda.cajado(C,m,o,a,v)
def segue(m,o,w):      # a esquerda no cabo so enquanto a direita segue o caminho de antes
    rel=np.linalg.norm(o.palma(".l")-o.palma(".r"),axis=1); q=ease((1-soft((rel-.30)/.10))*(1-soft(w/.35)),3,False); x=m.copia(); agarra(x,o)
    for b in BRACO: m.E[b+".l"]=mix(m.E[b+".l"],x.E[b+".l"],q)
# ------------------------------------------------------------ andar e correr com arma: as pernas sao as do andar e do correr novos
def passo(C,a):
    f=a[:-6] if a.endswith("_andar") else a[:-7]; an="andar" in a; f="armado" if a in("andar_armado","correr_armado") else f; b=C.le("andar" if an else "correr"); m=b.copia(); n=m.n; o=C.le(a).amostra(np.linspace(0,C.le(a).n-1,n)); t=np.arange(n)/(n-1)
    duas=f in DUAS or f=="escudo"; q=.55 if duas else .25; mm={x:np.broadcast_to(media(o.E[x][:-1]),o.E[x].shape) for x in o.E}
    DC=mix(b.D("chest"),o.D("chest"),q); DH=b.D("hips"); DS=mix(DH,DC,.5); m.E["spine"]=tr(DH)@DS; m.E["chest"]=tr(DS)@DC; m.E["head"]=tr(DC)@b.D("head")
    for s_,_ in LR:
        arma=s_==".r" or duas or f=="arcada" and False
        for x in BRACO:
            if arma: m.E[x+s_]=mix(mm[x+s_],o.E[x+s_],.45 if duas else .6)
        if arma and not duas:      # o braco da arma balanca menos que o livre e a ponta chega depois
            A=(7 if an else 10); m.E["upperarm"+s_]=rot("X",A*np.cos(TAU*(t+.5-.06)))@m.E["upperarm"+s_]; m.E["lowerarm"+s_]=rot("Z",-.35*A*np.cos(TAU*(t+.5-.14)))@m.E["lowerarm"+s_]; m.E["wrist"+s_]=m.E["wrist"+s_]@rot("Y",.30*A*np.cos(TAU*(t+.5-.22)))
    if f=="martelo": m.E["upperarm.r"]=rot("Y",(7 if an else 3))@m.E["upperarm.r"]      # a cabeca do martelo passa ao lado da coxa
    if duas:      # escudo e arma de duas maos sobem e descem com o passo, um tico depois
        z=np.cos(2*TAU*(t-.12)); 
        for s_,g in LR: m.E["clavicula"+s_]=rot("Y",g*(1.4 if an else 2.4)*z)@m.E["clavicula"+s_]
    if f in("montante","cajado") and not(f=="cajado"): agarra(m,o)
    if f=="arco" and an: agarra(m,o)
    for s_,_ in LR:      # as pernas nao mudam nem um grau
        for x in("upperleg","lowerleg","foot","toes"): m.E[x+s_]=b.E[x+s_].copy()
    m.lo=b.lo; return m
from chao import chao      # sentar, levantar, cair
def faz(C,a):
    loop=a.endswith("_guarda") or a in("parado_armado","conjurar","conjurar_alto","conjurar_baixo") or a.endswith("_conjurar")
    if a=="parado": return parado(C),1
    if a=="correr": return None,1
    if a=="andar": return C.le(a),1
    if a.endswith(("_andar","_correr")) or a in("andar_armado","correr_armado"): return passo(C,a),1
    if a.startswith(("sentar_","sentado_","erguer_")) or a in("cair","levantar"): return chao(C,a),1
    if a in("olhar","bocejar","interagir","ajeitar","vitoria","parado_cajado") or a.startswith(("sacar","guardar")) or a.endswith(("_sacar","_guardar")):
        m,o=sobre(C,a)
        if a in("sacar","guardar","adaga_sacar","adaga_guardar","escudo_sacar","escudo_guardar"): guarda.cintura(C,m,o,a,QUADRIL.get(C.k,{}))
        if a in("montante_sacar","montante_guardar"): m.w=guarda.montante(C,m,o,a); segue(m,o,m.w)
        if a in("cajado_sacar","cajado_guardar"): m.w=costas_cajado(C,m,o,a); segue(m,o,m.w)
        if a=="parado_cajado": cajado_em_pe(C,m)
        if a in("vitoria",): pass
        return m,1
    m=luta(C,a,loop)
    if a=="cajado_cravar": crava(C,a,m,None)
    return m,(2.2 if loop else 1)
def agarra_se(m,o):      # so enquanto as duas maos estavam no cabo
    rel=np.linalg.norm(o.palma(".l")-o.palma(".r"),axis=1); w=ease(1-soft((rel-.30)/.10),3,False); x=m.copia(); agarra(x,o)
    for b in BRACO: m.E[b+".l"]=mix(m.E[b+".l"],x.E[b+".l"],w)
def cajado_em_pe(C,m):
    """O cajado de pe ao lado, com a base no chao e a mao direita nele. O braco nao chega ao meio da haste: a mao segura mais acima (a haste corre na mao)."""
    n=m.n; j=C.I["handslot.r"]; h=C.I["hand.r"]; D0=media(C.le("cajado_andar").D("hand.r")); M=C.X["M_parado_cajado"].astype(float); rel=(M[0,h,:3,:3]@C.rest[h][:3,:3].T).T@(M[0,j,:3,:3]@C.rest[j][:3,:3].T); fio=rel@np.array([0,-1.,0]); up=np.array([[.05,-.05,1.]]); GH=swing((D0@fio)[None],up)[0]@D0; e=nz(up[0]); corre=.29
    base=np.array([-.275 if not C.F else -.255,-.115,.003]); palma=base+e*(.792+corre); Dw=GH@C.pulso.T; w=palma-GH@(C.R["handslot.r"]-C.R["hand.r"])-Dw@(C.R["hand.r"]-C.R["wrist.r"]); m.braco(".r",np.broadcast_to(w,(n,3)),np.broadcast_to(Dw,(n,3,3)),np.broadcast_to(np.array([-.45,.85,-.35]),(n,3)),1.); m.E["hand.r"]=np.broadcast_to(C.pulso,(n,3,3)).copy(); m.slot=np.broadcast_to(-fio*corre,(n,3))
def crava(C,a,m,o):
    """A base do cajado bate no chao: com as pernas mais altas faltava um palmo, entao a haste corre na mao ate la."""
    M=C.X["M_"+a].astype(float); h,j=C.I["hand.r"],C.I["handslot.r"]; Dh=M[:,h,:3,:3]@C.rest[h][:3,:3].T; Dj=M[:,j,:3,:3]@C.rest[j][:3,:3].T; fio=np.einsum("nji,njk->nik",Dh,Dj)@np.array([0,-1.,0]); vao=np.einsum("nji,nj->ni",Dh,M[:,j,:3,3]-M[:,h,:3,3]); base=lambda P,D:P+ap(D,vao-.792*fio); zo=base(M[:,h,:3,3],Dh)[:,2]; Dn=m.D("hand.r"); zn=base(m.P("hand.r"),Dn)[:,2]; w=soft((.42-zo)/.30); fz=ap(Dn,fio)[:,2]; alvo_=np.maximum(zo-min(zo.min(),.12),0)+.006; falta=ease((zn-alvo_)*soft((.45-zo)/.22)/np.maximum(fz,.3),1.2,False); m.slot=vao-(C.R["handslot.r"]-C.R["hand.r"])-fio*falta[:,None]
def saida(C,a,m,esc,out):
    n=m.n
    if m.__dict__.get("assenta") is not None: pass
    if esc!=1:      # guardas mais calmas: dura o tempo de um folego
        N=int(round(esc*FPS)); m=m.amostra(np.linspace(0,n-1,N+1)); out["tempo|"+a]=np.array([n-1,N])
    elif getattr(C.le(a),"mapa",None) is not None: out["mapa|"+a]=C.le(a).mapa
    elif n!=len(C.X["M_"+a]): out["tempo|"+a]=np.array([len(C.X["M_"+a])-1,n-1])
    REAL={b:C.rest[C.I[b]][:3,:3] for b in C.I}
    def poe(b,E): out[f"{a}|{b}"]=quat(REAL[b].T@E@REAL[b]).astype(np.float32)
    for b in OSSOS: poe(b,m.E[b])
    for s,_ in LR:      # ossos de ajuda: a torcao se espalha pelo braco, como em anime.py
        q=quat(m.E["wrist"+s]); q=np.c_[q[:,:2],np.zeros((m.n,2))]; W=q2(q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)); I_=np.broadcast_to(np.eye(3),W.shape)
        for b,w in(("torcao",.36),("torcao2",.70),("torcao3",1.)): poe(b+s,mix(I_,W,w))
        q=quat(m.E["upperarm"+s]); q=np.c_[q[:,:2],np.zeros((m.n,2))]; W=q2(q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)); poe("ombro"+s,mix(I_,m.E["upperarm"+s]@tr(W),.5))
        for b,w in(("giro1",.12),("giro2",.55)): poe(b+s,tr(W)@mix(I_,W,w))
    if a in("cajado_sacar","cajado_guardar"): poe("handslot.r",np.broadcast_to(guarda.pega(C),(m.n,3,3)))      # a haste nao gira dentro da mao
    if hasattr(m,"firme"): out["firme|"+a]=np.asarray(m.firme,np.float32)
    if hasattr(m,"giroslot"): poe("handslot.r",m.giroslot)
    if hasattr(m,"slot"): out[a+"|slot_loc"]=(m.slot@REAL["handslot.r"]).astype(np.float32)
    out[a+"|hips_loc"]=((m.h-C.R["hips"])@REAL["hips"]).astype(np.float32); C.feito[a]=m
def assenta(C,a,m):
    """Ninguem entra no chao: sobe pe, joelho, mao e cabeca o que a medida na malha mandou (chao_<k>.npz, feito por mede_chao.py)."""
    try: X=np.load(HERE+f"/chao_{C.k}.npz")
    except FileNotFoundError: return
    if a+"|pe.l" not in X.files or len(X[a+"|pe.l"])!=m.n: return
    v={c:ease(X[a+"|"+c],2.5,False,True) if X[a+"|"+c].max()>.001 else X[a+"|"+c]*0 for c in("pe.l","pe.r","canela","mao","cabeca")}; from chao import joelho_de
    pes=[(m.P("foot"+t).copy(),m.D("foot"+t).copy(),np.array([joelho_de(m,t,i) for i in range(m.n)])) for t,_ in LR]; mao=[(m.P("wrist"+t).copy(),m.D("wrist"+t).copy()) for t,_ in LR]; up=np.array([0,0,1.]); m.h=m.h+v["canela"][:,None]*up
    m.E["head"]=m.E["head"]@rot("X",np.degrees(v["cabeca"]/.13))
    for i,(t,_) in enumerate(LR):
        P,G,k=pes[i]; m.perna(t,P+np.maximum(v["pe"+t],v["canela"])[:,None]*up,G,k,.998); W,Q=mao[i]; b=1-soft((W[:,2]-.10)/.12)
        if v["mao"].max()>.001 or v["canela"].max()>.001: m.braco(t,W+(v["mao"]*b)[:,None]*up,Q)
CHAO=lambda a:a.startswith(("sentar_","sentado_","erguer_")) or a in("cair","levantar")
def acaba(S,C,a,m):
    """Depois de pronto: pescoco, braco fora do corpo e pe fora do chao, medidos na pele."""
    import ajusta; f=familia(a); loop=a in("parado","parado_armado","parado_cajado","conjurar","conjurar_alto","conjurar_baixo","andar","correr","andar_armado","correr_armado") or a.startswith("sentado_") or a.endswith(("_guarda","_andar","_correr","_conjurar")); guardando=a.endswith(("sacar","guardar")) or a.startswith(("sacar_","guardar_")); duas=f in DUAS and not guardando; ajusta.pescoco(m)
    if a=="correr": return
    if CHAO(a): ajusta.bacia(m); ajusta.nivela(S,m) if not loop and "clerigo" not in a else None; ajusta.joelho_firme(m) if not loop else None; ajusta.tornozelos(m)
    if CHAO(a) or a in("olhar","bocejar","interagir"): ajusta.punhos(m)
    preso=None
    if guardando and "arco" not in a: preso=getattr(m,"w",None); preso=np.ones(m.n) if preso is None else np.maximum(preso,.5)
    ajusta.afasta(S,m,loop,(not duas,not duas and a!="parado_cajado"),preso=preso,rodadas=7 if CHAO(a) or "arco" in a else 4)
    if f=="montante" and not loop and not guardando: ajusta.sem_tranco(m,lim=11.); agarra(m,C.le(a))
    if CHAO(a): ajusta.piso(S,m); ajusta.punhos(m); ajusta.desvia(S,m,loop); ajusta.punhos(m,80.,100.); ajusta.sem_tranco(m,loop); ajusta.desvia(S,m,loop,vezes=2); ajusta.sem_tranco(m,loop); ajusta.piso(S,m,2)
    elif not loop and not guardando: ajusta.piso(S,m,2)
    if guardando or a in("olhar","bocejar","interagir"):
        ajusta.desvia(S,m,loop,vezes=2,prende=preso)
        ajusta.sem_tranco(m,loop,prende=getattr(m,"firme",preso))
        if a=="sacar_arco":      # a mao vem das costas por fora do ombro, nao por cima do pescoco
            q=np.exp(-((np.arange(m.n)-16)/5.)**2)[:,None]; W=m.P("wrist.l")+q*np.array([.03 if C.F else .11,.03,.05]); m.braco(".l",W,m.D("wrist.l").copy())
        if "arco" in a or "costas" in a:
            for _ in range(3): ajusta.desvia(S,m,loop,vezes=1); ajusta.sem_tranco(m,loop,lim=11.)
def tudo(k,rx=".",parte=0,partes=1,so=None):
    from corpo import Pele
    C=Corpo(k); q=C.le("sacar",True); C.pulso=q.E["hand.r"][int(.17*FPS)]; S=Pele(C); out={}; nomes=[a for a in C.nomes if re.search(rx,a)]; nomes=sorted(nomes,key=lambda a:-len(C.X["M_"+a]))[parte::partes]
    for a in nomes:
        m,e=faz(C,a)
        if m is not None: m=m.copia_tudo(); acaba(S,C,a,m); saida(C,a,m,e,out)
    return C,out
def emendas(out):
    """Onde um movimento continua no outro, a pose e a mesma: a diferenca se espalha em poucos quadros."""
    par=[(f"sentar_{c}",-1,f"sentado_{c}",0) for c in("aprendiz","espadachim","mago","clerigo","arqueiro")]+[(f"erguer_{c}",0,f"sentado_{c}",0) for c in("aprendiz","espadachim","mago","clerigo","arqueiro")]+[(f"erguer_{c}",-1,"parado",0) for c in("aprendiz","espadachim","mago","clerigo","arqueiro")]+[(f"sentar_{c}",0,"parado",0) for c in("aprendiz","espadachim","mago","clerigo","arqueiro")]+[("levantar",0,"cair",-1),("levantar",-1,"parado",0)]+[(a,-1,"parado",0) for a in("guardar","adaga_guardar","montante_guardar","cajado_guardar","escudo_guardar","guardar_arco")]+[(a,0,"parado",0) for a in("sacar","adaga_sacar","montante_sacar","cajado_sacar","escudo_sacar","sacar_arco")]
    for a,i,b,j in par:
        if a+"|hips" not in out or b+"|hips" not in out: continue
        for f in [f for f in out if f.startswith(a+"|") and b+"|"+f.split("|")[1] in out and f.split("|")[1] not in("mapa","slot_loc","handslot.r")]:
            v=out[f].astype(float); w=out[b+"|"+f.split("|")[1]][j].astype(float); n=len(v); N=8 if "sacar" in a else 12 if "guardar" in a else min(16,n//2); d=np.arange(n) if i==0 else np.arange(n)[::-1]; q=(1-soft(d/N))[:,None]
            if v.shape[1]==3: v=v+(w-v[i])*q
            else: w=-w if (w*v[i]).sum()<0 else w; p=v[i].copy(); v=v+(w-p)*q; v/=np.linalg.norm(v,axis=1,keepdims=True)
            out[f]=v.astype(np.float32)
def fecha(k,p,n):
    """Ultima etapa, depois das emendas: pe plantado (passos.py) e o que restou de braco dentro do corpo. As pontas de cada movimento nao mudam."""
    import ajusta,passos; from corpo import Pele,gravado,braco_no_corpo
    C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; S=Pele(C); N=np.load(T+f"nv_{k}.npz"); out={}; nomes=sorted([a for a in C.nomes if a+"|hips" in N.files],key=lambda a:-len(N[a+"|hips"]))[p::n]
    for a in nomes:
        if a in("andar","correr","andar_armado","correr_armado") or a.endswith("_andar") or (a.endswith("_correr") and a!="cajado_correr"): continue
        m=gravado(C,N,a); loop=np.abs(N[a+"|hips"][0]-N[a+"|hips"][-1]).max()<1e-3 and (a.startswith(("sentado_","parado","conjurar")) or a.endswith(("_guarda","_conjurar","_correr"))); f=familia(a); guardando="sacar" in a or "guardar" in a; duas=(f in DUAS and not guardando) or a=="atirar"; pr=N["firme|"+a].astype(float) if "firme|"+a in N.files else None
        if a+"|slot_loc" not in N.files: del m.slot
        if not loop and not a.endswith('_correr'): (passos.levanta_ao_mover if CHAO(a) else passos.planta)(S,m)
        if loop and (a.startswith(("sentado_","conjurar")) and a!="sentado_clerigo" or a.endswith("_conjurar")): passos.finca(m)
        nota=lambda:(max(d.max() for _,d,_,_ in braco_no_corpo(S,m,2 if m.n>200 else 1).values())*1000,max(ajusta._tranco(m,t).max() for t,_ in LR)); ini=nota(); peso=lambda v:max(v[0]-6,0)+1.2*max(v[1]-max(ini[1],11),0); melhor=(peso(ini),m.copia())
        for r_ in range(6):      # fica com a melhor tentativa, nunca com a ultima
            if melhor[0]<.5: break
            if r_==3: m.E={b:v.copy() for b,v in melhor[1].E.items()}
            ajusta.desvia(S,m,loop,lim=.006-.001*(r_%3),vezes=1,prende=pr,so_cotovelo=(duas and a!="cajado_correr",duas)); v=peso(nota())
            if v<melhor[0]: melhor=(v,m.copia())
            if not duas:
                ajusta.sem_tranco(m,loop,lim=11.,prende=pr); v=peso(nota())
                if v<melhor[0]: melhor=(v,m.copia())
        m.E={b:v.copy() for b,v in melhor[1].E.items()}
        if a=="levantar": ajusta.joelho_firme(m,.074,.076)
        if CHAO(a) and not loop: passos.levanta_ao_mover(S,m)
        if CHAO(a) and not loop: passos.assenta(S,m)
        velho={x:N[a+"|"+x] for x in("handslot.r",) if a+"|"+x in N.files}; saida(C,a,m,1,out)
        for x,v in velho.items(): out[a+"|"+x]=v
        for x in("tempo","mapa","firme"):
            out.pop(x+"|"+a,None)
            if x+"|"+a in N.files: out[x+"|"+a]=N[x+"|"+a]
    np.savez(T+f"nv_{k}_f{p}.npz",**out)
if __name__=="__main__":      # quatro processos: cada um faz um quarto dos movimentos
    import subprocess; rx=sys.argv[2] if len(sys.argv)>2 else "."; k=sys.argv[1]
    if sys.argv[-1]=="refecha":      # so a ultima etapa, a partir do que as emendas deixaram
        import subprocess,shutil; shutil.copy(T+f"pre_{k}.npz",T+f"nv_{k}.npz"); out=dict(np.load(T+f"pre_{k}.npz")); ps=[subprocess.Popen([sys.executable,__file__,k,str(p),"6","fecha"]) for p in range(6)]; assert not any([p.wait() for p in ps]),"o fecho falhou"
        for p in range(6): out.update(np.load(T+f"nv_{k}_f{p}.npz"))
        np.savez(T+f"nv_{k}.npz",**out); sys.exit()
    if sys.argv[-1]=="fecha": fecha(k,int(sys.argv[2]),int(sys.argv[3])); sys.exit()
    if len(sys.argv)>4: p,n=map(int,sys.argv[3:5]); C,out=tudo(k,rx,p,n); np.savez(T+f"nv_{k}_{p}.npz",**out); print("NOVO",k,p,len(C.feito),"movimentos")
    else:
        N=6; ps=[subprocess.Popen([sys.executable,__file__,k,rx,str(p),str(N)]) for p in range(N)]; assert not any([p.wait() for p in ps]),"uma parte falhou"; out={}
        for p in range(N): out.update(np.load(T+f"nv_{k}_{p}.npz"))
        emendas(out); np.savez(T+f"nv_{k}.npz",**out); np.savez(T+f"pre_{k}.npz",**out)
        ps=[subprocess.Popen([sys.executable,__file__,k,str(p),str(N),"fecha"]) for p in range(N)]; assert not any([p.wait() for p in ps]),"o fecho falhou"
        for p in range(N): out.update(np.load(T+f"nv_{k}_f{p}.npz"))
        np.savez(T+f"nv_{k}.npz",**out)
