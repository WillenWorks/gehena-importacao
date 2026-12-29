"""Filme do Espadachim com espada curta e escudo. Uso: blender --background <arquivo.blend> --python filme_escudo.py -- <pasta> <parte> <partes>
As pecas trocam de lugar (mao, bainha, costas) como no jogo."""
import sys, os, json, runpy, bpy
from mathutils import Vector, Matrix
OUT, PART, OF = sys.argv[sys.argv.index("--") + 1:][:3]; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 8
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); FPS = sc.render.fps
hand, waist = armas.hang(rig, "gladio"), armas.stowed(rig, "gladio", False); armas.stowed(rig, "gladio", True); armas.belt(rig); sh = armas.shield(rig); sh.modifiers.remove(sh.modifiers["Esqueleto"]); C = armas.SHIELD_CENTER
TURN = Matrix.Translation(armas.BACK_CENTER) @ Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4() @ Matrix.Translation(-C)
def moved(b): b = rig.pose.bones[b]; return rig.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
def place(k):
    a, b = moved("chest") @ TURN, moved(armas.SHIELD_BONE); q, r = a.to_quaternion(), b.to_quaternion(); r = r if q.dot(r) >= 0 else -r; q = q.slerp(r, k); at = (a @ C).lerp(b @ C, k); sh.matrix_world = Matrix.Translation(at) @ q.to_matrix().to_4x4() @ Matrix.Translation(-C)
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def held(name, s):
    if name == "escudo_sacar": return ease((s - .17) / .20), s >= .17
    if name == "escudo_guardar": return 1 - ease((s - .67) / .20), s < .67
    return (1, True) if name.startswith("escudo_") else (0, False)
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
G, T, C_, I, P, H, D, S = "escudo_guarda", "escudo_estocada", "escudo_talho", "escudo_investida", "escudo_aparar", "escudo_aparar_alto", "escudo_sacar", "escudo_guardar"; ALL = (0, -.22, .92); SIDE = (0, -.05, .88)
SHOTS = [("Sacar e guardar", [D, G, S], 1, 40, 40, 14, 2.3, SIDE), ("Sacar e guardar, por trás", [D, G, S], 1, 145, 145, 14, 2.3, SIDE), ("A guarda", [G, G], 1, -80, 80, 12, 2.2, SIDE),
    ("Andar", ["escudo_andar"] * 2, 1, 60, 60, 10, 2.3, SIDE), ("Correr", ["escudo_correr"] * 3, 1, 60, 60, 10, 2.3, SIDE),
    ("Estocada", [G, T], 1, -55, -55, 13, 2.6, ALL), ("Estocada, câmera lenta", [T], .4, -85, -15, 10, 2.6, ALL), ("Talho", [G, C_], 1, -55, -55, 13, 2.6, ALL), ("Talho, câmera lenta", [C_], .4, -85, -15, 10, 2.6, ALL),
    ("Investida: escudo e corte", [G, I], 1, -55, -55, 13, 2.8, (0, -.4, .92)), ("Investida, câmera lenta", [I], .4, -85, -5, 10, 2.8, (0, -.4, .92)), ("Aparar com o escudo", [G, P, H], .8, -50, -50, 13, 2.3, SIDE),
    ("Lutando, na câmera do jogo", [G, T, P, C_, H, I, G], 1, 45, 45, 38, 2.9, ALL)]
n = 0; cuts = []
for title, acts, speed, y0, y1, pitch, size, where in SHOTS:
    speeds = [1 if a == G else speed for a in acts]; ends, total = [], 0.0
    for a, v in zip(acts, speeds): total += (long_(a) * (.6 if a == G and len(set(acts)) > 1 else 1)) / v; ends.append(total)
    count = round(total * FPS); cuts.append((n, title))
    for i in range(count):
        if n % OF == PART:
            t = i / FPS; k = next((j for j, e in enumerate(ends) if t < e), len(acts) - 1); own = (t - (ends[k - 1] if k else 0)); s = own * speeds[k]
            if k > 0 and own < .16 and acts[k] != acts[k - 1]: u = (own * FPS + 1) / (.16 * FPS + 1); join(acts[k - 1], (ends[k - 1] - (ends[k - 2] if k > 1 else 0)) * speeds[k - 1], acts[k], s, u * u * (3 - 2 * u))
            else: pose(acts[k], s)
            w, armed = held(acts[k], s); place(w); hand.hide_render = not armed; waist.hide_render = armed; shoot(f"f_{n:04d}", y0 + (y1 - y0) * i / count, pitch, size, (640, 720), where)
        n += 1
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w"))
