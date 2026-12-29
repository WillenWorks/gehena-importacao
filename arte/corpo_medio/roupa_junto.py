"""A barriga dobra junto com a camisa: a pele escondida copia os pesos do pano logo a frente dela. Sem isso ela fura o pano quando o tronco torce.
O caminho contrario (o pano copiar a pele) enruga o pano. Rodado por corpo.py e rapido.py."""
def together(low=.95, high=1.15, fade=.05, reach=.05):
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    skin, cloth = bpy.data.objects["Pele"], bpy.data.objects["Roupa"]; pts = [v.co.copy() for v in cloth.data.vertices]; faces = [tuple(p.vertices) for p in cloth.data.polygons]; tree_ = BVHTree.FromPolygons(pts, faces)
    names = {g.index: g.name for g in cloth.vertex_groups if g.name in rig.data.bones}; own = {g.index: g.name for g in skin.vertex_groups if g.name in rig.data.bones}; moved = 0
    for v in skin.data.vertices:
        k = soft((v.co.z - low) / fade) * soft((high - v.co.z) / fade)
        if k <= 0 or tree_.ray_cast(v.co, v.normal, reach)[0] is None: continue
        at, _, face, _ = tree_.find_nearest(v.co, reach)
        if at is None: continue
        ids = faces[face]; w = {}
        for i, part in zip(ids, poly_3d_calc([pts[i] for i in ids], at)):
            for g in cloth.data.vertices[i].groups:
                if g.group in names: w[names[g.group]] = w.get(names[g.group], 0) + g.weight * part
        t = sum(w.values()); mine = {own[g.group]: g.weight for g in v.groups if g.group in own}; both = {n: mine.get(n, 0) * (1 - k) + w.get(n, 0) / t * k for n in {*mine, *w}}; keep = sorted(both.items(), key=lambda x: -x[1])[:4]; t = sum(x for _, x in keep)
        for n in mine: skin.vertex_groups[n].remove([v.index])
        for n, x in keep: (skin.vertex_groups.get(n) or skin.vertex_groups.new(name=n)).add([v.index], x / t, "REPLACE")
        moved += 1
    print("PELE JUNTO", moved, "pontos")
together()
