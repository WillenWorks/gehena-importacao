"""Reducao que so junta um ponto a um vizinho que ja existe (nunca cria ponto novo): nada sai da forma original. junta(V,F,UV,goal) -> faces, uv, de que face veio"""
import numpy as np,heapq
def junta(V,F,UV,goal,edge_w=30.):
    V=np.asarray(V,float); L=V.tolist(); F=[list(map(int,f)) for f in F]; UV=[[tuple(np.round(c,5)) for c in f] for f in UV]; n=len(V); at=[set() for _ in range(n)]; alive=[True]*len(F)
    for i,f in enumerate(F): [at[a].add(i) for a in f]
    fa=np.array(F); nr=np.cross(V[fa[:,1]]-V[fa[:,0]],V[fa[:,2]]-V[fa[:,0]]); ln=np.maximum(np.linalg.norm(nr,axis=1),1e-14); u=nr/ln[:,None]; pl=np.c_[u,-(u*V[fa[:,0]]).sum(1)]; K=pl[:,:,None]*pl[:,None,:]*ln[:,None,None]; Q=np.zeros((n,4,4)); [np.add.at(Q,fa[:,j],K) for j in range(3)]
    cnt={}
    for i,f in enumerate(F):
        for j in range(3): cnt.setdefault((min(f[j],f[j-1]),max(f[j],f[j-1])),[]).append(i)
    rim=set()
    for (a,b),fs in cnt.items():
        if len(fs)!=2:
            rim|={a,b}; d=V[b]-V[a]; m=np.cross(d,u[fs[0]]); l=np.linalg.norm(m)
            if l>1e-12: m/=l; p=np.r_[m,-m@V[a]]; q=np.outer(p,p)*(d@d)*edge_w; Q[a]+=q; Q[b]+=q
    Q=[q for q in Q]; ver=[0]*n; H=np.c_[V,np.ones(n)]; heap=[]
    def push(a,b):      # a some dentro de b
        e=float(H[b]@(Q[a]+Q[b])@H[b]); d=V[a]-V[b]; heapq.heappush(heap,(e+1e-9*float(d@d),a,b,ver[a],ver[b]))
    for a,b in cnt: push(a,b); push(b,a)
    left=len(F)
    def nor(p,q,r):
        ax,ay,az=q[0]-p[0],q[1]-p[1],q[2]-p[2]; bx,by,bz=r[0]-p[0],r[1]-p[1],r[2]-p[2]; x,y,z=ay*bz-az*by,az*bx-ax*bz,ax*by-ay*bx; return x,y,z,(x*x+y*y+z*z)**.5,max(ax*ax+ay*ay+az*az,bx*bx+by*by+bz*bz,(ax-bx)**2+(ay-by)**2+(az-bz)**2)
    while left>goal and heap:
        _,a,b,va,vb=heapq.heappop(heap)
        if ver[a]!=va or ver[b]!=vb or not at[a] or not at[b]: continue
        gone=at[a]&at[b]
        if not gone or (a in rim and (b not in rim or len(gone)!=1)): continue
        na={x for i in at[a] for x in F[i]}-{a,b}; nb={x for i in at[b] for x in F[i]}-{a,b}
        if len(na&nb)!=len(gone): continue
        mp={UV[i][F[i].index(a)]:UV[i][F[i].index(b)] for i in gone}; ok=True
        for i in at[a]-gone:
            f=F[i]
            if UV[i][f.index(a)] not in mp: ok=False; break
            p=[L[x] for x in f]; q=[L[b if x==a else x] for x in f]; x0,y0,z0,l0,_m=nor(*p); x1,y1,z1,l1,m1=nor(*q)
            if l1<1e-10 or l1/m1**.5<.0006 or (l0>1e-12 and x0*x1+y0*y1+z0*z1<.35*l0*l1): ok=False; break      # nem agulha, nem face virada
        if not ok: continue
        for i in at[a]-gone: j=F[i].index(a); UV[i][j]=mp[UV[i][j]]; F[i][j]=b; at[b].add(i)
        for i in gone:
            alive[i]=False; left-=1
            for x in F[i]: at[x].discard(i)
        at[a]=set(); Q[b]=Q[b]+Q[a]; ver[a]+=1; ver[b]+=1
        for x in {x for i in at[b] for x in F[i]}-{b}: push(x,b); push(b,x)
    k=[i for i in range(len(F)) if alive[i]]; return np.array([F[i] for i in k]),np.array([UV[i] for i in k]),np.array(k)
