"""-- <k>: fotos do rosto com cada cor de cabelo e de olho"""
import bpy,sys,math,os
from mathutils import Matrix,Vector
sys.path.insert(0,os.getcwd()); import cores
k=sys.argv[-1]; D=os.getcwd()+"/trabalho/cor/"; rig=bpy.data.objects["Esqueleto"]; sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.27,.26,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85
act=bpy.data.actions["parado"]; rig.animation_data_create(); rig.animation_data.action=act; rig.animation_data.action_slot=act.slots[0]; sc.frame_set(int(act.frame_range[0])); bpy.context.view_layer.update(); head=rig.pose.bones["head"].matrix.translation.copy()
spots={p:[n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image and f"_{p}." in n.image.name] for p in("cabelo","nuca","sobr","iris")}; print("SPOTS",{a:len(b) for a,b in spots.items()})
def put(p,i):
    im=bpy.data.images.load(D+f"{k}_{i}_{p}.png",check_existing=True)
    for n in spots[p]: n.image=im
def shot(name,W,H,yaw,dz,size):
    sc.render.resolution_x,sc.render.resolution_y=W,H; yaw=math.radians(yaw); cam.matrix_world=Matrix.Translation(head+Vector((0,0,dz)))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-.05,4,"X")@Matrix.Translation((0,0,size*85/36)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
    for m in bpy.data.materials:
        q=m.node_tree.nodes.get("Sol") if m.node_tree else None
        if q: [setattr(q.inputs[a],"default_value",v) for a,v in enumerate(sun)]
    sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
put("iris",2)
for i in range(len(cores.CABELO)): [put(p,i) for p in("cabelo","nuca","sobr")]; shot(f"foto_{k}_c{i}.png",340,380,28,.11,.50)
[put(p,2) for p in("cabelo","nuca","sobr")]
for i in range(len(cores.OLHOS)): put("iris",i); shot(f"foto_{k}_o{i}.png",400,250,8,.075,.25)
