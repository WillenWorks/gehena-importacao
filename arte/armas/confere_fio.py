"""O fio vai na frente? E o braco, abre? Uso: blender --background <arquivo.blend> --python confere_fio.py -- <mov>:<contato em s>:<comprimento em m>[:2] ...
fio: graus entre o fio e o caminho da lamina (0 corta, 90 bate de lado); 2 = lamina de dois fios. braco: ombro ao punho, 1 = reto. mao: distancia do punho ao meio do peito, em metros."""
import bpy, sys, math
from mathutils import Vector
rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); fps = sc.render.fps; B = rig.pose.bones
def D(b): p = B[b]; return p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted()
R = {b.name: b.head_local for b in rig.data.bones}; ARM = {s: (R["upperarm." + s] - R["lowerarm." + s]).length + (R["lowerarm." + s] - R["wrist." + s]).length for s in "lr"}
for spec in sys.argv[sys.argv.index("--") + 1:]:
    name, hit, L, *two = spec.split(":"); hit, L = float(hit), float(L); a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; o = []
    for f in range(int(a.frame_range[1]) + 1):
        sc.frame_set(f); q = D("handslot.r"); w = (q @ Vector((0, -1, 0))).normalized(); o.append((B["handslot.r"].matrix.translation + w * L, w, (q @ Vector((-1, 0, 0))).normalized(), *[(B["wrist." + s].head - B["upperarm." + s].head).length / ARM[s] for s in "rl"], (B["wrist.r"].head - (B["upperarm.r"].head + B["upperarm.l"].head) / 2).length))
    rows = []
    for f in range(1, len(o) - 1):
        v = (o[f + 1][0] - o[f - 1][0]) * fps / 2; w = o[f][1]; flat = v - w * v.dot(w); e = o[f][2]; ang = math.degrees(e.angle(flat)) if flat.length > .5 else 0; ang = min(ang, 180 - ang) if two else ang; rows.append((f / fps, ang, flat.length, v.length))
    top = max(r[2] for r in rows); fast = [r for r in rows if hit - .09 <= r[0] <= hit + .035]; k = min(rows, key=lambda r: abs(r[0] - hit)); c = o[round(hit * fps)]; w = c[1]
    print("FIO", name, f"no contato {k[1]:.0f} graus, pior na descida {max(r[1] for r in fast):.0f}; ponta a {k[3]:.0f} m/s no contato (maximo {top:.0f}); braco dir {c[3]:.2f} esq {c[4]:.2f}; mao a {c[5]:.2f} m; aponta {math.degrees(math.atan2(-w.x, -w.y)):.0f}/{math.degrees(math.asin(w.z)):.0f}; ponta frente {-c[0].y:.2f} lado {-c[0].x:+.2f} alto {c[0].z:.2f}; maior mao {max(x[5] for x in o):.2f}", " ".join(f"{r[0]:.2f}:{r[1]:.0f}" for r in fast), flush=True)
