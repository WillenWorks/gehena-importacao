"""python pe_tras.py <k>: altura da sola dos dois pes nos golpes, antes e agora; acusa pe no ar que antes pisava e golpe com os dois pes no ar"""
import sys; from novo import *; from corpo import Pele,gravado
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); A=np.load(f"antes_do_ajuste_4/nv_{k}.npz"); N=np.load(T+f"nv_{k}.npz"); n_=0; P_=np.load(T+f"pre_{k}.npz"); import passos; from pes import desliza; VIVO=len(sys.argv)>2
def lo(m): return np.stack([S.malha(m,np.where(S.pe[t])[0][::3])[0][...,2].min(1) for t,_ in LR],1)*100
for a in C.nomes:
    if CHAO(a) or a.endswith(("andar","correr","_armado")) or a+"|hips" not in N.files or len(N[a+"|hips"])>200: continue
    g=gravado(C,P_ if VIVO else N,a); h0=g.h.copy()
    if VIVO: passos.planta(S,g)
    x,y=lo(gravado(C,A,a)),lo(g); r=[]; D=desliza(S,g)
    if VIVO and (h0-g.h)[:,2].max()>.01: r.append(f"quadril desce {(h0-g.h)[:,2].max()*100:.1f} cm")
    if max(D[t][0].sum() for t,_ in LR)>.015: r.append(f"desliza {max(D[t][0].sum() for t,_ in LR)*100:.1f} cm")
    for i,t in enumerate("lr"):
        q=np.where((x[:,i]<1.2)&(y[:,i]>2.0))[0]
        if len(q): r.append(f"{t} no ar em {q.min()}..{q.max()} ({len(q)}q, {y[q,i].max():.1f} cm)")
    r=[x_ for x_ in r if 'no ar em' not in x_]; d=np.where(y.min(1)>1.5)[0]; d0=np.where(x.min(1)>1.5)[0]
    if len(d)>len(d0)+1: r.append(f"DOIS NO AR {d.min()}..{d.max()} ({len(d)}; antes {len(d0)})")
    if a in("aprendiz_estocada","machado_fenda"): r.append(f"sola r {y[::5,1].round(1)}")
    if r: n_+=1; print(k,a,"; ".join(r))
print(k,n_)
