import sys,numpy as np; from novo import *
for k in "mf":
    N=np.load(T+f"nv_{k}.npz")
    for a in("sacar","guardar","escudo_sacar","escudo_guardar","cajado_sacar","cajado_guardar","adaga_sacar","montante_sacar"):
        f=N["firme|"+a] if "firme|"+a in N.files else None; q=np.where(f>.5)[0] if f is not None else []
        print(k,a,len(N[a+"|hips"]),"firme",(q.min(),q.max()) if len(q) else "nenhum")
