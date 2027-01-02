import bpy,os,sys,pathlib,json,hashlib,gzip
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_b032_south_upper_2027 import apply,check
from refine_b032_street_two_storeys import check_b032_street_two_storeys
from refine_b032_east_upper_2027 import check_b032_east_upper_2027
data=json.load(gzip.open(os.environ['CUGB_LAYERS']))
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def old():return check_b032_street_two_storeys(s,data),check_b032_east_upper_2027(s)
if mode=='apply':
 before={o.name:sig(o) for o in s.objects};s['B032_SOUTH_BASE']=json.dumps(before)
 print('APPLY',apply(s),flush=True);print('OLD AFTER',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items())
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_CANDIDATE'],compress=True)
elif mode=='check':
 before=json.loads(s['B032_SOUTH_BASE']);assert all(sig(s.objects[n])==v for n,v in before.items())
 print('COLD',check(s),flush=True);print('OLD COLD',old(),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items())
else:raise ValueError(mode)
