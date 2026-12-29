import sys; import novo; from novo import *; import ajusta; from corpo import Pele
k,a=sys.argv[1:3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; S=Pele(C); m,_=faz(C,a); m=m.copia_tudo()
v=lambda n:print(f"{a} {n:10s}",*(f"{t} {ajusta._tranco(m,t).max():.0f}@q{ajusta._tranco(m,t).argmax()}" for t in(".l",".r")))
v("cru"); ajusta.afasta(S,m,False,rodadas=7); v("afasta"); ajusta.desvia(S,m,vezes=2); v("desvia"); ajusta.sem_tranco(m); v("liso"); ajusta.sem_tranco(m,vezes=30); v("liso30")
q=ajusta._tranco(m,".l"); print([round(x) for x in q])
