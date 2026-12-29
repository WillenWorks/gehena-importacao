"""Filme do Aprendiz com as armas. Uso: blender --background <arquivo.blend> --python filme.py -- <pasta> <parte> <partes>"""
import sys, os, json, runpy, bpy
from mathutils import Vector
OUT, PART, OF = sys.argv[sys.argv.index("--") + 1:][:3]; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); ARMS = {k: armas.hang(rig, k) for k in ("faca", "espada", "gladio")}; ARMS["escudo"] = armas.shield(rig); ARMS["costas"] = armas.on_back(rig); ARMS["bainha"] = armas.stowed(rig, "gladio", True); ARMS["guardada"] = armas.stowed(rig, "gladio", False); ARMS["cinto"] = armas.belt(rig); FPS = sc.render.fps
def pose(name, s):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = min(s * FPS, a.frame_range[1]); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
def snap(): return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}, {b.name: b.value for b in keys}
def join(before, s0, name, s, k):
    pose(before, s0); q, m = snap(); pose(name, s); now, n = snap(); rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + n[b.name] * k
    bpy.context.view_layer.update()
def long_(n): return bpy.data.actions[n].frame_range[1] / FPS
G, T, P, C = "aprendiz_guarda", "aprendiz_talho", "aprendiz_pancada", "aprendiz_estocada"; ALL = (0, -.20, .98); SIDE_ = (0, -.05, .88)
# titulo, arma, movimentos, velocidade, camera de, ate, inclinacao, tamanho, onde
SHOTS = [("A pegada, dedos juntos", "espada", [G, G, G], 1, -140, 110, 14, .62, "mao"),
    ("Correr, de lado", "espada", ["correr"] * 4, 1, 90, 90, 5, 2.2, SIDE_), ("Correr, câmera lenta", "espada", ["correr"], .35, 60, 20, 14, 2.2, SIDE_), ("Andar", "faca", ["andar"] * 3, 1, 75, 40, 10, 2.2, SIDE_),
    ("Talho", "espada", [G, T], 1, 50, 50, 13, 2.6, ALL), ("Talho, câmera lenta", "espada", [T], .4, 80, 10, 10, 2.6, ALL),
    ("Pancada", "espada", [G, P], 1, 50, 50, 13, 2.6, ALL), ("Pancada, câmera lenta", "espada", [P], .4, 85, 20, 10, 2.6, ALL),
    ("Estocada", "faca", [G, C], 1, 50, 50, 13, 2.6, ALL), ("Estocada, câmera lenta", "faca", [C], .4, 85, 20, 10, 2.6, ALL),
    ("Lutando, na câmera do jogo", "espada", [G, T, C, P, G], 1, 45, 45, 38, 2.9, ALL)]
n = 0; cuts = []
for title, arm, acts, speed, y0, y1, pitch, size, where in SHOTS:
    ends, total = [], 0.0
    for a in acts: total += long_(a) / speed; ends.append(total)
    count = round(total * FPS); cuts.append((n, title))
    for k, o in ARMS.items(): o.hide_render = k not in arm.split("+")
    for i in range(count):
        if n % OF == PART:
            t = i / FPS; k = next((j for j, e in enumerate(ends) if t < e), len(acts) - 1); own = t - (ends[k - 1] if k else 0)
            if k > 0 and own < .16 and acts[k] != acts[k - 1]: u = (own * FPS + 1) / (.16 * FPS + 1); join(acts[k - 1], long_(acts[k - 1]), acts[k], own * speed, u * u * (3 - 2 * u))
            else: pose(acts[k], own * speed)
            shoot(f"f_{n:04d}", y0 + (y1 - y0) * i / count, pitch, size, (640, 720), tuple(rig.matrix_world @ rig.pose.bones["handslot.r"].head + Vector((0, 0, .06))) if where == "mao" else where)
        n += 1
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w"))
