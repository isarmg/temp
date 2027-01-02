import bpy,sys,gzip,json
from pathlib import Path
P=Path.cwd();S=P.parents[1]/'campus-recover-0102/stage88-90/cugb-campus-3d'
sys.path[:0]=[str(P),str(S/'lod/campus-finish'),str(S/'lod'),str(S)]
from refine_teach14_east_apron2027 import apply,check,COL
from check_lecture_hall import check_lecture_hall
s=bpy.context.scene;data=json.load(gzip.open(S/'lod/conference-east/scope-layers.json.gz','rt'))
from mathutils import Vector
from check_teaching import check_north_plaque
def historic():
 print('OLD LECTURE',check_lecture_hall(s,data),flush=True)
 d=bpy.context.evaluated_depsgraph_get()
 def cast(a,b):
  delta=Vector(b)-Vector(a);return s.ray_cast(d,Vector(a),delta.normalized(),distance=delta.length)
 a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
 assert not cast(a,b)[0]and not cast(b,a)[0]
 h,_,_,_,ob,_=cast((205.1,209.98,1.65),(181.63,210.17,1.65));assert h and ob.get('立面归属')=='B105'
 print('OLD TEACH14 passage 3; plaque',check_north_plaque(s,data),flush=True)
if bpy.data.collections.get(COL):
 print('COLD',check(s),flush=True);historic()
else:
 historic();apply(s);historic();bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'))
