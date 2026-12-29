"""Uma pessoa por vez: giro (todas) e andar, correr e parar (cabelo comprido). Uso: blender --background ../corpo_medio/molde_medio.blend --python filme.py -- <pasta com corpo.png e rosto.png> <M1..F10> <giro|passo|rosto>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; OUT_, WHO, KIND = A; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT_, "nenhum", "fem"]
exec(compile(open(os.path.join(HERE, "prova.py"), encoding="utf8").read(), "prova.py", "exec")); from expressoes import mood_at; import balanco
sc.eevee.taa_render_samples = 6; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.150, .142, .148, 1); MOODS = g["MOODS"]
name, title, make = next(q for q in E.MALE + E.FEMALE if q[0] == "Cabelo_" + WHO)
for k in FEM: k.value = 1 if WHO[0] == "F" else 0
h = F.Hair(name, sum(map(ord, name))); h.body = TREE; make(h); o = h.make(rig, ALL); keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); sway = balanco.Sway(rig); FPS = 60; R = 30
def pose(a, s):
    act = bpy.data.actions[a]; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; f = (s * FPS) % act.frame_range[1]; sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(a, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
def mood(**m):
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}
seed = sum(map(ord, WHO)); START = (seed % 7) * .37
if KIND == "giro":
    for i in range(-20, 120):
        pose("parado", START + (i + 20) / R); s = i / R; b = max(0, 1 - abs(s - 1.2 - seed % 5 * .1) / .1); mood(piscando=b); [sway.step(1 / R / 2) for _ in range(2)]
        if i >= 0: shoot(f"giro_{i:03d}", 360 * i / 120, 7, .92, (300, 372), (0, .01, 1.375))
elif KIND == "passo":
    SEQ = [("parado", .8, 0), ("andar", 1.8, 1.31), ("correr", 2.6, 3.88), ("parado", 1.8, 0)]; n = 0; last = None; total = sum(round(d * R) for _, d, _ in SEQ); speed = 0
    for j, (a, d, v) in enumerate(SEQ):
        hold = snap() if j else None
        for i in range(round(d * R)):
            pose(a, i / R); k = min((i + 1) / 7, 1); k = k * k * (3 - 2 * k); speed += (v - speed) * .28
            if hold and k < 1:
                now = snap(); rig.animation_data.action = None
                for b in rig.pose.bones: q, p = hold[b.name]; r, t = now[b.name]; b.rotation_quaternion = q.slerp(r if q.dot(r) >= 0 else -r, k); b.location = p.lerp(t, k)
            for _ in range(3): sway.step(1 / R / 3, Vector((0, speed / R / 3, 0)))
            shoot(f"passo_{n:03d}", 215 - 130 * n / total, 14, 2.05, (400, 500), (0, 0, .93)); n += 1
else:
    LIST = [("neutro", {}), ("alegria", dict(alegria=1)), ("bravo", dict(bravo=1)), ("surpreso", dict(surpreso=1)), ("triste", dict(triste=1)), ("grito", dict(grito=1))]
    for i, (n_, m) in enumerate(LIST): pose("parado", 1); mood(**m); shoot(f"cara_{i}", 18, 4, .50, (360, 400), (0, 0, 1.55))
print("FEITO", WHO, KIND)
