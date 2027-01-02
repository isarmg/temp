import bpy,sys,os,pathlib,json,gzip,hashlib
from array import array
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_EAST'],os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_b030_west_mid_2027 import apply_b030_west_mid_2027 as apply,check_b030_west_mid_2027 as check,MOD as MASK,check_old
s=bpy.context.scene;data=json.load(gzip.open(os.environ['CUGB_LAYERS']));mode=sys.argv[sys.argv.index('--')+1]
def sig(o):
 h=hashlib.sha256();h.update(repr((tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,o.hide_get(),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=MASK),tuple((m.link,m.material.name if m.material else '')for m in o.material_slots)if o.type=='MESH' else())).encode())
 if o.type=='MESH':
  for seq,k,w,t in [(o.data.vertices,'co',3,'f'),(o.data.edges,'vertices',2,'i'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
   a=array(t,[0])*(len(seq)*w);seq.foreach_get(k,a);h.update(a.tobytes())
 return h.hexdigest()
def old():return check_old(s)
bpy.context.view_layer.update()
if mode=='apply':
 before={o.name:sig(o)for o in s.objects};baseline=old();print('BASE',len(before),baseline,flush=True);s['B030_WEST_MID_BASE']=json.dumps(before);s['B030_WEST_MID_OLD_CHECKS']=json.dumps(baseline,sort_keys=True)
 print('APPLY',apply(s),flush=True);after=old();print('OLD AFTER',after,flush=True);assert json.dumps(after,sort_keys=True)==s['B030_WEST_MID_OLD_CHECKS'];assert all(sig(s.objects[n])==v for n,v in before.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_CANDIDATE'],compress=True)
elif mode=='check':
 before=json.loads(s['B030_WEST_MID_BASE']);bad=[n for n,v in before.items()if sig(s.objects[n])!=v];print('OLD RAW MISMATCH',bad,flush=True);assert not bad
 print('COLD',check(s),flush=True);after=old();print('OLD COLD',after,flush=True);assert json.dumps(after,sort_keys=True)==s['B030_WEST_MID_OLD_CHECKS']
else:raise ValueError(mode)
