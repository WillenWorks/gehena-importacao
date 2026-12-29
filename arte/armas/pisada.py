"""Mede a pisada na malha: altura do calcanhar, da planta e da ponta (cm) e lugar do pe (cm, frente negativo), quadro a quadro.
blender --background molde_medio.blend --python pisada.py -- correr,andar"""
import bpy, sys
rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); dg = bpy.context.evaluated_depsgraph_get()
body = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == rig and o.vertex_groups.get("foot.l")]
rig.data.pose_position = "REST"; bpy.context.view_layer.update(); PARTS = {}
for side in "lr":
    pts = []
    for o in body:
        gi = {g.index for g in o.vertex_groups if g.name in ("foot." + side, "toes." + side)}
        for v in o.data.vertices:
            if sum(g.weight for g in v.groups if g.group in gi) > .8: p = o.matrix_world @ v.co; pts.append((p.y, p.z, o.name, v.index))
    lo = min(p[1] for p in pts); sole = [p for p in pts if p[1] < lo + .025]; a = min(p[0] for p in sole); b = max(p[0] for p in sole); L = b - a
    PARTS[side] = {"calc": [p[2:] for p in sole if p[0] > b - .25 * L], "planta": [p[2:] for p in sole if a + .25 * L < p[0] < a + .45 * L], "ponta": [p[2:] for p in sole if p[0] < a + .15 * L]}
    print("PE", side, "comprimento %.1f cm" % (L * 100), {k: len(v) for k, v in PARTS[side].items()}, "chao %.3f" % lo)
rig.data.pose_position = "POSE"
for n in sys.argv[sys.argv.index("--") + 1].split(","):
    a = bpy.data.actions[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; e = int(a.frame_range[1]); prev = None
    for f in range(0, e + 1):
        sc.frame_set(f); dg.update(); m = {o.name: o.evaluated_get(dg) for o in body}; out = {}
        for k, ids in PARTS["l"].items(): q = [m[o].matrix_world @ m[o].data.vertices[i].co for o, i in ids]; w = min(q, key=lambda p: p.z); out[k] = (w.z * 100, sum(p.y for p in q) / len(q) * 100)
        low = min(v[0] for v in out.values()); y = out["planta"][1]
        print("PISA", n, "%2d" % f, "%.2f" % (f / e), " ".join("%s %5.1f" % (k, v[0]) for k, v in out.items()), "| y calc %6.1f planta %6.1f" % (out["calc"][1], y), "vel %5.2f m/s" % ((y - prev) * .6) if prev is not None else "", "CHAO " + "+".join(k for k, v in out.items() if v[0] < .8) if low < .8 else ""); prev = y
