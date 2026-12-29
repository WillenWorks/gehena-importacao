"""Mostra do corpo em movimento. Uso: blender --background molde_medio.blend --python mostra.py -- <pasta> <filme|folha> <parte> <partes>"""
import sys, os, runpy, math, json, bpy
from mathutils import Vector
OUT, WHAT, PART, OF = sys.argv[sys.argv.index("--") + 1:][:4]; PART, OF = int(PART), int(OF); HERE = os.path.dirname(os.path.abspath(__file__)); BODY_ = os.path.dirname(bpy.data.filepath); sys.path.insert(0, HERE)
from arma import sword; from expressoes import mood_at
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY_, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS"))
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; sc.eevee.taa_render_samples = 8; rig.animation_data_create(); had = set(bpy.data.objects); sword(rig); BLADE = [o for o in bpy.data.objects if o not in had]; FPS = sc.render.fps
def pose(name, s, blink=0.0):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = min(s * FPS, a.frame_range[1]); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(name, s)
    if blink > 0: m = {**{k: v * (1 - blink) for k, v in m.items()}, "piscando": blink}
    for o in BLADE: o.hide_render = name == "atirar"      # ali a arma e um arco, que ainda nao existe
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
def join(before, s0, name, s, k):
    """Passagem gradual entre dois movimentos, como o jogo faz: k = 0 ainda no anterior, 1 ja no novo."""
    pose(before, s0); q = {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}; m = {b.name: b.value for b in keys}
    pose(name, s); now = {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones}; rig.animation_data.action = None
    for b in rig.pose.bones: a, c = q[b.name], now[b.name]; b.rotation_quaternion = a[0].slerp(c[0] if a[0].dot(c[0]) >= 0 else -c[0], k); b.location = a[1].lerp(c[1], k)
    for b in keys:
        if b.name in MOODS: b.value = m[b.name] * (1 - k) + b.value * k
    bpy.context.view_layer.update()
def long_(name): return bpy.data.actions[name].frame_range[1] / FPS
def spot(bone, up=0.0): return tuple(rig.matrix_world @ rig.pose.bones[bone].head + Vector((0, 0, up)))
if WHAT == "folha":
    jobs = json.load(open(os.path.join(OUT, "pedidos.json")))
    for i, (file, act, s, yaw, pitch, size, w, h, where) in enumerate(jobs):
        if i % OF == PART: pose(act, s); shoot(file, yaw, pitch, size, (w, h), spot("head", .17) if where == "rosto" else spot("wrist.r") if where == "punho" else tuple(where))
    sys.exit()
# filme: (titulo, [movimentos em seguida], velocidade, camera de, camera ate, inclinacao)
A, C = "QUATRO ATAQUES COMUNS", "TRÊS CONJURAÇÕES"; SLOW = .36
SHOTS = [(A, ["parado_armado", "golpe", "golpe_volta", "estocada", "golpe_forte"], 1, 38, 38, 14), ("Diagonal, câmera lenta", ["golpe"], SLOW, 50, -20, 10), ("De volta, câmera lenta", ["golpe_volta"], SLOW, 40, -30, 10), ("Estocada, câmera lenta", ["estocada"], SLOW, 65, 5, 10), ("Golpe forte, câmera lenta", ["golpe_forte"], SLOW, 60, -10, 10),
    (C, ["conjurar", "lancar", "conjurar_alto", "lancar_alto", "conjurar_baixo", "lancar_baixo"], 1, 48, 18, 12), ("Soltar a magia, câmera lenta", ["lancar", "lancar_alto", "lancar_baixo"], .5, 62, 10, 10),
    ("TRÊS JEITOS DE APANHAR", ["apanhar", "parado_armado", "apanhar_lado", "parado_armado", "apanhar_baixo"], .7, 40, 40, 12), ("DEFENDER", ["defender"], .7, 35, 10, 10), ("PARADO: AJEITA A ARMA", ["ajeitar"], 1.2, 30, 15, 8), ("PEGAR E COMEMORAR", ["interagir", "vitoria"], 1, 45, 20, 10), ("ANDAR E CORRER", ["andar"] * 3 + ["correr"] * 4, 1, 70, 30, 12)]
n = 0; cuts = []
for title, acts, speed, y0, y1, pitch in SHOTS:
    ends, total = [], 0.0
    for a in acts: total += long_(a) / speed; ends.append(total)
    count = round(total * FPS); cuts.append((n, title))
    for i in range(count):
        t = i / FPS; k = next((j for j, e in enumerate(ends) if t < e), len(acts) - 1); own = t - (ends[k - 1] if k else 0); mixing = k > 0 and own < .18 and acts[k] != acts[k - 1]
        if n % OF == PART and (mixing or WHAT == "filme"):
            if mixing: u = (own * FPS + 1) / (.18 * FPS + 1); join(acts[k - 1], long_(acts[k - 1]) if acts[k - 1] != "andar" else own % long_("andar"), acts[k], own * speed, u * u * (3 - 2 * u))
            else: pose(acts[k], own * speed)
            shoot(f"f_{n:04d}", y0 + (y1 - y0) * i / count, pitch, 2.35, (640, 720), (0, -.10, .92))
        n += 1
if PART == 0: json.dump([n, cuts], open(os.path.join(OUT, "cortes.json"), "w"))
