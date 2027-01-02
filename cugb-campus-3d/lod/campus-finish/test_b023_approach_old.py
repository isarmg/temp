import bpy,sys,gzip,json,hashlib
from pathlib import Path
p=Path('campus-recover-0102/stage113-114/cugb-campus-3d/lod/campus-finish').resolve()
sys.path[:0]=[str(Path('b023-east-new').resolve()),str(p),str(p.parent),str(p.parent.parent)]
import refine_b023_north_east_grass_2027 as g
import b023_sw_slot_recess as sw
import b023_se_east_slot_recess as se
from check_conference_north import check_conference_north
import refine_conference_atrium_grid as atrium
import refine_conference_roof_fields as roof
import refine_conference_south_roof_cover as southroof
import refine_conference_east_lawn107 as lawn
import refine_conference_south_walk108 as walk
import runpy
data=json.load(gzip.open(p.parent/'conference-east/scope-layers.json.gz','rt'))
s=bpy.context.scene
def allsig():return {o.name:g.signature(o) for o in s.objects if o.type=='MESH' and not o.name.startswith(g.P)}
def oldchecks():
 runpy.run_path(str(p/'check_conference_west_high_sign.py'))
 return {'SW':sw.check(s,data),'SE':se.check(s,data),'north':check_conference_north(s,data),'atrium':atrium.check(s),'roof':roof.check(s),'southroof':southroof.check(s),'southlawn':lawn.check(s),'southwalk':walk.check(s)}
if g.COL not in bpy.data.collections:
 for m in (southroof,atrium):
  if m.GROUP not in bpy.data.collections:m.apply(s)
 if sw.COL not in bpy.data.collections:sw.apply(s,data)
 if se.COL not in bpy.data.collections:se.apply(s,data)
 old=oldchecks();sig=allsig();print('OLD',json.dumps(old,ensure_ascii=False),flush=True)
 new=g.apply(s)
 assert allsig()==sig
 assert oldchecks()==old
 s['B023 near grass fixture signatures']=json.dumps(sig,sort_keys=True)
 s['B023 near grass fixture historical']=json.dumps(old,sort_keys=True,ensure_ascii=False)
 print('RESULT',new,'all mesh protected',len(sig),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('b023-east-new/grass-candidate.blend').resolve()),compress=True)
else:
 sig=allsig();assert sig==json.loads(s['B023 near grass fixture signatures'])
 old=oldchecks();assert json.dumps(old,sort_keys=True,ensure_ascii=False)==s['B023 near grass fixture historical']
 print('COLD',g.check(s),'old',old,'all mesh protected',len(sig),flush=True)
