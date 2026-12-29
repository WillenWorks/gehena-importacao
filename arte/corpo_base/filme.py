"""Grava os quadros das animacoes. Uso: blender --background corpo_base.blend --python filme.py -- <pasta> <liso|pixel>"""
import sys, os, runpy, math
OUT, LOOK, PART, OF = sys.argv[sys.argv.index("--") + 1:][:4]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos.py")); bpy, sc, rig = g["bpy"], g["sc"], g["rig"]
rig.animation_data_create(); n = 0; FPS = 20
# (animacao, voltas, giro da camera em graus, expressao, segura no fim)
for name, loops, turn, face, hold in (("parado", 5, 360, -1, 0), ("andar", 4, 360, 0, 0), ("correr", 3, 90, 0, 0), ("golpe", 1, 0, 1, 0), ("apanhar", 2, 0, 2, 0), ("vitoria", 1, 0, 3, 0)):
    a = bpy.data.actions[name]; rig.animation_data.action = a
    if a.slots: rig.animation_data.action_slot = a.slots[0]
    s, e = a.frame_range; per = max(2, round((e - s) / sc.render.fps * FPS)); total = per * loops + hold
    for i in range(total):
        if n % int(OF) != int(PART): n += 1; continue
        f = s + (e - s) * (1 if i >= per * loops else (i % per) / per)
        sc.frame_set(int(f), subframe=f - int(f)); g["face"](i * 10 // total if face < 0 else face)
        args = (f"{LOOK}_{n:04d}", 40 + turn * i / total, 30); at = (0, 0, 0.86)
        if LOOK == "liso": g["shoot"](*args, 2.5, (600, 600), at)
        else: g["pixels"](*args, 2.5, 150, at)
        n += 1
print("QUADROS", n)
