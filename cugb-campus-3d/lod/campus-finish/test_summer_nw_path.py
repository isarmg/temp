import bpy,sys,json,gzip
from pathlib import Path
p=Path('campus-recover-0102/stage113-114/cugb-campus-3d').resolve()
sys.path[:0]=[str(Path('summer-nw-recover').resolve()),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_summer_nw_outer_walk_2027 as m
import refine_b036_north_portal2027 as a
import check_dining_north_access as n
import b036_nw_corner_louvers as nw
import refine_dining_west_bollards as balls
import refine_northstairs098 as st
import refine_plaza_surface as surf
import refine_northroad_link as road
import refine_northbeds098 as beds
import refine_summer_stone_platform as stage
import refine_summer_stage_west_beds as stagebeds
import refine_westplaza106 as west
layers=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'))
s=bpy.context.scene
def serial(x):return json.loads(json.dumps(x,ensure_ascii=False))
def signatures():return serial(n.scan(s,omit=(m.NAME,)))
def oldchecks():
 r={}
 for name,fn in [('B036-current-portal',lambda:a.check(s)),('B036-current-NW-louvers',lambda:nw.check(s,layers)),('B036-current-balls',lambda:balls.check(s)),('B036-legacy-north-access',lambda:a.legacy_check(n.verify_dining_north_access,s)),('plaza-surface',lambda:surf.check(s)),('north-road-link',lambda:road.check(s)),('north-east-beds',lambda:beds.check(s)),('north-east-stairs',lambda:st.check(s)),('north-stage',lambda:stage.check(s)),('north-stage-west-beds',lambda:stagebeds.check(s)),('southwest-wall',lambda:west.check(s))]:
  r[name]=fn();print('OLD CHECK',name,r[name],flush=True)
 return serial(r)
if bpy.data.collections.get(m.COL):
 old=oldchecks();assert old==json.loads(s['NW_walk_old_checks'])
 sig=signatures();assert sig==json.loads(s['NW_walk_old_signatures'])
 print('COLD',m.check(s),'total old objects',len(sig[0]),flush=True)
else:
 if not bpy.data.collections.get(a.COL):
  if not bpy.data.collections.get(nw.COL):print('QUEUE NW LOUVERS',nw.apply(s,layers),flush=True)
  print('QUEUE B036 NORTH PORTAL',a.apply(s),flush=True)
  bpy.ops.wm.save_as_mainfile(filepath=str(Path('summer-nw-recover/fixture-with-portal.blend').resolve()),compress=True)
 old=oldchecks();sig=signatures()
 print('APPLY',m.apply(s),flush=True)
 after=oldchecks();assert after==old;assert signatures()==sig
 s['NW_walk_old_checks']=json.dumps(old,ensure_ascii=False)
 s['NW_walk_old_signatures']=json.dumps(sig,ensure_ascii=False)
 print('ALL OLD EXACT',len(sig[0]),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('summer-nw-recover/candidate.blend').resolve()),compress=True)
