import sys; from novo import *; import ajusta; from corpo import Pele
k,a=sys.argv[1:3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); m,_=faz(C,a); m=m.copia_tudo(); Q=list(range(*map(int,sys.argv[3].split(","))))
def v(n): print(f"{n:8s} quadril z",[round(float(m.h[q,2]),2) for q in Q]," ".join(f"\n      {t} joelho z {[round(float(m.P('lowerleg'+t)[q,2]),2) for q in Q]} pe z {[round(float(m.P('foot'+t)[q,2]),2) for q in Q]}" for t in(".l",".r")))
v("cru"); ajusta.bacia(m); v("bacia"); ajusta.tornozelos(m); v("tornoz"); ajusta.piso(S,m,1); v("piso1"); ajusta.piso(S,m,1); v("piso2")
