import sys; from novo import *; import guarda,instantes; from corpo import Pele,braco_no_corpo
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; S=Pele(C); m0,o=sobre(C,"cajado_sacar"); base_=guarda.COSTAS[k]["sa"]; J=guarda.AJ["caj"]
for e in(.20,.25,.30,.35,.40,.45,.52,.60):
    r=[]
    for dy in(0,.012,.025):
        guarda.COSTAS[k]["sa"]=(base_[0],base_[1]+dy,base_[2]); J["e"]=e; m=m0.copia_tudo(); costas_cajado(C,m,o,"cajado_sacar"); q=m.amostra([8,12,16,20,24]); x=braco_no_corpo(S,q,1)[".r"][1].max(1); fa=np.linalg.norm(m.palma(".r")[12]-(m.P("chest")[12]+m.D("chest")[12]@(np.array(guarda.COSTAS[k]["sa"])-nz(np.array(guarda.COSTAS[k]["sw"]))*(.80-e+.008)-C.R["chest"]))); F=ap(m.D("lowerarm.r"),np.array([-1.,0,0])); H=ap(m.D("hand.r"),np.array([-1.,0,0])); r.append(f"dy {dy}: "+"/".join(str(round(v*1000)) for v in x)+f"mm falta {fa*100:.1f}cm punho {np.degrees(np.arccos((F*H).sum(1))).max():.0f}")
    print(k,e," | ".join(r))
