"""A lamina corre dentro da bainha? Por quadro, enquanto a ponta esta la dentro: angulo entre as duas e quanto a lamina sai do eixo na boca (cm). python confere_bainha.py <k>"""
import sys; from novo import *; import guarda,instantes; from corpo import gravado
k=sys.argv[1]; C=Corpo(k); N=np.load(T+f"nv_{k}.npz"); C.pulso=C.le("sacar",True).E["hand.r"][10]; pg=guarda.pega(C); K=guarda.COSTAS[k]
for a in("sacar","guardar","escudo_sacar","escudo_guardar","adaga_sacar","adaga_guardar","montante_sacar","montante_guardar","cajado_sacar","cajado_guardar"):
    if a+"|hips" not in N.files: continue
    m=gravado(C,N,a); s=np.arange(m.n)/FPS; ad=a.startswith("adaga"); big=a[:3] in("mon","caj"); ti,po=instantes.de(a.split("_")[0]); osso="chest" if big else "hips"; D=m.D(osso); O=m.P(osso); Dh=m.D("hand.r"); p=m.palma(".r")+ap(Dh,m.slot); lam=ap(Dh@pg,np.array([0,1. if ad else -1.,0]))
    if a+"|handslot.r" in N.files: RS=C.rest[C.I["handslot.r"]][:3,:3]; lam=ap(Dh,ap(RS@q2(N[a+"|handslot.r"].astype(float))@RS.T,np.array([0,1. if ad else -1.,0])))
    if big: way=nz(np.array(K["gw"] if a[0]=="m" else K["sw"])); base=np.array(K["ga"] if a[0]=="m" else K["sa"])-way*.008-C.R["chest"]
    else:
        r="adaga_sacar" if ad else "sacar"; x=gravado(C,N,r); f=10; H=x.D("hips")[f]; way=H.T@x.D("hand.r")[f]@pg@np.array([0,1. if ad else -1.,0]); base=H.T@(x.palma(".r")[f]-x.h[f])
    lp=ap(tr(D),p-O)-base; ll=ap(tr(D),lam); ponta,boca=(.875,.56) if a[0]=="m" else (.29,.075) if ad else (.554,.08) if a[0]!="c" else (0,0); fora=-(lp@way); dentro=(ponta-fora>boca) if a[0]!="c" else np.zeros(m.n,bool); j_=int(round((ti if "sacar" in a else po)*FPS)); v_=dentro.copy(); dentro[:]=False
    for j in (range(j_,m.n) if "sacar" in a else range(j_,-1,-1)):
        if not v_[j]: break
        dentro[j]=True
    pass
    an=np.degrees(np.arccos(np.clip(ll@way,-1,1))); q=(boca-lp@way)/np.maximum(ll@way,.2); desv=np.linalg.norm(lp+ll*q[:,None]-way*boca,axis=1); i=int(round((ti if "sacar" in a else po)*FPS)); print("BAINHA",k,f"{a:17s} na troca: {np.linalg.norm(lp[i])*100:.1f} cm {an[i]:.1f} graus;",f"dentro {dentro.sum()} quadros, pior {desv[dentro].max()*100:.1f} cm {an[dentro].max():.1f} graus" if dentro.any() else "", "sai no quadro",(np.where(dentro)[0][[0,-1]].tolist() if dentro.any() else ""))
    if "-v" in sys.argv: print([(j,round(float(an[j])),round(float(desv[j]*100),1),round(float(fora[j]*100))) for j in range(0,m.n,3)])
