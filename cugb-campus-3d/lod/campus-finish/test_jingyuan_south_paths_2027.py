import bpy,sys,os,json,hashlib,pathlib
p=pathlib.Path(__file__).parent;f=pathlib.Path(os.environ['CUGB_FALLBACK']);sys.path[:0]=[str(p),str(f),str(f.parent),str(f.parent.parent)]
from refine_jingyuan_south_paths_2027 import apply_jingyuan_south_paths_2027 as apply,check_jingyuan_south_paths_2027 as check
from jingyuan_bamboo_walk import verify
from check_jingyuan_sward import check_jingyuan_sward
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 attrs=tuple((a.name,len(a.data),a.data_type,a.domain) for a in o.data.attributes) if o.type=='MESH' else ()
 if '原地短草' in o.name:attrs=tuple(a for a in attrs if a[0]!='cugb_jingyuan_south_keep')
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [],attrs,tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))).encode()).hexdigest()
if mode=='apply':
 before={o.name:sig(o) for o in s.objects};print('BASE',len(before),flush=True);print('APPLY',apply(s),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());s['JINGYUAN_SOUTH_FIXTURE_ORIGINAL']=json.dumps(before);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 before=json.loads(s['JINGYUAN_SOUTH_FIXTURE_ORIGINAL']);assert all(sig(s.objects[n])==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 print('READBACK',check(s),flush=True);print('LEGACY_BAMBOO_WALK',verify(s),flush=True);print('LEGACY_SWARD',check_jingyuan_sward(s),flush=True)
