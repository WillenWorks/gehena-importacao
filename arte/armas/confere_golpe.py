"""Para onde a arma aponta e onde esta a ponta dela, a cada 0,02 s. Uso: blender --background <arquivo.blend> --python confere_golpe.py -- <movimento> <comprimento em m>
frente: alcance da ponta; lado: + para a direita dele; alto: altura; aponta: graus (0 frente, + para fora) e elevacao; veloz: m/s da ponta."""
import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); L = float(A[1]) if len(A) > 1 else .5; a = bpy.data.actions[A[0]]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; out = []; old = None
def at(f): sc.frame_set(int(f)); h = rig.pose.bones["handslot.r"]; w = (h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))).normalized(); return h.matrix.translation + w * L, w
fps = sc.render.fps
for f in range(int(a.frame_range[1]) + 1):
    t, w = at(f); v = (t - old).length * fps if old else 0; old = t; out.append((f / fps, t, w, v))
top = max(out, key=lambda o: o[3])[0]; far = max(out, key=lambda o: -o[1].y)[0]
print("GOLPE", A[0], f"mais veloz em {top:.2f} s; mais longe em {far:.2f} s;", " ".join(f"[{s:.2f} fr{-t.y:.2f} ld{-t.x:+.2f} al{t.z:.2f} ap{math.degrees(math.atan2(-w.x, -w.y)):.0f}/{math.degrees(math.asin(w.z)):.0f} v{v:.0f}]" for s, t, w, v in out[::2] if top - .10 <= s <= max(top, far) + .06), flush=True)
