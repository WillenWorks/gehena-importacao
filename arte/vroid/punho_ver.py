import sys; from novo import *; import guarda; from corpo import gravado
C=Corpo("m"); N=np.load(T+"nv_m.npz"); C.pulso=C.le("sacar",True).E["hand.r"][10]
for a in("cajado_sacar","montante_sacar"):
    m=gravado(C,N,a); F=ap(m.D("lowerarm.r"),np.array([-1.,0,0])); H=ap(m.D("hand.r"),np.array([-1.,0,0])); W=ap(m.D("wrist.r"),np.array([-1.,0,0]));print(a)
    for j in range(0,m.n,4): print("  ",j,"punho",round(float(np.degrees(np.arccos(F[j]@H[j])))),"antebraco",F[j].round(2).tolist(),"mao",H[j].round(2).tolist(),"cotovelo",m.P("lowerarm.r")[j].round(2).tolist(),"punho em",m.P("wrist.r")[j].round(2).tolist())
print(C.pulso.round(2))
