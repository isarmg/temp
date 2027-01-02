import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_yaolan_midline_2027 import apply_yaolan_midline_2027,check_yaolan_midline_2027
from refine_yaolan_east_road import COL as OLD_COL
from check_yaolan_east_road import check_yaolan_east_road
mode=sys.argv[sys.argv.index('--')+1];layers=json.load(gzip.open(os.environ['CUGB_LAYERS'],'rt'));s=bpy.context.scene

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
  keys=('OSM 校园地表','路沿石 · 与地图道路轮廓一致','w244249229','w437731458','w437731461','w1481016181','摇篮路东','摇篮路 · 原','金石坪','B029','教4 ·','高大杨树','摇篮路交','摇篮路 ·')
  t.objects=[n for n in f.objects if any(k in n for k in keys) and not n.startswith('摇篮路东段 ·')]
 s.collection.children.link(t.collections[0])
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update();print('ACTUAL BASELINE',len(s.objects),flush=True)
 print('ORIGINAL EAST ROAD',check_yaolan_east_road(s,layers),flush=True);save(os.environ['CUGB_FIXTURE'])
elif mode=='apply':
 bpy.context.view_layer.update();before={o.name:sig(o)for o in s.objects};s['YAOLAN_MIDLINE_BASELINE']=json.dumps(before);print('BASE',len(before),flush=True)
 apply_yaolan_midline_2027(s,layers);bpy.context.view_layer.update();assert all(sig(s.objects[n])==v for n,v in before.items());print('APPLY',check_yaolan_midline_2027(s,layers),flush=True);print('ORIGINAL EAST ROAD',check_yaolan_east_road(s,layers),flush=True);save(os.environ['CUGB_CANDIDATE'])
elif mode=='check':
 bpy.context.view_layer.update();before=json.loads(s['YAOLAN_MIDLINE_BASELINE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('COLD MISMATCH',len(bad),bad[:25],flush=True);assert not bad;print('PRESERVED',len(before),flush=True);print('COLD',check_yaolan_midline_2027(s,layers),flush=True);print('ORIGINAL EAST ROAD',check_yaolan_east_road(s,layers),flush=True)
else:raise ValueError(mode)
