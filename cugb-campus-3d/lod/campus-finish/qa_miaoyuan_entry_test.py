import bpy,sys,gzip,json
from pathlib import Path
p=Path('cugb-campus-3d').resolve()
sys.path[:0]=[str(Path(__file__).resolve().parent),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_miaoyuan_west_entry_core_2027 as n
import refine_miaoyuan_west065 as west
import refine_miaoyuan_sign065 as sign
import refine_miaoyuan_pergola as perg
import refine_miaoyuan_platform067 as p67
import refine_miaoyuan_platform068 as p68
import refine_miaoyuan_rock069 as rock
import refine_miaoyuan_rill067 as r67
import refine_miaoyuan_stepping070 as step
import refine_miaoyuan_rill066_069 as rill
import refine_teach13_east_parking_apron2027 as parking
import refine_teach1_south_lawn_2027 as lawn
from check_miaoyuan_north_walk import state,verify_miaoyuan_north_walk
l=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'));s=bpy.context.scene
mode=sys.argv[-1];bpy.context.view_layer.update()
def old():
 return dict(west=west.check_miaoyuan_west065(s,l),sign=sign.check_miaoyuan_sign065(s,l),pergola=perg.check_miaoyuan_pergola(s,l),p67=p67.check_miaoyuan_platform067(s,l),p68=p68.check_miaoyuan_platform068(s,l),rock=rock.check_miaoyuan_rock069(s,l),r67=r67.check_miaoyuan_rill067(s,l),step=step.check_miaoyuan_stepping070(s,l),rill=rill.check(s),north=verify_miaoyuan_north_walk(s),parking=parking.check(s),lawn=lawn.check(s))
def save(name):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/'+name+'.blend').resolve()),compress=True)
def signatures():
 return json.dumps(state(s,tuple(o.name for o in s.collection.children[n.COL].objects) if n.COL in s.collection.children else ()),sort_keys=True)
def actual_ground():
 print('ACTUAL ORIGINAL PARK SUPPORT',n.ground(s,bpy.context.evaluated_depsgraph_get()),flush=True)
if mode=='prior':
 for mod,func in ((rill,rill.apply),(lawn,lawn.apply),(parking,parking.apply)):
  if mod.COL not in bpy.data.collections:func(s)
 bpy.context.view_layer.update();before=old();print('PRIOR',before,flush=True)
 s['MIA_WEST_PRE']=signatures();s['MIA_WEST_PRE_CHECK']=json.dumps(before,sort_keys=True)
 save('joint_fixture');actual_ground()
elif mode=='apply':
 assert signatures()==s['MIA_WEST_PRE'];actual_ground()
 print('APPLY',n.apply(s,l),flush=True)
 assert signatures()==s['MIA_WEST_PRE']
 assert json.dumps(old(),sort_keys=True)==s['MIA_WEST_PRE_CHECK']
 save('candidate')
elif mode=='cold':
 assert signatures()==s['MIA_WEST_PRE']
 assert json.dumps(old(),sort_keys=True)==s['MIA_WEST_PRE_CHECK']
 print('COLD',n.check(s,l),flush=True);print('OLD SIGNATURES',len(json.loads(s['MIA_WEST_PRE'])),flush=True)
elif mode=='negative':
 o=s.objects[n.PAVE]
 def must_fail(label,mutate,restore,fn):
  mutate();bpy.context.view_layer.update()
  try:fn()
  except (AssertionError,KeyError,RuntimeError,ValueError) as e:print('NEGATIVE PASS',label,repr(e),flush=True)
  else:raise AssertionError('negative unexpectedly passed: '+label)
  finally:restore();bpy.context.view_layer.update()
  assert json.dumps(old(),sort_keys=True)==s['MIA_WEST_PRE_CHECK'];n.check(s,l)
 z=o.location.z
 must_fail('moved actual path surface',lambda:setattr(o.location,'z',z+.02),lambda:setattr(o.location,'z',z),lambda:n.check(s,l))
 y=o.location.y
 must_fail('moved footprint sideways',lambda:setattr(o.location,'y',y+.4),lambda:setattr(o.location,'y',y),lambda:n.check(s,l))
 prior=s.objects[sign.STONE];x=prior.location.x
 def changed():assert signatures()==s['MIA_WEST_PRE']
 must_fail('moved old title stone',lambda:setattr(prior.location,'x',x+.05),lambda:setattr(prior.location,'x',x),changed)
 assert signatures()==s['MIA_WEST_PRE'];print('ALL MUTATIONS REVERTED',flush=True)
else:raise ValueError(mode)
