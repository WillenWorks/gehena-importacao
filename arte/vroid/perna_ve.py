import sys; from novo import *; from corpo import gravado
k="m"; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]
for f in(f"antes_do_ajuste_4/nv_{k}.npz",T+f"nv_{k}.npz"):
    m=gravado(C,np.load(f),"machado_fenda"); H,F,K=m.P("upperleg.l"),m.P("foot.l"),m.P("lowerleg.l"); a=np.degrees(np.arccos(np.clip((nz(K-H)*nz(F-K)).sum(1),-1,1)))
    for i in range(8,24): print(i,"dobra",a[i].round(0),"pe",F[i].round(3),"quadril",m.h[i].round(3),"joelho",K[i].round(3))
    print()
