"""Filme das outras armas do Espadachim. Uso: blender --background <arquivo.blend> --python filme_armas.py -- <pasta> <parte> <partes>"""
import sys, os, json, runpy, bpy
from mathutils import Vector
OUT, PART, OF = sys.argv[sys.argv.index("--") + 1:][:3]; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps; ARMS = {k: armas.hang(rig, k) for k in ("gladio", "punhal", "machado", "montante")}
ARMS.update(escudo=armas.shield(rig), vembrassa=armas.bracer(rig), cinto=armas.belt(rig), costas=armas.slung(rig, False), bainha_montante=armas.slung(rig, True)); ARMS.update({"bainha_" + k: armas.stowed(rig, k, True) for k in ("gladio", "punhal", "machado")})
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
ALL = (0, -.24, .92); SIDE = (0, -.05, .92)
L, F, M, D = (["lamina_talho", "lamina_reves", "lamina_fundo"], ["faca_estocada", "faca_corte", "faca_abre"], ["machado_ceifa", "machado_gancho", "machado_fenda"], ["montante_estocada", "montante_varre", "montante_talho"])
# titulo, arma, no braco esquerdo, movimentos, velocidade, camera de, ate, inclinacao, tamanho, onde
SHOTS = [("Espada curta sozinha", "gladio", "", ["lamina_guarda", *L], 1, -50, -50, 13, 2.6, ALL), ("Espada curta, câmera lenta", "gladio", "", L, .45, -85, 25, 10, 2.6, ALL),
    ("Faca", "punhal", "", ["faca_guarda", *F], 1, -50, -50, 13, 2.5, ALL), ("Faca, câmera lenta", "punhal", "", F, .45, -85, 25, 10, 2.5, ALL),
    ("Machado", "machado", "", ["machado_guarda", *M], 1, -50, -50, 13, 2.8, ALL), ("Machado, câmera lenta", "machado", "", M, .45, -85, 25, 10, 2.8, ALL),
    ("Machado e escudo", "machado", "escudo", ["escudo_guarda", "escudo_talho", "escudo_investida", "escudo_fenda"], 1, -40, -20, 13, 2.7, ALL),
    ("Duas mãos: sacar e guardar", "montante", "", ["montante_sacar", "montante_guarda", "montante_guardar"], 1, 35, 35, 12, 2.8, SIDE), ("Sacar e guardar, por trás", "montante", "", ["montante_sacar", "montante_guarda", "montante_guardar"], 1, 150, 150, 12, 2.8, SIDE),
    ("Espada de duas mãos", "montante", "", ["montante_guarda", *D], 1, -50, -50, 13, 3.0, ALL), ("Duas mãos, câmera lenta", "montante", "", D, .45, -85, 25, 10, 3.0, ALL),
    ("Duas mãos: aparar e correr", "montante", "", ["montante_aparar", "montante_aparar_alto", "montante_correr", "montante_correr", "montante_correr"], .9, 30, 60, 12, 2.7, SIDE),
    ("Vembrassa no braço esquerdo", "gladio", "vembrassa", ["lamina_guarda", "lamina_fundo", "lamina_reves"], .8, 60, 20, 12, 2.2, SIDE)]
n = 0; cuts = []
for title, arm, left, acts, speed, y0, y1, pitch, size, where in SHOTS:
    speeds = [1 if a.endswith("_guarda") else speed for a in acts]; ends, total = [], 0.0
    for a, v in zip(acts, speeds): total += long_(a) * (.6 if a.endswith("_guarda") else 1) / v; ends.append(total)
    count = round(total * FPS); cuts.append((n, title))
    for i in range(count):
        if n % OF == PART:
            t = i / FPS; k = next((j for j, e in enumerate(ends) if t < e), len(acts) - 1); own = t - (ends[k - 1] if k else 0); s = own * speeds[k]
            if k > 0 and own < .16 and acts[k] != acts[k - 1]: u = (own * FPS + 1) / (.16 * FPS + 1); join(acts[k - 1], (ends[k - 1] - (ends[k - 2] if k > 1 else 0)) * speeds[k - 1], acts[k], s, u * u * (3 - 2 * u))
            else: pose(acts[k], s)
            back = arm == "montante" and (acts[k] == "montante_sacar" and s < .20 or acts[k] == "montante_guardar" and s >= .70)
            for q, o in ARMS.items(): o.hide_render = not (q == arm and not back or q == "costas" and back or q == "bainha_" + arm or q == "cinto" or q == left)
            shoot(f"f_{n:04d}", y0 + (y1 - y0) * i / count, pitch, size, (640, 720), where)
        n += 1
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w"))
