"""-- <prefixo> job;job  job=mov:t:yaw:pitch:osso:tamanho[:expressao[:dz]]"""
import bpy,sys,math,os
from mathutils import Matrix,Vector
out,jobs=sys.argv[sys.argv.index("--")+1:]; rig=bpy.data.objects["Esqueleto"]; sys.path.insert(0,os.getcwd()); import fisica; done_=set(); sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform="Standard"; sc.render.resolution_x=int(os.environ.get("PX",420)); sc.render.resolution_y=int(os.environ.get("PY",640))
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.27,.26,1); sc.world=w; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; rig.animation_data_create(); faces=[bpy.data.objects[n].data.shape_keys.key_blocks for n in("Rosto","Olhos")]
for i,job in enumerate(jobs.split(";")):
    hair,_,job=job.partition("@") if "@" in job else (os.environ.get("HAIR","0"),"",job)      # "3@parado:..." usa o cabelo 3
    kit,_,hair=hair.rpartition("/")      # "gladio+escudo/3@..." poe o equipamento
    if kit and "cena" not in globals(): import cena; KITS={}
    if kit or "KITS" in globals():
        if kit and kit not in KITS: KITS[kit]=cena.Kit(rig,kit)
        for n_,k_ in KITS.items(): k_.ver(n_==kit)
    for o in bpy.data.objects:
        if o.name.startswith("Cabelo"): o.hide_render=o.name!="Cabelo"+hair
        if o.name=="Nuca": o.hide_render=False
    mov,t,yaw,pitch,bone,size,*more=job.split(":"); act=bpy.data.actions[mov]
    if hair not in "0" or os.environ.get("MOLA"):
        if mov not in done_: rig.animation_data.action=act; rig.animation_data.action_slot=act.slots[0]; e_=int(act.frame_range[1]); lp_=mov.split("_")[-1] in("andar","correr","guarda","parado","conjurar") or mov.startswith(("parado","sentado","olhar")); fisica.grava(rig,act,fisica.simula(rig,act,range(e_+1),loop=lp_)); done_.add(mov)
    rig.animation_data.action=act; rig.animation_data.action_slot=act.slots[0]; sc.frame_set(int(act.frame_range[0]+float(t)*(act.frame_range[1]-act.frame_range[0])))
    for q in list(faces[0])[1:]+list(faces[1])[1:]: q.value=1. if more and q.name==more[0] else 0.
    if kit: KITS[kit].em(mov,sc.frame_current/sc.render.fps); (cena.rosto(mov,sc.frame_current/sc.render.fps) if not more else None)
    bpy.context.view_layer.update(); at=rig.pose.bones[bone].matrix.translation.copy(); at.z+=float(more[1]) if len(more)>1 else 0; yaw,pitch=math.radians(float(yaw)),math.radians(float(pitch)); cam.matrix_world=Matrix.Translation(at)@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.pi/2-pitch,4,"X")@Matrix.Translation((0,0,float(size)*85/36)); sun=Matrix.Rotation(yaw,3,"Z")@Vector((-.42,-.62,.66)).normalized()
    for m in bpy.data.materials:
        s=m.node_tree.nodes.get("Sol") if m.node_tree else None
        if s: [setattr(s.inputs[a],"default_value",v) for a,v in enumerate(sun)]
    sc.render.filepath=f"{out}{i}.png"; bpy.ops.render.render(write_still=True)
