"""Miaoyuan western gray brick path: verified internal core, not the unconfirmed parking seam."""
import bpy,bmesh,math,hashlib,json,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_miaoyuan_platform067 import mat
COL='淼园西口 · 064–065灰砖入园径内核'
PAVE='淼园西口 · 独立灰砖步道内核'
PARK='花园 · 原边界草皮'
GROUND='OSM 校园地表'
SRC='校方064/b与065/f,b同题石及近端斜树；两站可证8m内部段，旧停车终边不改，所余西接缝未证。'
X0,X1,Y0,Y1=365.5,373.5,243.5,245.0
THICK=.038
def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def tree(o,m=None):
 v=o.data
 return BVHTree.FromPolygons([(m or o.matrix_world)@q.co for q in v.vertices],[tuple(f.vertices)for f in v.polygons],all_triangles=False)
def down(s,d,x,y,z=.32):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.42)
 return (o.name,p.z)if h else None
def points():
 for i in range(80):
  for j in range(15):yield X0+(X1-X0)*(i+.5)/80,Y0+(Y1-Y0)*(j+.5)/15
def vicinity(o,m=None):
 if o.type!='MESH' or not o.data.polygons:return False
 p=[(m or o.matrix_world)@Vector(q)for q in o.bound_box]
 return not (min(q.x for q in p)>X1+.1 or max(q.x for q in p)<X0-.1 or min(q.y for q in p)>Y1+.1 or max(q.y for q in p)<Y0-.1 or min(q.z for q in p)>.34 or max(q.z for q in p)<-.025)
def controls(s,d):
 a={}
 for i in range(20):
  x=X0+(X1-X0)*(i+.5)/20
  for y in (Y0-.18,Y0-.4,Y1+.18,Y1+.4):a[f'{x:.4f},{y:.4f}']=down(s,d,x,y)
 for j in range(9):
  y=Y0+(Y1-Y0)*(j+.5)/9
  for x in (X0-.18,X0-.4,X1+.18,X1+.4):a[f'{x:.4f},{y:.4f}']=down(s,d,x,y)
 return a
def ground(s,d):
 zlist=[]
 g=tree(s.objects[PARK])
 for x,y in points():
  q=down(s,d,x,y);p=g.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.4)[0]
  assert q and q[0]==PARK and p is not None and abs(p.z-q[1])<1e-4,('old support',x,y,q,p)
  zlist.append(q[1])
 assert max(zlist)-min(zlist)<.0001,zlist[:2]
 return len(zlist),sum(zlist)/len(zlist)
def collision(s,d,o):
 t=tree(o);count=0
 for old in s.objects:
  if old==o or old.name in (PARK,GROUND) or old.hide_render or old.hide_viewport or old.hide_get():continue
  if not vicinity(old):continue
  ob=old.evaluated_get(d);bt=tree(ob)
  assert not t.overlap(bt),('existing geometry overlap',old.name)
  # Check low actual vertices and footprint centroids of original roots, stones and objects.
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   assert not (X0<=p.x<=X1 and Y0<=p.y<=Y1 and p.z<.32),('old low footprint',old.name,tuple(p))
  count+=1
 for inst in d.object_instances:
  if not inst.is_instance:continue
  ob=inst.object
  if not vicinity(ob,inst.matrix_world):continue
  bt=tree(ob,inst.matrix_world)
  assert not t.overlap(bt),('existing instance overlap',ob.name)
  for v in ob.data.vertices:
   p=inst.matrix_world@v.co
   assert not (X0<=p.x<=X1 and Y0<=p.y<=Y1 and p.z<.32),('old instance footprint',ob.name,tuple(p))
  count+=1
 return count
def apply(s,l=None):
 assert COL not in bpy.data.collections
 d=bpy.context.evaluated_depsgraph_get()
 n,z=ground(s,d);old={o.name:sig(o)for o in s.objects if vicinity(o)}
 observed=controls(s,d)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['evidence']=SRC;c['old']=json.dumps(old,ensure_ascii=False);c['controls']=json.dumps(observed,ensure_ascii=False);c['park_z']=z
 b=z+.00005;t=z+THICK
 v=[(X0,Y0,b),(X1,Y0,b),(X1,Y1,b),(X0,Y1,b),(X0,Y0,t),(X1,Y0,t),(X1,Y1,t),(X0,Y1,t)]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 m=bpy.data.meshes.new(PAVE);m.from_pydata(v,[],f);m.update();assert not m.validate()
 o=bpy.data.objects.new(PAVE,m);c.objects.link(o)
 material=mat('淼园西口 · 错缝灰石砖',(.49,.50,.47),False)
 # Procedural brick pattern, not thousands of independent broken stone chips.
 nodes=material.node_tree.nodes;links=material.node_tree.links
 tex=nodes.new('ShaderNodeTexCoord');brick=nodes.new('ShaderNodeTexBrick')
 brick.inputs['Scale'].default_value=3;brick.inputs['Brick Width'].default_value=.60;brick.inputs['Row Height'].default_value=.30;brick.inputs['Mortar Size'].default_value=.008
 brick.inputs['Color1'].default_value=(.35,.37,.35,1);brick.inputs['Color2'].default_value=(.46,.47,.43,1);brick.inputs['Mortar'].default_value=(.23,.24,.22,1)
 links.new(tex.outputs['Object'],brick.inputs['Vector']);links.new(brick.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
 o.data.materials.append(material);bpy.context.view_layer.update()
 return check(s,l)
def check(s,l=None):
 c=bpy.data.collections[COL];assert len(c.objects)==1 and c['evidence']==SRC
 o=c.objects[PAVE];assert o.type=='MESH' and not o.hide_render
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;vol=bm.calc_volume(signed=True);bm.free()
 assert abs(vol-(X1-X0)*(Y1-Y0)*(THICK-.00005))<.0001,vol
 for name,q in json.loads(c['old']).items():assert sig(s.objects[name])==q,name
 d=bpy.context.evaluated_depsgraph_get();z=c['park_z'];g=tree(s.objects[PARK]);nt=tree(o)
 hit=0
 for x,y in points():
  q=down(s,d,x,y);a=nt.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.4)[0]
  b=g.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.4)[0]
  assert q and q[0]==PAVE and a and b and abs(q[1]-(z+THICK))<.0001 and abs(a.z-q[1])<.0001 and abs(b.z-z)<.0001,(x,y,q,a,b)
  hit+=1
 old=json.loads(c['controls']);now=controls(s,d)
 for k,v in old.items():
  q=now[k];assert (q is None and v is None) or (q and v and q[0]==v[0] and abs(q[1]-v[1])<.0001),(k,v,q)
 co=collision(s,d,o)
 return dict(editable_closed_meshes=1,nominal_run_m=8.,nominal_core_width_m=1.5,nominal_area_m2=12.,old_park_support=hit,new_surface=hit,independent_new_mesh=hit,old_outside_controls=len(old),old_sensitive_meshes=len(json.loads(c['old'])),actual_neighbor_bvh_checks=co,existing_park_unchanged=True,parking_seam_unresolved=True)
