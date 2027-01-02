import os
import sys,bpy,json,gzip
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'cugb-campus-3d'
sys.path[:0]=[os.environ['CAMPUS_WEST_QA_OUT'],str(base/'lod/campus-finish'),str(base/'lod'),str(base)]
import refine_west_north_blue_courts as blue
import refine_west_north_red_apron as red
import refine_grandstand_west_walk as west
import refine_west_field_outer_apron as outer
import refine_grandstand_south_front_cages as south
s=bpy.context.scene
print('MODEL',len(s.objects),flush=True)
print('collections',[(i,len(bpy.data.collections[i].objects) if i in bpy.data.collections else None)for i in (blue.COL,red.COL,south.GROUP)],flush=True)
print('south OLDN',[(n,[m.name for m in s.objects[n].modifiers]if s.objects.get(n) else None)for n in south.OLDN],flush=True)
print('west wall',s.objects.get(west.WALL),flush=True)
print('track',s.objects.get(blue.TRACK),flush=True)
# Retain all original meshes selected by both protection functions, all
# geometry whose actual world bounds overlap broad combined test footprint,
# and their complete ancestor chain. Distant scene render objects only removed.
old_blue=blue.protected(s);old_red=red.protect(s);keep=set(old_blue)|set(old_red)
for o in s.objects:
 if o.type=='MESH':
  q=[o.matrix_world@Vector(v) for v in o.bound_box]
  if min(v.x for v in q)<=275 and max(v.x for v in q)>=120 and min(v.y for v in q)<=125 and max(v.y for v in q)>=-85:keep.add(o.name)
for n in tuple(keep):
 o=s.objects[n]
 while o.parent:
  o=o.parent;keep.add(o.name)
bpy.data.batch_remove(ids=[o for o in s.objects if o.name not in keep])
bpy.context.view_layer.update()
assert blue.protected(s)==old_blue and red.protect(s)==old_red
print('FIXTURE',len(s.objects),len(old_blue),len(old_red),'EXACT ORIGINAL SIGNATURES',flush=True)
out=Path(os.environ['CAMPUS_WEST_QA_OUT'])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'fixture.blend'),compress=True)
