import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_b032_east_upper_2027 import apply_b032_east_upper_2027,check_b032_east_upper_2027
from refine_b032_street_two_storeys import check_b032_street_two_storeys,COL,ROOT,ROOF
data=json.load(gzip.open(os.environ['CUGB_LAYERS']))
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def save(path):bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
def old():return check_b032_street_two_storeys(s,data)
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False)as(f,t):
  t.collections=[n for n in f.collections if 'B032' in n]
  t.objects=[n for n in f.objects if n.startswith(('B032','北街 ·','东北切角 ·'))]
  t.meshes=[n for n in f.meshes if n in (ROOT,ROOT+' · 示意门窗',ROOF)];assert len(t.meshes)==3
 for c in t.collections:s.collection.children.link(c)
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for m in t.meshes:m.use_fake_user=True
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update();print('ACTUAL BASELINE',len(s.objects),flush=True);save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 bpy.context.view_layer.update();print('OLD BASE',old(),flush=True);before={o.name:sig(o)for o in s.objects};s['B032_EAST_BASE']=json.dumps(before)
 print('APPLY',apply_b032_east_upper_2027(s),flush=True);print('OLD AFTER',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 bpy.context.view_layer.update();before=json.loads(s['B032_EAST_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check_b032_east_upper_2027(s),flush=True);print('OLD COLD',old(),flush=True)
else:raise ValueError(mode)
