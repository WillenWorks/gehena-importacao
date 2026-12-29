"""Levantar de onde esta: apoia a mao ou o joelho, joga o peso sobre os pes e empurra. Nenhum e o sentar de tras para a frente. Usado por chao.py.
Tempos em segundos; metros; frente -Y. Os pes acabam onde o parado os quer, sem voltar atras."""
from novo_base import *
Z=lambda *v:np.array(v,float)
def E3(x=0,y=0,z=0): return eu(("X",x),("Y",y),("Z",z))
def mao_chao(sg,vira,incl=16): return eu(("Y",sg*incl),("Z",vira))      # palma no chao; vira: para onde os dedos apontam
def quadro_mao(s,u):
    x=nz(u*np.array([1,1,.9])); y=nz(np.cross(np.broadcast_to(Z(0,0,1),x.shape),x)); z=np.cross(x,y); M=np.stack([x,y,z],-1); return M if s>0 else M@np.diag([-1.,-1.,1.])
def monta(C,ini,seg,q,corpo,pes,maos,solta,polo_joelho={},dedos={}):
    """ini: a pose de onde sai (um quadro). q: quadril (t,(x,y,z)). corpo: (t,hips,spine,chest,head) com (x,y,z) de cada giro. pes[lado]: (t,pos,giro,joelho). maos[lado]: (t0,t1,'chao',pos,vira) ou (t0,t1,'coxa',lado,quanto) ou (t0,t1,'solta')."""
    from novo import parado
    n=int(round(seg*FPS))+1; t=np.arange(n)/FPS; A=ini; B=parado(C).amostra([0]); um=lambda R:np.broadcast_to(R,(n,3,3))
    m=Mov(C,{b:giros([0,seg],[A.E[b][0],B.E[b][0]],t) for b in OSSOS},curva([0]+[x[0] for x in q]+[seg],[A.h[0]]+[Z(*x[1]) for x in q]+[B.h[0]],t)); ts=[0]+[x[0] for x in corpo]+[seg]
    for i,b in enumerate(("hips","spine","chest","head")): m.E[b]=giros(ts,[A.E[b][0]]+[E3(*x[1+i]) for x in corpo]+[B.E[b][0]],t)
    F=[]
    for s,sg in LR:
        from chao import joelho_de
        pB,gB=B.P("foot"+s)[0],B.D("foot"+s)[0]; ks=[(0,A.P("foot"+s)[0],A.D("foot"+s)[0],joelho_de(A,s,0))]; 
        for x in pes[s]: ks.append((x[0],pB if x[1] is None else Z(*x[1]),gB if x[2] is None else x[2],nz(Z(sg*.12,-1,.35)) if len(x)<4 else nz(Z(*x[3]))))
        ks.append((seg,pB,gB,joelho_de(B,s,0))); tt=[k[0] for k in ks]; F.append((curva(tt,[k[1] for k in ks],t),giros(tt,[k[2] for k in ks],t),nz(curva(tt,[k[3] for k in ks],t))))
        dk=dedos.get(s); m.E["toes"+s]=giros([0]+[x[0] for x in (dk or [])]+[seg],[A.E["toes"+s][0]]+[E3(x[1]) for x in (dk or [])]+[B.E["toes"+s][0]],t)
    for i,(s,_) in enumerate(LR): hj=m.P("upperleg"+s); p=F[i][0]; dx=((hj-p)[:,:2]**2).sum(1); top=p[:,2]+np.sqrt(np.maximum((.992*C.L)**2-dx,.0025)); m.h[:,2]-=ease(np.maximum(hj[:,2]-top,0),2,False,True)
    tras=np.zeros(n); alto_=np.zeros(n); D=.300*C.L      # a perna nao dobra mais que isto: com o pe ja recolhido, o quadril espera atras dele (e um pouco acima) ate subir
    for i,(s,_) in enumerate(LR): hj=m.P("upperleg"+s); d=hj-F[i][0]; frente=d[:,1]>-.03; falta=np.maximum(D**2-d[:,0]**2-d[:,2]**2,0); b=np.where(frente,np.maximum(np.sqrt(falta)-d[:,1],0),0); b1=np.minimum(b,.13); r=np.maximum(D**2-d[:,0]**2-(d[:,1]+b1)**2,0); tras=np.maximum(tras,b1); alto_=np.maximum(alto_,np.maximum(np.sqrt(r)-d[:,2],0)*(np.linalg.norm(d,axis=1)<D))
    pico=lambda v:ease(np.maximum.reduce([np.roll(v,j) for j in range(-4,5)]),4,False,True)*soft(np.arange(n)/10)*soft((n-1-np.arange(n))/10)
    m.h[:,1]+=pico(tras); m.h[:,2]+=np.minimum(pico(alto_),.12)
    for i,(s,_) in enumerate(LR): m.perna(s,*F[i],.998)
    for s,sg in LR:      # os bracos soltos vao do jeito de sentado ao parado; por cima, cada apoio
        a,b=solta[s]; u=soft((t-a)/(b-a))
        for x in BRACO: m.E[x+s]=mix(um(A.E[x+s][0]),um(B.E[x+s][0]),u)
        W=np.broadcast_to(A.P("wrist"+s)[0],(n,3)).copy(); G=um(A.D("wrist"+s)[0]).copy(); w=np.ones(n); Hq=um(A.E["hand"+s][0]); S0=A.P("upperarm"+s)[0]; pol=np.broadcast_to(nz(A.P("lowerarm"+s)[0]-(S0+A.P("wrist"+s)[0])/2),(n,3)).copy(); hnd=m.E["hand"+s].copy(); hw=np.zeros(n)
        for x in maos[s]:
            u=soft((t-x[0])/(x[1]-x[0])); arc=np.sin(np.pi*np.clip((t-x[0])/(x[1]-x[0]),0,1))**2
            if x[2]=="solta": w=w*(1-u); hw=hw*(1-u); continue
            if x[2]=="chao": P=np.broadcast_to(Z(*x[3]),(n,3)); R=um(mao_chao(sg,x[4])); po=Z(sg*.75,.60,.10); alto=.13 if A.P("wrist"+s)[0][2]>.17 else .05      # do colo ao chao, por cima da coxa
            else: o=x[3]; h,k=m.P("upperleg"+o),m.P("lowerleg"+o); v=nz(k-h); R=quadro_mao(sg,v); P=h+(k-h)*x[4]+np.array([sg*.012 if o==s else sg*.028,0,.066])-ap(R,Z(sg*.060,0,0)); po=Z(sg*.80,.30,-.45) if o==s else Z(sg*.95,-.05,.15); alto=.03
            W=W*(1-u[:,None])+P*u[:,None]; W[:,2]+=alto*arc; G=mix(G,R,u); pol=nz(pol*(1-u[:,None])+po*u[:,None]); hnd=mix(hnd,um(eu(("Y",sg*6))),u); hw=np.maximum(hw,u)
        m.E["hand"+s]=mix(m.E["hand"+s],hnd,hw); m.braco(s,W,G,pol,w)
    m.lo=np.zeros((n,6)); return m
def balanca(m,s,t0,q=1.):
    """O braco solto acompanha a subida e assenta um tempo depois."""
    t=np.arange(m.n)/FPS-t0; g=1 if s==".l" else -1; y=np.where(t>0,np.exp(-4.2*np.maximum(t,0))*np.sin(TAU*1.35*np.maximum(t,0)),0)*(1-soft((np.arange(m.n)/FPS-(m.n-1)/FPS+.18)/.18)); m.E["upperarm"+s]=rot("X",-13*q*y)@rot("Y",-g*5*q*abs(y))@m.E["upperarm"+s]; m.E["lowerarm"+s]=m.E["lowerarm"+s]@rot("Z",-g*10*q*np.maximum(y,0))
PONTA=eu(("X",70))
def ergue(C,cl,ini):
    zp=.168 if C.F else .186; zf=C.R["foot.l"][2]; q=.97 if C.F else 1.
    if cl=="aprendiz":      # empurra o chao com as duas maos, puxa os pes, fica de cocoras e sobe com a mao no joelho
        m=monta(C,ini,1.45,[(.14,(0,.092,.128)),(.44,(0,.13,.21)),(.70,(-.015,.115,.365)),(.86,(-.02,.075,.50)),(1.12,(-.035,.02,.83))],
          [(.14,(-12,0,0),(6,0,0),(7,0,0),(6,0,0)),(.44,(-2,0,-3),(14,0,-3),(12,0,-3),(-6,0,0)),(.70,(17,0,-5),(17,0,-4),(16,0,-4),(-20,0,4)),(.86,(23,0,-3),(13,0,-3),(13,0,-3),(-17,0,3)),(1.12,(11,2,2),(5,-1,0),(6,-1,-1),(-4,0,1))],
          {".r":[(.10,ini.P("foot.r")[0],ini.D("foot.r")[0]),(.26,(-.13,-.20,zf+.07),eu(("X",8))),(.42,None,None),(.8,None,None)],".l":[(.18,ini.P("foot.l")[0],ini.D("foot.l")[0]),(.36,(.20,-.32,zf+.09),eu(("X",10),("Z",8))),(.56,None,None),(.9,None,None)]},
          {".r":[(.08,.32,"chao",(-.31,.22,.095),35),(.64,.88,"coxa",".r",.92),(.94,1.20,"solta")],".l":[(.10,.36,"chao",(.32,.22,.095),-35),(.56,.80,"coxa",".l",.92),(.98,1.24,"solta")]},{".r":(.6,1.15),".l":(.5,1.15)}); balanca(m,".r",.98); balanca(m,".l",1.02,.8)
    elif cl=="espadachim":      # mao no chao, gira por cima da perna dobrada ate ficar com um joelho no chao; empurra o joelho e sobe
        m=monta(C,ini,1.60,[(.16,(.012,.118,.135)),(.42,(.040,.085,.355)),(.54,(.032,.062,.405)),(.70,(.012,.035,.458)),(.84,(-.02,.005,.47)),(1.02,(-.045,-.01,.62)),(1.28,(-.045,.01,.88))],
          [(.16,(-4,5,6),(9,3,3),(8,2,3),(2,0,-4)),(.46,(17,9,10),(15,3,4),(12,2,4),(-12,0,-8)),(.66,(12,4,4),(11,1,2),(10,0,2),(-10,0,-3)),(.84,(17,0,-2),(14,0,-2),(13,0,-2),(-16,0,2)),(1.02,(23,-2,-5),(13,0,-3),(12,0,-3),(-16,0,4)),(1.28,(9,2,2),(3,-1,-1),(4,-1,-1),(-3,0,0))],
          {".r":[(.10,ini.P("foot.r")[0],ini.D("foot.r")[0]),(.24,(-.165,-.22,zf+.03),eu(("X",5),("Z",-10))),(.36,(-.135,-.115,zf),eu(("Z",-8))),(.96,(-.135,-.115,zf),eu(("Z",-8))),(1.10,(-.108,-.03,zf+.04),eu(("X",8),("Z",-6))),(1.24,None,None)],
           ".l":[(.14,ini.P("foot.l")[0],ini.D("foot.l")[0]),(.40,(-.02,-.17,.165),ini.D("foot.l")[0],(.9,-.35,-.25)),(.54,(.035,.19,.195),eu(("X",80),("Z",48)),(.85,-.55,-.25)),(.70,(.105,.36,zp),PONTA,(.16,-1,-.25)),(.88,(.105,.36,zp),PONTA,(.14,-1,-.2)),(1.04,(.11,.24,zf+.085),eu(("X",58)),(.12,-1,.2)),(1.20,(.115,.06,zf+.035),eu(("X",16)),(.12,-1,.3)),(1.32,None,None)]},
          {".l":[(.08,.30,"chao",(.36,.08,.095),-70),(.60,.84,"coxa",".r",.70),(1.02,1.30,"solta")],".r":[(.10,.40,"coxa",".r",.86),(1.06,1.34,"solta")]},{".r":(.7,1.3),".l":(.6,1.25)},dedos={".l":[(.44,-20),(.62,-52),(.88,-52),(1.10,-30),(1.32,0)]}); balanca(m,".r",1.10,.7); balanca(m,".l",1.06)
    elif cl=="mago":      # descruza com calma, uma mao no chao ao lado, junta os pes e sobe reto, as maos nas coxas
        m=monta(C,ini,1.80,[(.22,(-.015,.105,.142)),(.58,(-.055,.115,.22)),(.86,(-.03,.10,.345)),(1.08,(-.02,.065,.50)),(1.42,(-.035,.015,.88))],
          [(.22,(-2,-4,-4),(7,-2,-2),(6,-2,-2),(3,2,3)),(.58,(1,-5,-7),(12,-2,-4),(10,-2,-4),(-4,3,6)),(.86,(13,-3,-4),(17,-1,-2),(14,-1,-2),(-14,0,3)),(1.08,(18,0,0),(14,0,0),(12,0,0),(-15,0,0)),(1.42,(8,2,2),(3,-1,0),(4,-1,-1),(-3,0,0))],
          {".l":[(.16,ini.P("foot.l")[0],ini.D("foot.l")[0]),(.36,(.06,-.33,zf+.075),eu(("X",18),("Z",12)),(.6,-.7,.6)),(.58,None,None,(.2,-1,.5)),(1.2,None,None)],".r":[(.44,(.03,-.30,.075),ini.D("foot.r")[0]),(.64,(-.10,-.25,zf+.075),eu(("X",16),("Z",-10)),(-.5,-.8,.6)),(.84,None,None,(-.2,-1,.5)),(1.3,None,None)]},
          {".r":[(.10,.42,"chao",(-.36,.08,.095),65),(.84,1.08,"coxa",".r",.80),(1.16,1.48,"solta")],".l":[(.16,.46,"chao",(.35,.09,.095),-65),(.74,.98,"coxa",".l",.80),(1.14,1.46,"solta")]},{".r":(.8,1.4),".l":(.7,1.4)}); balanca(m,".r",1.22,.5); balanca(m,".l",1.20,.5)
    elif cl=="clerigo":      # ergue-se sobre os joelhos, planta um pe, as duas maos no joelho, e sobe
        m=monta(C,ini,1.75,[(.14,(0,.085,.255)),(.40,(0,-.105,.455)),(.58,(.03,-.095,.485)),(.80,(.025,-.055,.470)),(.98,(-.01,-.045,.455)),(1.18,(-.045,-.035,.62)),(1.46,(-.045,.0,.89))],
          [(.14,(13,0,0),(9,0,0),(8,0,0),(-5,0,0)),(.40,(6,0,0),(2,0,0),(2,0,0),(-3,0,0)),(.58,(2,-5,4),(1,3,-1),(2,2,-1),(1,0,0)),(.80,(8,-3,3),(8,1,0),(8,1,0),(-4,0,0)),(.98,(20,0,0),(16,0,0),(13,0,0),(-14,0,0)),(1.18,(26,0,0),(14,0,0),(11,0,0),(-18,0,0)),(1.46,(9,2,2),(3,-1,0),(4,-1,0),(-3,0,0))],
          {".r":[(.40,(-.085,.235,.062),eu(("X",120)),(-.10,-1,-.2)),(.56,(-.125,.12,.23),eu(("X",62)),(-.22,-1,.1)),(.70,(-.12,-.05,zf+.09),eu(("X",12),("Z",-8)),(-.2,-1,.4)),(.82,None,None),(1.3,None,None)],
           ".l":[(.40,(.085,.235,.062),eu(("X",120)),(.10,-1,-.2)),(.72,(.095,.235,zp),PONTA,(.10,-1,-.2)),(1.04,(.095,.235,zp),PONTA,(.10,-1,-.15)),(1.22,(.105,.17,zf+.08),eu(("X",56)),(.1,-1,.2)),(1.38,(.112,.03,zf+.03),eu(("X",12)),(.1,-1,.3)),(1.50,None,None)]},
          {".r":[(.14,.40,"coxa",".r",.50),(.66,.92,"coxa",".r",.84),(1.24,1.52,"solta")],".l":[(.14,.40,"coxa",".l",.50),(.70,.98,"coxa",".r",.66),(1.20,1.48,"solta")]},{".r":(.9,1.5),".l":(.8,1.45)},dedos={".l":[(.40,-10),(.66,-52),(1.04,-52),(1.26,-28),(1.50,0)],".r":[(.40,-6),(.58,0),(.8,0)]}); balanca(m,".r",1.28,.6); balanca(m,".l",1.24,.6)
    else:      # arqueiro: solta os joelhos, rola para a frente, dedos no chao a frente dos pes, e sobe leve
        m=monta(C,ini,1.30,[(.14,(0,.225,.130)),(.42,(-.01,.17,.225)),(.62,(-.015,.115,.36)),(.80,(-.03,.075,.53)),(1.04,(-.04,.015,.87))],
          [(.14,(-9,0,0),(10,0,0),(9,0,0),(4,0,0)),(.42,(3,0,5),(16,0,4),(14,0,4),(-11,0,-4)),(.62,(21,0,7),(19,0,5),(16,0,5),(-26,0,-7)),(.80,(24,0,3),(13,0,2),(11,0,2),(-20,0,-3)),(1.04,(10,2,0),(3,-1,-1),(4,-1,-1),(-4,0,1))],
          {".r":[(.10,ini.P("foot.r")[0],ini.D("foot.r")[0]),(.24,(-.12,-.12,zf+.055),eu(("X",12))),(.38,None,None),(.8,None,None)],".l":[(.20,ini.P("foot.l")[0],ini.D("foot.l")[0]),(.34,(.13,-.17,zf+.055),eu(("X",12))),(.48,None,None),(.85,None,None)]},
          {".r":[(.10,.50,"chao",(-.17,-.36,.115),-62),(.66,1.02,"solta")],".l":[(.08,.38,"chao",(.33,.10,.105),-60),(.50,.72,"coxa",".l",.84),(.84,1.10,"solta")]},{".r":(.6,1.05),".l":(.55,1.05)}); balanca(m,".r",.84,1.1); balanca(m,".l",.90,.9)
    return m
def do_chao(C,ini):
    """Deitado de costas: vira para o lado apoiando o antebraco e a mao, recolhe uma perna, joelho no chao, empurra e sobe."""
    zp=.168 if C.F else .186; zf=C.R["foot.l"][2]; g=ini
    return monta(C,ini,2.10,[(.20,(-.01,.75,.115)),(.52,(-.05,.62,.165)),(.80,(-.075,.42,.325)),(1.02,(-.035,.16,.445)),(1.22,(-.02,.07,.465)),(1.42,(-.04,.03,.60)),(1.74,(-.045,.01,.89))],
      [(.20,(-80,-3,-2),(12,0,-2),(14,0,-4),(22,0,-4)),(.52,(-46,-14,-12),(16,-5,-5),(16,-4,-7),(14,2,4)),(.80,(-8,-20,-20),(17,-6,-5),(15,-3,-5),(-4,6,10)),(1.02,(16,-7,-9),(17,-2,-3),(14,-1,-3),(-14,2,5)),(1.22,(19,0,0),(15,0,0),(13,0,0),(-15,0,0)),(1.42,(25,0,0),(13,0,0),(12,0,0),(-18,0,0)),(1.74,(9,2,2),(3,-1,0),(4,-1,0),(-3,0,0))],
      {".l":[(.26,(.20,.02,zf),eu(("Z",10))),(.62,(.17,.02,zf),eu(("Z",10)),(.25,-1,.6)),(.78,(.15,.0,zf+.04),eu(("X",6),("Z",8)),(.2,-1,.5)),(.92,None,None),(1.6,None,None)],
       ".r":[(.24,(-.25,.26,.08),g.D("foot.r")[0],(-.45,-.6,.7)),(.50,(-.16,.22,.085),eu(("X",20),("Z",45)),(-.8,-.5,.25)),(.76,(-.05,.34,.085),eu(("X",55),("Z",62)),(-.75,-.65,.0)),(1.00,(-.095,.395,zp),PONTA,(-.14,-1,-.25)),(1.28,(-.095,.385,zp),PONTA,(-.12,-1,-.2)),(1.46,(-.09,.26,zf+.088),eu(("X",56)),(-.1,-1,.2)),(1.62,(-.082,.09,zf+.03),eu(("X",14)),(-.1,-1,.3)),(1.76,None,None)]},
      {".r":[(.10,.42,"chao",(-.36,.93,.085),30),(.60,.86,"chao",(-.37,.42,.095),60),(1.04,1.28,"coxa",".l",.68),(1.50,1.82,"solta")],".l":[(.34,.72,"coxa",".l",.80),(1.52,1.84,"solta")]},{".r":(1.1,1.75),".l":(1.0,1.75)},dedos={".r":[(.76,-20),(1.0,-52),(1.28,-52),(1.52,-28),(1.76,0)]})
