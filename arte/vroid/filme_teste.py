"""Comparacao: blender -b <arquivo> --python filme_teste.py -- <pasta> <nome> <cabelo> <parte> <partes>"""
import bpy,sys,os,math
from mathutils import Matrix,Vector
OUT,NOME,CAB,PART,OF=sys.argv[sys.argv.index("--")+1:]; PART,OF=int(PART),int(OF); sys.path.insert(0,os.getcwd()); import fisica,cena
rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=8; sc.view_settings.view_transform="Standard"; sc.render.resolution_x,sc.render.resolution_y=360,500
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.27,.26,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; rig.animation_data_create()
for o in bpy.data.objects:
    if o.name.startswith("Cabelo"): o.hide_render=o.name!="Cabelo"+CAB
CENAS=[("parado",3.,20,20,4),("andar",2.6,30,30,4),("andar",2.2,90,90,4),("correr",2.2,30,30,4),("correr",2.,90,90,4),("parado",1.8,45,45,47),("andar",2.,45,45,47),("correr",2.,45,45,47)]; n=0
for ci,(a,seg,y0,y1,pitch) in enumerate(CENAS):
    q=round(seg*30); base=n; n+=q
    if ci%OF!=PART: continue
    ac=bpy.data.actions[a]; rig.animation_data.action=ac; rig.animation_data.action_slot=ac.slots[0]; L=ac.frame_range[1]; mola=fisica.Mola(rig)
    for i in range(-60,q*2):
        f=(i%L); sc.frame_set(int(f),subframe=f-int(f)); bpy.context.view_layer.update(); mola.passo()
        if i<0 or i%2: continue
        s=i/60; pis=max(0,1-abs((s%2.7)-1.6)/.09)
        for o in("Rosto","Olhos"):
            for b in bpy.data.objects[o].data.shape_keys.key_blocks[1:]: b.value=pis if b.name=="Fcl_EYE_Close" else 0
        bpy.context.view_layer.update(); yaw=math.radians(y0); foc=Vector((0,0,.86)); cam.matrix_world=Matrix.Translation(foc)@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-math.radians(pitch),4,"X")@Matrix.Translation((0,0,2.15*85/36)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
        for m in bpy.data.materials:
            z=m.node_tree.nodes.get("Sol") if m.node_tree else None
            if z: [setattr(z.inputs[e],"default_value",v) for e,v in enumerate(sun)]
        sc.render.filepath=f"{OUT}/{NOME}_{base+i//2:04d}.png"; bpy.ops.render.render(write_still=True)
print("FILME",NOME,PART,n)
