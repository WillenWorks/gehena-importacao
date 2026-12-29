"""Deixa a pessoa no peso do jogo: tira mecha que nunca aparece e reduz. blender -b pessoa_<k>.blend --python leve.py -- <k>  grava leve_<k>.blend"""
import bpy,sys,math,os,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from junta import junta
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
k=sys.argv[-1]; rig=bpy.data.objects["Esqueleto"]; rig.data.pose_position="REST"; bpy.context.view_layer.update(); GOAL={"Nuca":450,"Pele":6000,"Regata":3400,"Short":1700}; HAIR=6000
D=[Vector((math.cos(i*2.39996)*math.sqrt(1-c*c),math.sin(i*2.39996)*math.sqrt(1-c*c),c)) for i in range(160) for c in[1-1.55*(i+.5)/160]]      # de todos os lados e um pouco de baixo
tri=lambda me:sum(len(p.vertices)-2 for p in me.polygons)
def cull(o,others,zlim):
    me=o.data; V=[v.co.copy() for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]; AV,AF=list(V),list(F)
    for q in others: b=len(AV); AV+=[v.co.copy() for v in q.data.vertices]; AF+=[tuple(b+i for i in p.vertices) for p in q.data.polygons]
    T=BVHTree.FromPolygons(AV,AF); seen=np.zeros(len(V),bool)
    for i,v in enumerate(me.vertices):
        if v.co.z<zlim: seen[i]=True; continue
        n=v.normal
        for d in D:
            if n.dot(d)<-.35: continue
            if T.ray_cast(v.co+d*.0012+n*.0006,d,.6)[0] is None: seen[i]=True; break
    for _ in range(2):      # duas voltas de sobra em volta do que se ve, para nao abrir furo
        s0=seen.copy()
        for p in F:
            if s0[list(p)].any(): seen[list(p)]=True
    dead=[i for i,p in enumerate(F) if not seen[list(p)].any()]; import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in dead],context="FACES"); bm.to_mesh(me); bm.free(); return len(dead)
def shrink(o,goal):
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS"); sp=[e for e in bm.edges if len(e.link_faces)>2]; bmesh.ops.split_edges(bm,edges=sp) if sp else None; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context="FACES"); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS"); bm.to_mesh(o.data); bm.free(); print("LEVE",o.name,"arestas com 3 faces",len(sp))
    src=o.data.copy(); n0=tri(o.data); ratio=goal/n0
    if ratio>=1: return n0
    kd=KDTree(len(src.vertices)); [kd.insert(v.co,v.index) for v in src.vertices]; kd.balance(); soft=[Vector((0,0,1))]*len(src.vertices)
    for l,n in zip(src.loops,src.corner_normals): soft[l.vertex_index]=n.vector.copy()
    if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
    m=o.modifiers.new("Leve","DECIMATE"); m.ratio=ratio; o.modifiers.move(len(o.modifiers)-1,0); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="Leve")
    T=BVHTree.FromPolygons([v.co for v in src.vertices],[tuple(p.vertices) for p in src.polygons]); far=0
    for v in o.data.vertices:      # ponto que a reducao jogou para longe volta para a forma original
        d=T.find_nearest(v.co)[3]
        if d>.004: v.co=kd.find(v.co)[0]; far+=1
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bad=[f for f in bm.faces if T.find_nearest(f.calc_center_median())[3]>.004]; nb=len(bad); bmesh.ops.delete(bm,geom=bad,context="FACES"); bm.to_mesh(o.data); bm.free()      # face que ligou duas mechas soltas
    WORST=max(T.find_nearest(p.center)[3] for p in o.data.polygons); print("LEVE",o.name,"pontos puxados de volta",far,"faces tortas tiradas",nb,"maior desvio mm",round(WORST*1000,1))
    names={g.index for g in o.vertex_groups if g.name in rig.data.bones}
    for v in o.data.vertices:
        g=sorted(((x.weight,x.group) for x in v.groups if x.group in names),reverse=True); t=sum(w for w,_ in g[:4]) or 1
        for i,(w,q) in enumerate(g): o.vertex_groups[q].add([v.index],w/t,"REPLACE") if i<4 else o.vertex_groups[q].remove([v.index])
    def nearest(v):      # normal do ponto mais perto que olha para o mesmo lado
        c=kd.find_n(v.co,6); return soft[next((i for _,i,_ in c if soft[i].dot(v.normal)>-.1),c[0][1])]
    o.data.normals_split_custom_set_from_vertices([nearest(v) for v in o.data.vertices]); return n0
def shrink_hair(o,goal):
    me=o.data; n=len(me.vertices); g=lambda c,k,q,t=np.float32:(lambda a:(c.foreach_get(q,a),a.reshape(-1,k) if k>1 else a)[1])(np.empty(len(c)*k,t))
    me.calc_loop_triangles(); T=g(me.loop_triangles,3,"vertices",np.int32); TL=g(me.loop_triangles,3,"loops",np.int32); TM=g(me.loop_triangles,1,"material_index",np.int32); V=g(me.vertices,3,"co"); uv=g(me.uv_layers[0].data,2,"uv"); N=np.zeros((n,3)); lv=g(me.loops,1,"vertex_index",np.int32); np.add.at(N,lv,g(me.corner_normals,3,"vector"))
    pt=[(a.name,a.data_type,g(a.data,4,"color") if "COLOR" in a.data_type else g(a.data,3,"vector")) for a in me.attributes if a.domain=="POINT" and a.name in("Contorno","Repouso")]; W=[[(x.group,x.weight) for x in v.groups] for v in me.vertices]
    f,u,src=junta(V,T,uv[TL],goal); us=np.unique(f); r=np.full(n,-1); r[us]=range(len(us)); f=r[f]; q=bpy.data.meshes.new(me.name+" leve"); q.from_pydata(V[us].tolist(),[],f.tolist()); [q.materials.append(m) for m in me.materials]; q.polygons.foreach_set("material_index",TM[src]); q.polygons.foreach_set("use_smooth",[True]*len(f)); q.uv_layers.new(name=me.uv_layers[0].name).data.foreach_set("uv",u.astype(np.float32).ravel())
    for nm,ty,d in pt: a=q.color_attributes.new(nm,ty,"POINT") if "COLOR" in ty else q.attributes.new(nm,ty,"POINT"); a.data.foreach_set("color" if "COLOR" in ty else "vector",d[us].astype(np.float32).ravel())
    m=N[us]; q.normals_split_custom_set_from_vertices((m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9)).tolist()); assert len(q.polygons)==len(f); gn=[x.name for x in o.vertex_groups]; o.data=q; o.vertex_groups.clear(); [o.vertex_groups.new(name=x) for x in gn]
    for i,j in enumerate(us.tolist()): [o.vertex_groups[a].add([i],w,"REPLACE") for a,w in W[j]]
    A=BVHTree.FromPolygons(V.tolist(),T.tolist()); print("LEVE",k,o.name,"maior desvio mm",round(1000*max(A.find_nearest(p.center)[3] for p in q.polygons),1))
face=bpy.data.objects["Rosto"]; skin=bpy.data.objects["Pele"]; zl=rig.data.bones["mecha1.t"].head_local.z+.02
for o in sorted([o for o in bpy.data.objects if o.type=="MESH"],key=lambda o:o.name):
    if o.name.startswith("Cabelo"): t0=time.time(); d=cull(o,[face,skin],zl); t1=time.time(); a=tri(o.data); shrink_hair(o,HAIR); print('TEMPO',o.name,round(t1-t0,1),round(time.time()-t1,1)); print("LEVE",k,o.name,"escondidos",d,"restavam",a,"->",tri(o.data))
    elif o.name in GOAL: a=shrink(o,GOAL[o.name]); print("LEVE",k,o.name,a,"->",tri(o.data))
    else: print("LEVE",k,o.name,tri(o.data))
rig.data.pose_position="POSE"; bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f"//leve_{k}.blend"),compress=True)
