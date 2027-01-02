import bpy,sys,json,gzip
from pathlib import Path
p=Path('campus-recover-0102/stage97-99/cugb-campus-3d').resolve()
sys.path[:0]=[str(Path('b036-realign-new').resolve()),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_b036_north_portal2027 as a
import check_dining_b036 as d
import check_dining_north_access as n
import refine_dining_north_forecourt as f
import refine_b036_glass_core2026 as g
import refine_b036_southeast_arc as arc
import b036_nw_corner_louvers as nw
import refine_dining_west_bollards as balls
layers=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'))
s=bpy.context.scene
if nw.COL not in bpy.data.collections:print('QUEUE96 NW APPLY',nw.apply(s,layers),flush=True)
def old():
 ans={}
 for name,fn in [('dining',lambda:d.check(s)),('west ribs',lambda:d.check_north_west_ribs(s,layers)),('north access',lambda:n.verify_dining_north_access(s)),('forecourt',lambda:f.check(s)),('core2026',lambda:g.check(s)),('SE',lambda:arc.check(s)),('NW louvers',lambda:nw.check(s,layers)),('balls',lambda:balls.check(s))]:
  ans[name]=fn();print('OLD',name,ans[name],flush=True)
 return json.loads(json.dumps(ans,ensure_ascii=False))
if a.COL not in bpy.data.collections:
 prev=old();print('APPLY',a.apply(s),flush=True)
 with a.history(s):assert old()==prev
 print('CURRENT NW',nw.check(s,layers),flush=True)
 print('CURRENT BALLS',balls.check(s),flush=True)
 print('AFTER-HISTORY',a.check(s),flush=True)
 s['B036 north history expected']=json.dumps(prev,ensure_ascii=False)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('b036-realign-new/candidate-full.blend').resolve()),compress=True)
else:
 prev=json.loads(s['B036 north history expected'])
 print('COLD',a.check(s),flush=True)
 with a.history(s):assert old()==prev
 print('COLD CURRENT NW',nw.check(s,layers),flush=True)
 print('COLD CURRENT BALLS',balls.check(s),flush=True)
 print('COLD AFTER-HISTORY',a.check(s),flush=True)
