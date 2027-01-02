"""Actual official model extraction, save and independent cold readback; no synthetic baseline."""
import bpy,sys,os,pathlib,json,hashlib
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_teach4_north_brick_walk_2027 import COL,ROAD,apply_teach4_north_brick_walk_2027,check_teach4_north_brick_walk_2027
from refine_teach4_north_road_surface import MAT,apply as apply_road,check as check_road
mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name if m.material else '') for m in o.material_slots] if o.type=='MESH' else [],tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))).encode()).hexdigest()
if mode=='fixture':
 with bpy.data.libraries.load(os.environ['CUGB_OFFICIAL'],link=False) as (f,t):
  keys=('B029','教4','教四','w627111140','w437731461','OSM 校园地表','森园','草','路缘','北侧','灰坪','道牙','摇篮路','校园树','校园 · 树','OSM 树','沿路树','道路树')
  t.objects=[n for n in f.objects if any(k in n for k in keys)]
 s=bpy.context.scene
 for o in t.objects:
  while o:
   if o.name not in s.objects:s.collection.objects.link(o)
   o=o.parent
 for o in s.objects:
  if o.hide_render:o.hide_viewport=True
 bpy.context.view_layer.update()
 if s.objects[ROAD].data.materials[0].name!=MAT:
  print('REPLAY PREVIOUS ROAD MATERIAL',apply_road(s),flush=True)
 print('PRIOR ROAD',check_road(s),flush=True)
 print('ACTUAL BASELINE',len(s.objects),flush=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_FIXTURE'],compress=True)
elif mode=='apply':
 s=bpy.context.scene;bpy.context.view_layer.update();print('PRIOR ROAD ON COLD BASELINE',check_road(s),flush=True)
 before={o.name:sig(o) for o in s.objects};print('BASE',len(before),flush=True)
 apply_teach4_north_brick_walk_2027(s);bpy.context.view_layer.update();print('NEW GEOMETRY',len(bpy.data.collections[COL].objects),flush=True)
 assert all(sig(s.objects[n])==v for n,v in before.items());s['TEACH4_BRICK_WALK_ORIGINAL']=json.dumps(before)
 print('APPLY',check_teach4_north_brick_walk_2027(s),flush=True);print('PRIOR ROAD AFTER',check_road(s),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
elif mode=='check':
 s=bpy.context.scene;bpy.context.view_layer.update();before=json.loads(s['TEACH4_BRICK_WALK_ORIGINAL']);bad=[n for n,v in before.items() if sig(s.objects[n])!=v];print('COLD MISMATCH',len(bad),bad[:30],flush=True);assert not bad;print('PRESERVED',len(before),flush=True)
 print('COLD',check_teach4_north_brick_walk_2027(s),flush=True);print('PRIOR ROAD',check_road(s),flush=True)
else:raise ValueError(mode)
