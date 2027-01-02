import bpy,sys,gzip,json
from pathlib import Path
from mathutils import Vector
p=Path('cugb-campus-3d').resolve();sys.path[:0]=[str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_b105_east_road_south_stone2027 as n
import refine_teach14_east_apron2027 as old
import b105_east_south_lawn as lawn
import refine_admin_east_apron2027 as admin
import refine_library_west_paving as lib
from check_lecture_hall import check_lecture_hall
from check_teaching import check_north_plaque
from check_dining_north_access import scan
l=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'));s=bpy.context.scene
mode=sys.argv[-1];bpy.context.view_layer.update()
def sig():return json.dumps(scan(s),sort_keys=True)
def passage():
 d=bpy.context.evaluated_depsgraph_get()
 def cast(a,b):
  delta=Vector(b)-Vector(a);return s.ray_cast(d,Vector(a),delta.normalized(),distance=delta.length)
 a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
 assert not cast(a,b)[0] and not cast(b,a)[0]
 hit,_,_,_,o,_=cast((205.1,209.98,1.65),(181.63,210.17,1.65));assert hit and o.get('立面归属')=='B105'
 return {'open_both_directions':True,'adjacent_wall_solid':True}
def checks():
 return {'old_apron':n.historical(s),'old_south_lawn':lawn.check(s,l),'old_admin':admin.check(s),'old_library':lib.check(s),'old_lecture':check_lecture_hall(s,l),'old_north_sign':check_north_plaque(s,l),'old_passage':passage()}
def save(name):
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/'+name+'.blend').resolve()),compress=True,relative_remap=False)
if mode=='prior':
 for module,args in ((lib,()),(old,()),(lawn,(l,)),(admin,())):
  if not bpy.data.collections.get(module.COL):print('PRIOR APPLY',module.__name__,module.apply(s,*args),flush=True)
 bpy.context.view_layer.update()
 before=checks();print('OLD',before,flush=True);s['B105_ROAD_PRE_SIG']=sig();s['B105_ROAD_PRE_CHECK']=json.dumps(before,sort_keys=True);save('joint_fixture')
elif mode=='apply':
 assert sig()==s['B105_ROAD_PRE_SIG']
 print('NEW',n.apply(s,l),flush=True);assert sig()==s['B105_ROAD_PRE_SIG']
 assert json.dumps(checks(),sort_keys=True)==s['B105_ROAD_PRE_CHECK'];save('candidate')
elif mode=='cold':
 assert sig()==s['B105_ROAD_PRE_SIG']
 assert json.dumps(checks(),sort_keys=True)==s['B105_ROAD_PRE_CHECK']
 print('COLD',n.check(s,l),flush=True);print('OLD OBJECT SIGNATURES',len(json.loads(s['B105_ROAD_PRE_SIG'])[0]),flush=True)
elif mode=='negative':
 r,m,t,oldmix,out,sep=n.context(s)
 def reject(label,change,restore):
  change()
  try:n.check(s,l)
  except (AssertionError,KeyError,RuntimeError) as e:print('NEGATIVE PASS',label,repr(e),flush=True)
  else:raise AssertionError('unexpected pass '+label)
  finally:restore()
  n.check(s,l)
 a=t.nodes[n.P+'南界'];y=a.inputs[1].default_value
 reject('illegal new mask extension',lambda:setattr(a.inputs[1],'default_value',y-.1),lambda:setattr(a.inputs[1],'default_value',y))
 mix=t.nodes[n.P+'当前完整混合'];socket=mix.inputs[2].links[0].from_socket
 reject('wrong material branch',lambda:t.links.new(oldmix.outputs[0],mix.inputs[2]),lambda:t.links.new(socket,mix.inputs[2]))
 x=r.location.x
 reject('road moved',lambda:(setattr(r.location,'x',x+.005),bpy.context.view_layer.update()),lambda:(setattr(r.location,'x',x),bpy.context.view_layer.update()))
 assert sig()==s['B105_ROAD_PRE_SIG'];assert json.dumps(checks(),sort_keys=True)==s['B105_ROAD_PRE_CHECK'];print('RESTORED ALL',flush=True)
else:raise ValueError(mode)
