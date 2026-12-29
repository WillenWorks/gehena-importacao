"""python pes.py <k> [regex] [lim cm]: quanto cada pe desliza enquanto esta pisado, medido na sola (pele). Pisado: a parte mais baixa do pe a menos de 8 mm do chao em dois quadros seguidos; desliza: o quanto o ponto de contato anda."""
import sys; from novo import *; from corpo import Pele,gravado
def desliza(S,m,passo=1):
    r={}
    for t,_ in LR:
        ix=np.where(S.pe[t])[0][::3]; V=S.malha(m,ix)[0]; z=V[...,2]; lo=z.min(1); a=np.zeros(m.n)
        for i in range(m.n-1):
            c=(z[i]<.010)&(z[i+1]<.010)
            if c.sum()>=2: a[i+1]=np.linalg.norm(V[i+1,c,:2]-V[i,c,:2],axis=1).min()
        r[t]=(a,lo)
    return r
if __name__=="__main__":
    k=sys.argv[1]; rx=sys.argv[2] if len(sys.argv)>2 else "."; lim=float(sys.argv[3]) if len(sys.argv)>3 else 2.; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); N=np.load(T+f"nv_{k}.npz"); L=[]
    for a in C.nomes:
        if not re.search(rx,a) or a+"|hips" not in N.files or a.endswith(("andar","correr","andar_armado","correr_armado")): continue
        m=gravado(C,N,a); R=desliza(S,m); 
        for t in(".l",".r"): x=R[t][0]*100; L.append((x.sum(),a,t,m.n,x.max(),np.where(x>.15)[0]))
    L.sort(key=lambda x:-x[0]); print(k,"deslizam mais de",lim,"cm:",sum(x[0]>lim for x in L))
    for s,a,t,n,mx,q in L:
        if s>lim: print(f"  {a:24s}{t} {s:5.1f} cm, max {mx:.1f} cm/quadro, {n} quadros, desliza em {q.min() if len(q) else '-'}..{q.max() if len(q) else '-'} ({len(q)})")
