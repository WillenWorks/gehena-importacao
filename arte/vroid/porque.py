import sys; from novo import *; from corpo import Pele,gravado; import passos
k="m"; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); P=np.load(T+f"pre_{k}.npz")
for a in "aprendiz_talho martelo_marreta mateira_bote mateira_lasca montante_talho escudo_investida martelo_sobe faca_abre".split():
    m=gravado(C,P,a); print(a,m.n)
    for t,_ in LR:
        lo=passos.sola(S,m,t)[...,2].min(1); b=m.P("foot"+t)+ap(m.D("foot"+t),C.R["toes"+t]-C.R["foot"+t]); d=np.linalg.norm(b[:,:2]-b[0,:2],axis=1); air=np.where(lo>.012)[0]; print("  ",t,"anda ate",d.max().round(2),"termina a",d[-1].round(3),"sobe ate",lo.max().round(3),"no ar",(len(air),(air.min(),air.max()) if len(air) else ""),"distancia cada 5q",d[::5].round(2))
