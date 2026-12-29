"""Confere, quadro a quadro, se a arma atravessa o corpo e se os dedos seguram o cabo.
Uso: blender --background <arquivo.blend> --python confere_arma.py -- <movimentos> <parte> <partes> [armas, separadas por virgula]"""
import bpy, sys, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import armas
ACTS, PART, OF, KINDS = (sys.argv[sys.argv.index("--") + 1:] + ["faca,espada"])[:4]; rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create()
ARMS = {k: armas.bow(rig, "r") if k == "arco_direita" else armas.hang(rig, k) for k in KINDS.split(",")}; BODY = [bpy.data.objects[n] for n in ("Pele", "Roupa", "Regata", "Short", "Rosto") if n in bpy.data.objects]
for o in (*ARMS.values(), *BODY):
    m = o.modifiers.get("Contorno"); o.modifiers.remove(m) if m else None
HAND = {}                                                       # a mao da arma fica fora da conta do corpo
for o in BODY: ids = {g.index for g in o.vertex_groups if g.name.endswith((".r", ".l") if KINDS in ("montante", "cajado") else ".r") and g.name.split(".")[0].rstrip("123") in ("hand", "wrist", "indicador", "medio", "anelar", "minimo", "polegar", "torcao")}; HAND[o.name] = {v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > .3}
RAYS = [Vector(d) for d in ((.3, .2, .93), (-.8, .5, .33), (.1, -.95, -.3), (.85, .1, -.5), (-.2, .95, .2), (-.3, -.2, -.93), (-.75, -.6, .25))]
def inside(tree, p):
    """Dentro se quase todos os raios saem por uma parede virada para fora (um pode escapar pelo buraco de onde saiu a mao)."""
    n = 0
    for d in RAYS:
        _, normal, _, _ = tree.ray_cast(p, d)
        if normal is None or normal.dot(d) <= 0: n += 1
        if n > 1: return False
    return True
names = sorted(bpy.data.actions.keys()) if ACTS == "todos" else ACTS.split(",")
for i, name in enumerate(names):
    if i % int(OF) != int(PART) or name == "atirar": continue
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; last = int(a.frame_range[1]); bad = {k: [] for k in ARMS}; hold = []; low = {k: 9 for k in ARMS}
    span = {"montante_sacar": (12, last), "montante_guardar": (0, 40), "cajado_sacar": (12, last), "cajado_guardar": (0, 42)}.get(name, (0, last))      # fora disso a espada esta nas costas
    for f in range(span[0], span[1] + 1, 2):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); trees = []
        for o in BODY:
            e = o.evaluated_get(dg); me = e.to_mesh(); vs = [o.matrix_world @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
            trees.append(BVHTree.FromPolygons(vs, [p for p in polys if not any(v in HAND[o.name] for v in p)]))
            if o.name == "Pele": hand = [vs[v] for v in HAND["Pele"] if o.data.vertices[v].co.x < 0]
            e.to_mesh_clear()
        b = rig.pose.bones["handslot.r"]; m = rig.matrix_world @ b.matrix @ rig.data.bones["handslot.r"].matrix_local.inverted(); at = rig.data.bones["handslot.r"].head_local; c = m @ at; d = (m.to_3x3() @ Vector((0, -1, 0))).normalized(); w = rig.pose.bones["wrist.r"]; c = rig.matrix_world @ w.matrix @ w.bone.matrix_local.inverted() @ at      # o meio da mao, mesmo com a haste correndo dentro dela
        for k, o in ARMS.items():
            me = o.data; pts = [m @ v.co for v in me.vertices]; deep = 0; low[k] = min(low[k], min(p.z for p in pts))
            for p in pts:
                if (p - c).dot(d) < .10 and (p - c).dot(d) > -.08: continue
                for t in trees:
                    if inside(t, p): deep = max(deep, t.find_nearest(p)[3])
            if deep > .004: bad[k].append((f, round(deep * 100, 1)))
        far = [((q := v - c) - d * q.dot(d)).length - .012 for v in hand if abs((v - c).dot(d)) < .06]; hold.append(min(far))
    print("CONFERE", name, "quadros", len(hold), *[f"{k}: {len(v)} quadros, pior {max(v, key=lambda q: q[1]) if v else 0}" for k, v in bad.items()], "altura minima", {k: round(v * 100) for k, v in low.items()}, f"{[(f, d) for v in bad.values() for f, d in v][:12]} dedo no cabo: entra no maximo {-min(hold) * 100:.2f} cm, folga maxima {max(hold) * 100:.2f} cm", flush=True)
