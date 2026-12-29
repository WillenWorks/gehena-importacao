"""python sonda_chao.py <k> <mov>: que parte passa mais do chao, por quadro"""
import sys; from novo import *; from corpo import Pele,gravado
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][10]; S=Pele(C); N=np.load(T+f"nv_{k}.npz")
for a in sys.argv[2:]:
    m=gravado(C,N,a); V=S.malha(m,np.arange(S.tronco.size)[::2])[0][...,2]; J=[b for b in OSSOS]; P=np.stack([m.P(b) for b in J],1)
    for i in np.where(V.min(1)<-.008)[0][::2]: v=S.malha(m.amostra(np.array([i])),np.arange(S.tronco.size)[::2])[0][0]; j=v[:,2].argmin(); print(k,a,f"q{i} {v[j,2]*1000:.0f} mm perto de",J[np.linalg.norm(P[i]-v[j],axis=1).argmin()])
