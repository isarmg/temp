import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_teach4_south_tip_2027 import apply_teach4_south_tip_2027,check_teach4_south_tip_2027,MASK
from check_teaching_24 import check as old_main
from check_teaching24_ends import check_teaching24_ends
from refine_teach4_east_walk import check as east_walk,ANCHORS as A1
from refine_teach4_southeast_lawn import check as lawn,ANCHORS as A2
data=json.load(gzip.open(os.environ['CUGB_LAYERS']))
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def save(p):bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=p,compress=True)
def old():
 return (check_teaching24_ends(s,data),east_walk(s) if bpy.data.collections.get("教4东侧 · 实景连续灰砖步道") else "official15 lacks later ground patch",lawn(s) if bpy.data.collections.get("教4东南角 · 实景翼墙草坪与灰坪") else "official15 lacks later lawn patch")
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False)as(f,t):
  t.collections=[n for n in f.collections if 'B029' in n or 'B009' in n or '教4' in n or '教2' in n]
  keys=('B029','B009','教4','教2','OSM 校园地表','摇篮路','高大杨树','墙根')
  t.objects=[n for n in f.objects if any(k in n for k in keys) or n in A1 or n in A2]
  t.texts=[n for n in f.texts if "教2教4牌" in n]
 for col in t.collections:
  if col not in s.collection.children[:]:s.collection.children.link(col)
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update();print('ACTUAL BASELINE',len(s.objects),flush=True);save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 bpy.context.view_layer.update();print('OLD BASE',old(),flush=True);before={o.name:sig(o)for o in s.objects};s['B029_SOUTH_TIP_BASE']=json.dumps(before)
 print('APPLY',apply_teach4_south_tip_2027(s,data),flush=True);print('OLD AFTER',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 bpy.context.view_layer.update();before=json.loads(s['B029_SOUTH_TIP_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check_teach4_south_tip_2027(s,data),flush=True);print('OLD COLD',old(),flush=True)
else:raise ValueError(mode)
