import sys; from novo import *; import ajusta; from corpo import Pele
k,a,t=sys.argv[1],sys.argv[2],"."+sys.argv[3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); m,e=faz(C,a); m=m.copia_tudo()
def diz(m,q):
    s=m.amostra(np.array([q])); z=lambda g:S.malha(s,np.where(g)[0])[0][0][:,2].min(); G=s.D("foot"+t)[0]; print(q,"sola",z(S.pe[t]).round(3),"canela",z(S.canela[t]).round(3),"tornozelo",s.P("foot"+t)[0].round(2),"ponta para",(G@[0,-1,0]).round(2),"cima",(G@[0,0,1]).round(2),"joelho",s.P("lowerleg"+t)[0].round(2))
for q in range(int(sys.argv[4]),int(sys.argv[5]),3): diz(m,q)
