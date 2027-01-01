"""Continuous observed warm-gray pavement between B024 old sidewalk and lawn."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
import refine_dorm9_lawn_edge as old
import refine_dorm9_southwest_lawn113 as lawn
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学9南路113 · 连续灰砖人行接带';TAG='学9南路113实见灰砖人行面'
NAME='学9南路113 · 灰砖步面'
SOURCE='校方113/6664805 b、115/6664803 b，暖灰连续行走面；119/6664799 l证东端另有红砖，不外推'
WALKS=('摇篮路体育馆段 · 学10侧沥青外步道','摇篮路西段 · 楼侧步行铺面')
GRASS='路旁间断草带';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A';PITS='树池地块';BARK='摇篮路高杨 · 树皮'
X0,X1=49.004,80.;BASE=-.0205;Z=Vector((0,0,1))
# Existing two old tree pits plus two visible model trunk locations, as measured
# from the authentic release, not new trees. Rectangular openings are local
# photo-scale allowances; old pits/trunks are unmodified.
HOLES=((50.55,51.45,122.90,123.81),(60.2036,61.1660,122.8698,123.8322),(66.55,67.45,123.24,124.14),(74.258,75.2204,123.1914,124.1537))
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def walk_segments(scene):
 out=[]
 for name in WALKS:
  o=scene.objects[name];v=[o.matrix_world@p.co for p in o.data.vertices]
  for e in o.data.edges:
   a,b=[v[i]for i in e.vertices]
   if max(a.x,b.x)<X0-.02 or min(a.x,b.x)>X1+.02:continue
   out.append((a,b))
 return out
def edge_at(seg,x):
 c=[]
 for a,b in seg:
  if min(a.x,b.x)-1e-6<=x<=max(a.x,b.x)+1e-6:
   if abs(b.x-a.x)<1e-7:
    c.extend((a,b))
   else:c.append(a+(b-a)*max(0,min(1,(x-a.x)/(b.x-a.x))))
 assert c,(x,'missing old walk edge')
 y=max(q.y for q in c);z=max(q.z for q in c if abs(q.y-y)<.0002)
 assert 121.9<y<125 and .01<z<.12,(x,y,z)
 return y,z
def layout(scene):
 seg=walk_segments(scene)
 # Exact piecewise-linear vertex abscissae; +/-6mm around original ends
 # avoids crossing a vertical edge where two old paths meet.
 xs={X0,X1}
 for a,b in seg:
  for q in(a,b):
   if X0<q.x<X1:
    for d in(-.006,0,.006):
     if X0<q.x+d<X1:xs.add(round(q.x+d,6))
 xs=sorted(xs)
 south=[]
 for x in xs:
  yz=[edge_at(seg,max(X0,min(X1,x+d)))for d in(-.004,0,.004)]
  y,z=max(yz)
  south.append((x,max(y+.006,123.22),z if y>123.214 else .080))
 north=[(x,old.edge(x)-.095,.075)for x in xs]
 assert min(b[1]-a[1]for a,b in zip(south,north))>.7
 outline=[p[:2]for p in south]+[north[-1][:2],north[0][:2]]
 holes=[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]for x0,x1,y0,y1 in HOLES]
 return south,north,outline,holes
def inside(p,poly):
 x,y=p;v=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:v=not v
 return v
def geom(scene):
 south,north,outer,holes=layout(scene);v=[];e=[]
 for p in(outer,*holes):
  k=len(v);v.extend(Vector(q)for q in p);e.extend((k+i,k+(i+1)%len(p))for i in range(len(p)))
 # Split at old path stations so elevation changes smoothly along exact
 # old sidewalk, and constrained triangulation can cut partially-open pits.
 n=len(south)
 vv,ee,ff,*_=delaunay_2d_cdt(v,e,[],0,1e-7);keep=[]
 for f in ff:
  assert len(f)==3
  q=sum((vv[i]for i in f),Vector((0,0)))/3
  if not inside(q,outer)or any(inside(q,p)for p in holes):continue
  a,b,c=[vv[i]for i in f]
  cross=(b-a).cross(c-a)
  if abs(cross)<1e-8:continue
  if cross<0:f=f[::-1]
  keep.append(tuple(f))
 used=sorted({i for f in keep for i in f});mp={j:i for i,j in enumerate(used)};pts=[vv[i]for i in used];m=len(pts)
 def top(q):
  x,y=q
  # interpolation on exact south and north strip boundaries
  for a,b,na,nb in zip(south,south[1:],north,north[1:]):
   if a[0]-.0001<=x<=b[0]+.0001:
    k=max(0,min(1,(x-a[0])/(b[0]-a[0])))
    y0=a[1]*(1-k)+b[1]*k;y1=na[1]*(1-k)+nb[1]*k
    z0=a[2]*(1-k)+b[2]*k
    t=max(0,min(1,(y-y0)/(y1-y0)));return z0*(1-t)+.075*t
  raise AssertionError((x,y))
 verts=[(q.x,q.y,BASE)for q in pts]+[(q.x,q.y,top(q))for q in pts];faces=[];boundary={}
 for f in keep:
  f=tuple(mp[i]for i in f);faces.extend((tuple(reversed(f)),tuple(i+m for i in f)))
  for a,b in zip(f,f[1:]+f[:1]):
   k=tuple(sorted((a,b)));boundary[k]=None if k in boundary else(a,b,b+m,a+m)
 faces.extend(q for q in boundary.values()if q is not None)
 area=sum(abs((vv[b]-vv[a]).cross(vv[c]-vv[a]))/2 for a,b,c in keep)
 return verts,faces,area,outer,holes
def mat():
 m=bpy.data.materials.new(GROUP+' · 暖灰砖材');m.diffuse_color=(.44,.42,.38,1);m.use_nodes=True
 nd=m.node_tree.nodes;lk=m.node_tree.links;p=nd['Principled BSDF'];p.inputs['Roughness'].default_value=.88
 g=nd.new('ShaderNodeNewGeometry');b=nd.new('ShaderNodeTexBrick');b.inputs['Color1'].default_value=(.42,.40,.36,1);b.inputs['Color2'].default_value=(.49,.47,.43,1);b.inputs['Mortar'].default_value=(.32,.30,.27,1);b.inputs['Scale'].default_value=1.;b.inputs['Brick Width'].default_value=.30;b.inputs['Row Height'].default_value=.15;b.inputs['Mortar Size'].default_value=.003;b.inputs['Mortar Smooth'].default_value=.001;lk.new(g.outputs['Position'],b.inputs['Vector']);lk.new(b.outputs['Color'],p.inputs['Base Color'])
 return m
def pre(scene):
 assert scene.objects[lawn.NAMES[1]].get(lawn.TAG)
 dg=bpy.context.evaluated_depsgraph_get();ground=tree(scene.objects[GROUND],dg);w=[tree(scene.objects[n],dg)for n in WALKS]
 grass=scene.objects[GRASS];assert grass.type=='MESH'and all(abs((grass.matrix_world@v.co).z-.004)<.0001 for v in grass.data.vertices)
 pits=tree(scene.objects[PITS],dg);bark=tree(scene.objects[BARK],dg)
 # Exactly two actual tree pits and two true trunks bound these holes.
 for x,y in((60.68,123.35),(74.74,123.67)):
  q=pits.ray_cast((x,y,.5),-Z,1)[0];assert q is not None and abs(q.z-.0255)<.0001
 for x,y in((51.,123.35),(67.,123.69)):
  assert bark.ray_cast((x-.6,y,1.15),Vector((1,0,0)),1.2)[0]is not None
 south,north,poly,holes=layout(scene);n=4
 for i in range(1,81):
  x=X0+(X1-X0)*i/81
  for y in (123.3,123.6,123.9,124.2,124.5,124.8,125.1,125.4,125.7,126.):
   if not inside((x,y),poly)or any(inside((x,y),h)for h in holes):continue
   q=Vector((x,y,.29));p=ground.ray_cast(q,-Z,.5)[0];assert p is not None and abs(p.z+.02)<.0001
   assert all(t.ray_cast(q,-Z,.5)[0]is None for t in w),(x,y);n+=3
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='学9南西/中可见暖灰砖步道，西x49.004至x80，原泛草保留在下，旧路缘/低栅4-6mm接合；实际树坑保护。'
 v,f,ar,*_=geom(scene);me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(NAME,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE;me.materials.append(mat());bpy.context.view_layer.update()
 return check(scene)
def check(scene):
 sup=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}=={NAME};o=scene.objects[NAME];dg=bpy.context.evaluated_depsgraph_get();v,f,ar,poly,holes=geom(scene)
 assert o.get(TAG)and o.visible_get()and len(o.data.vertices)==len(v) and all((o.matrix_world@p.co-Vector(q)).length<.0001 for p,q in zip(o.data.vertices,v))
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 t=tree(o,dg);r=0;voids=0
 for i in range(1,81):
  x=X0+(X1-X0)*i/81
  for y in (123.3,123.6,123.9,124.2,124.5,124.8,125.1,125.4,125.7,126.):
   if not inside((x,y),poly):continue
   q=Vector((x,y,.29));p=t.ray_cast(q,-Z,.5)[0]
   if any(inside((x,y),h)for h in holes):
    assert p is None;voids+=1;continue
   assert p is not None and .009<p.z<.122,(x,y,p)
   ok,a,_,_,hit,_=scene.ray_cast(dg,q,-Z,distance=.5);assert ok and hit.name==NAME and abs(p.z-a.z)<.0001,(x,y,hit.name if ok else None);r+=2
 assert voids>3
 lo=[min(q[i]for q in v)for i in range(3)];hi=[max(q[i]for q in v)for i in range(3)]
 zero=refs=gr=ground=0
 for obj in scene.objects:
  if obj==o or obj.type!='MESH' or obj.hide_viewport or obj.hide_render:continue
  bb=[obj.matrix_world@Vector(q)for q in obj.bound_box]
  if any(max(q[i]for q in bb)<lo[i]or min(q[i]for q in bb)>hi[i]for i in range(3)):continue
  if obj.name==SAT:assert satellite_overlay(obj);refs+=1;continue
  ov=t.overlap(tree(obj,dg))
  if obj.name==GROUND:assert ov and abs(lo[2]-BASE)<.0001;ground+=1
  elif obj.name==GRASS:
   assert ov and all(abs((obj.matrix_world@q.co).z-.004)<.0001 for q in obj.data.vertices);gr+=1
  else:assert not ov,(obj.name,len(ov));zero+=1
 assert (ground,gr)==(1,1)
 return {'meshes':1,'widthwise_run_m':round(X1-X0,3),'continuous_warm_gray_pavement_m2':round(ar,3),'real_root_clearance_openings':len(HOLES),'old_ground_edge_rays':sup,'new_scene_surface_rays':r,'open_root_rays':voids,'physical_zero':zero,'exact_ground_contact':ground,'exact_legacy_flat_grass_underlayer':gr,'reference_pairs':refs}
