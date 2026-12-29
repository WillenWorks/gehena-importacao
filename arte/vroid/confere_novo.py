"""Confere os movimentos novos por conta, sem abrir o Blender: python confere_novo.py <k> [regex]. Compara com os de antes."""
import sys; from novo import *
from corpo import gravado
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; N_=np.load(T+f"nv_{k}.npz"); C.feito={a:gravado(C,N_,a) for a in C.nomes if a+"|hips" in N_.files}; rx=sys.argv[2] if len(sys.argv)>2 else "."; LINHAS=[]; soma={}
def vel(R): return ang(R[1:],R[:-1])*FPS
def pico(R):      # tranco: quanto o giro por quadro muda de um quadro para o outro, em graus
    q=np.einsum("nji,njk->nik",R[:-1],R[1:]); return float(ang(q[1:],q[:-1]).max()) if len(R)>3 else 0
for a,m in C.feito.items():
    o=C.le(a); r={}; loop=a.endswith(("_guarda","_andar","_correr","_conjurar")) or a in("parado","parado_armado","parado_cajado","conjurar","conjurar_alto","conjurar_baixo","andar_armado","correr_armado") or a.startswith("sentado")
    esc=0
    for t,_ in LR:
        for b in("foot","toes"):
            p=m.P(b+t); z=p[:,2]-C.R[b+t][2]; plano=np.abs(z)<.004; pi=plano[1:]&plano[:-1]; v=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1); esc=max(esc,float((v*pi).sum()))
    r["escorrega_cm"]=esc*100 if not a.endswith(("andar","correr","armado")) else 0
    j=0; vj=0
    for t,_ in LR:
        kn=m.P("lowerleg"+t); h=m.P("upperleg"+t); f=m.P("foot"+t); u=nz(f-h); d=kn-h; pd=d-u*dot(d,u); ok=np.linalg.norm(pd,axis=1)>.03; fr=nz(frente(m.D("foot"+t))*.5+frente(m.D("hips"))*.5); fr=nz(fr-u*dot(fr,u)); g=np.degrees(np.arccos(np.clip((nz(pd)*fr).sum(1),-1,1))); j=max(j,float((g*ok).max())); vj=max(vj,float(vel(m.D("upperleg"+t)).max()))
    r["joelho_graus"]=j; r["coxa_g/s"]=vj; r["coxa_antes"]=max(float(vel(o.D("upperleg"+t)).max()) for t,_ in LR)
    r["tranco_arma"]=pico(m.D("hand.r")); r["tranco_antes"]=pico(o.D("hand.r")); r["tranco_corpo"]=max(pico(m.D(b)) for b in("hips","chest","head","upperarm.l","upperarm.r","lowerarm.l","lowerarm.r","upperleg.l","upperleg.r","lowerleg.l","lowerleg.r")); r["tranco_c_antes"]=max(pico(o.D(b)) for b in("hips","chest","head","upperarm.l","upperarm.r","lowerarm.l","lowerarm.r","upperleg.l","upperleg.r","lowerleg.l","lowerleg.r"))
    acc=np.diff(m.h,2,axis=0); r["quadril_mm"]=float(np.abs(acc).max()*1000); r["pe_chao_mm"]=min(float((m.P("foot"+t)[:,2]).min()) for t,_ in LR)*1000
    r["emenda"]=max(float(ang(m.D(b)[0],m.D(b)[-1])) for b in OSSOS) if loop else 0
    e=max(float(np.linalg.norm(m.P("lowerleg"+t)[:,:2]*0,axis=1).max()) for t,_ in LR); r["resp_mm"]=float(np.ptp(m.P("upperarm.l")[:,2])*1000) if loop else 0
    # comeca onde a guarda (ou o parado) esta?
    g=guarda_de(familia(a)); q=0
    if not loop and g in C.feito and not a.startswith(("sentar","erguer","cair","levantar","olhar","bocejar","interagir","ajeitar","vitoria","sacar","guardar")) and not a.endswith(("sacar","guardar","disparar")) and not a.startswith("lancar"): G=C.feito[g]; q=max(max(float(ang(m.D(b)[i],G.D(b)[0])) for b in OSSOS) for i in(0,-1))
    r["liga_guarda"]=q
    if re.search(rx,a): LINHAS.append((a,r))
cols=list(LINHAS[0][1])
for c in cols:
    top=sorted(LINHAS,key=lambda x:-x[1][c])[:7]
    if c=="pe_chao_mm": top=sorted(LINHAS,key=lambda x:x[1][c])[:7]
    print(k,f"{c:15s}"," ".join(f"{a}={r[c]:.1f}" for a,r in top))
print(k,"trancos piores que antes:"," ".join(f"{a}={r['tranco_arma']:.0f}/{r['tranco_antes']:.0f}" for a,r in LINHAS if r["tranco_arma"]>max(6,1.25*r["tranco_antes"])))
print(k,"corpo pior que antes:"," ".join(f"{a}={r['tranco_corpo']:.0f}/{r['tranco_c_antes']:.0f}" for a,r in LINHAS if r["tranco_corpo"]>max(6,1.25*r["tranco_c_antes"])))
print(k,"respiracao mm:"," ".join(f"{a}={r['resp_mm']:.0f}" for a,r in LINHAS if r["resp_mm"] and "andar" not in a and "correr" not in a))

CL=("aprendiz","espadachim","mago","clerigo","arqueiro"); par=[(f"sentar_{c}",-1,f"sentado_{c}",0) for c in CL]+[(f"sentado_{c}",0,f"erguer_{c}",0) for c in CL]+[(f"erguer_{c}",-1,"parado",0) for c in CL]+[("cair",-1,"levantar",0),("levantar",-1,"parado",0)]+[(a,-1,"parado",0) for a in("guardar","adaga_guardar","montante_guardar","cajado_guardar","escudo_guardar","guardar_arco")]+[("parado",0,a,0) for a in("sacar","adaga_sacar","montante_sacar","cajado_sacar","escudo_sacar","sacar_arco")]
print(k,"emendas entre movimentos (graus, cm do quadril):"," ".join(f"{a}>{b}={max(float(ang(C.feito[a].D(o)[i],C.feito[b].D(o)[j])) for o in OSSOS):.0f}/{np.linalg.norm(C.feito[a].h[i]-C.feito[b].h[j])*100:.1f}" for a,i,b,j in par if a in C.feito and b in C.feito))
