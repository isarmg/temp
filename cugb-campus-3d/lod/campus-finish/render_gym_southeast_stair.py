import bpy,sys
from mathutils import Vector
sys.path.insert(0,sys.argv[-1]);import refine_gym_southeast_stair_maker as r
s=bpy.context.scene;root,p,u,v=r.frame(s)
c=bpy.data.cameras.new('临时实际模型审阅');o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);s.camera=o
o.location=p(-9.6,6.9,4.55);o.rotation_euler=(p(3.45,1.43,2.25)-o.location).to_track_quat('-Z','Y').to_euler()
c.lens=35;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1300;s.render.resolution_y=900;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.3;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.world.color=(.75,.75,.75)
s.render.filepath=str(__import__('pathlib').Path(__file__).parent/'actual-preview.png');bpy.ops.render.render(write_still=True)
