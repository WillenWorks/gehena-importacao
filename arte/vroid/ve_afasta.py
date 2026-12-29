import sys; from novo import *; import ajusta; from corpo import Pele,braco_no_corpo
k,a=sys.argv[1:3]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; S=Pele(C); m,_=faz(C,a); m=m.copia_tudo(); ajusta.pescoco(m)
def v(n):
    R=braco_no_corpo(S,m,2); print(f"{n:10s}"," ".join(f"{t} {R[t][1].max()*1000:.0f}mm q{R[t][0][R[t][1].max(1).argmax()]}" for t in(".l",".r"))," serie .l",(R['.l'][1].max(1)[:14]*1000).round().astype(int).tolist())
v("cru"); ajusta.bacia(m); v("bacia"); ajusta.tornozelos(m); ajusta.punhos(m); v("punhos")
for i in range(7): ajusta.afasta(S,m,False,rodadas=1); v(f"afasta{i}")
ajusta.piso(S,m); v("piso"); ajusta.punhos(m); v("punhos")
import time; t0=time.time(); ajusta.desvia(S,m); v('desvia'); print('tempo',round(time.time()-t0,1)); ajusta.punhos(m); ajusta.piso(S,m,2); v('fim')
