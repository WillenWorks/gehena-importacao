"""Em cada movimento de chao: quanto a altura do pe mudou em cada etapa de acaba()"""
import sys; from novo import *; import novo,ajusta; from corpo import Pele
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); reg=[]
def pega(nome):
    f=getattr(ajusta,nome)
    def g(*a,**kw):
        m=next(x for x in a if isinstance(x,Mov)); z0=[m.P("foot"+t)[:,2].copy() for t,_ in LR]; r=f(*a,**kw)
        for i,(t,_) in enumerate(LR): d=m.P("foot"+t)[:,2]-z0[i]; q=int(abs(d).argmax()); reg.append((abs(d[q]),nome,t,q,d[q]))
        return r
    setattr(ajusta,nome,g)
for n in("nivela","bacia","tornozelos","joelho_firme","piso","afasta","desvia"): pega(n)
for a in sys.argv[2].split(","):
    reg.clear(); m,e=faz(C,a); m=m.copia_tudo(); acaba(S,C,a,m); print(k,a,*[f"{n}{t} q{q} {d*100:+.0f}cm" for v,n,t,q,d in sorted(reg,reverse=True)[:6]])
    for t,_ in LR: P=m.P("foot"+t)[:,2]; print("   altura do pe",t,"maior",P.max().round(2),"q",int(P.argmax()))
