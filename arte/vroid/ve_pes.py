import sys; import passos; from novo import *; from corpo import Pele,gravado; from pes import desliza; import time
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); N=np.load(T+f"nv_{k}.npz"); CH=lambda a:a.startswith(("sentar_","erguer_")) or a in("cair","levantar")
for a in sys.argv[2].split(","):
    m=gravado(C,N,a); A=desliza(S,m); h0=m.h.copy(); t0=time.time()
    (passos.levanta_ao_mover if CH(a) else passos.planta)(S,m); B=desliza(S,m); print(k,f"{a:20s}",*(f"{t} {A[t][0].sum()*100:5.1f} -> {B[t][0].sum()*100:4.1f} cm, sola min {B[t][1].min()*1000:.0f} mm;" for t in(".l",".r")),f"quadril desce {(h0-m.h)[:,2].max()*100:.1f} cm, {time.time()-t0:.1f}s")
