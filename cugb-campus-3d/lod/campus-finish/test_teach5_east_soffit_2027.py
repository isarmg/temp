import bpy,sys,os,pathlib,json,gzip,hashlib
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_EAST'],os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_teach5_east_soffit_2027 import apply_teach5_east_soffit_2027 as apply,check_teach5_east_soffit_2027 as check
MASK='not-modified'
s=bpy.context.scene;data=json.load(gzip.open(os.environ['CUGB_LAYERS']));mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def old():
 import importlib
 names=('teach5_west_north','teach5_west_centre','teach5_north_return_2027','teach5_south_lower_2027','teach5_roof','teach5_roof_mast')
 out={}
 for n in names:
  m=importlib.import_module('refine_'+n);f=getattr(m,'check_'+n,None)
  if f:out[n]=f(s,data)
 from check_teach5_west_south import check_teach5_west_south
 out['teach5_west_south']=check_teach5_west_south(s,data,expected_scenes=1)
 return out
bpy.context.view_layer.update()
if mode=='apply':
 if os.environ.get('CUGB_META'):
  for k,v in json.load(open(os.environ['CUGB_META'])).items():s[k]=v
 before={o.name:sig(o)for o in s.objects};baseline=old();print('BASE',len(before),baseline,flush=True);s['B006_EAST_SOFFIT_BASE']=json.dumps(before);s['B006_EAST_SOFFIT_OLD_CHECKS']=json.dumps(baseline,sort_keys=True)
 print('APPLY',apply(s,data),flush=True);after=old();print('OLD AFTER',after,flush=True);assert json.dumps(after,sort_keys=True)==s['B006_EAST_SOFFIT_OLD_CHECKS'];assert all(sig(s.objects[n])==v for n,v in before.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_CANDIDATE'],compress=True)
elif mode=='check':
 before=json.loads(s['B006_EAST_SOFFIT_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check(s,data),flush=True);after=old();print('OLD COLD',after,flush=True);assert json.dumps(after,sort_keys=True)==s['B006_EAST_SOFFIT_OLD_CHECKS']
else:raise ValueError(mode)
