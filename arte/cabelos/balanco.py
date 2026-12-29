"""O cabelo comprido chega depois do corpo: cada osso dele persegue o lugar de repouso como um pendulo com freio, e nunca entra no tronco.
A mesma conta vai para o jogo."""
from mathutils import Vector, Matrix
import estilos as E, fio as F
STIFF, DAMP, AIR, HEAVY = 150.0, 13.0, 2.0, 2.0                              # mola, freio, vento contrario e peso
class Sway:
    def __init__(self, rig):
        self.rig = rig; self.links = []
        for c, pts in E.CHAINS.items():
            n = [f"cabelo_{c.split('.')[0]}{i + 1}" + ("." + c.split(".")[1] if "." in c else "") for i in range(len(pts))]
            for i, name in enumerate(n):
                b = rig.data.bones[name]; end = rig.data.bones[n[i + 1]].head_local if i + 1 < len(n) else b.head_local + (b.head_local - rig.data.bones[n[i - 1]].head_local); self.links.append((rig.pose.bones[name], end.copy()))
        self.p = {}; self.v = {}; self.was = Vector((0, 0, 0))
    def rest(self):
        for b, _ in self.links: b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (1, 0, 0, 0)
    def step(self, dt, move=Vector((0, 0, 0))):
        """move = quanto a pessoa andou no mundo neste quadro (o corpo fica parado na cena)."""
        import bpy
        self.rest(); bpy.context.view_layer.update(); chest = self.rig.pose.bones["chest"]; C = chest.matrix @ chest.bone.matrix_local.inverted(); Ci = C.inverted(); now = {}; speed = -move / dt; push = (speed - self.was) / dt; self.was = speed; push = push.normalized() * min(push.length, 14) if push.length else push
        for b, end in self.links:
            parent = now.get(b.parent.name) or b.parent.matrix; m = parent @ b.parent.bone.matrix_local.inverted() @ b.bone.matrix_local; head = m.translation.copy(); want = m @ (b.bone.matrix_local.inverted() @ end); L = (want - head).length; p = self.p.get(b.name, want); v = self.v.get(b.name, Vector((0, 0, 0)))
            v = v + ((want - p) * STIFF - v * DAMP - (v + speed) * AIR - push * .3 + Vector((0, 0, -HEAVY))) * dt; q = p + v * dt; q = head + (q - head).normalized() * L
            loc = Ci @ q; r0 = (Vector((end.x, end.y - .01))).length; flat = Vector((loc.x, loc.y - .01)); r = flat.length
            if end.z < 1.40 and r < r0 * .98 and r > 1e-4: flat *= r0 * .98 / r; q = C @ Vector((flat.x, flat.y + .01, loc.z)); q = head + (q - head).normalized() * L
            a, d = (want - head).normalized(), (q - head).normalized()
            if a.angle(d) > .6: d = a.slerp(d, .6 / a.angle(d)); q = head + d * L
            self.v[b.name] = (q - p) / dt if (q - p).length < .5 else Vector((0, 0, 0)); self.p[b.name] = q
            turn = a.rotation_difference(d).to_matrix().to_4x4(); new = Matrix.Translation(head) @ turn @ Matrix.Translation(-head) @ m; now[b.name] = new; b.rotation_quaternion = (m.inverted() @ new).to_quaternion()
