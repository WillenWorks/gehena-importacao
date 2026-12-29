"""Medidas da mao esquerda em repouso, em cm a partir do pulso: juntas, pontas, grossura e a altura da palma. -- <saida.json>"""
import bpy,sys,json,numpy as np
rig=bpy.data.objects["Esqueleto"]; b=rig.data.bones; w0=np.array(b["wrist.l"].head_local); J=lambda n:((np.array(b[n].head_local)-w0)*100)
o=bpy.data.objects["Pele"]; V=(np.array([v.co[:] for v in o.data.vertices])-w0)*100; gi={g.index:g.name for g in o.vertex_groups}; W={}
for v in o.data.vertices:
    for e in v.groups: W.setdefault(gi[e.group],{})[v.index]=e.weight
out={"slot":J("handslot.l").tolist(),"hand":J("hand.l").tolist(),"dedos":{}}
for f in("indicador","medio","anelar","minimo","polegar"):
    p=[J(f"{f}{i}.l") for i in(1,2,3)]; own=np.array(sorted({i for n in"123" for i,x in W.get(f"{f}{n}.l",{}).items() if x>.5})); P=V[own]; ax=(p[2]-p[1])/np.linalg.norm(p[2]-p[1]); t=(P-p[2])@ax; tip=p[2]+ax*t.max(); p.append(tip); r=[]
    for i in range(4):
        a=p[max(i-1,0)] if i==3 else p[i]; c=p[3] if i==3 else p[i+1]; d=(c-a)/np.linalg.norm(c-a); at=p[i] if i<3 else tip-d*.45; q=P[abs((P-at)@d)<(.45 if i else .7)]; e=q-at; e=e-(e@d)[:,None]*d
        c0=(e.max(0)+e.min(0))/2; r.append(float(np.linalg.norm(e-c0*0,axis=1).mean())); 
    out["dedos"][f]=[[*map(float,x),rr] for x,rr in zip(p,r)]
hand=np.array(sorted({i for n in("hand.l","wrist.l","torcao3.l") for i,x in W.get(n,{}).items() if x>.3}|{i for f in("indicador","medio","anelar","minimo") for i,x in W.get(f+"1.l",{}).items() if x>.2})); H=V[hand]
out["palma"]=[[x,*[float(H[(abs(H[:,0]-x)<.8)&(abs(H[:,1]-y)<1.1)][:,2].min()) if ((abs(H[:,0]-x)<.8)&(abs(H[:,1]-y)<1.1)).any() else None for y in(-2,0,2)]] for x in range(3,12)]
json.dump(out,open(sys.argv[-1],"w")); print("MAO",json.dumps(out,default=float)[:0],"slot",[round(x,2) for x in out["slot"]],"hand",[round(x,2) for x in out["hand"]]); [print("MAO",f,[[round(x,2) for x in q] for q in d]) for f,d in out["dedos"].items()]; print("MAO palma",[[q if q is None else round(q,2) for q in x] for x in out["palma"]])
