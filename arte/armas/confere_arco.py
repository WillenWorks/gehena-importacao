"""Confere o arco quadro a quadro: arco, corda e flecha contra o corpo; mao e antebraco direitos contra a cabeca e o tronco; e se a corda esta mesmo nos dedos.
Uso: blender --background <arquivo.blend> --python confere_arco.py -- <movimentos> [passo]"""
import bpy, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import armas
ACTS, STEP = (sys.argv[sys.argv.index("--") + 1:] + ["2"])[:2]; rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); BOW, ARROW_ = armas.bow(rig), armas.arrow(rig); QUIVER_, BACK_ = armas.quiver(rig), armas.bow_back(rig); PARTS = [BOW, ARROW_, QUIVER_, BACK_]; BODY = [bpy.data.objects[n] for n in ("Pele", "Roupa", "Regata", "Short", "Rosto") if n in bpy.data.objects]
for o in (*PARTS, *BODY):
    m = o.modifiers.get("Contorno"); o.modifiers.remove(m) if m else None
FREE = armas.bow(rig); FREE.modifiers.clear(); cords = 9 * 6; NB = len(BOW.data.vertices) - cords
def group(o, side, names): ids = {g.index for g in o.vertex_groups if g.name.endswith(side) and g.name.split(".")[0].rstrip("123") in names}; return {v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > .3}
HANDS = ("hand", "wrist", "indicador", "medio", "anelar", "minimo", "polegar"); LOW = (*HANDS, "torcao", "lowerarm", "cotovelo")
L_ = {o.name: group(o, ".l", HANDS) for o in BODY}; R_ = {o.name: group(o, ".r", HANDS) for o in BODY}; RA = {o.name: group(o, ".r", (*LOW, "upperarm", "giro", "ombro")) for o in BODY}; ARM_R = group(BODY[0], ".r", LOW)
RAYS = [Vector(d) for d in ((.3, .2, .93), (-.8, .5, .33), (.1, -.95, -.3), (.85, .1, -.5), (-.2, .95, .2), (-.3, -.2, -.93), (-.75, -.6, .25))]
def inside(t, p):
    n = 0
    for d in RAYS:
        _, w, _, _ = t.ray_cast(p, d)
        if w is None or w.dot(d) <= 0: n += 1
        if n > 1: return False
    return True
def mesh(o, dg): e = o.evaluated_get(dg); me = e.to_mesh(); vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return vs, fs
WHERE = {}
def deep(ps, trees):
    d, p = max(((t.find_nearest(p)[3], tuple(p)) for p in ps for t in trees if inside(t, p)), default=(0, None))
    if d > .004: b = min((b for b in rig.pose.bones if b.bone.use_deform or True), key=lambda b: ((b.head + b.tail) / 2 - Vector(p)).length); WHERE[b.name] = max(WHERE.get(b.name, 0), round(d * 100, 1))
    return d * 100
for name in ACTS.split(","):
    WHERE.clear(); a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; last = int(a.frame_range[1]); drawn = name.startswith("arco_"); out = {k: [] for k in (("arco", "corda", "flecha", "mao", "aljava", "folga") if drawn else ("aljava", "guardado"))}
    for f in range(0, last + 1, int(STEP)):
        s = f / sc.render.fps; sc.frame_set(f); bpy.context.view_layer.update(); off, pull = armas.string_to_hand(rig, BOW, name, s); dg = bpy.context.evaluated_depsgraph_get(); B = {o.name: mesh(o, dg) for o in BODY}
        rest = [BVHTree.FromPolygons(v, [p for p in q if not any(i in L_[n] or i in R_[n] for i in p)]) for n, (v, q) in B.items()]; core = [BVHTree.FromPolygons(v, [p for p in q if not any(i in RA[n] for i in p)]) for n, (v, q) in B.items()]
        v, _ = mesh(QUIVER_, dg); every = [BVHTree.FromPolygons(*B[n]) for n in B]; out["aljava"].append((f, round(deep([p for p in v[::3]], every), 1)))
        if name in armas.BOW_SWING:                             # o arco saindo das costas: confere no caminho
            armas.bow_carry(rig, FREE, name, s, 0); bpy.context.view_layer.update(); hand = rig.matrix_world @ rig.pose.bones["handslot.l"].head; v = [FREE.matrix_world @ p.co for p in FREE.data.vertices]; out["guardado"].append((f, round(deep([p for p in v[::3] if (p - hand).length > .09], rest), 1))); low = 0; continue
        if not drawn: v, _ = mesh(BACK_, dg); out["guardado"].append((f, round(deep(v[::4], every), 1))); low = min([low, *[p.z for p in v]]) if f else min(p.z for p in v); continue
        v, _ = mesh(BOW, dg); hand = rig.matrix_world @ rig.pose.bones["handslot.l"].head; out["arco"].append((f, round(deep([p for p in v[:NB:3] if (p - hand).length > .09], rest), 1)))
        cs = [sum(v[NB + i * 6:NB + i * 6 + 6], Vector()) / 6 for i in range(9)]; line = [p.lerp(q, k / 10) for p, q in zip(cs, cs[1:]) for k in range(10)]; out["corda"].append((f, round(deep(line, rest), 1)))
        if armas.within(armas.HELD, name, s): v, _ = mesh(ARROW_, dg); out["flecha"].append((f, round(deep([p for p in v[::2] if (p - hand).length > .07], rest), 1)))
        out["mao"].append((f, round(deep([B["Pele"][0][i] for i in list(ARM_R)[::3]], core), 1)))
        if armas.within(armas.ON_CORD, name, s): out["folga"].append((f, round(off, 2)))
    print("ARCO", name, "perto de", WHERE, *[f"{k}: pior {max(v, key=lambda x: x[1]) if v else '-'} em {sum(x[1] > .4 for x in v)} quadros {[x for x in v if x[1] > .4][:14]};" for k, v in out.items()], "" if drawn else f"altura minima do arco guardado {low * 100:.0f} cm", flush=True)
