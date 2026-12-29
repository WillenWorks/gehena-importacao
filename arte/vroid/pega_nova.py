"""Pegada para a mao de cada corpo: a mesma conta de corpo_medio/pega.py, com as juntas e grossuras medidas (trabalho/mao_<k>.json). MAO=<k> python pega_nova.py -> pega_<k>.json"""
import sys,os,json,numpy as np
V=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,V+"/../corpo_medio"); import pega
K=os.environ["MAO"]; D=json.load(open(f"{V}/trabalho/mao_{K}.json")); fat=lambda i,r:r
q={f:[(np.array(p[:3]),max(p[3],.55) if i==0 else p[3]) for i,p in enumerate(c)] for f,c in D["dedos"].items()}
for f in("indicador","medio","anelar","minimo"): pega.CHAIN[f]=q[f]
q["polegar"][0]=(q["polegar"][0][0],q["polegar"][1][1]*1.25); pega.THUMB[:]=q["polegar"]; e=1.
base=np.mean([pega.CHAIN[f][0][0][0] for f in("indicador","medio","anelar")]); palm=min(r[2] for r in D["palma"] if r[0] in(7,8,9)); pega.AT=(round(float(base-.75*e),2),0,round(palm-pega.RADIUS+.30,2)); pega.SOFT=.10
for f in pega.LIMIT: pega.LIMIT[f]=(*pega.LIMIT[f][:2],78)
def walk(t,x): return pega.walk(t,x)
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    tilts=list(range(0,40,3)); start=pega.thumb_job((24,None,1)); out={"slot":list(pega.AT)}
    with ProcessPoolExecutor(2) as pool: u,d=pool.submit(walk,tilts[8:],start[1]),pool.submit(walk,tilts[:8][::-1],start[1]); done={**u.result(),**d.result()}
    for t in tilts:
        g,c,x=done[t]; line=pega.handle(pega.AT,t); r={f:pega.close(f,line,pega.RADIUS) for f in()}; out[t]={**g,"polegar":[round(float(v),2) for v in x]}
        if t%12==0: print(K,t,"polegar custo",round(c,2),{f[:3]:[round(v) for v in z[:3]] for f,z in g.items()},"entre dedos",pega.GAPS(t))
    json.dump(out,open(f"{V}/pega_{K}.json","w")); print(K,"slot",pega.AT)
