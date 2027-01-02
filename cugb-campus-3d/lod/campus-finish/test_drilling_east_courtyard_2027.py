import bpy,os,sys,pathlib,json,hashlib
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_drilling_east_courtyard_2027 import apply_drilling_east_courtyard_2027,check_drilling_east_courtyard_2027
from refine_drilling_practice_low import COL as OLD_COL,check as check_old
mode=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else ())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def save(p):
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=p,compress=True)
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False)as(f,t):
  t.collections=[n for n in f.collections if n==OLD_COL];assert len(t.collections)==1
  keys=('B033','教10','w437731458','OSM 校园地表','蓝色','青蓝','旧构件','岩石','展品','B025','教11','南翼楼北','北绿地')
  t.objects=[n for n in f.objects if any(k in n for k in keys)]
 s.collection.children.link(t.collections[0])
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update();print('ACTUAL BASELINE',len(s.objects),flush=True)
 print('ORIGINAL DRILLING',check_old(s),flush=True);save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 bpy.context.view_layer.update();before={o.name:sig(o)for o in s.objects};s['DRILL_EAST_COURT_BASELINE']=json.dumps(before);print('BASE',len(before),flush=True)
 apply_drilling_east_courtyard_2027(s);bpy.context.view_layer.update();assert all(sig(s.objects[n])==v for n,v in before.items());print('APPLY',check_drilling_east_courtyard_2027(s),flush=True);print('ORIGINAL DRILLING',check_old(s),flush=True);save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 bpy.context.view_layer.update();before=json.loads(s['DRILL_EAST_COURT_BASELINE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('COLD MISMATCH',len(bad),bad[:25],flush=True);assert not bad;print('PRESERVED',len(before),flush=True);print('COLD',check_drilling_east_courtyard_2027(s),flush=True);print('ORIGINAL DRILLING',check_old(s),flush=True)
else:raise ValueError(mode)
