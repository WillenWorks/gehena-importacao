"""Pe plantado nao desliza: gira na ponta, no mesmo lugar. Quando tem de mudar de lugar, sai do chao e da um passo. Usado por ajusta/novo.py, medido por pes.py."""
from novo_base import *
from chao import joelho_de
def sola(S,m,t):
    ix=np.where(S.pe[t])[0][::3]; return S.malha(m,ix)[0]
def _planos(b,peso,mult):
    """Divide o caminho do pe em lugares parados (programacao dinamica): poucos lugares, cada um perto de onde o pe estava."""
    n=len(b); W=np.r_[0,np.cumsum(peso)]; B=np.vstack([[0,0],np.cumsum(b*peso[:,None],0)]); Q=np.r_[0,np.cumsum((b**2).sum(1)*peso)]
    def custo(i,j): w=W[j]-W[i]; s=B[j]-B[i]; return Q[j]-Q[i]-(s@s)/max(w,1e-9)
    best=np.full(n+1,1e9); best[0]=0; de=np.zeros(n+1,int)
    for j in range(1,n+1):
        for i in range(0,j):
            if j-i<7 and not(i==0 and j==n): continue
            c=best[i]+custo(i,j)+mult
            if c<best[j]: best[j]=c; de[j]=i
    r=[]; j=n
    while j>0: r.append((de[j],j)); j=de[j]
    return r[::-1]
def _alcanca(m,pes):      # a perna nao chega: o quadril desce o que falta
    f=np.zeros(m.n)
    for i,(t,_) in enumerate(LR): hj=m.P("upperleg"+t); dx=((hj-pes[i])[:,:2]**2).sum(1); top=pes[i][:,2]+np.sqrt(np.maximum((.994*m.C.L)**2-dx,.02)); f=np.maximum(f,hj[:,2]-top)
    f=np.maximum(f,0)
    if f.max()>.0005: m.h[:,2]-=np.minimum(ease(f,3,False,True),.10)
def calcanhar(m,pes,gs,maximo=42.):
    """O corpo avanca e a perna de tras estica: o calcanhar sobe, com a ponta do pe no mesmo lugar."""
    for i,(t,_) in enumerate(LR):
        falta=np.maximum(np.linalg.norm(m.P("upperleg"+t)-pes[i],axis=1)-.972*m.C.L,0)
        if falta.max()<.002: continue
        off=m.C.R["toes"+t]-m.C.R["foot"+t]; g=np.minimum(np.degrees(np.arcsin(np.clip(falta*1.25/np.linalg.norm(off),0,.9))),maximo); j=np.arange(-3,4); g=ease(np.maximum.reduce([np.roll(g,x) for x in j]),2.5,False,True)*soft(np.arange(m.n)/4)*soft((m.n-1-np.arange(m.n))/4); R=rot("X",g); G2=gs[i]@R; pes[i]=pes[i]+ap(gs[i],off)-ap(G2,off); gs[i]=G2; m.E["toes"+t]=tr(R)@m.E["toes"+t]
def planta(S,m,sobe=.034):
    """Golpes e gestos em pe."""
    n=m.n; C=m.C; f=np.arange(n)
    if n<16: return
    pes=[None,None]; gs=[None,None]; ks=[None,None]; mudou=False; LO=[sola(S,m,t)[...,2].min(1) for t,_ in LR]; ocupa=[lo_>.011 for lo_ in LO]      # ocupa: quando cada pe esta no ar
    ordem=sorted((0,1),key=lambda i:-ocupa[i].sum())
    for lado in ordem:      # primeiro o que ja da o passo; o outro espera ele pisar
        t=LR[lado][0]; outro=ocupa[1-lado]; outro=outro|np.roll(outro,1)|np.roll(outro,-1); meu=np.zeros(n,bool)
        P,G=m.P("foot"+t).copy(),m.D("foot"+t).copy(); k=np.array([joelho_de(m,t,i) for i in range(n)]); off=C.R["toes"+t]-C.R["foot"+t]; b=P+ap(G,off); lo=LO[lado]; no=lo<.012; peso=np.where(no,1.,.04)
        seg=_planos(b[:,:2],peso,.0035); lug=[]
        i=0      # lugar em que o pe nem chega a pisar nao e lugar: faz parte do passo
        while len(seg)>1 and i<len(seg):
            if no[seg[i][0]:seg[i][1]].sum()<4 and 0<i<len(seg)-1: x=(seg[i][0]+seg[i][1])//2; seg[i-1]=(seg[i-1][0],x); seg[i+1]=(x,seg[i+1][1]); del seg[i]
            else: i+=1
        for a,z in seg: w=peso[a:z]; lug.append((b[a:z,:2]*w[:,None]).sum(0)/w.sum())
        lug[0]=b[0,:2]; lug[-1]=b[-1,:2] if len(seg)>1 else b[0,:2]
        if max(np.linalg.norm(x-lug[0]) for x in lug)<.235 and np.linalg.norm(b[-1,:2]-b[0,:2])<.02 and lo.max()<.075 and not outro.all() and lado==ordem[1]:      # so se arrastava e voltava: fica plantado
            nb=b.copy(); nb[:,:2]=b[0,:2]+(b[-1,:2]-b[0,:2])*soft(f/(n-1))[:,None]; nb[:,2]-=np.maximum(lo-lo[0],0); pes[lado]=nb-ap(G,off); gs[lado]=G; ks[lado]=k; mudou=True; ocupa[lado]=np.zeros(n,bool); continue
        # lugares quase iguais viram um so
        i=1
        while i<len(seg):
            if np.linalg.norm(lug[i]-lug[i-1])<.035:
                if i==len(seg)-1 and i-1>0: lug[i-1]=lug[i]
                seg[i-1]=(seg[i-1][0],seg[i][1]); fim=lug[i]; del seg[i],lug[i]
                if len(seg)==1: lug[0]=b[0,:2]
            else: i+=1
        c=np.broadcast_to(lug[0],(n,2)).copy(); alt=np.zeros(n)
        for i in range(1,len(seg)):
            q=seg[i][0]; d=np.linalg.norm(lug[i]-lug[i-1]); meio=max(4.,min(4+d*22,9.)); a,z=q-meio,q+meio
            ar=np.where(~no)[0]; proprio=False; baixo=False
            if len(ar):      # o tempo no ar do passo original, inteiro
                x=ar[abs(ar-q).argmin()]; l=r=x
                while l-1>=0 and not no[l-1]: l-=1
                while r+1<n and not no[r+1]: r+=1
                if abs(x-q)<=10: proprio=True; junto=r-l>4 and outro[l:r+1].any(); a,z=(l-1,r+1) if junto else (min(a,l-1),max(z,r+1))
            if not proprio and outro[int(max(a,0)):int(min(z,n-1))+1].any():      # um pe de cada vez: espera o outro pisar
                for d_ in sorted(range(-16,25),key=lambda v:abs(v)-(.5 if v>0 else 0)):
                    a1,z1=int(a+d_),int(z+d_)
                    if a1<1 or z1>n-2 or outro[a1:z1+1].any() or (i>1 and a1<=fim_): continue
                    a,z=a+d_,z+d_; break
                else: baixo=True
            else: a=max(a,seg[i-1][0]+(0 if i==1 else (seg[i-1][1]-seg[i-1][0])/2)); z=min(z,seg[i][1]-(1 if i==len(seg)-1 else (seg[i][1]-seg[i][0])/2))
            u=np.clip((f-a)/max(z-a,1),0,1)
            c+=(lug[i]-lug[i-1])*soft(np.clip((u-.10)/.80,0,1))[:,None]; fim_=z; alt=np.maximum(alt,(.010 if baixo else min(.014+d*.16,sobe))*soft(np.clip(u/.45,0,1))*soft(np.clip((1-u)/.45,0,1)))
        # o que sobra entre o fim do caminho antigo e o novo lugar nas pontas e zero por construcao
        nb=b.copy(); nb[:,:2]=c; nb[:,2]+=np.maximum(alt-np.maximum(lo,0),0)*(alt>.001); novo=nb-ap(G,off); mudou|=abs(novo-P).max()>.002; pes[lado]=novo; gs[lado]=G; ks[lado]=k; ocupa[lado]=(alt>.004)|((lo>.011)&(alt>.001))
    if not mudou: return
    calcanhar(m,pes,gs); _alcanca(m,pes)
    for i,(t,_) in enumerate(LR): m.perna(t,pes[i],gs[i],ks[i],.998)
def levanta_ao_mover(S,m,folga=.016):
    """No chao (sentar, erguer, cair): pe que anda passa um dedo acima do chao em vez de arrastar."""
    n=m.n
    for r in range(3):
        fez=False; pes=[]
        for t,_ in LR:
            P,G=m.P("foot"+t).copy(),m.D("foot"+t).copy(); k=np.array([joelho_de(m,t,i) for i in range(n)]); V=sola(S,m,t); z=V[...,2]; lo=z.min(1); v=np.zeros(n)
            for i in range(n-1):
                c=z[i]<lo[i]+.012; x=np.linalg.norm(V[i+1,c,:2]-V[i,c,:2],axis=1).min(); v[i]=max(v[i],x); v[i+1]=max(v[i+1],x)
            q=soft((v-.0008)/.0016); f=np.maximum(folga*q-np.maximum(lo,0),0)
            if f.max()>.002: fez=True; e=ease(np.maximum.reduce([np.roll(f,s) for s in(-2,-1,0,1,2)]),1.6,False,True); e=e*soft(np.arange(n)/5)*soft((n-1-np.arange(n))/5); P[:,2]+=e
            pes.append((P,G,k))
        if not fez: break
        _alcanca(m,[p[0] for p in pes])
        for i,(t,_) in enumerate(LR): m.perna(t,*pes[i],.998)
def finca(m,lim=.035):
    """Ciclo parado (sentado, conjurando): a respiracao mexe o corpo, nao os pes."""
    for t,_ in LR:
        P,G=m.P("foot"+t).copy(),m.D("foot"+t).copy(); d=np.linalg.norm(P-P[:1],axis=1).max()
        if .0015<d<lim: k=np.array([joelho_de(m,t,i) for i in range(m.n)]); m.perna(t,np.broadcast_to(P[:1],P.shape).copy(),np.broadcast_to(G[:1],G.shape).copy(),k,.998)
def assenta(S,m,deixa=.004):
    """O que ainda passa do chao (menos de dois dedos): o corpo todo sobe esse tanto, macio. As pontas nao mudam."""
    n=m.n; z=S.malha(m,np.arange(S.tronco.size)[::2])[0][...,2].min(1); f=np.maximum(-z-deixa,0); f=np.maximum.reduce([np.roll(f,s) for s in(-2,-1,0,1,2)])
    if f.max()>.001: i=np.arange(n); m.h[:,2]+=np.minimum(ease(f,2.5,False,True),.02)*soft(i/6)*soft((n-1-i)/6)
