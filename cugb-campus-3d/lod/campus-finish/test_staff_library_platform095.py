import bpy,sys,json,hashlib,gzip
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path.insert(0,str(src))
import refine_staff_library_platform095 as r
import staff_library,refine_b022_west_middle,check_canteens,refine_b022_east_north_eave095
s=bpy.context.scene;data=json.load(gzip.open(src.parent/'conference-east/scope-layers.json.gz'))
def raw():
 return {o.name:hashlib.sha256(repr((o.type,o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices]if o.type=='MESH'else (o.data.body,o.data.font.name),[tuple(f.vertices)for f in o.data.polygons]if o.type=='MESH'else (),[f.material_index for f in o.data.polygons]if o.type=='MESH'else (),[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type in ('MESH','FONT')and not o.get(r.TAG)}
def pose():
 return {o.name:[o.hide_render,o.hide_viewport,[[round(x,5)for x in row]for row in o.matrix_world]]for o in s.objects if o.type in ('MESH','FONT')and not o.get(r.TAG)}
def old():
 return dict(library=staff_library.check(s,data),west=refine_b022_west_middle.check(s),canteens=check_canteens.check_canteens(s,data,cameras=False),eave=refine_b022_east_north_eave095.check(s))
before=raw();poses=pose();f=p/'raw.json';g=p/'pose.json';prior=old();print('prior PASS',prior,flush=True)
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s,data)
else:
 f.write_text(json.dumps(before,ensure_ascii=False));g.write_text(json.dumps(poses,ensure_ascii=False))
 v=r.apply(s,data);assert prior==old() and before==raw()
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'platform-final.blend'),compress=True)
r.set_active(s,False)
assert before==raw() and prior==old()
restored=pose();wanted=json.loads(g.read_text())
assert set(restored)==set(wanted)
for name,a in restored.items():
 b=wanted[name];assert a[:2]==b[:2] and max(abs(x-y)for ra,rb in zip(a[2],b[2])for x,y in zip(ra,rb))<.00003,name
r.set_active(s,True)
assert r.check(s,data)==v and before==raw() and prior==old()
print('PASS',len(before),json.dumps(v,ensure_ascii=False),flush=True)
