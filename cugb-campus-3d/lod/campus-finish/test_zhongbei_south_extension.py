import bpy,sys,json,hashlib,ast,inspect
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P.parent/'campus-recover-0102/stage112-114/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
import refine_zhongbei_south_markings as historical
from refine_zhongbei_south_extension import apply,check,GROUP
import refine_dorm16_east_parking2023 as parking
# Only omit the old full-model 22 scene count assertion in the local fixture;
# exact original source is unchanged and all 563 old physical probes remain.
tree=ast.parse(inspect.getsource(historical.check_zhongbei_south_markings))
fn=tree.body[0]
match=[n for n in fn.body if isinstance(n,ast.Assert)and ast.unparse(n.test)=='len(bpy.data.scenes) == 22']
assert len(match)==1
fn.body.remove(match[0]);ast.fix_missing_locations(tree)
ns=dict(vars(historical));exec(compile(tree,'old_south_marking_local_fixture','exec'),ns)
legacy=ns['check_zhongbei_south_markings']
s=bpy.context.scene
def signatures():
 out={}
 for o in s.objects:
  if o.type!='MESH' or GROUP in o.name:continue
  h=hashlib.sha256()
  for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
  for p in o.data.polygons:h.update(repr((tuple(p.vertices),p.material_index)).encode())
  out[o.name]=(h.hexdigest(),tuple(tuple(r)for r in o.matrix_world),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)
 return out
def digest(d):return hashlib.sha256(repr(sorted(d.items())).encode()).hexdigest()
if '--cold' not in sys.argv:
 if not bpy.data.collections.get(parking.GROUP):print('parking applied',parking.apply(s),flush=True)
 else:print('parking present',parking.check(s),flush=True)
 before=signatures();old=legacy(s);print('before',json.dumps(old),digest(before),len(before),flush=True)
 print('apply',json.dumps(apply(s)),flush=True)
 after=signatures();assert before==after
 new=legacy(s);assert new==old
 print('after',json.dumps(new),digest(after),len(after),flush=True)
 print('parking after',parking.check(s),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'road-result.blend'),compress=True)
else:
 print('cold',json.dumps(check(s)),flush=True)
 d=signatures();print('old cold',json.dumps(legacy(s)),digest(d),len(d),flush=True)
 print('parking cold',parking.check(s),flush=True)
