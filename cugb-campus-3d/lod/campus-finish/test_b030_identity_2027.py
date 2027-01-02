import bpy,sys,pathlib,os,json,gzip,hashlib
from array import array
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from refine_b030_identity_2027 import apply,check,OLD_OBJECT,OBJECT,CODE,OLD_INDEX
data=json.load(gzip.open(os.environ['CUGB_LAYERS']))
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.get('档案编号',o.parent.name) if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def save(p):bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=p,compress=True)
def capture():
 return {(o.get('档案编号') or o.name):sig(o)for o in s.objects}
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False)as(f,t):
  t.objects=[n for n in f.objects if n.startswith(('B030','B031','B036','校医院 ·','餐饮楼'))]
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 bpy.context.view_layer.update();print('source objects',len(s.objects),flush=True);save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 before=capture();s['B030_IDENTITY_TEST_SIGNATURE']=json.dumps(before)
 row,=[r for r in data['buildings'] if r.get('archive_code')==CODE];assert row['name']=='中国地质大学校医院';row['name']=OLD_INDEX
 print('APPLY',apply(s,data),flush=True);assert before==capture();save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 assert json.loads(s['B030_IDENTITY_TEST_SIGNATURE'])==capture()
 print('COLD',check(s,data),flush=True)
else:raise ValueError(mode)
