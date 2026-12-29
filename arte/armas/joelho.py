"""Curva do joelho, do quadril e do tornozelo na passada (graus; joelho 0 = perna reta) e a velocidade do joelho (graus por quadro).
blender --background molde_medio.blend --python joelho.py -- andar,correr"""
import bpy, sys, math
rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); B = rig.pose.bones
def ang(a, b): return math.degrees(a.angle(b))
for n in sys.argv[sys.argv.index("--") + 1].split(","):
    a = bpy.data.actions[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; e = int(a.frame_range[1]); K = []; H = []; T = []; X = []
    for f in range(e + 1):
        sc.frame_set(f); h, k, t, d = (B[x].head.copy() for x in ("upperleg.l", "lowerleg.l", "foot.l", "toes.l")); u, l = k - h, t - k
        K.append(ang(u, l)); H.append(math.degrees(math.atan2(-u.y, -u.z))); T.append(ang(l, d - t)); X.append((k.x - (h.x + t.x) / 2) * 100)
    print("JOELHO", n, [round(v) for v in K]); print("  vel", [round(b - a, 1) for a, b in zip(K, K[1:])]); print("  quadril", [round(v) for v in H]); print("  tornozelo", [round(v) for v in T]); print("  lado", [round(v, 1) for v in X])
