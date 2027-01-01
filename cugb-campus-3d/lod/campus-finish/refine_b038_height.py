"""B038 exterior: reversible nominal 34m roof elevation from three campus panoramas."""
import json,math,hashlib,struct
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from check_b038_south import check_b038_south
from refine_b038_east import check_b038_east
from refine_b038_west_corner import check_b038_west_corner
from refine_b038_north_rebuild import check_b038_north_rebuild
from refine_b038_roof import check_b038_roof
from refine_b038_south import ROOF,ESTIMATED_TOP
BOTTOM=-.027; TOP=34.; OLD=ESTIMATED_TOP; SCALE=(TOP-BOTTOM)/(OLD-BOTTOM)
DELTA=TOP-OLD; MARK='B038三站全景修正高度'; ARCHIVE='B038修正前可逆变换JSON'
UP=Vector((0,0,1))
RING=tuple(Vector((x,y,0)) for x,y in ((-101.092,304.959),(32.889,307.386),(33.689,321.976),(-101.435,319.780)))
S=Matrix.Translation((0,0,BOTTOM))@Matrix.Diagonal((1,1,SCALE,1))@Matrix.Translation((0,0,-BOTTOM))
T=Matrix.Translation((0,0,DELTA))

def rootof(scene):
 r,=[o for o in scene.objects if o.get('档案编号')=='B038' and o.get('地图ID')=='w658096480']; return r

def archive(root):return json.loads(root[ARCHIVE])
def fmt(m):return [list(x) for x in m]
def mdiff(a,b):return max(abs(x-y) for r,s in zip(a,b) for x,y in zip(r,s))
def sig(o):
 h=hashlib.sha256(repr((o.name,o.parent.name if o.parent else None,tuple(m.name for m in o.data.materials),tuple((m.name,m.type,m.show_render,m.show_viewport,getattr(m,'vertex_group','')) for m in o.modifiers),tuple(g.name for g in o.vertex_groups),o.hide_render,o.hide_viewport,o.hide_get())).encode())
 if o.type=='MESH':
  for v in o.data.vertices:
   h.update(struct.pack('<3f',*v.co))
   for g in v.groups:h.update(struct.pack('<if',g.group,g.weight))
  for f in o.data.polygons:h.update(struct.pack('<i'+'i'*len(f.vertices),f.material_index,*f.vertices))
 else:h.update(str(o.data.body).encode())
 return h.hexdigest()

def switch(root,new):
 old=archive(root);root.location=old['location'];root.scale=old['scale']
 for n,m in old['roof_inverse'].items():bpy.data.objects[n].matrix_parent_inverse=Matrix(m)
 root[ROOF]=OLD;root['高度 m']=old['height'];root['高度来源']=old['source']
 if new:
  root.location.z=(S@Vector(old['location'])).z;root.scale.z=old['scale'][2]*SCALE
  newroot=S@Matrix(old['root_world'])
  for n,m in old['roof_inverse'].items():bpy.data.objects[n].matrix_parent_inverse=newroot.inverted()@T@Matrix(old['root_world'])@Matrix(m)
  root[ROOF]=TOP;root['高度 m']=TOP-root.location.z;root['高度来源']='2023校方098/099/100三独立站同屋角相对角距，及2023成府路多站交叉验证；34m名义估配，非现场测绘。'
 bpy.context.view_layer.update()

def apply(scene):
 r=rootof(scene);assert ARCHIVE not in r and r.parent is None and r[ROOF]==OLD
 bpy.context.view_layer.update();assert abs(min((r.matrix_world@v.co).z for v in r.data.vertices)-BOTTOM)<.00015
 children=list(r.children);assert len(children)==114 and all(not o.children for o in children)
 roofs=[o for o in children if o.get('B038屋面实证')];assert len(roofs)==33
 record={'location':list(r.location),'scale':list(r.scale),'root_world':fmt(r.matrix_world),'height':r['高度 m'],'source':r['高度来源'],'roof_inverse':{o.name:fmt(o.matrix_parent_inverse) for o in roofs},'signature':{o.name:sig(o) for o in [r]+children},'basis':{o.name:fmt(o.matrix_basis) for o in children},'inverse':{o.name:fmt(o.matrix_parent_inverse) for o in children}}
 r[ARCHIVE]=json.dumps(record,ensure_ascii=False);r[MARK]=True;switch(r,True)
 return {'old_top':OLD,'new_top':TOP,'roof_objects_translated':len(roofs),'child_objects':len(children)}

def old_checks(scene,layers):
 return {'south':check_b038_south(scene,layers),'east':check_b038_east(scene,layers),'west':check_b038_west_corner(scene,layers),'roof':check_b038_roof(scene,layers),'north':check_b038_north_rebuild(scene,layers)}

def grid(root):
 # All four facade faces, 17 z samples on each position. At window midlines
 # dense sampling checks previously visible panes, frames, masonry, both ends.
 for i,(a,b) in enumerate(zip(RING,RING[1:]+RING[:1])):
  edge=b-a; normal=Vector((edge.y,-edge.x,0)).normalized();N=52 if i in (0,2) else 10
  for j in range(N):
   q=a+edge*((j+.37)/N)
   for k in range(17):
    h=3.31+k*(23.86/16)
    yield f'wall{i}',q+UP*h+normal*.65,-normal,.72
 # Roof: three large real roof projections and 8 cap tops are sampled
 # both densely across the floor plate and by individual cap centers.
 for i in range(41):
  u=(i+.5)/41
  s=RING[0].lerp(RING[1],u);n=RING[3].lerp(RING[2],u)
  for j in range(9):yield 'roof',s.lerp(n,(j+.5)/9)+UP*40,-UP,16
 for o in root.children:
  if o.get('B038屋面实证') and '盖板' in o.name:
   p=sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices);yield 'roof',Vector((p.x,p.y,40)),-UP,16

def _cast(scene,ray):
 kind,p,d,dist=ray;ok,q,_,ix,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),p,d,distance=dist)
 return (o.name,q.copy(),ix) if ok else None

def current_check(scene,layers,check_history=True):
 r=rootof(scene);assert r[MARK] and r[ROOF]==TOP;old=archive(r);rr=Matrix(old['root_world']);names={r.name,*[o.name for o in r.children]}
 assert len(names)==115 and set(old['signature'])==names
 assert mdiff(r.matrix_world,S@rr)<3e-5
 # Every mesh vertex stays in its original editable local geometry. Reversible
 # persistent transform is checked for each individual object, including the old archive.
 vertices=roofverts=0
 for o in [r]+list(r.children):
  assert sig(o)==old['signature'][o.name],o.name
  if o==r: continue
  obase=Matrix(old['basis'][o.name]);oinv=Matrix(old['inverse'][o.name]);assert mdiff(o.matrix_basis,obase)<1e-7
  oldworld=rr@oinv@obase
  trans=T if o.name in old['roof_inverse'] else S
  expected=trans@oldworld
  actual=r.matrix_world@o.matrix_parent_inverse@o.matrix_basis
  assert mdiff(actual,expected)<4e-5,(o.name,mdiff(actual,expected))
  if o.type=='MESH':
   for v in o.data.vertices:
    assert ((actual@v.co)-(expected@v.co)).length<.0002,o.name;vertices+=1
    if trans==T:roofverts+=1
  if not o.hide_get() and not o.hide_viewport:assert mdiff(o.matrix_world,expected)<.0001,o.name
 world=[r.matrix_world@v.co for v in r.data.vertices];base=min(v.z for v in world);top=max(v.z for v in world);assert abs(base-BOTTOM)<.0001 and abs(top-TOP)<.0001
 row,=[a for a in layers['buildings'] if a['archive_code']=='B038'];xy={(round(x,3),round(y,3)) for ring in row['polygon'] for x,y in ring}
 for z in (base,top):assert {(round(v.x,3),round(v.y,3)) for v in world if abs(v.z-z)<.0001}==xy
 # Independently compare actual transformed B038 union XY box against the two
 # neighboring actual original footprint meshes; disjoint boxes prove no 3D collision.
 points=list(world)
 for o in r.children:
  if o.type=='MESH' and not o.hide_get() and not o.hide_viewport:
   points.extend(o.matrix_world@v.co for v in o.data.vertices)
 box=lambda vs:(min(v.x for v in vs),min(v.y for v in vs),max(v.x for v in vs),max(v.y for v in vs))
 b=box(points);clearance={}
 for code in ('B021','B027'):
  q,=[o for o in scene.objects if o.get('档案编号')==code]
  qb=box([q.matrix_world@v.co for v in q.data.vertices]); gap=max(b[0]-qb[2],qb[0]-b[2],b[1]-qb[3],qb[1]-b[3]);assert gap>1,(code,b,qb)
  clearance[code]=round(gap,3)
 terrain=scene.objects['OSM 校园地表'];tree=BVHTree.FromPolygons([terrain.matrix_world@v.co for v in terrain.data.vertices],[tuple(p.vertices) for p in terrain.data.polygons]);from ground_rough_masses import samples
 ground=list(samples(tree,r,base));assert len(ground)>=8 and all(abs(z-base-.007)<.00012 for z in ground)
 # Historical state is a reversible evidentiary reference, not current pass.
 # Capture baseline scene hit at precisely sampled positions; compare NEW scene hits.
 try:
  switch(r,False);oldhist=old_checks(scene,layers) if check_history else {}
  rays=[]
  for ray in grid(r):
   hit=_cast(scene,ray)
   if hit and hit[0] in names:rays.append((ray,hit))
 finally:switch(r,True)
 counts={};types=set();err=0
 for (kind,p,d,dist),(name,oldpoint,ix) in rays:
  if kind=='roof':newp=p+UP*DELTA;expected=T@oldpoint
  else:newp=S@p;expected=S@oldpoint
  actual=_cast(scene,(kind,newp,d,dist))
  assert actual and actual[0]==name and (actual[1]-expected).length<.003,(kind,name,actual and actual[0],tuple(expected),actual and tuple(actual[1]))
  counts[kind]=counts.get(kind,0)+1;err=max(err,(actual[1]-expected).length);types.add(name)
 assert all(counts.get('wall'+str(i),0)>(500 if i in (0,2) else 75) for i in range(4)) and counts.get('roof',0)>=350
 # Actual separate roof protrusions preserved as translated shapes: no overlap
 # with neighbors is introduced above original footprint; eight cap top rays
 # in the grid must hit eight different roof cap objects.
 assert len([n for n in types if '盖板' in n and n.startswith('B038屋面')])==8
 return {'estimated_roof_world_m':top,'base_world_m':base,'mesh_vertices_verified':vertices,'roof_vertices_undistorted':roofverts,'current_scene_rays':counts,'actual_hit_objects':len(types),'max_world_hit_error_m':err,'footprint_corners':len(xy),'ground_rays':len(ground),'neighbor_root_xy_clearance_m':clearance,'historical_rollback_checks':oldhist}
