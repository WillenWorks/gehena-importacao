"""Fotos do VRM sem mexer em nada: corpo inteiro e cabeca. -- m saida"""
import bpy, sys, math, mathutils
k,out=sys.argv[-2:]; sc=bpy.context.scene; sc.render.engine="BLENDER_WORKBENCH"; s=sc.display.shading; s.light="STUDIO"; s.color_type="TEXTURE"; s.show_cavity=False; sc.view_settings.view_transform="Standard"
sc.render.resolution_x=420; sc.render.resolution_y=640; w=bpy.data.worlds.new("w"); w.color=(.5,.48,.47); sc.world=w; s.background_type="WORLD"
for o in bpy.data.objects:
    if o.type=="ARMATURE" or o.name.startswith("Ico"): o.hide_render=True
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type="ORTHO"
top=max((o.matrix_world@v.co).z for o in bpy.data.objects if o.type=="MESH" and o.name=="Hair" for v in o.data.vertices)
n=0
for z,size,angs in ((top/2,1.80,(0,40,90,180)),(top-.17,.62,(0,40,90,180))):
    for a in angs:
        r=math.radians(a); cam.data.ortho_scale=size; cam.location=(3*math.sin(r),-3*math.cos(r),z); cam.rotation_euler=(math.pi/2,0,r); sc.render.filepath=f"{out}_{n}.png"; bpy.ops.render.render(write_still=True); n+=1
