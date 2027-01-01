"""B033 photo-visible L rear roof parapet and one stable pale roof projection."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B033 · 南翼楼 | 实见屋缘与浅色凸形'
MARK='B033屋缘实景'
SOURCE='校工会2023高处原照224864.jpg实见东侧与L形后檐低边；Esri current、34007/49999/41468原生瓦片复核屋缘，current及34007同位浅点。'
Z=15.24
BLOCK=(490.82,-75.62)
def ref(scene,layers):
 root,=[o for o in scene.objects if o.get('档案编号')=='B033']
 row,=[r for r in layers['buildings'] if r['archive_code']=='B033']
 assert row['key']==root.get('地图ID')=='w437731456'
 q=[Vector(p) for p in row['polygon'][0]];assert len(q)==6
 verts=[root.matrix_world@v.co for v in root.data.vertices]
 assert len(verts)==12 and abs(max(v.z for v in verts)-Z)<.001
 assert all(min((p-v.xy).length for v in verts)<.002 for p in q)
 assert sum(a.x*b.y-a.y*b.x for a,b in zip(q,q[1:]+q[:1]))<0
 return root,q
def path(q):
 a,b,c,d,e,f=q
 return (a+(b-a).normalized()*.5,b,c,d,e+(d-e).normalized()*.5)
def offsets(q,d):
 ts=[(b-a).normalized() for a,b in zip(q,q[1:])]
 ns=[Vector((t.y,-t.x)) for t in ts]
 xx=[q[0]+ns[0]*d]
 for p,a,b in zip(q[1:-1],ns,ns[1:]):
  g=(a+b).normalized();xx.append(p+g*(d/g.dot(a)))
 xx.append(q[-1]+ns[-1]*d)
 return xx
def ribbon(q,d0,d1):
 return offsets(q,d0)+offsets(q,d1)[::-1]
def inside(p,q):
 r=False;x,y=p
 for (a,b),(c,d) in zip(q,q[1:]+q[:1]):
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:r=not r
 return r
def mesh(name,poly,z0,z1,group,root,mat,kind):
 n=len(poly);pts=[Vector((p.x,p.y,z)) for z in (z0,z1) for p in poly]
 a=sum(pts,Vector())/len(pts)
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 m=bpy.data.meshes.new(name);m.from_pydata([p-a for p in pts],[],faces);m.materials.append(mat);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);group.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.location=a;o[MARK]=True;o['范围类别']=kind
 return o
def mat(name,color):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.82;return m
def blockpoly(q):
 u=(q[0]-q[-1]).normalized();v=Vector((u.y,-u.x));p=Vector(BLOCK)
 return [p+u*a+v*b for a,b in ((-.63,-.45),(.63,-.45),(.63,.45),(-.63,.45))]
def support(q,root,pts):
 vv=[root.matrix_world@v.co for v in root.data.vertices];tree=BVHTree.FromPolygons(vv,[tuple(f.vertices) for f in root.data.polygons])
 n=0
 for p in pts:
  assert inside(p,q),(p,'outside source')
  hit,_,_,_=tree.ray_cast(Vector((p.x,p.y,25)),Vector((0,0,-1)),12.)
  assert hit is not None and abs(hit.z-Z)<.001,(p,hit)
  n+=1
 return n
def apply_teach10_roof_edge_2027(scene,layers):
 if bpy.data.collections.get(COL):return check_teach10_roof_edge_2027(scene,layers)
 root,q=ref(scene,layers);path0=path(q);a=ribbon(path0,.10,.37);b=ribbon(path0,.045,.425);p=blockpoly(q)
 support(q,root,a+b+p)
 group=bpy.data.collections.new(COL);root.users_collection[0].children.link(group);group['实景']=SOURCE
 group['范围']='仅校方高处照明确东端、南折L后缘连续低墙与浅压边；北前檐原薄边保留，西端遮挡不推断；白色凸形无设备功能判断。'
 dark=mat('南翼楼屋缘 · 低灰褐边',(.28,.29,.27));light=mat('南翼楼屋缘 · 浅灰压边',(.53,.55,.51));pale=mat('南翼楼屋面 · 浅色可辨凸形',(.73,.75,.72))
 mesh('南翼楼屋缘 · 东南L形低墙',a,Z-.004,Z+.38,group,root,dark,'低墙')
 mesh('南翼楼屋缘 · 东南L形浅灰压边',b,Z+.38,Z+.46,group,root,light,'压边')
 mesh('南翼楼屋面 · 东翼浅色实见凸形',p,Z-.004,Z+.31,group,root,pale,'凸形')
 bpy.context.view_layer.update();return check_teach10_roof_edge_2027(scene,layers)
def check_teach10_roof_edge_2027(scene,layers):
 root,q=ref(scene,layers);group=bpy.data.collections[COL];assert len(group.objects)==3
 foot=[]
 for o in group.objects:
  assert o.type=='MESH' and o.parent==root and o.get(MARK) and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  for v in o.data.vertices:
   p=o.matrix_world@v.co;assert Z-.005<=p.z<=Z+.461;foot.append(p.xy)
 support_count=support(q,root,foot);dp=bpy.context.evaluated_depsgraph_get();top=0;bare=0
 def check(p,kind,z):
  ok,h,_,_,o,_=scene.ray_cast(dp,Vector((p.x,p.y,25)),Vector((0,0,-1)),distance=12)
  assert ok and o in group.objects.values() and o.get('范围类别')==kind and abs(h.z-z)<.001,(p,kind,o.name if ok else None)
 def bare_check(p):
  ok,h,_,_,o,_=scene.ray_cast(dp,Vector((p.x,p.y,25)),Vector((0,0,-1)),distance=12)
  assert ok and o==root and abs(h.z-Z)<.001,(p,o.name if ok else None)
 pp=path(q)
 for a,b in zip(pp,pp[1:]):
  t=(b-a).normalized();n=Vector((t.y,-t.x))
  for i in range(1,10):
   p=a+(b-a)*i/10
   check(p+.235*n,'压边',Z+.46);top+=1
  for n0 in (.95,1.6):
   bare_check((a+b)/2+n*n0);bare+=1
 p=Vector(BLOCK)
 for dx,dy in ((0,0),(-.35,-.18),(-.35,.18),(.35,-.18),(.35,.18)):
  check(p+Vector((dx,dy)),'凸形',Z+.31);top+=1
 for dx,dy in ((1.5,0),(-1.5,0),(0,1.5),(0,-1.5)):
  bare_check(p+Vector((dx,dy)));bare+=1
 return {'closed_editable_meshes':3,'visible_roof_edge_segments':4,'edge_route_m':round(sum((b-a).length for a,b in zip(pp,pp[1:])),3),'single_pale_roof_projection':1,'source_roof_support_probes':support_count,'native_edge_and_projection_top_probes':top,'open_roof_control_probes':bare}
