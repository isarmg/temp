"""Jingyuan south network: two photographed double-tile branches and second plaza."""
import bpy,bmesh,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_jingyuan_sward import GROUP as SWARD,_roots
from jingyuan_bamboo_walk import NAMES,PLAZA,MASK as OLD_MASK
from refine_dongxu_sward import signed_clearance
COL='晶园 · 南段双列踏板与第二石坪 2027'
TILES='晶园南段 · 双列灰石踏板'
SQUARE='晶园南段 · 第二方形石坪'
MASK='cugb_jingyuan_south_keep'
GRASS='中国地质大学花园 · 原边界草皮'
GROUND='OSM 校园地表'
DOOR='B006 · 北立面 · 北面园路衔接'
ROAD='residential · w627109331'
# Relative registration to the retained old north plaza; final foot and east road seams use actual meshes.
P2=((401.50,74.55),(404.58,76.50),(406.62,73.29),(403.54,71.35))
ROUTES=(((403.68,82.15),(403.92,80.35),(404.11,77.75),(404.08,75.55)),
        ((403.94,72.05),(404.58,70.71),(406.06,67.65),(406.78,65.10)),
        ((406.70,82.37),(408.25,79.55),(408.25,77.38),(410.05,75.41),(412.00,73.55),(415.55,70.10),(417.0,70.10),(423.30,70.10),(427.86,70.10)))
TOP=.057;BOTTOM=.004
WIDTH=1.12
def area(p):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))/2
def ccw(p):return list(p if area(p)>0 else p[::-1])
def clean(p):
 r=[]
 for q in p:
  if not r or (Vector(q)-Vector(r[-1])).length>1e-6:r.append(tuple(q))
 if len(r)>1 and (Vector(r[0])-Vector(r[-1])).length<1e-6:r.pop()
 return r
def split(p,a,b):
 a,b=Vector(a),Vector(b);d=b-a
 def sd(q):return d.cross(Vector(q)-a)+.002*d.length
 ins=[];out=[]
 for q,r in zip(p,p[1:]+p[:1]):
  dq,dr=sd(q),sd(r)
  (ins if dq>=0 else out).append(q)
  if (dq>=0)!=(dr>=0):
   v=tuple(Vector(q).lerp(Vector(r),dq/(dq-dr)));ins.append(v);out.append(v)
 return clean(ins),clean(out)
def subtract(p,clip):
 if any(max(a[i] for a in p)<min(b[i] for b in clip)-.003 or max(b[i] for b in clip)<min(a[i] for a in p)-.003 for i in (0,1)):return [p]
 inside=ccw(p);frags=[];clip=ccw(clip)
 for a,b in zip(clip,clip[1:]+clip[:1]):
  if len(inside)<3:break
  inside,outside=split(inside,a,b)
  if len(outside)>=3 and abs(area(outside))>.01:frags.append(ccw(outside))
 return frags
def make_polys():
 polys=[]
 for route in ROUTES:
  for a,b in zip(route,route[1:]):
   a,b=Vector(a),Vector(b);v=b-a;d=v.normalized();n=Vector((-d.y,d.x));count=max(1,round(v.length/.54));step=v.length/count
   for i in range(count):
    f=a+d*(i*step+.012);g=a+d*((i+1)*step-.012)
    for side in (-.28,.28):
     u=f+n*side;w=g+n*side;delta=n*.264
     parts=[ccw([tuple(u-delta),tuple(w-delta),tuple(w+delta),tuple(u+delta)])]
     for collider in [list(PLAZA),list(P2)]+polys:
      parts=[q for p in parts for q in subtract(p,collider)]
      if not parts:break
     polys.extend(parts)
 return tuple(tuple(q) for q in polys)
POLYS=make_polys()
BOUNDS=tuple((p,min(v[0] for v in p),max(v[0] for v in p),min(v[1] for v in p),max(v[1] for v in p)) for p in (P2,)+POLYS)
def covered(x,y,margin=.08):
 # Clip against actual generated slabs, not entire path envelope.
 return any(a-margin<=x<=b+margin and c-margin<=y<=d+margin and signed_clearance(x,y,p)>-margin for p,a,b,c,d in BOUNDS)
def srcsig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def ground_hits(obs,x,y):
 results=[]
 for o in obs:
  m=o.matrix_world;iv=m.inverted();ok,p,_,_=o.ray_cast(iv@Vector((x,y,.35)),iv.to_3x3()@Vector((0,0,-1)),distance=.8)
  if ok:results.append(((m@p).z,o.name))
 return max(results) if results else (None,'NONE')
def support(scene,points):
 obs=[scene.objects[n] for n in (GROUND,GRASS,DOOR,ROAD,NAMES['plaza'],'东门斜路 · 连续车步共享灰面','林间小路')]
 allowed={GROUND,GRASS};hits={}
 for x,y in points:
  z,n=ground_hits(obs,x,y)
  assert n in allowed,(x,y,n,z);hits[n]=hits.get(n,0)+1
 return hits
def probes():
 for poly in (P2,)+POLYS:
  cen=sum((Vector(p) for p in poly),Vector((0,0)))/len(poly)
  yield tuple(cen)
  for p in poly:yield tuple(cen.lerp(Vector(p),.70))
def make_mesh(c,name,polys,mat):
 verts=[];faces=[];npoly=[]
 for p in polys:
  p=ccw(p);q=len(verts);n=len(p);npoly.append(n)
  verts.extend((*v,z) for z in (BOTTOM,TOP) for v in p)
  faces.append(tuple(q+i for i in reversed(range(n))));faces.append(tuple(q+n+i for i in range(n)))
  faces.extend((q+i,q+(i+1)%n,q+(i+1)%n+n,q+i+n) for i in range(n))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(mat);ob['各石板截面']=npoly;return ob
def mask_grass(scene,c):
 for o in bpy.data.collections[SWARD].objects:
  if '原地短草' not in o.name:continue
  old=o.data.attributes[OLD_MASK].data
  values=[not covered(*(o.matrix_world@v.co).xy) for v in o.data.vertices]
  a=o.data.attributes.new(MASK,'BOOLEAN','POINT');a.data.foreach_set('value',values)
  old=o.data.attributes[OLD_MASK].data
  g=o.modifiers[0].node_group;node,=[n for n in g.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];sock=node.inputs['Selection'];assert len(sock.links)==1
  previous=sock.links[0].from_socket
  new=g.nodes.new('GeometryNodeInputNamedAttribute');new.data_type='BOOLEAN';new.inputs['Name'].default_value=MASK;new.label='晶园南段石板退让'
  andn=g.nodes.new('FunctionNodeBooleanMath');andn.operation='AND';andn.label='旧竹径遮罩及南段遮罩'
  g.links.new(previous,andn.inputs[0]);g.links.new(new.outputs['Attribute'],andn.inputs[1]);g.links.new(andn.outputs[0],sock)
  c[o.name+'·保留']=sum(k.value and v for k,v in zip(old,values));c[o.name+'·新增退让']=sum(k.value and not v for k,v in zip(old,values))
def apply_jingyuan_south_paths_2027(scene):
 assert bpy.data.collections.get(COL) is None
 # Trees retain original anchors. Source locations estimated against imagery and clear of real modeled trunks.
 for x,y,r in _roots(scene):
  assert all(signed_clearance(x,y,p)<-r-.015 for p in (P2,)+POLYS),(x,y,r)
 hits=support(scene,list(probes()))
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['旧地面支持']=repr(hits)
 c['来源']='校方023/r、024/f及024/l；Wayback34007和41468共同可辨；近似配准而非测绘。'
 for n in (GROUND,GRASS,DOOR,ROAD,NAMES['plaza'],NAMES['tiles']):c['签名·'+n]=srcsig(scene.objects[n])
 mat=scene.objects[NAMES['tiles']].data.materials[0];pmat=scene.objects[NAMES['plaza']].data.materials[0]
 make_mesh(c,TILES,POLYS,mat);make_mesh(c,SQUARE,(P2,),pmat)
 mask_grass(scene,c);scene.view_layers[0].update();return check_jingyuan_south_paths_2027(scene)
def check_jingyuan_south_paths_2027(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==2
 for n in (GROUND,GRASS,DOOR,ROAD,NAMES['plaza'],NAMES['tiles']):assert srcsig(scene.objects[n])==c['签名·'+n]
 deps=scene.view_layers[0].depsgraph;objs=(c.objects[SQUARE],c.objects[TILES]);trees=[BVHTree.FromObject(o,deps) for o in objs]
 i=0;vol=0
 for o,t in zip(objs,trees):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol+=bm.calc_volume(signed=True);bm.free()
  n0=0
  for n in o['各石板截面']:
   q=sum((v.co for v in o.data.vertices[n0:n0+2*n]),Vector())/(2*n)
   h=t.ray_cast(q+Vector((0,0,1)),Vector((0,0,-1)),2)[0];assert h and abs(h.z-TOP)<1e-5
   n0+=2*n;i+=1
  assert n0==len(o.data.vertices)
 assert i==len(POLYS)+1
 for x,y,r in _roots(scene):assert all(signed_clearance(x,y,p)<-r-.015 for p in (P2,)+POLYS)
 hits=support(scene,list(probes()))
 assert repr(hits)==c['旧地面支持']
 # Exact old surface and new visible top, including the two route terminals.
 samples=0
 for x,y in probes():
  h=[b.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),1)[0] for b in trees]
  assert any(p and abs(p.z-TOP)<1e-5 for p in h),(x,y);samples+=1
 # Road boundary and entrance seam; old two surfaces still unchanged, tiles terminate immediately beside existing.
 seam=[]
 for o,(x,y) in ((scene.objects[ROAD],(428.04,70.10)),(scene.objects[DOOR],(406.78,64.90))):
  p=Vector((x,y,.4));m=o.matrix_world;iv=m.inverted();ok,_,_,_=o.ray_cast(iv@p,iv.to_3x3()@Vector((0,0,-1)),distance=.8);assert ok,(o.name,x,y)
  d=min(b.find_nearest(Vector((x,y,TOP)))[3] for b in trees);assert d<.27,(x,y,d);seam.append(round(d,3))
 # Every route centerline stays within 4cm of a real tile, plaza or old seam surface.
 network=trees+[BVHTree.FromObject(scene.objects[n],deps) for n in (NAMES['plaza'],DOOR,ROAD)]
 continuity=0;gap=0.
 for route in ROUTES:
  for a,b in zip(route,route[1:]):
   for j in range(41):
    p=Vector(a).lerp(Vector(b),j/40);q=Vector((p.x,p.y,TOP))
    d=min(t.find_nearest(q)[3] for t in network);gap=max(gap,d);assert d<.04,(p,d);continuity+=1
 # Preserve original emitted grass point geometry/attribute, check only new selection, no fabricated lawn.
 effective={};removed=0
 for o in bpy.data.collections[SWARD].objects:
  if '原地短草' not in o.name:continue
  old=o.data.attributes[OLD_MASK].data;flags=o.data.attributes[MASK].data;assert len(flags)==len(o.data.vertices)
  for v,k in zip(o.data.vertices,flags):assert k.value==(not covered(*(o.matrix_world@v.co).xy))
  count=sum(a.value and b.value for a,b in zip(old,flags))
  assert count==c[o.name+'·保留'];effective[o.name]=count;removed+=sum(a.value and not b.value for a,b in zip(old,flags))
 actual={n:0 for n in effective}
 for inst in deps.object_instances:
  if inst.is_instance and inst.parent and inst.parent.original.name in actual:actual[inst.parent.original.name]+=1
 assert actual==effective,(actual,effective)
 return {'new_meshes':2,'slabs':i-1,'second_plaza_m2':round(abs(area(list(P2))),2),'total_route_centerline_m':round(sum((Vector(b)-Vector(a)).length for r in ROUTES for a,b in zip(r,r[1:])),2),'old_support_probes':sum(hits.values()),'new_surface_probes':samples,'new_masked_grass_clusters':removed,'remaining_grass_clusters':sum(effective.values()),'old_tree_roots_preserved':14,'seam_distances_m':seam,'centerline_probes':continuity,'max_centerline_gap_m':round(gap,4),'positive_volume_m3':round(vol,3)}
