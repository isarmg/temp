import bpy,sys,os,pathlib,json,hashlib,gzip
p=pathlib.Path(__file__).parent;f=pathlib.Path(os.environ['CUGB_FALLBACK']);sys.path[:0]=[str(p),str(f),str(f.parent),str(f.parent.parent)]
from refine_yaoyuan_name_sign_2027 import apply_yaoyuan_name_sign_2027 as apply,check_yaoyuan_name_sign_2027 as check
s=bpy.context.scene;mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.parent.name if o.parent else '',o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [],tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))).encode()).hexdigest()
if mode=='apply':
 before={o.name:sig(o) for o in s.objects};print('BASE',len(before),flush=True);print('APPLY',apply(s),flush=True);assert all(sig(s.objects[n])==v for n,v in before.items());s['YAOYUAN_SIGN_FIXTURE_ORIGINAL']=json.dumps(before);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 before=json.loads(s['YAOYUAN_SIGN_FIXTURE_ORIGINAL']);assert all(sig(s.objects[n])==v for n,v in before.items());print('PRESERVED',len(before),flush=True);print('READBACK',check(s),flush=True)
 layers=json.load(gzip.open(os.environ["CUGB_LAYERS"],"rt"))
 from refine_yifu_west_cap_2027 import check_yifu_west_cap_2027
 from refine_yifu_north_ramp import check_yifu_north_ramp
 from refine_yifu_roof_fields import check as old_roof
 print("LEGACY_WEST_CAP",check_yifu_west_cap_2027(s,layers),flush=True)
 print("LEGACY_NORTH_RAMP",check_yifu_north_ramp(s,layers),flush=True)
 print("LEGACY_ROOF",old_roof(s),flush=True)
