"""Argila: junta volumes que se atravessam numa pele so, alisa as emendas, e tira dela a malha leve do jogo. Rodado por partes.py."""
import numpy as np
from mathutils.kdtree import KDTree
def ropeto(p, pts, seg=14, n=None, squash=1.0):
    """Tubo de pontas redondas que passa pelos pontos (x, y, z, grossura)."""
    q = [(*k,) for k in pts]; q = spline(q, n or len(q) * 5) if len(q) > 1 else q; P_ = [Vector(k[:3]) for k in q]; R = [k[3] for k in q]; rings = []; m = len(P_)
    def frame(i):
        d = (P_[min(i + 1, m - 1)] - P_[max(i - 1, 0)]).normalized(); ref = Vector((0, 0, 1)) if abs(d.z) < .85 else Vector((0, 1, 0)); a = d.cross(ref).normalized(); return d, a, d.cross(a)
    d, a, b = frame(0); rings += [(P_[0] - d * R[0] * math.cos(k), a * R[0] * math.sin(k), b * R[0] * math.sin(k) * squash, 2, {}) for k in (.25, .6, 1.0, 1.3)]
    for i in range(m): _, a, b = frame(i); rings.append((P_[i], a * R[i], b * R[i] * squash, 2, {}))
    d, a, b = frame(m - 1); rings += [(P_[-1] + d * R[-1] * math.cos(k), a * R[-1] * math.sin(k), b * R[-1] * math.sin(k) * squash, 2, {}) for k in (1.3, 1.0, .6, .25)]
    p.loft(rings, seg)
def blob(p, c, r, *turn):
    """Bola achatada: raios em x, y, z, girada se preciso ((eixo, graus)...)."""
    m = Matrix.Identity(3)
    for ax, deg in turn: m = Matrix.Rotation(math.radians(deg), 3, ax) @ m
    p.loft([(Vector(c) + m @ Vector((0, 0, -r[2] * math.cos(k))), m @ Vector((r[0] * math.sin(k), 0, 0)), m @ Vector((0, r[1] * math.sin(k), 0)), 2, {}) for k in [math.pi * (i + .5) / 12 for i in range(12)]], 18)
def to_mesh(V, T, name="m"):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(T.size); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype=np.int32)); me.update(calc_edges=True); return me
def arrays(me):
    me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); T = np.empty(len(me.loop_triangles) * 3, dtype=np.int64); me.loop_triangles.foreach_get("vertices", T); return V.reshape(-1, 3), T.reshape(-1, 3)
def modified(me, kind, **k):
    ob = bpy.data.objects.new("tmp", me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new("m", kind)
    for a, v in k.items(): setattr(m, a, v)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob.evaluated_get(dg); out = arrays(e.to_mesh()); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return out
def tris_of(p): return np.array([v[:] for v in p.v]), np.array([(q[0], q[i], q[i + 1]) for q, _ in p.f for i in range(1, len(q) - 1)])
def edges_of(T): e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); return np.unique(e, axis=0)
def spread(E, n, X, times, share=.5):
    """Mistura cada ponto com os vizinhos."""
    deg = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; X = X.reshape(n, -1).copy()
    for _ in range(times):
        s = np.stack([np.bincount(E[:, 0], X[E[:, 1], c], n) + np.bincount(E[:, 1], X[E[:, 0], c], n) for c in range(X.shape[1])], 1); X += (s / deg - X) * share
    return X
def normals_of(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.stack([sum(np.bincount(T[:, k], f[:, c], len(V)) for k in range(3)) for c in range(3)], 1); return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def cut(V, T, side):
    """Corta a malha onde side(ponto) passa de positivo (fica) a negativo (sai), com a beirada certinha."""
    s = side(V); s = np.where(np.abs(s) < 1e-6, 1e-6, s); k = s[T] > 0; n = k.sum(1); out = [T[n == 3]]; new, made, extra = [], {}, []
    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in made: t = s[a] / (s[a] - s[b]); made[key] = len(V) + len(new); new.append(V[a] + (V[b] - V[a]) * t)
        return made[key]
    for t, kk in zip(T[(n > 0) & (n < 3)], k[(n > 0) & (n < 3)]):
        i = int(np.argmax(kk if kk.sum() == 1 else ~kk)); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
        if kk.sum() == 1: extra.append((a, mid(a, b), mid(a, c)))
        else: p, q = mid(a, b), mid(a, c); extra += [(p, b, c), (p, c, q)]
    V = np.concatenate([V, np.array(new)]) if new else V; T = np.concatenate(out + ([np.array(extra)] if extra else [])); used = np.unique(T); back = np.full(len(V), -1); back[used] = np.arange(len(used)); return V[used], back[T]
from mathutils.bvhtree import BVHTree
def light(V, T, size, start=15000, rounds=6):
    """Malha leve de triangulos parelhos. size(ponto) = tamanho do lado ali: fino nos dedos e nas juntas, largo onde nao dobra. A luz (normais) vem da malha detalhada."""
    N = normals_of(V, T); skin_ = BVHTree.FromPolygons(V.tolist(), T.tolist()); v, t = modified(to_mesh(V, T), "DECIMATE", ratio=min(start / len(T), 1), use_collapse_triangulate=True)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in v]
    for q in t:
        try: bm.faces.new([vs[i] for i in q])
        except ValueError: pass
    want = lambda e: size((e.verts[0].co + e.verts[1].co) / 2)
    for turn in range(rounds):
        for _ in range(2):
            long_ = [e for e in bm.edges if e.calc_length() > 1.36 * want(e)]
            if long_: bmesh.ops.bisect_edges(bm, edges=long_, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        for _ in range(3):
            short = sorted(((e.calc_length() / want(e), i, e) for i, e in enumerate(bm.edges)), key=lambda q: q[:2]); busy, weld = set(), {}
            for k, _i, e in short:
                if k > .74: break
                a, b = e.verts
                if a in busy or b in busy or (a.is_boundary and b.is_boundary and not e.is_boundary): continue
                na, nb = {x.other_vert(a) for x in a.link_edges}, {x.other_vert(b) for x in b.link_edges}
                if len(na & nb) != (1 if e.is_boundary else 2): continue
                if b.is_boundary and not a.is_boundary: a, b = b, a
                if a.is_boundary == b.is_boundary: a.co = (a.co + b.co) / 2
                weld[b] = a; busy |= na | nb | {a, b}
            if not weld: break
            bmesh.ops.weld_verts(bm, targetmap=weld)
        bm.normal_update()
        for _ in range(2):
            for e in list(bm.edges):
                if not e.is_valid or len(e.link_faces) != 2: continue
                f, g = e.link_faces; c, d = (next(x for x in h.verts if x not in e.verts) for h in (f, g)); a, b = e.verts
                if c is d or f.normal.dot(g.normal) < .55 or any(x.other_vert(c) is d for x in c.link_edges): continue
                if (a.co - c.co).angle(b.co - c.co, 0) + (a.co - d.co).angle(b.co - d.co, 0) > math.pi + .05: bmesh.utils.edge_rotate(e, True)
            bm.normal_update()
        for p in bm.verts:
            if p.is_boundary or not p.link_edges: continue
            m = sum((x.other_vert(p).co for x in p.link_edges), Vector()) / len(p.link_edges) - p.co; q = skin_.find_nearest(p.co + (m - p.normal * m.dot(p.normal)) * .7)[0]
            if q: p.co = q
    bm.verts.index_update(); v = np.array([p.co[:] for p in bm.verts]); t = np.array([[x.index for x in f.verts] for f in bm.faces]); bm.free(); n = []
    _, inv, many = np.unique(np.sort(t, 1), axis=0, return_inverse=True, return_counts=True); odd = many[inv.ravel()] > 1; t = t[~odd]      # duas faces coladas sao uma aba sem volume
    if odd.any(): print("ABAS", int(odd.sum()))
    kd = KDTree(len(V)); [kd.insert(p, i) for i, p in enumerate(V)]; kd.balance()
    for p in v: n.append(sum((Vector(N[i]) / (d + .05) for _, i, d in kd.find_n(p, 4)), Vector()).normalized())
    n_ = np.array([a[:] for a in n]); face_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); wrong = (face_ * (n_[t[:, 0]] + n_[t[:, 1]] + n_[t[:, 2]])).sum(1) < -.5 * np.linalg.norm(face_, axis=1); t[wrong] = t[wrong][:, ::-1]      # triangulo virado ao contrario
    if wrong.any(): print("DESVIRADOS", int(wrong.sum()))
    return v, t, n
def hollows(V, T, voxel, wide=4.0):
    """Quanto cada ponto esta no fundo de uma dobra (positivo) ou numa quina para fora (negativo)."""
    E = edges_of(T); n = len(V); far = spread(E, n, V, max(int((wide / voxel) ** 2 * 2), 4)); c = ((far - V) * normals_of(V, T)).sum(1); return spread(E, n, c, 3)[:, 0]
def swell(P, axis, center, table, only=None, along=((0, 1), (1, 1))):
    """Incha a argila aos poucos ao longo de um eixo: table = [(lugar, vezes)...]. Quem incha fica com a malha mais miuda, porque ela e feita com quadrados de um tamanho so. along estica so no comprimento: mais aneis naquela junta, sem mais lados."""
    P = P.copy(); m = np.ones(len(P), bool) if only is None else only(P); a = np.linspace(table[0][0], table[-1][0], 400); k = np.interp(a, *zip(*[(x, v) for x, v in table])); k = np.convolve(np.pad(k, 20, "edge"), np.ones(41) / 41, "valid"); k2 = k * np.interp(a, *zip(*along)); run = np.concatenate([[0], np.cumsum((k2[1:] + k2[:-1]) / 2 * np.diff(a))]); x = P[m, axis]
    s = np.interp(x, a, k); go = np.interp(x, a, run) + np.minimum(x - a[0], 0) * k2[0] + np.maximum(x - a[-1], 0) * k2[-1] + a[0]
    for c in range(3): P[m, c] = go if c == axis else center[c] + (P[m, c] - center[c]) * s
    return P
def rings(V, T, size, warp, name, seen=lambda P: np.ones(len(P), bool), fit=2.2, tries=8):
    """Faz a malha em aneis e mede, no que aparece, o quanto ela foge da argila e quantos quadrados dobraram. Se perdeu um pedaco (alca, dedo), tenta de novo; fica a mais fiel.
    A melhor tentativa de cada forma fica guardada em aneis.json: forma igual nao repete o trabalho."""
    import hashlib, json
    book = os.path.join(HERE, "aneis.json"); done = json.load(open(book)) if os.path.exists(book) else {}; key_ = hashlib.md5(np.round(np.concatenate([V, warp(V)]), 3).tobytes() + str(size).encode()).hexdigest(); best = None; P = V[::max(len(V) // 12000, 1)]; P = P[seen(P)]
    for seed in [done[name][1]] if done.get(name, [0])[0] == key_ else range(1, tries + 1):
        got = rings_once(V, T, size, warp, seed=seed); b = BVHTree.FromPolygons(got[0].tolist(), got[1].tolist()); far = np.array([b.find_nearest(Vector(p))[3] for p in P]); odd = int(seen(got[4]).sum()) if len(got[4]) else 0; miss = float(far.max()) + .15 * odd
        if best is None or miss < best[0]: best = (miss, seed, got, odd, P[int(far.argmax())].round().tolist(), float(far.max()))
        if miss <= fit: break
    done[name] = [key_, best[1]]; json.dump(done, open(book, "w")); print("ANEIS %s: tentativa %d, foge no maximo %.1f em %s, %d dobrados, %d triangulos" % (name, best[1], best[5], best[4], best[3], len(best[2][1]))); return best[2][:4]
def rings_once(V, T, size, warp, work=90000, relax=5, seed=1):
    """Malha leve em quadrados, com aneis que acompanham os membros e dobram bem (QuadriFlow, que ja vem no Blender). Devolve triangulos cortados do jeito que menos foge da forma."""
    N = normals_of(V, T); W = warp(V); me = to_mesh(W * .1, T); ob = bpy.data.objects.new("tmp", me); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.03); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.03); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if len(me.polygons) > work: ob.modifiers.new("d", "DECIMATE").ratio = work / len(me.polygons); bpy.ops.object.modifier_apply(modifier="d")
    me = ob.data; area = sum(p.area for p in me.polygons) * 100; r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False, use_preserve_boundary=True, use_preserve_sharp=False, smooth_normals=False, mode="FACES", target_faces=int(area / size ** 2), seed=seed); assert "FINISHED" in r, r
    me = ob.data; q = np.array([p.vertices[:] for p in me.polygons]); v = np.array([p.co[:] for p in me.vertices]) * 10; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); tree_ = BVHTree.FromPolygons(W.tolist(), T.tolist())
    e = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); u, many = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = u[many == 1]; edge = np.zeros(len(v), bool); edge[rim.ravel()] = True; assert (many < 3).all(), "aresta com tres faces"
    rimE = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a, inv, c = np.unique(np.sort(rimE, 1), axis=0, return_inverse=True, return_counts=True); seg = W[a[c == 1]]      # beirada da argila
    def to_rim(p): d = seg[:, 1] - seg[:, 0]; k = np.clip(((p - seg[:, 0]) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); x = seg[:, 0] + d * k[:, None]; return x[np.argmin(((x - p) ** 2).sum(1))]
    for turn in range(relax + 1):
        if turn:
            m = spread(u, len(v), v, 1, 1.0); mr = spread(rim, len(v), v, 1, 1.0); f = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); n = np.stack([sum(np.bincount(q[:, k], f[:, c_], len(v)) for k in range(4)) for c_ in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            d = m - v; d -= n * (d * n).sum(1, keepdims=True); v = np.where(edge[:, None], v + (mr - v) * .5, v + d * .6)
        for i in range(len(v)): v[i] = to_rim(v[i]) if edge[i] else tree_.find_nearest(Vector(v[i]))[0]
    out = np.empty_like(v); n_ = np.empty_like(v)
    for i, p in enumerate(v):                                      # do lugar inchado de volta ao verdadeiro, triangulo por triangulo
        h, _, f, _ = tree_.find_nearest(Vector(p)); A, B_, C = W[T[f]]; m = np.stack([B_ - A, C - A], 1); s = np.linalg.lstsq(m, np.array(h) - A, rcond=None)[0]; w = np.clip([1 - s.sum(), *s], 0, 1); w /= w.sum(); out[i] = w @ V[T[f]]; n_[i] = w @ N[T[f]]
    out[edge & (np.abs(out[:, 0]) < .02), 0] = 0                    # o meio do corpo fica exatamente no meio, para costurar
    real = BVHTree.FromPolygons(V.tolist(), T.tolist()); t = []; low_ = np.zeros(len(out), bool)
    def corners(): return np.stack([(np.cross(out[q[:, (i + 1) % 4]] - out[q[:, i]], out[q[:, i - 1]] - out[q[:, i]]) * n_[q[:, i]]).sum(1) / (np.linalg.norm(out[q[:, (i + 1) % 4]] - out[q[:, i]], axis=1) * np.linalg.norm(out[q[:, i - 1]] - out[q[:, i]], axis=1) + 1e-9) for i in range(4)], 1)
    if np.median(corners()) < 0: q = q[:, ::-1]
    for turn in range(40):                                         # quadrado dobrado sobre si mesmo: abre, puxando os cantos para o meio dos vizinhos
        bad = corners().min(1) < .18
        if not bad.any(): break
        low_[:] = False; low_[q[bad].ravel()] = True; low_ &= ~edge; m = spread(u, len(out), out, 1, 1.0)
        for i in np.flatnonzero(low_): h, k_, f, _ = real.find_nearest(Vector(out[i] * .4 + m[i] * .6)); out[i] = h; w = np.array(k_); n_[i] = N[T[f]].mean(0) if (N[T[f]].mean(0) * w).sum() > 0 else w
    folded = out[q[bad]].mean(1)
    for a, b, c, d in q.tolist():
        k = [real.find_nearest(Vector((out[i] + out[j]) / 2))[3] for i, j in ((a, c), (b, d))]; g = [(lambda d_, n: float(d_[0] * np.cross(n, d_)[0]) / (d_ @ d_ + 1e-9))(out[j] - out[i], n_[i]) for i, j in ((a, c), (b, d))]      # corte sempre para o mesmo lado: o antebraco torce sem serrilhar
        first = k[0] <= k[1] if abs(k[0] - k[1]) > .25 else g[0] >= g[1]; t += [(a, b, c), (a, c, d)] if first else [(a, b, d), (b, c, d)]
    return out, np.array(t), [Vector(a).normalized() for a in n_], q, folded
