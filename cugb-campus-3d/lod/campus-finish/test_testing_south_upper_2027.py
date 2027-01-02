import bpy,sys,pathlib,json,gzip,hashlib,os
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_testing_south_upper_2027 import apply_testing_south_upper_2027 as apply,check_testing_south_upper_2027 as check
from refine_testing_nw_2027 import check_testing_nw_2027
from refine_testing_north_end_2027 import check_testing_north_end_2027
from refine_testing_roof_visible import check_testing_roof_visible
from refine_testing_west_return_runs import check_testing_west_return_runs
from refine_testing_west_top_extension import check_testing_west_top_extension
from check_test11_east_upper import check as check_east
s=bpy.context.scene;data=json.load(gzip.open(os.environ['CUGB_LAYERS']));mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers),tuple(c.name for c in o.users_collection),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def old():return dict(nw=check_testing_nw_2027(s,data),north=check_testing_north_end_2027(s,data),roof=check_testing_roof_visible(s,data),west=check_testing_west_return_runs(s,data),westtop=check_testing_west_top_extension(s,data),east=check_east(s))
bpy.context.view_layer.update()
if mode=='apply':
 before={o.name:sig(o)for o in s.objects};print('BASE',len(before),old(),flush=True);s['B025_SOUTH_UPPER_BASE']=json.dumps(before)
 print('APPLY',apply(s,data),flush=True);print('OLD AFTER',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_CANDIDATE'],compress=True)
elif mode=='check':
 before=json.loads(s['B025_SOUTH_UPPER_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check(s,data),flush=True);print('OLD COLD',old(),flush=True)
else:raise ValueError(mode)
