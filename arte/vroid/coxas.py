import sys; from novo import *; from corpo import gravado
C=Corpo("m"); N=np.load(T+"nv_m.npz")
for a in("erguer_espadachim","levantar"):
    m=gravado(C,N,a)
    for t in(".l",".r"): v=ang(m.D("upperleg"+t)[1:],m.D("upperleg"+t)[:-1]); i=int(v.argmax()); print(a,t,"q",i,[round(float(x)) for x in v[max(0,i-7):i+8]]); 
    i0=max(0,i-8)
    for q in range(6,76,6): print("  ",q,"quadril",m.h[q].round(2).tolist(),*(f"{t} joelho {m.P('lowerleg'+t)[q].round(2).tolist()} pe {m.P('foot'+t)[q].round(2).tolist()}" for t in(".l",".r")))
