import bpy,sys
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;c=bpy.data.cameras.new('临时实际模型审阅');o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);s.camera=o
o.location=(41,40,17.5);o.rotation_euler=(Vector((19.7,51,1.0))-o.location).to_track_quat('-Z','Y').to_euler()
c.type='ORTHO';c.ortho_scale=29;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1300;s.render.resolution_y=900;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.3;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.world.color=(.75,.75,.75)
s.render.filepath=str(Path(__file__).parent/'actual-preview.png');bpy.ops.render.render(write_still=True)
