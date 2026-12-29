"""Filme da passada com o chao correndo embaixo, para ver o pe travado nele. Uso: blender --background <arquivo.blend> --python passada.py -- <pasta> <parte> <partes>"""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "filme.py"), encoding="utf8").read(); a, b = src.index("# titulo, arma"), src.index("n = 0; cuts = []"); exec(src[:a])
FEET = (0, -.05, .36); BODY_ = (0, -.05, .88); PACE = {"correr": 3.88, "andar": 1.31}
mat = bpy.data.materials.new("Marca"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.23, .19, .16, 1); t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); MARKS = []
for i in range(9):
    me = bpy.data.meshes.new("Marca"); me.from_pydata([(-.42, -.012, -.004), (.42, -.012, -.004), (.42, .012, -.004), (-.42, .012, -.004)], [], [(0, 1, 2, 3)]); me.materials.append(mat); o = bpy.data.objects.new("Marca", me); sc.collection.objects.link(o); MARKS.append(o)
def floor(name, s):
    for i, o in enumerate(MARKS): o.location.y = (i * .30 + PACE[name] * s) % 2.7 - 1.35
SHOTS = [("Andar, velocidade normal", "espada", ["andar"] * 5, 1, 90, 90, 5, 2.2, BODY_), ("Andar, o joelho (lento)", "espada", ["andar"] * 2, .35, 90, 90, 4, 1.25, FEET), ("Andar, de frente", "espada", ["andar"] * 4, 1, 35, 35, 12, 2.2, BODY_),
    ("Correr, velocidade normal", "espada", ["correr"] * 6, 1, 90, 90, 5, 2.2, BODY_), ("Correr, o joelho (lento)", "espada", ["correr"] * 2, .25, 90, 90, 4, 1.25, FEET), ("Andar, na câmera do jogo", "espada", ["andar"] * 4, 1, 45, 45, 38, 2.4, BODY_), ("Correr, na câmera do jogo", "espada", ["correr"] * 5, 1, 45, 45, 38, 2.4, BODY_)]
body = src[b:]; a = "            shoot(f\"f_{n:04d}\""; assert body.count(a) == 1; exec(body.replace(a, "            floor(acts[0], t * speed)\n" + a))
