import bpy,sys
from pathlib import Path
P=Path.cwd();S=P.parents[1]/'campus-recover-0102/stage88-90/cugb-campus-3d'
sys.path[:0]=[str(P),str(S/'lod/campus-finish'),str(S/'lod'),str(S)]
from refine_teach14_east_apron2027 import apply,check,COL,MAT,R
from refine_admin_east_apron2027 import apply as admin_apply,check as admin_check,COL as AC
s=bpy.context.scene
if bpy.data.collections.get(COL):
 assert bpy.data.collections.get(AC);print('COLD JOINT TEACH14',check(s),flush=True);print('COLD JOINT ADMIN',admin_check(s),flush=True)
else:
 print('JOINT TEACH14',apply(s),flush=True)
 assert s.objects[R].data.materials[0].name==MAT
 print('JOINT ADMIN AFTER ROAD CORRECTION',admin_apply(s),flush=True)
 print('JOINT TEACH14 AFTER ADMIN',check(s),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'joint-candidate.blend'))
