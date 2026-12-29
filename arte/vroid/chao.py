"""Sentar, ficar sentado, levantar e cair, para os corpos do VRoid. Usado por novo.py.
Cada descida tem caminho proprio para os pes, os joelhos, as maos e o quadril: nenhuma perna passa por dentro do chao nem da a volta."""
import numpy as np
from novo_base import *
Z=lambda *v:np.array(v,float)
def ini(C):
    from novo import parado
    return parado(C).amostra([0])
def pes_de(m,i=0): return [m.P("foot"+t)[i] for t,_ in LR],[m.D("foot"+t)[i] for t,_ in LR]
def joelho_de(m,t,i=0):
    h,k,a=(m.P(b+t)[i] for b in("upperleg","lowerleg","foot")); u=nz(a-h); return nz(k-h-u*((k-h)@u))
def clerigo_sentado(C,o):
    """De joelhos, sentado nos calcanhares: joelhos e peito do pe no chao."""
    m=o.copia(); n=m.n; f=1 if not C.F else .72; m.h=np.broadcast_to(Z(0,.112,.262),(n,3)).copy(); m.E["hips"]=np.broadcast_to(eu(("X",4)),(n,3,3)).copy(); m.E["spine"]=np.broadcast_to(eu(("X",-2)),(n,3,3)).copy(); m.E["chest"]=np.broadcast_to(eu(("X",2)),(n,3,3)).copy()
    for t,s in LR: alvo=np.broadcast_to(Z(s*.075,.222,.066),(n,3)); g=np.broadcast_to(eu(("X",152),("Z",-s*7)),(n,3,3)); m.perna(t,alvo,g,np.broadcast_to(nz(Z(s*.17*f,-1,.05)),(n,3)),.999); m.E["toes"+t]=np.broadcast_to(eu(("X",12)),(n,3,3)).copy()
    return m
def maos_no_colo(C,m):      # nas coxas, cotovelos soltos
    n=m.n
    for t,s in LR:
        h,k=m.P("upperleg"+t),m.P("lowerleg"+t); u=nz(k-h); alvo=h+(k-h)*.56+np.array([-s*.012,0,.088]); g=quadro_mao(s,u); m.braco(t,alvo-ap(g,Z(s*.055,0,0)),g,np.broadcast_to(Z(s*.75,.75,-.35),(n,3)),1.); m.E["hand"+t]=np.broadcast_to(eu(("Y",s*8)),(n,3,3)).copy()
def quadro_mao(s,u):      # mao estendida ao longo de u, palma para baixo (repouso: dedos para fora em x, palma para baixo)
    x=nz(u*np.array([1,1,.9])); y=nz(np.cross(np.broadcast_to(Z(0,0,1),x.shape),x)); z=np.cross(x,y); M=np.stack([x,y,z],-1); return M if s>0 else M@np.diag([-1.,-1.,1.])
def sentado(C,a,limpo=False):
    cl=a.split("_")[1]; o=C.le("sentado_"+cl); m=o.copia(); n=m.n
    if cl=="clerigo": m=clerigo_sentado(C,o); maos_no_colo(C,m)
    if limpo: return m.amostra([0])
    v=round(n/FPS/4.2); ar=folego(n,v); W=[(m.P("wrist"+t).copy(),m.D("wrist"+t).copy()) for t,_ in LR]; Pe=[(m.P("foot"+t).copy(),m.D("foot"+t).copy(),np.array([joelho_de(m,t,i) for i in range(n)])) for t,_ in LR]
    respira(m,ar,1.15,False); s1=onda(n,1,.05); m.E["chest"]=m.E["chest"]@rot("Z",1.2*s1); m.E["head"]=m.E["head"]@rot("Z",2.5*onda(n,1,.12))@rot("X",1.0*onda(n,2,.3)); m.h[:,1]+=.0025*ar
    for i,(t,_) in enumerate(LR): m.perna(t,*Pe[i],.999); m.braco(t,W[i][0],W[i][1])      # maos e pes nao saem de onde estao apoiados
    m.lo=o.lo; return m
# ---- descidas: quadril (tempo 0-1, lugar), inclinacoes, janelas dos pes, maos
def ang_(m,b,i=0): return m.E[b][i]
CLAVES={
 "aprendiz":dict(q=[(.20,(0,.035,.80)),(.46,(0,.165,.40)),(.66,(0,.125,.140))],tr=[(.20,12,6,-4),(.46,11,19,-16),(.66,6,2,-4)],pe={".r":(.32,.64,.055),".l":(.46,.86,.055)},mao={".l":(.26,.66),".r":(.30,.68)}),
 "espadachim":dict(q=[(.20,(-.02,.02,.80)),(.46,(-.01,.135,.40)),(.68,(0,.118,.140))],tr=[(.20,10,5,-4),(.46,10,17,-14),(.68,6,2,-4)],pe={".r":(.10,.36,.060),".l":(.40,.82,.050)},mao={".l":(.56,.94),".r":(.40,.86)},apoio=(".l",(.34,.16,.075),.38,.80)),
 "mago":dict(q=[(.22,(0,.0,.79)),(.50,(0,.10,.42)),(.72,(0,.112,.150))],tr=[(.22,11,6,-4),(.50,11,18,-14),(.72,8,2,-4)],pe={".r":(.06,.32,.055),".l":(.46,.84,.035)},pe2={".r":(.55,.90,.025)},meio={".r":(.055,-.17)},mao={".l":(.48,.94),".r":(.52,.96)}),
 "arqueiro":dict(q=[(.22,(0,.05,.79)),(.50,(0,.23,.38)),(.70,(0,.205,.138))],tr=[(.22,14,7,-5),(.50,13,21,-18),(.70,14,6,-6)],pe={".r":(.12,.36,.055),".l":(.24,.50,.055)},mao={".l":(.40,.96),".r":(.36,.92)}),
}
def descida(C,cl,n):
    from novo import parado
    A=ini(C); B=sentado(C,"sentado_"+cl,True); t=np.arange(n)/(n-1)
    if cl=="clerigo": return ajoelha(C,A,B,t)
    K=CLAVES[cl]; ts=[0]+[x[0] for x in K["q"]]+[1]; m=Mov(C,{b:giros([0,.35,1],[A.E[b][0],mix(A.E[b],B.E[b],.45)[0],B.E[b][0]],t) for b in OSSOS},curva(ts,[A.h[0]]+[Z(*x[1]) for x in K["q"]]+[B.h[0]],t))
    DhA,DhB=A.E["hips"][0],B.E["hips"][0]; ti=[0]+[x[0] for x in K["tr"]]+[1]
    m.E["hips"]=giros(ti,[DhA]+[eu(("X",x[1]))@mix(DhA[None],DhB[None],x[0]*.4)[0] for x in K["tr"]]+[DhB],t); m.E["spine"]=giros(ti,[A.E["spine"][0]]+[eu(("X",x[2])) for x in K["tr"]]+[B.E["spine"][0]],t); m.E["chest"]=giros(ti,[A.E["chest"][0]]+[eu(("X",x[2]*.7)) for x in K["tr"]]+[B.E["chest"][0]],t); m.E["head"]=giros(ti,[A.E["head"][0]]+[eu(("X",x[3])) for x in K["tr"]]+[B.E["head"][0]],t)
    (pA,gA),(pB,gB)=pes_de(A),pes_de(B); pes=[]; gs=[]; polos=[]
    for i,(s,sg) in enumerate(LR):
        a,b,alto=K["pe"][s]; u=soft((t-a)/(b-a)); p=pA[i]+(pB[i]-pA[i])*u[:,None]; g=mix(gA[i][None],gB[i][None],np.array([0.]))[0]; G=mix(np.broadcast_to(gA[i],(n,3,3)),np.broadcast_to(gB[i],(n,3,3)),u); p[:,2]+=alto*np.sin(np.pi*np.clip((t-a)/(b-a),0,1))
        if s in K.get("pe2",{}):      # primeiro cruza na frente, depois de sentado se ajeita
            a2,b2,al2=K["pe2"][s]; me=Z(*K["meio"][s],pA[i][2]); u2=soft((t-a2)/(b2-a2)); p=pA[i]+(me-pA[i])*u[:,None]; p=p+(pB[i]-me)*u2[:,None]; p[:,2]+=alto*np.sin(np.pi*np.clip((t-a)/(b-a),0,1))+al2*np.sin(np.pi*np.clip((t-a2)/(b2-a2),0,1)); G=mix(np.broadcast_to(gA[i],(n,3,3)),np.broadcast_to(gB[i],(n,3,3)),u2); u=u2
        kB=joelho_de(B,s); ag=soft((t-.20)/.30); kA=nz(Z(sg*.12,-1,.9)+np.outer(ag,Z(sg*.35,0,0))); pes.append(p); gs.append(G); polos.append((kA,kB,ease(u,3,False,True)))
    # agachado, o calcanhar sobe se a perna pedir; e o quadril nunca pede perna que nao existe
    for i,(s,_) in enumerate(LR): hj=m.P("upperleg"+s); dx=((hj-pes[i])[:,:2]**2).sum(1); top=pes[i][:,2]+np.sqrt(np.maximum((.992*C.L)**2-dx,.0025)); m.h[:,2]-=ease(np.maximum(hj[:,2]-top,0),2,False,True)
    for i,(s,_) in enumerate(LR): kA,kB,u=polos[i]; m.perna(s,pes[i],gs[i],polo_em_volta(kA,kB,u,pes[i]-m.P("upperleg"+s)),.999); m.E["toes"+s]=giros([0,1],[A.E["toes"+s][0],B.E["toes"+s][0]],t)
    for s,sg in LR:      # bracos: primeiro um pouco a frente, para equilibrar; depois ate o lugar de descanso
        a,b=K["mao"][s]; u=soft((t-a)/(b-a)); eq=np.sin(np.pi*np.clip(t/(a+.12),0,1))**2
        for x in BRACO: m.E[x+s]=mix(np.broadcast_to(A.E[x+s][0],(n,3,3)),np.broadcast_to(B.E[x+s][0],(n,3,3)),u)
        m.E["upperarm"+s]=rot("X",-16*eq)@rot("Y",-sg*7*eq)@m.E["upperarm"+s]; m.E["lowerarm"+s]=m.E["lowerarm"+s]@rot("Z",-sg*16*eq)
        if cl in("mago","arqueiro") or cl=="espadachim" and s==".l":      # a mao passa por cima da coxa, nao por dentro
            W=m.P("wrist"+s).copy(); W+=np.sin(np.pi*u)[:,None]**2*np.array([sg*.05,-.03,dict(mago=.21,arqueiro=.15).get(cl,.09)]); m.braco(s,W,m.D("wrist"+s).copy())
        W=np.broadcast_to(B.P("wrist"+s)[0],(n,3)); m.braco(s,W,B.D("wrist"+s)[0],None,soft((t-(b-.14))/.14))
    if "apoio" in K:      # uma mao toca o chao ao lado enquanto o corpo desce
        s,on,a,b=K["apoio"]; g=eu(("Y",0),("Z",-20 if s==".l" else 20)); q=soft((t-a)/.16)*(1-soft((t-(b-.16))/.16)); m.braco(s,np.broadcast_to(Z(*on),(n,3)),g,None,q)
    return m
def ajoelha(C,A,B,t):
    """Um passo a frente, um joelho, o outro, e senta nos calcanhares."""
    n=len(t); m=Mov(C,{b:giros([0,1],[A.E[b][0],B.E[b][0]],t) for b in OSSOS},curva([0,.16,.42,.52,.66,.76,1],[A.h[0],Z(-.01,-.05,.86),Z(-.005,-.215,.485),Z(0,-.225,.472),Z(0,-.215,.470),Z(0,-.16,.452),B.h[0]],t))
    ti=[0,.20,.45,.68,.86,1]; m.E["hips"]=giros(ti,[A.E["hips"][0],eu(("X",8)),eu(("X",3)),eu(("X",3)),eu(("X",13)),B.E["hips"][0]],t); m.E["spine"]=giros(ti,[A.E["spine"][0],eu(("X",5)),eu(("X",1)),eu(("X",1)),eu(("X",5)),B.E["spine"][0]],t); m.E["chest"]=giros(ti,[A.E["chest"][0],eu(("X",5)),eu(("X",2)),eu(("X",2)),eu(("X",5)),B.E["chest"][0]],t); m.E["head"]=giros(ti,[A.E["head"][0],eu(("X",2)),eu(("X",4)),eu(("X",4)),eu(("X",-6)),B.E["head"][0]],t)
    (pA,gA),(pB,gB)=pes_de(A),pes_de(B); L,R=pA[0],pA[1]; ponta=eu(("X",62)); 
    # esquerdo: passo a frente, fica; depois volta por baixo ate ajoelhar. direito: sobe o calcanhar, recua um pouco, deita
    lp=curva([0,.04,.17,.30,.50,.60,.70,.80,1],[L,L,Z(.10,-.24,L[2]+.06),Z(.105,-.50,L[2]),Z(.105,-.50,L[2]),Z(.10,-.15,.125),Z(.080,.17,.105),pB[0]+Z(0,0,.004),pB[0]],t); lg=giros([0,.30,.50,.62,.72,.84,1],[gA[0],gA[0]*0+eu(("Z",3)),eu(("Z",3)),eu(("X",50)),eu(("X",110)),gB[0],gB[0]],t)
    rp=curva([0,.10,.26,.42,.62,.80,1],[R,R,Z(-.085,.14,.155),Z(-.080,.225,.125),Z(-.080,.225,.118),pB[1]+Z(0,0,.004),pB[1]],t); rg=giros([0,.10,.26,.42,.62,.80,1],[gA[1],gA[1],eu(("X",42)),eu(("X",82)),eu(("X",88)),gB[1],gB[1]],t)
    for s,p,g,sg in((".l",lp,lg,1),(".r",rp,rg,-1)):
        hj=m.P("upperleg"+s); dx=((hj-p)[:,:2]**2).sum(1); top=p[:,2]+np.sqrt(np.maximum((.992*C.L)**2-dx,.0025)); m.h[:,2]-=ease(np.maximum(hj[:,2]-top,0),2,False,True)
    for s,p,g,sg in((".l",lp,lg,1),(".r",rp,rg,-1)): kB=joelho_de(B,s); u=soft((t-.5)/.4); m.perna(s,p,g,polo_em_volta(Z(sg*.08,-1,.25),kB,u,p-m.P("upperleg"+s)),.999); m.E["toes"+s]=giros([0,.26,.62,.84,1],[A.E["toes"+s][0]]+([eu(("X",0)),eu(("X",-20))] if s==".l" else [eu(("X",-38)),eu(("X",-55))])+[B.E["toes"+s][0]]*2,t)
    for s,sg in LR:
        u=soft((t-.55)/.38); eq=np.sin(np.pi*np.clip(t/.62,0,1))**2
        for x in BRACO: m.E[x+s]=mix(np.broadcast_to(A.E[x+s][0],(n,3,3)),np.broadcast_to(B.E[x+s][0],(n,3,3)),u)
        m.E["upperarm"+s]=rot("X",-9*eq)@m.E["upperarm"+s]; m.E["lowerarm"+s]=m.E["lowerarm"+s]@rot("Z",-sg*14*eq); m.braco(s,np.broadcast_to(B.P("wrist"+s)[0],(n,3)),B.D("wrist"+s)[0],None,soft((t-.82)/.16))
    return m
def chao(C,a):
    o=C.le(a); n=o.n
    if a.startswith("sentado_"): return sentado(C,a)
    if a.startswith("sentar_"): m=descida(C,a.split("_")[1],n); m.lo=o.lo; return m
    if a.startswith("erguer_"):
        from levanta import ergue
        return ergue(C,a.split("_")[1],sentado(C,"sentado_"+a.split("_")[1]).amostra([0]))
    from novo import parado
    m=o.copia(); j=np.arange(n)/(n-1)
    if a=="cair":      # sai da guarda nova; as pernas dobram para o lado certo ate o fim
        from novo import luta
        g=luta(C,"apanhar",False); w=1-soft(j/.34); wj=w
    else: g=parado(C); w=soft((j-.52)/.44)
    i=0; ref=(o.P("foot.l")[0 if a=="cair" else -1],o.P("foot.r")[0 if a=="cair" else -1]); alvo=(g.P("foot.l")[i],g.P("foot.r")[i]); hr=o.h[0 if a=="cair" else -1]; polos=[np.array([joelho_de(o,t,f) for f in range(n)]) for t,_ in LR]
    m.h=o.h+(g.h[i]-hr)*w[:,None]
    for b in ("hips",)+TRONCO+tuple(x+t for x in BRACO for t,_ in LR): m.E[b]=mix(o.E[b],np.broadcast_to(g.E[b][i],o.E[b].shape),soft((w-.35)/.65) if a!="cair" else w)
    pes=[]
    for q,(t,s) in enumerate(LR):
        jan=((0,.22),(.05,.30))[q] if a=="cair" else ((.52,.74),(.66,.90))[q]; u=soft((j-jan[0])/(jan[1]-jan[0])); v=1-u if a=="cair" else u; p=o.P("foot"+t)+(alvo[q]-ref[q])*v[:,None]*np.array([1,1,0]); p[:,2]+=.030*np.sin(np.pi*np.clip((j-jan[0])/(jan[1]-jan[0]),0,1)); G=mix(o.D("foot"+t),np.broadcast_to(g.D("foot"+t)[i],(n,3,3)),v if a!="cair" else w); pes.append((p,G,v))
    for q,(t,s) in enumerate(LR): hj=m.P("upperleg"+t); p=pes[q][0]; dx=((hj-p)[:,:2]**2).sum(1); top=p[:,2]+np.sqrt(np.maximum((.990*C.L)**2-dx,.0025)); m.h[:,2]-=ease(np.maximum(hj[:,2]-top,0)*(p[:,2]<.2),3,False,True)
    for q,(t,s) in enumerate(LR): k=polo_de(m,pes[q][1]); wj=(w if a=="cair" else soft((j-.45)/.3)); m.perna(t,pes[q][0],pes[q][1],polo_em_volta(polos[q],k,wj,pes[q][0]-m.P("upperleg"+t)),.995)
    m.lo=o.lo
    if a=="levantar":
        from levanta import do_chao
        return do_chao(C,m.amostra([0]))
    return m
