import bpy,sys,json,runpy
from pathlib import Path
p=Path('campus-recover-0102/stage113-114/cugb-campus-3d/lod/campus-finish').resolve()
sys.path[:0]=[str(Path('b023-east-new').resolve()),str(p),str(p.parent),str(p.parent.parent)]
import refine_b023_north_door_approach2027 as a
import refine_b023_north_east_grass_2027 as g
s=bpy.context.scene
def sig():return {o.name:g.signature(o)for o in s.objects if o.type=='MESH'and not o.name.startswith(a.P)}
def prev():
 # The underlying test saves the original regional signatures and traverses 8 older checks.
 # Exclude the one new object from its all-mesh census without modifying its check logic.
 data={n:v for n,v in sig().items()if not n.startswith(g.P)}
 assert data==json.loads(s['B023 near grass fixture signatures'])
 # Full old module checks, including the original grass's geometry and signature.
 import gzip,b023_sw_slot_recess as sw,b023_se_east_slot_recess as se
 from check_conference_north import check_conference_north
 import refine_conference_atrium_grid as atrium,refine_conference_roof_fields as roof,refine_conference_south_roof_cover as southroof,refine_conference_east_lawn107 as lawn,refine_conference_south_walk108 as walk
 layers=json.load(gzip.open(p.parent/'conference-east/scope-layers.json.gz','rt'))
 runpy.run_path(str(p/'check_conference_west_high_sign.py'))
 v={'SW':sw.check(s,layers),'SE':se.check(s,layers),'north':check_conference_north(s,layers),'atrium':atrium.check(s),'roof':roof.check(s),'southroof':southroof.check(s),'southlawn':lawn.check(s),'southwalk':walk.check(s)}
 assert json.dumps(v,sort_keys=True,ensure_ascii=False)==s['B023 near grass fixture historical']
 return {'historical':v,'grass':g.check(s)}
if a.COL not in bpy.data.collections:
 old=prev();ss=sig();v=a.apply(s);assert sig()==ss and prev()==old
 s['B023 north approach fixture sig']=json.dumps(ss,sort_keys=True)
 print('APPLY',v,'ALL MESH',len(ss),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('b023-east-new/candidate.blend').resolve()),compress=True)
else:
 assert sig()==json.loads(s['B023 north approach fixture sig'])
 print('COLD',a.check(s),'ALL MESH',len(sig()),'HIST',prev(),flush=True)
