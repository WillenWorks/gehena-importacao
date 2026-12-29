"""Fotos de conferencia. Uso: blender --background ../corpo_medio/molde_medio.blend --python prova.py -- <pasta> <nomes separados por virgula> [far] [cores]"""
import sys, os, runpy, bpy, math
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; OUT, NAMES = A[0], A[1].split(","); FAR = "far" in A
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(HERE, "..", "corpo_medio", "fotos.py")); shoot, sc, rig = g["shoot"], g["sc"], g["rig"]; sys.path.insert(0, HERE)
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.30, .285, .28, 1); sc.eevee.taa_render_samples = 8
import estilos as E, fio as F, tinta; tinta.color(open(os.path.join(OUT, 'cor.txt')).read().strip() if os.path.exists(os.path.join(OUT, 'cor.txt')) else '54463D'); from mathutils import Vector; from mathutils.bvhtree import BVHTree
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for c, pts in E.CHAINS.items():
    parent = "head"
    for i, p in enumerate(pts): n = f"cabelo_{c.split('.')[0]}{i + 1}" + ("." + c.split(".")[1] if "." in c else ""); b = rig.data.edit_bones.new(n); b.head = F.to_body(Vector(p)); b.tail = b.head + Vector((0, 0, -.06)); b.parent = rig.data.edit_bones[parent]; parent = n
bpy.ops.object.mode_set(mode="OBJECT")
def mesh_of(names):
    vs, fs = [], []
    for n in names: o = bpy.data.objects[n]; k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[k + i for i in p.vertices] for p in o.data.polygons]
    return vs, fs
SOLID = mesh_of(("Pele", "Roupa")); ALL = mesh_of(("Pele", "Roupa", "Rosto")); TREE = BVHTree.FromPolygons(*SOLID)
if os.path.exists(os.path.join(OUT, "corpo.png")):
    for m, f in (("Corpo", "corpo.png"), ("Corpo linha", "corpo.png"), ("Rosto", "rosto.png"), ("Rosto linha", "rosto.png")):
        for n in bpy.data.materials[m].node_tree.nodes:
            if n.type == "TEX_IMAGE" and "pincel" not in n.image.name: n.image = bpy.data.images.load(os.path.join(OUT, f), check_existing=True)
if "fem" in A or os.environ.get("FEM"): import feminina; feminina.apply(); FEM = [bpy.data.objects[n].data.shape_keys.key_blocks["feminina"] for n in ("Pele", "Roupa", "Rosto")]
else: FEM = []
for name, title, make in E.MALE + E.FEMALE:
    for k in FEM: k.value = 1 if "_F" in name else 0
    if name not in NAMES and NAMES != ["todos"]: continue
    h = F.Hair(name, sum(map(ord, name)), FAR); h.body = TREE; make(h); o = h.make(rig, ALL); print("CABELO", name, title, o["triangulos"])
    long_ = min(v.z for v in h.v) < 735
    for i, (yaw, pitch) in enumerate(((0, 4), (38, 12), (90, 6), (180, 10), (215, 40))): shoot(f"{name}_{i}", yaw, pitch, .74 if long_ else .56, (420, 480), (0, .0, 1.44 if long_ else 1.545))
    bpy.data.objects.remove(o)
