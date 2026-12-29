"""Quanto pe, canela, mao e cabeca entram no chao nos movimentos de sentar, levantar e cair: soma em chao_<k>.npz. python mede_chao.py <k> <medida.npz>"""
import numpy as np,sys,os
k,f=sys.argv[1:]; N=np.load(f); F=f"chao_{k}.npz"; O=dict(np.load(F)) if os.path.exists(F) else {}; pior={}
for c in N.files:
    a=c[3:]
    if not c.startswith("lo_") or not(a.startswith(("sentar_","sentado_","erguer_")) or a in("cair","levantar")): continue
    l=N[c].astype(float); d=lambda i,folga=.003:np.maximum(-l[:,i]-folga,0); e={"pe.l":d(0),"pe.r":d(1),"canela":d(4),"mao":d(5)}; outros=l[:,[0,1,2,4,5]].min(1); e["cabeca"]=np.where(l[:,3]<outros-.004,d(3,.004),0); pior[a]=round(l[:,3].min()*1000)
    for q,v in e.items(): g=O.get(f"{a}|{q}"); O[f"{a}|{q}"]=v+(g if g is not None and len(g)==len(v) else 0)
np.savez(F,**O); print(k,"abaixo do chao, mm:",dict(sorted(pior.items(),key=lambda x:x[1])[:9]))
