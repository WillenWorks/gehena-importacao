"""python pev2.py <k> <mov> <passo> : a pose do pe e do joelho em cada etapa (crua, pre, final)"""
import sys; from novo import *; from corpo import gravado
k,a=sys.argv[1:3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; m,o=faz(C,a); p=gravado(C,np.load(T+f"pre_{k}.npz"),a)
for i in range(20,min(m.n,64),int(sys.argv[3])): print(i,*(f"{nome}: pe.r {x.P('foot.r')[i].round(2)} joelho.r {x.P('lowerleg.r')[i].round(2)} quadril.r {x.P('upperleg.r')[i].round(2)} |" for nome,x in(("crua",m),("pre",p))))
