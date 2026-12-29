import bpy
for n in("Corpo","Corpo linha"):      # as armas copiam o desenho do material do corpo
    if n not in bpy.data.materials and n+".001" in bpy.data.materials: bpy.data.materials[n+".001"].name=n
