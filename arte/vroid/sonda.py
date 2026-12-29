"""python sonda.py <k> <mov>:<lado>:<q0>:<q1> ...: quanto o braco entra, onde e para que lado sairia (eixos do quadril), quadro a quadro"""
import sys; from novo import *; from corpo import Pele,gravado,braco_no_corpo
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); N=np.load(T+f"nv_{k}.npz")
for x in sys.argv[2:]:
    a,t,q0,q1=x.split(":"); m=gravado(C,N,a); fr=np.arange(int(q0),int(q1)+1,max(1,(int(q1)-int(q0))//12)); s=m.amostra(fr); _,d,pu,u=braco_no_corpo(S,s,1,("."+t,))["."+t]; print(k,a,t)
    for i,q in enumerate(fr):
        j=d[i].argmax(); H=s.D("hips")[i]; print(f"  q{q} {d[i].max()*1000:4.0f} mm u{u[i,j]:.2f} para fora {np.round(H.T@pu[i,j],2)} punho no quadril {np.round(H.T@(s.P('wrist.'+t)[i]-s.h[i]),3)}")
