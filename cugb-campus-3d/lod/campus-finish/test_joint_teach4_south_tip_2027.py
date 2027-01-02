import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_REPAIR'],os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_teach4_south_tip_2027 import apply_teach4_south_tip_2027,check_teach4_south_tip_2027,MASK
import refine_teach4_east_walk as walk
from refine_teach4_southeast_lawn import check as lawn
assert pathlib.Path(walk.__file__).parent==pathlib.Path(os.environ['CUGB_REPAIR'])
data=json.load(gzip.open(os.environ['CUGB_LAYERS']))
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def older():
 return walk.check(s),lawn(s) if bpy.data.collections.get('教4东南角 · 实景翼墙草坪与灰坪') else 'not in repaired walk fixture'
if mode=='apply':
 bpy.context.view_layer.update();print('JOINT BASE',len(s.objects),older(),flush=True);before={o.name:sig(o)for o in s.objects};s['B029_SOUTH_TIP_JOINT_BASE']=json.dumps(before)
 print('JOINT APPLY',apply_teach4_south_tip_2027(s,data),flush=True);print('JOINT AFTER',older(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_JOINT'],compress=True)
elif mode=='check':
 bpy.context.view_layer.update();before=json.loads(s['B029_SOUTH_TIP_JOINT_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('JOINT OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('JOINT COLD',check_teach4_south_tip_2027(s,data),flush=True);print('JOINT OLD COLD',older(),flush=True)
else:raise ValueError(mode)
