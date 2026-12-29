"""Camera do jogo (IsoCamera: 47 graus, campo 32, 24 m; perto 12 m; rosto 7 graus a 4,2 m) em pixels de 1080p. -- <prefixo> <escalas da cabeca>"""
import bpy,sys,math
from mathutils import Matrix,Vector
out,scales=sys.argv[sys.argv.index("--")+1:]; rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; r=sc.render; r.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=32; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.13,.115,.105,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam
for o in bpy.data.objects:
    if o.type in("LIGHT",): o.hide_render=True
act=bpy.data.actions["parado"]; rig.animation_data_create(); rig.animation_data.action=act; rig.animation_data.action_slot=act.slots[0]; sc.frame_set(int(act.frame_range[0])); F=540/math.tan(math.radians(16)); yaw=math.radians(28)
for s in scales.split(","):
    rig.pose.bones["head"].scale=(float(s),)*3; bpy.context.view_layer.update()
    for n,(p,d,h,W,H) in {"longe":(47,24,1.,130,150),"perto":(47,12,1.,230,260),"rosto":(7,4.2,1.35,470,560)}.items():
        r.resolution_x,r.resolution_y=W,H; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24; cam.data.lens=F*24/H; cam.matrix_world=Matrix.Translation((0,0,h))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-math.radians(p),4,"X")@Matrix.Translation((0,0,d)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
        for m in bpy.data.materials:
            q=m.node_tree.nodes.get("Sol") if m.node_tree else None
            if q: [setattr(q.inputs[a],"default_value",v) for a,v in enumerate(sun)]
        r.filepath=f"{out}_{s}_{n}.png"; bpy.ops.render.render(write_still=True)
