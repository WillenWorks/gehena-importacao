"""A mao esquerda no cabo da espada de duas maos, quadro a quadro. Uso: blender --background <arquivo.blend> --python confere_duas_maos.py -- <movimentos>
fora: distancia do meio da mao ao eixo do cabo (cm); torta: angulo entre a pegada dos dedos e o cabo; entre: distancia entre as duas maos ao longo do cabo (cm)."""
import bpy, sys, math
from mathutils import Vector
rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); GRIP = Vector((.076, 0, -.032))
def move(b): b = rig.pose.bones[b]; return b.matrix @ b.bone.matrix_local.inverted()
def slot_l(r): b = rig.pose.bones["handslot.l"]; return (b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))).normalized()      # a direcao que os dedos seguem
for name in sys.argv[sys.argv.index("--") + 1].split(","):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; out = []
    for f in range(0, int(a.frame_range[1]) + 1):
        sc.frame_set(f); h = rig.pose.bones["handslot.r"]; q = (h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted()); c = h.matrix.translation; way = (q @ Vector((0, -1, 0))).normalized()
        w = rig.pose.bones["wrist.l"]; r = w.matrix.to_3x3() @ w.bone.matrix_local.to_3x3().inverted(); m = w.matrix.translation + r @ GRIP; d = m - c; along = d.dot(way); out.append((f, (d - way * along).length * 100, math.degrees(slot_l(r).angle(way)), -along * 100))
    bad = [(o[0], round(o[1], 1), round(o[2])) for o in out if o[1] > 1.2 or o[2] > 20]
    print("MAOS", name, f"| fora {max(o[1] for o in out):.1f} | torta {max(o[2] for o in out):.0f} | entre {min(o[3] for o in out):.1f} a {max(o[3] for o in out):.1f} | ruins {len(bad)} de {len(out)}", bad[::max(len(bad) // 8, 1)], flush=True)
