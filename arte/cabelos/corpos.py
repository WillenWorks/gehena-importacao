"""Os dois corpos lado a lado, com cabelo. Uso: blender --background ../corpo_medio/molde_medio.blend --python corpos.py -- <pasta> <so estas vistas>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], "nenhum"]
exec(compile(open(os.path.join(HERE, "prova.py"), encoding="utf8").read(), "prova.py", "exec")); import feminina; feminina.apply()
key = [bpy.data.objects[n].data.shape_keys.key_blocks["feminina"] for n in ("Pele", "Roupa", "Rosto")]; rig.animation_data_create(); a = bpy.data.actions["parado"]
for w in (0, 1):
    for k in key: k.value = w
    name, _, make = (E.MALE[0], E.FEMALE[3])[w]; h = F.Hair(name, 5); h.body = TREE; make(h); o = h.make(rig, ALL)
    for i, bald in enumerate((True, False)):
        o.hide_render = bald; rig.animation_data.action = None; [setattr(b, "rotation_quaternion", (1, 0, 0, 0)) for b in rig.pose.bones]; [setattr(b, "location", (0, 0, 0)) for b in rig.pose.bones]
        for j, yaw in enumerate((0, 40, 90)): shoot(f"rosto{w}{i}{j}", yaw, 4, .50, (420, 440), (0, 0, 1.56))
        rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(20)
        for j, yaw in enumerate((0, 40, 90, 180)): shoot(f"corpo{w}{i}{j}", yaw, 6, 2.0, (420, 760), (0, 0, .90))
    bpy.data.objects.remove(o)
