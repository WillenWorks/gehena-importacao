"""Arma de prova, so para as fotos: mostra para onde a mao aponta. Nao vai para o jogo."""
import bpy, math
from mathutils import Vector
def sword(rig, side="r"):
    K = .00175; b = rig.data.bones["handslot." + side]; o = b.head_local; V, F, M = [], [], []
    def box(y0, y1, wx, wz, wx1, wz1, mat):                      # ao longo de -Y (lado do polegar); o fio olha para os dedos (X)
        n = len(V)
        for y, a, c in ((y0, wx, wz), (y1, wx1, wz1)): V.extend(o + Vector((sx * a, -y, sz * c)) for sx, sz in ((-1, 0), (0, -1), (1, 0), (0, 1)))
        F.extend([(n, n + 1, n + 2, n + 3), (n + 7, n + 6, n + 5, n + 4)] + [(n + i, n + 4 + i, n + 4 + (i + 1) % 4, n + (i + 1) % 4) for i in range(4)]); M.extend([mat] * 6)
    box(-.075, .055, .013, .013, .013, .013, 1); box(-.095, -.075, .02, .02, .02, .02, 2); box(.055, .075, .062, .018, .062, .018, 2); box(.075, .50, .026, .008, .023, .007, 0); box(.50, .60, .023, .007, .001, .001, 0)
    m = bpy.data.meshes.new("Arma"); m.from_pydata([v[:] for v in V], [], F); obj = bpy.data.objects.new("Arma", m); bpy.context.collection.objects.link(obj)
    for name, c in (("aco", (.42, .44, .46, 1)), ("couro", (.10, .05, .03, 1)), ("latao", (.36, .24, .09, 1)), ("arma linha", (.035, .018, .012, 1))):
        t = bpy.data.materials.new(name); t.use_nodes = True; nt = t.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = c; u = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], u.inputs[0]); t.use_backface_culling = name == "arma linha"; m.materials.append(t)
    for p, i in zip(m.polygons, M): p.material_index = i
    import bmesh
    k = bmesh.new(); k.from_mesh(m); bmesh.ops.recalc_face_normals(k, faces=k.faces); k.to_mesh(m); k.free()
    s = obj.modifiers.new("Contorno", "SOLIDIFY"); s.thickness = .0045; s.offset = 1; s.use_flip_normals = True; s.material_offset = 3; s.material_offset_rim = 3
    g = obj.vertex_groups.new(name="handslot." + side); g.add(range(len(V)), 1, "REPLACE"); a = obj.modifiers.new("Ossos", "ARMATURE"); a.object = rig; return obj
