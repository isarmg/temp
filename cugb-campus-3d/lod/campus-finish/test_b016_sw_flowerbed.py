import bpy,sys,json
from pathlib import Path
p=Path('campus-recover-0102/stage109-111/cugb-campus-3d/lod/campus-finish').resolve()
sys.path[:0]=[str(Path('b016-sw-recover').resolve()),str(p),str(p.parent),str(p.parent.parent)]
import refine_b016_sw_flowerbed_2027 as m
import refine_admin_east_apron2027 as a18
from check_library_east import check_library_east
from check_library_west import check_library_west
from check_library_returns import check_library_returns
from check_library_terrace import check_library_terrace
from check_library_north import check_library_north
from check_library_ribs import check_library_ribs
s=bpy.context.scene
def oldcheck(admin_result=None):
 r={f.__module__+'.'+f.__name__:f(s) for f in (check_library_east,check_library_west,check_library_returns,check_library_terrace,check_library_north,check_library_ribs)}
 r[a18.check.__module__+'.'+a18.check.__name__]=a18.check(s) if admin_result is None else admin_result
 return r
def sig():return {o.name:m.signature(o)for o in s.objects if o.type=='MESH' and not o.name.startswith(m.P)}
if bpy.data.collections.get(m.GROUP):
 a=sig();assert json.dumps(a,sort_keys=True,ensure_ascii=False)==s['B016_SW_FixtureSignatures']
 old=oldcheck();assert json.dumps(old,sort_keys=True,ensure_ascii=False)==s['B016_SW_OldChecks']
 print('COLD',m.check(s),'old',old,'all old signatures',len(a),flush=True)
else:
 if not bpy.data.collections.get(a18.COL):
  admin_result=a18.apply(s);print('B018 APPLY UNCHANGED SOURCE',admin_result,flush=True)
  bpy.ops.wm.save_as_mainfile(filepath=str(Path('b016-sw-recover/b018-intermediate.blend').resolve()),compress=True)
 else:admin_result=a18.check(s);print('B018 INTERMEDIATE PRECHECK',admin_result,flush=True)
 a=sig();old=oldcheck(admin_result);print('OLD',old,flush=True)
 result=m.apply(s)
 assert sig()==a and oldcheck()==old
 s['B016_SW_FixtureSignatures']=json.dumps(a,sort_keys=True,ensure_ascii=False)
 s['B016_SW_OldChecks']=json.dumps(old,sort_keys=True,ensure_ascii=False)
 print('APPLY',result,'all old signatures',len(a),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('b016-sw-recover/candidate-joint.blend').resolve()),compress=True)
