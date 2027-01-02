import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_teach3_east_upper_2027 import apply_teach3_east_upper_2027,check_teach3_east_upper_2027,MASK
from check_teaching_corners import check_teaching_corners as check_old
data=json.load(gzip.open(os.environ["CUGB_LAYERS"]))
mode=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else ())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def save(p):
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=p,compress=True)
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False)as(f,t):
  t.collections=[n for n in f.collections if 'B007' in n or 'B008' in n or '教学区 · 教1东面与教3东北角' in n]
  keys=('B007','B008','教3','教1','东面楼上','东短墙','原校园地表','OSM 校园地表','教2教3','北折','两院南侧')
  t.objects=[n for n in f.objects if any(k in n for k in keys)]
 for col in t.collections:s.collection.children.link(col)
 
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update();print('ACTUAL BASELINE',len(s.objects),flush=True)
 save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 bpy.context.view_layer.update();print('ORIGINAL TEACH3 BASE',check_old(s,data),flush=True);before={o.name:sig(o)for o in s.objects};s['TEACH3_EAST_BASELINE']=json.dumps(before);print('BASE',len(before),flush=True)
 apply_teach3_east_upper_2027(s,data);bpy.context.view_layer.update();assert all(sig(s.objects[n])==v for n,v in before.items());print('APPLY',check_teach3_east_upper_2027(s,data),flush=True);print('ORIGINAL TEACH3',check_old(s,data),flush=True);save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 bpy.context.view_layer.update();print('ORIGINAL TEACH3 BASE',check_old(s,data),flush=True);before=json.loads(s['TEACH3_EAST_BASELINE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('COLD MISMATCH',len(bad),bad[:25],flush=True);assert not bad;print('PRESERVED',len(before),flush=True);print('COLD',check_teach3_east_upper_2027(s,data),flush=True);print('ORIGINAL TEACH3',check_old(s,data),flush=True)
else:raise ValueError(mode)
