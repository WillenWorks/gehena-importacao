"""Mede quanto cada junta abre em cada movimento, em graus, e o caminho da mao e da ponta da arma em metros.
Uso: blender --background <arquivo.blend> --python amplitude.py -- <movimentos>"""
import bpy, sys, math
from mathutils import Vector
rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); FPS = sc.render.fps
def D(b): p = rig.pose.bones[b]; return p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted()
def at(b): return rig.pose.bones[b].head.copy()
def read():
    r = {}; hip, chest = D("hips"), D("chest")
    for s, k in (("d", ".r"), ("e", ".l")):
        up, low, foot = at("upperleg" + k), at("lowerleg" + k), at("foot" + k); t = hip.inverted() @ (low - up); r["quadril_" + s] = math.degrees(math.atan2(-t.y, -t.z)); r["joelho_" + s] = math.degrees((low - up).angle(foot - low))
        a, e, w = at("upperarm" + k), at("lowerarm" + k), at("wrist" + k); u = chest.inverted() @ (e - a); r["ombro_frente_" + s] = math.degrees(math.atan2(-u.y, -u.z)) if u.yz.length > .06 else 0; r["ombro_abre_" + s] = math.degrees((u).angle(Vector((0, 0, -1)))); r["cotovelo_" + s] = math.degrees((e - a).angle(w - e))
    f = hip.col[1], chest.col[1]; yaw = [math.degrees(math.atan2(v.x, v.y)) for v in f]; r["giro_quadril"], r["giro_peito"] = yaw; r["torcao"] = yaw[1] - yaw[0]; return r
for name in sys.argv[sys.argv.index("--") + 1].split(","):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; last = int(a.frame_range[1]); R = []; hand, tip, hips, gap = [], [], [], []
    for f in range(last + 1):
        sc.frame_set(f); R.append(read()); b = rig.pose.bones["handslot.r"]; m = b.matrix @ b.bone.matrix_local.inverted(); hand.append(at("wrist.r")); tip.append(m @ (b.bone.head_local + Vector((0, -.45, 0)))); hips.append(at("hips").z); gap.append(abs(at("foot.l").y - at("foot.r").y))
    way = lambda p: sum((y - x).length for x, y in zip(p, p[1:])); fast = max((y - x).length for x, y in zip(tip, tip[1:])) * FPS
    print("AMP", name, f"{last / FPS:.2f}s", " ".join(f"{k} {min(r[k] for r in R):.0f}..{max(r[k] for r in R):.0f}" for k in R[0]), f"| mao anda {way(hand):.2f} m, ponta {way(tip):.2f} m, ponta a {fast:.0f} m/s, passo {max(gap):.2f} m, quadril sobe-desce {(max(hips) - min(hips)) * 100:.0f} cm")
