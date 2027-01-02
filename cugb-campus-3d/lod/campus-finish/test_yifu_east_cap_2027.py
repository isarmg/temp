import bpy,sys,os,pathlib,json,gzip,hashlib
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_EAST'],os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_yifu_east_cap_2027 import apply_yifu_east_cap_2027 as apply,check_yifu_east_cap_2027 as check,MASK
from refine_yifu_east_wall_2027 import check_yifu_east_wall_2027
from check_yifu import check_yifu
from refine_yifu_crest_current import check_yifu_current_crest
from refine_yifu_north_ramp import check_yifu_north_ramp
from refine_yifu_west_cap_2027 import check_yifu_west_cap_2027
from refine_yifu_roof_fields import check as roof
s=bpy.context.scene;data=json.load(gzip.open(os.environ['CUGB_LAYERS']));mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def old():return dict(original=check_yifu(s,data),south_crest=check_yifu_current_crest(s,data),east_mid=check_yifu_east_wall_2027(s,data),north_ramp=check_yifu_north_ramp(s,data),west_cap=check_yifu_west_cap_2027(s,data),roof=roof(s))
bpy.context.view_layer.update()
if mode=='apply':
 before={o.name:sig(o)for o in s.objects};print('BASE',len(before),old(),flush=True);s['B017_EAST_CAP_BASE']=json.dumps(before)
 print('APPLY',apply(s,data),flush=True);print('OLD AFTER',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_CANDIDATE'],compress=True)
elif mode=='check':
 before=json.loads(s['B017_EAST_CAP_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check(s,data),flush=True);print('OLD COLD',old(),flush=True)
else:raise ValueError(mode)
