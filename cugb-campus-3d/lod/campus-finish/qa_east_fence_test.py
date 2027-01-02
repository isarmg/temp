import bpy,sys,gzip,json,os
from pathlib import Path
p=Path('cugb-campus-3d').resolve()
sys.path[:0]=[str(Path(__file__).resolve().parent),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_east_basket_far_north_fence_2027 as n
import refine_east_basket_north_planter_2027 as planter
import refine_jinshiping_far_east_walk_2027 as walk
from refine_east_north_basketball import check_east_north_basketball
from refine_east_basket_east_seats_2027 import apply_east_basket_east_seats_2027,check_east_basket_east_seats_2027
from refine_east_basket_north_seats_2027 import build as north_apply,check as north_check
from refine_yaolan_midline_2027 import apply_yaolan_midline_2027,check_yaolan_midline_2027
from refine_jinshiping_east import check_jinshiping_east
from check_jinshiping_exhibits import verify
from check_yaolan_east_road import check_yaolan_east_road
from check_dining_north_access import scan
l=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'));s=bpy.context.scene
mode=sys.argv[-1];bpy.context.view_layer.update()
def old():
 a=check_east_north_basketball(s,l);b=check_east_basket_east_seats_2027(s,l);c=north_check(s,l);d=check_jinshiping_east(s);verify();e=check_yaolan_east_road(s,l);f=planter.check(s);g=check_yaolan_midline_2027(s,l);w=walk.check(s,l)
 return dict(courts=a,east_seats=b,north_seats=c,jinshi=d,road=e,north_planter=f,midline=g,far_east_path=w)
def save(name):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/'+name+'.blend').resolve()),compress=True)
def signatures():
 return json.dumps(scan(s,tuple(o.name for o in s.collection.children[n.COL].objects) if n.COL in s.collection.children else ()),sort_keys=True)
if mode=='prior':
 apply_east_basket_east_seats_2027(s,l);north_apply(s,l);apply_yaolan_midline_2027(s,l);planter.apply(s);walk.apply(s,l);bpy.context.view_layer.update()
 before=old();print('PRIOR',before,flush=True);s['EAST_FENCE_PRE']=signatures();s['EAST_FENCE_PRE_CHECK']=json.dumps(before,sort_keys=True);save('joint_fixture')
 print('ACTUAL GROUND POSTS',n.ground(s,bpy.context.evaluated_depsgraph_get()),flush=True)
elif mode=='apply':
 assert signatures()==s['EAST_FENCE_PRE']
 print('ACTUAL GROUND POSTS',n.ground(s,bpy.context.evaluated_depsgraph_get()),flush=True)
 print('APPLY',n.apply(s,l),flush=True)
 assert signatures()==s['EAST_FENCE_PRE']
 assert json.dumps(old(),sort_keys=True)==s['EAST_FENCE_PRE_CHECK']
 save('candidate')
elif mode=='cold':
 assert signatures()==s['EAST_FENCE_PRE']
 assert json.dumps(old(),sort_keys=True)==s['EAST_FENCE_PRE_CHECK']
 print('COLD',n.check(s,l),flush=True)
 print('OLD SIGNATURES',len(json.loads(s['EAST_FENCE_PRE'])[0]),flush=True)
elif mode=='negative':
 o=s.objects[n.POST]
 def must_fail(label,mutate,restore):
  mutate();bpy.context.view_layer.update()
  try:n.check(s,l)
  except (AssertionError,KeyError,RuntimeError) as e:print('NEGATIVE PASS',label,repr(e),flush=True)
  else:raise AssertionError('negative unexpectedly passed: '+label)
  finally:restore();bpy.context.view_layer.update()
  n.check(s,l)
 x=o.location.x
 must_fail('moved actual pole geometry',lambda:setattr(o.location,'x',x+.15),lambda:setattr(o.location,'x',x))
 w=s.objects[n.WIRE];z=w.location.z
 must_fail('moved actual wire grid',lambda:setattr(w.location,'z',z+.035),lambda:setattr(w.location,'z',z))
 prior=s.objects[walk.NAME];v=prior.location.y
 must_fail('changed previously verified pedestrian surface',lambda:setattr(prior.location,'y',v+.01),lambda:setattr(prior.location,'y',v))
 assert signatures()==s['EAST_FENCE_PRE'];print('ALL MUTATIONS REVERTED',flush=True)
else:raise ValueError(mode)
