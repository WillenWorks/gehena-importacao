"""python ajoelha.py <k> <mov> <lado> <q0> <q1>: altura da sola e da canela, crua e em cada etapa"""
import sys; from novo import *; import ajusta,passos; from corpo import Pele,gravado
k,a,t=sys.argv[1],sys.argv[2],"."+sys.argv[3]; q=np.arange(int(sys.argv[4]),int(sys.argv[5]),5); C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C)
def diz(n,m): s=m.amostra(q); z=lambda g:(S.malha(s,np.where(g)[0])[0][...,2].min(1)*100).round(0); print(f"{n:9s} sola",z(S.pe[t]),"canela",z(S.canela[t]),"tornozelo",(s.P("foot"+t)[:,2]*100).round(0))
print(a,q); diz("antes",gravado(C,np.load(f"antes_do_ajuste_4/nv_{k}.npz"),a)); m,e=faz(C,a); m=m.copia_tudo(); diz("crua",m); ajusta.pescoco(m); ajusta.bacia(m); diz("bacia",m); ajusta.nivela(S,m); diz("nivela",m); ajusta.joelho_firme(m); diz("joelho",m); ajusta.tornozelos(m); diz("tornoz",m); ajusta.piso(S,m); diz("piso",m)
