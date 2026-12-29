"""Procura, no quadro pior, que mudanca de braco livra o cotovelo."""
import sys; from novo import *; import ajusta; from corpo import Pele,gravado,braco_no_corpo
k,a,t,q=sys.argv[1],sys.argv[2],"."+sys.argv[3],int(sys.argv[4]); C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); m=gravado(C,np.load(T+f"nv_{k}.npz"),a); g=1 if t==".l" else -1; s=m.amostra(np.arange(q-3,q+4)); W0,G0,E0,S0=(x.copy() for x in(s.P("wrist"+t),s.D("wrist"+t),s.P("lowerarm"+t),s.P("upperarm"+t))); r=[]
print("cotovelo",E0[3].round(3),"punho",W0[3].round(3),"ombro",S0[3].round(3),"joelho",s.P("lowerleg"+t)[3].round(3),"tornozelo",s.P("foot"+t)[3].round(3))
for v in [(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1)]:
    for sw,sp in((0,0),(0,.08),(0,.25),(.02,0),(.02,.1),(.04,0),(.04,.1),(.07,.05)):
        u=np.array(v,float)*[g,1,1]; u=u/max(np.linalg.norm(u),1); c=s.copia(); ajusta._poe(c,t,g,W0,G0,E0,S0,u*sw,u*sp); d=braco_no_corpo(S,c,1,(t,))[t][1].max(1)*1000; r.append((d.max()+100*sw,d.round(0),v,sw,sp))
r.sort(key=lambda x:x[0]); [print(*x) for x in r[:8]]; print("hoje",*[x for x in r if x[3]==0 and x[4]==0][0])
