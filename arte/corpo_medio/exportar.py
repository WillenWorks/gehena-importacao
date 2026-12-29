"""Exporta para a Unity. Uso: blender --background molde_medio.blend --python exportar.py -- <pasta de destino>"""
import bpy, sys, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from expressoes import FACE
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True); rig = bpy.data.objects["Esqueleto"]; fps = bpy.context.scene.render.fps
sys.path.insert(0, os.path.join(HERE, "..", "armas")); import armas
for piece in ("faca", "espada", "gladio", "punhal", "machado", "montante", "cajado", "varinha", "adaga", "cetro", "martelo", "mateira"): o = armas.hang(rig, piece); o.name = piece.capitalize(); o.parent = rig      # uma malha por arma, presa so a mao
for piece in ("faca", "espada", "gladio", "punhal", "machado", "varinha", "adaga", "cetro", "martelo", "mateira"): o = armas.stowed(rig, piece, True); o.name = piece.capitalize() + "Bainha"; o.parent = rig
o = armas.slung(rig, True); o.name = "MontanteBainha"; o.parent = rig
o = armas.bracer(rig); o.name = "Vembrassa"; o.parent = rig
o = armas.belt(rig); o.name = "Cinto"; o.parent = rig
o = armas.shield(rig); o.name = "Escudo"; o.parent = rig
for name, o in (("Arco", armas.bow(rig)), ("Flecha", armas.arrow(rig)), ("Aljava", armas.quiver(rig)), ("AljavaVazia", armas.quiver(rig, 0)), ("Correia", armas.baldric(rig))): o.name = name; o.parent = rig      # o arco leva a forma "Puxado"
for o in bpy.data.objects:
    if o.type == "MESH":
        o.modifiers.remove(o.modifiers["Contorno"]); o.data.materials.pop(index=1)
        if "contorno" in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups["contorno"])      # a grossura da linha ja esta na cor do ponto
# Corpo mais leve para a distancia normal do jogo, com o mesmo esqueleto e a mesma pintura. O rosto fica igual, por causa das expressoes.
from mathutils.kdtree import KDTree
for name, keep in (("Pele", .30), ("Roupa", .36)):
    o = bpy.data.objects[name]; src = o.data; o.shape_key_clear() if len(src.shape_keys.key_blocks) == 1 else None
    kd = KDTree(len(src.vertices)); [kd.insert(v.co, v.index) for v in src.vertices]; kd.balance(); soft = [None] * len(src.vertices)
    for l, n in zip(src.loops, src.corner_normals): soft[l.vertex_index] = n.vector.copy()
    far = o.copy(); far.data = src.copy(); far.name = name + "Longe"; bpy.context.scene.collection.objects.link(far)
    if "custom_normal" in far.data.attributes: far.data.attributes.remove(far.data.attributes["custom_normal"])
    m = far.modifiers.new("Leve", "DECIMATE"); m.ratio = keep; far.modifiers.move(len(far.modifiers) - 1, 0); bpy.context.view_layer.objects.active = far; bpy.ops.object.modifier_apply(modifier="Leve")
    for v in far.data.vertices:                                   # no maximo 4 ossos por ponto, somando 1
        g = sorted(((x.weight, x.group) for x in v.groups), reverse=True); t = sum(w for w, _ in g[:4])
        for i, (w, k) in enumerate(g): far.vertex_groups[k].add([v.index], w / t, "REPLACE") if i < 4 else far.vertex_groups[k].remove([v.index])
    far.data.normals_split_custom_set_from_vertices([soft[kd.find(v.co)[1]] for v in far.data.vertices])
    print("LEVE", name, sum(len(p.vertices) - 2 for p in src.polygons), "->", sum(len(p.vertices) - 2 for p in far.data.polygons), "rosto", sum(len(p.vertices) - 2 for p in bpy.data.objects["Rosto"].data.polygons))
import respiracao
for name in ("Pele", "PeleLonge", "Roupa", "RoupaLonge"): print("AR", name, round(respiracao.shape(bpy.data.objects[name]) * 1000, 1), "mm")
# A velocidade natural do passo (RunPace e WalkPace do jogo) sai de armas/pisada.py.
rig.animation_data_create()
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "pessoa.fbx"), object_types={"ARMATURE", "MESH"}, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, apply_scale_options="FBX_SCALE_UNITS", colors_type="LINEAR", axis_forward="-Z", axis_up="Y",
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=.1, path_mode="STRIP")
for a, b in (("corpo_pronto", "corpo"), ("rosto_jogo_medio", "rosto"), ("pincel", "pincel"), ("../armas/armas_aprendiz", "armas")): shutil.copy(os.path.join(HERE, a + ".png"), os.path.join(OUT, f"pessoa_{b}.png"))
# Uma linha por instante: movimento, segundo, expressoes.
with open(os.path.join(OUT, "pessoa_expressoes.txt"), "w", newline="\n") as f:
    for name, keys in FACE.items():
        for s, m in keys: f.write(f"{name} {s:g} " + ",".join(f"{k}={v:g}" for k, v in m.items() if v) + "\n")
print("EXPORTADO", os.path.getsize(os.path.join(OUT, "pessoa.fbx")) // 1024, "KB")
