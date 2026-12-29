"""python prova_mov.py <k> <mov,...>: faz, acaba e fecha so estes movimentos, sem gravar; mede tranco, pe, braco e chao"""
import sys; from novo import *; import ajusta,passos; from corpo import Pele,braco_no_corpo; from pes import desliza
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C)
for a in sys.argv[2].split(","):
    m,e=faz(C,a); m=m.copia_tudo(); acaba(S,C,a,m); passos.levanta_ao_mover(S,m)
    if a=="levantar": ajusta.joelho_firme(m,.074,.076)
    passos.levanta_ao_mover(S,m); passos.assenta(S,m); r=[]
    for b in OSSOS:
        if b.startswith("clav"): continue
        R=m.D(b); q=np.einsum("nji,njk->nik",R[:-1],R[1:]); x=ang(q[1:],q[:-1]); i=int(x.argmax()); r.append((round(float(x[i])),b,i+1))
    if len(sys.argv)>3: [print("  ",i,"pe.r",m.P("foot.r")[i].round(3),"joelho.r",m.P("lowerleg.r")[i].round(3),"cima",m.D("foot.r")[i][:,2].round(2)) for i in range(48,68)]
    r.sort(reverse=True); P=desliza(S,m); z=S.malha(m,np.arange(S.tronco.size)[::2])[0][...,2].min(1); print(k,a,"tranco",r[:3],"pes",*(f"{t} {P[t][0].sum()*100:.1f} cm (max {P[t][0].max()*100:.1f} q{int(P[t][0].argmax())})" for t,_ in LR),"braco",[round(d.max()*1000) for _,d,_,_ in braco_no_corpo(S,m,2).values()],"chao",(z.min()*1000).round(),"q",int(z.argmin()))
