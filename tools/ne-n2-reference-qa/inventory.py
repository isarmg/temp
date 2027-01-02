import bpy,os,sys,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'cugb-campus-3d'
sys.path[:0]=[str(base/'lod/campus-finish'),str(base/'lod'),str(base)]
from refine_ne_gate_low_rows import COL as ROWS
from refine_ne_gate_parcel_strip import COL as PARCEL
from refine_ne_west_roof_gable_2027 import COL as GABLE
s=bpy.context.scene
o=s.objects['校区参考边界']
def fingerprint(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for p in o.data.polygons:h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return h.hexdigest()
def facts(o):
 return dict(name=o.name,data_name=o.data.name,type=o.type,collections=[c.name for c in o.users_collection],parent=o.parent.name if o.parent else None,props=dict(o.items()),dataprops=dict(o.data.items()),materials=[m.name for m in o.data.materials],mat_colors=[list(m.diffuse_color) for m in o.data.materials],display=o.display_type,hide_render=o.hide_render,hide_viewport=o.hide_viewport,hide_get=o.hide_get(),visible=o.visible_get(),matrix=[list(r)for r in o.matrix_world],modifiers=[m.name for m in o.modifiers],nverts=len(o.data.vertices),npolys=len(o.data.polygons),n_edges=len(o.data.edges),face_size=sorted(set(len(p.vertices) for p in o.data.polygons)),z=sorted(set(v.co.z for v in o.data.vertices)),fingerprint=fingerprint(o))
print('REFERENCE',json.dumps(facts(o),ensure_ascii=False,sort_keys=True),flush=True)
print('SCENE',s.name,len(s.objects), 'groups',[(name,len(bpy.data.collections[name].objects) if name in bpy.data.collections else None) for name in (ROWS,PARCEL,GABLE)],flush=True)
# Keep complete genuine reference/ground and all native geometry whose
# actual world extent intersects region broad enough for both N1/N2 rows,
# street and clearance. Retain complete old row/parcel groups and ancestors.
keep={o.name}
for obj in s.objects:
 if obj.type=='MESH':
  q=[obj.matrix_world@Vector(v) for v in obj.bound_box]
  if min(v.x for v in q)<=450 and max(v.x for v in q) >=335 and min(v.y for v in q)<=370 and max(v.y for v in q)>=300:keep.add(obj.name)
for name in (ROWS,PARCEL,GABLE):
 if name in bpy.data.collections:keep.update(o.name for o in bpy.data.collections[name].all_objects)
keep.update(o.name for o in s.objects if o.get('档案编号')=='B103' or o.name.startswith('B103 · ') or o.name=='B103 · 屋顶编号')
for n in tuple(keep):
 o1=s.objects[n]
 while o1.parent:o1=o1.parent;keep.add(o1.name)
old=facts(o)
bpy.data.batch_remove(ids=[obj for obj in s.objects if obj.name not in keep])
bpy.context.view_layer.update()
assert facts(o)==old
print('FIXTURE',len(s.objects),'native reference unchanged',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['N2_QA_OUT'])/'fixture.blend'),compress=True)
