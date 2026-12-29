"""Exporta para a Unity. Uso: blender --background corpo_base.blend --python exportar.py -- <pasta de destino>"""
import bpy, sys, os, shutil
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); rig = bpy.data.objects["Esqueleto"]
for o in bpy.data.objects:
    if o.type == "MESH":
        o.modifiers.remove(o.modifiers["Contorno"]); o.data.materials.pop(index=1)
# Velocidade natural do passo: quanto o pe apoiado escorrega para tras por segundo.
for name in ("andar", "correr"):
    a = bpy.data.actions[name]; rig.animation_data_create(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s, e = map(int, a.frame_range); fps = bpy.context.scene.render.fps; p = []
    for f in range(s, e + 1): bpy.context.scene.frame_set(f); p.append(rig.pose.bones["toes.l"].head.copy())
    low = min(q.z for q in p); v = [(b.y - a_.y) * fps for a_, b in zip(p, p[1:]) if (a_.z + b.z) / 2 < low + 0.012]; print("PASSO", name, "duracao", round((e - s) / fps, 3), "m/s", round(sorted(v)[len(v) // 2], 2))
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "pessoa.fbx"), object_types={"ARMATURE", "MESH"}, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, apply_scale_options="FBX_SCALE_UNITS", colors_type="LINEAR", axis_forward="-Z", axis_up="Y",
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.2, path_mode="STRIP")
for n in ("corpo", "rosto"): shutil.copy(os.path.join(HERE, n + "_jogo.png"), os.path.join(OUT, f"pessoa_{n}.png"))
shutil.copy(os.path.join(HERE, "pincel.png"), os.path.join(OUT, "pessoa_pincel.png")); print("EXPORTADO", os.path.getsize(os.path.join(OUT, "pessoa.fbx")) // 1024, "KB")
