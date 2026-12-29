import sys; from novo import *; from guarda import *; import guarda,instantes; from corpo import Pele,braco_no_corpo
k=sys.argv[1]; C=Corpo(k); C.pulso=C.le("sacar",True).E["hand.r"][int(.17*FPS)]; S=Pele(C); m0,o=sobre(C,"cajado_sacar"); f=int(round(instantes.CAJADO[0]*FPS)); orig=guarda.mao_em; r=[]
for e in(.36,.40,.44,.48,.52,.56):
    for g in(-50,-25,0,25,50):
        guarda.AJ["caj"]["e"]=e; way=nz(Z(*COSTAS[k]["sw"])); cont=[0]
        def mao(C_,w,n,_g=g):
            R=orig(C_,w,n); cont[0]+=1; return guarda.eixo(np.asarray(w)/np.linalg.norm(w),np.array([_g]))[0]@R if cont[0]==1 else R
        guarda.mao_em=mao; m=m0.copia(); m.__dict__.update({a:v for a,v in m0.__dict__.items() if a not in("E","h","C")}); 
        try: costas_cajado(C,m,o,"cajado_sacar")
        except Exception as x: print("erro",e,g,x); continue
        s=m.amostra(np.arange(f,f+9,2)); d=braco_no_corpo(S,s,1,(".r",))[".r"][1].max(1)*1000; x=np.array([-1.,0,0]); dv=np.degrees(np.arccos(np.clip((ap(s.D("lowerarm.r"),x)*ap(s.D("hand.r"),x)).sum(1),-1,1))); r.append((d.max()+max(dv.max()-75,0)*.6,e,g,d.round(0),dv.round(0),np.round(s.P("wrist.r")[0]-s.h[0],2)))
r.sort(key=lambda v:v[0]); print(k); [print(*x) for x in r[:9]]; print("hoje",*[x for x in r if x[1]==.40 and x[2]==0])
