"""Render an isolated B009 east-wing inspection crop without modifying the blend."""
import bpy
from mathutils import Vector
import sys
sc, = [s for s in bpy.data.scenes if any(o.get('档案编号')=='B009' for o in s.objects)]
root, = [o for o in sc.objects if o.get('档案编号')=='B009']
keep=set(root.children_recursive)|{root}
for o in sc.objects:
    if o.type not in {'LIGHT','CAMERA'} and o not in keep:
        o.hide_render=True
    elif o.type == 'LIGHT': o.hide_render=True
cam = bpy.data.objects.new("北翼检验固定相机",bpy.data.cameras.new("北翼检验固定相机"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.location=(430,249,11)
cam.rotation_euler=(Vector((443.5,214.7,4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'; cam.data.ortho_scale=22
sun=bpy.data.objects.new("北翼检验光",bpy.data.lights.new("北翼检验光","SUN"))
sc.collection.objects.link(sun);sun.data.energy=2.5
sun.rotation_euler=Vector((.2,-.65,-1)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new("北翼天光");w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.4,.46,.58,1)
sc.world=w
sc.render.engine='CYCLES';sc.cycles.samples=30;sc.cycles.use_denoising=False
sc.render.resolution_percentage=100;sc.render.resolution_x=960;sc.render.resolution_y=600
sc.render.image_settings.file_format='PNG';sc.render.filepath=sys.argv[-1]
bpy.context.window.scene=sc
bpy.ops.render.render(write_still=True)
