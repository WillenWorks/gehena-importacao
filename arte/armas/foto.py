"""Fotos de conferencia. Uso: blender --background <arquivo.blend> --python foto.py -- <pasta> <pedidos.json> <parte> <partes>
Pedido: [arquivo, arma, movimento, segundo, giro, inclinacao, tamanho, largura, altura, onde]"""
import sys, os, json, runpy, bpy
from mathutils import Vector
OUT, JOBS, PART, OF = sys.argv[sys.argv.index("--") + 1:][:4]; HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, "..", "corpo_medio"); sys.path[:0] = [HERE, BODY]
from expressoes import mood_at; import armas
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]; g = runpy.run_path(os.path.join(BODY, "fotos.py")); sc, shoot, rig, MOODS = (g[k] for k in ("sc", "shoot", "rig", "MOODS")); sc.eevee.taa_render_samples = 12
keys = bpy.data.objects["Rosto"].data.shape_keys.key_blocks; rig.animation_data_create(); ARMS = {k: armas.hang(rig, k) for k in ("faca", "espada", "gladio")}; ARMS["escudo"] = armas.shield(rig); ARMS["costas"] = armas.on_back(rig); ARMS["bainha"] = armas.stowed(rig, "gladio", True); ARMS["guardada"] = armas.stowed(rig, "gladio", False); ARMS["cinto"] = armas.belt(rig)
for k in ("punhal", "machado", "montante"): ARMS[k] = armas.hang(rig, k)
ARMS["cajado"] = armas.hang(rig, "cajado"); ARMS["cajado_costas"] = armas.staff_back(rig); ARMS["vembrassa"] = armas.bracer(rig); ARMS["nas_costas"] = armas.slung(rig, False); ARMS["bainha_costas"] = armas.slung(rig, True)
ARMS["varinha"] = armas.hang(rig, "varinha")
for k in ("cetro", "martelo"): ARMS[k] = armas.hang(rig, k)
if "adaga_sacar" in bpy.data.actions:
    ARMS["adaga"] = armas.hang(rig, "adaga"); ARMS["guarda_adaga"] = armas.stowed(rig, "adaga", False); ARMS["bainha_adaga"] = armas.stowed(rig, "adaga", True)
for k in ("punhal", "machado", "varinha", "cetro", "martelo"): ARMS["guarda_" + k] = armas.stowed(rig, k, False); ARMS["bainha_" + k] = armas.stowed(rig, k, True); FPS = sc.render.fps
ARMS.update(arco=armas.bow(rig), arco_costas=armas.bow_back(rig), arco_direita=armas.bow(rig, "r"), flecha=armas.arrow(rig), aljava=armas.quiver(rig), correia=armas.baldric(rig), mateira=armas.hang(rig, "mateira"), guarda_mateira=armas.stowed(rig, "mateira", False), bainha_mateira=armas.stowed(rig, "mateira", True))
for i, (file, arm, act, s, yaw, pitch, size, w, h, where) in enumerate(json.load(open(JOBS))):
    if i % int(OF) != int(PART): continue
    for k, o in ARMS.items(): o.hide_render = k not in arm.split("+")
    a = bpy.data.actions[act]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = min(s * FPS, a.frame_range[1]); sc.frame_set(int(f), subframe=f - int(f)); m = mood_at(act, s)
    if "arco" in arm.split("+"): armas.string_to_hand(rig, ARMS["arco"], act, s); ARMS["flecha"].hide_render = not armas.within(armas.HELD, act, s)
    for k in keys:
        if k.name in MOODS: k.value = m.get(k.name, 0)
    spot = lambda b, up=0: tuple(rig.matrix_world @ rig.pose.bones[b].head + Vector((0, 0, up)))
    if yaw == "mao":                                           # camera presa na mao: pitch = de que lado olhar
        pass
    shoot(file, yaw, pitch, size, (w, h), spot("head", .17) if where == "rosto" else spot("handslot.r") if where == "mao" else tuple(where))
