import sys; from novo import *; from corpo import gravado
k,a=sys.argv[1:3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]
M=[gravado(C,np.load(f),a) for f in(f"antes_do_ajuste_4/nv_{k}.npz",T+f"nv_{k}.npz")]
for i in range(0,M[0].n,int(sys.argv[3])): print(i,*(f"quadril {m.h[i,2]:.2f} pe.l {m.P('foot.l')[i].round(2)} pe.r {m.P('foot.r')[i].round(2)} joelho.r {m.P('lowerleg.r')[i].round(2)} |" for m in M))
