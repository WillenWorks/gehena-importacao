"""python trancos.py <k> <regex> [lim]: que osso, em que quadro, muda de giro de repente"""
import sys; from novo import *; from corpo import gravado
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; N=np.load(f"antes_do_ajuste_4/nv_{k}.npz"); L=float(sys.argv[3]) if len(sys.argv)>3 else 12
for a in C.nomes:
    if not re.search(sys.argv[2],a) or a+"|hips" not in N.files: continue
    m=gravado(C,N,a); r=[]
    for b in OSSOS:
        if b.startswith("clav"): continue
        for nome,R in(("",m.D(b)),("~",m.E[b])):
            q=np.einsum("nji,njk->nik",R[:-1],R[1:]); x=ang(q[1:],q[:-1]); i=int(x.argmax()); 
            if x[i]>L: r.append((float(x[i]),nome+b,i+1,int((x>L).sum())))
    r.sort(reverse=True)
    if r: print(k,a," ".join(f"{b}:{x:.0f}@q{i}({c})" for x,b,i,c in r[:9]))
