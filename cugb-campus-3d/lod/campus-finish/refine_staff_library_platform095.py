"""B022 self-service library real shared raised apron from 094/f and 095/l."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from staff_library import GROUP as LIBGROUP,frame,local
GROUP='B022自助图书馆 · 实景共用台基'
TAG='B022 self-service library raised base 095'
MARK='自助图书馆平台垂直修正 m'
ORIGINAL='自助图书馆旧局部矩阵'
DZ=.10
X0,X1=-1.95,2.35
Y0,Y1=-4.08,-.63
BOTTOM,TOP=-.020,DZ
# frame() includes original base height .066 m.
OLD=('廊下浅柜','柜体蓝侧板','柜侧暗窗','东边木色柱','柱座','东边廊架搁栅','东边檐下浅板','东边平篷')
SRC='校方095/l近照及独立094/f：馆棚下共用抬高整片浅灰铺面与深灰前石缘；两站车辆遮挡边角，名义尺寸估配非测绘'
def targets(scene):
 c=scene.collection.children.get(LIBGROUP);assert c and len(c.objects)==20
 root,=[o for o in scene.objects if o.get('档案编号')=='B022']
 old=[scene.objects['B022 · '+k] for k in OLD]
 assert all(o.parent==root for o in old+list(c.objects))
 return root,old+list(c.objects)
def shift(objs,delta):
 for o in objs:
  m=o.matrix_world.copy();m.translation.z+=delta;o.matrix_world=m
def mat():
 name='B022馆台基 · 浅灰石'
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(.46,.47,.45,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.86
 return m
def apply(scene,data):
 root,obs=targets(scene);assert not scene.collection.children.get(GROUP)
 assert all(MARK not in o and ORIGINAL not in o for o in obs)
 # Keep exact old local matrix for reversible model elevation, no raw mesh
 # edits or replacement. This is one rigid upward correction of all parts.
 for o in obs:
  o[ORIGINAL]=[v for row in o.matrix_local for v in row];o[MARK]=DZ
 shift(obs,DZ)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SRC;c['范围']='馆棚下共同台基4.30×3.45m、相对旧通道路面抬高0.10m；原28件棚/柜/标识整体只上移，不扩大、不调整平面或修改源网格。'
 vertices=[local(data,x,y,z) for z in (BOTTOM,TOP) for x,y in ((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1))]
 faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 mesh=bpy.data.meshes.new('B022馆台基 · 连续浅灰石台');mesh.from_pydata(vertices,[],faces);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);mesh.materials.append(mat());o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o[TAG]=True;o['依据']=SRC
 bpy.context.view_layer.update();return check(scene,data)
def set_active(scene,enabled):
 root,obs=targets(scene);c=scene.collection.children[GROUP]
 from mathutils import Matrix
 for o in obs:
  arr=o[ORIGINAL];m0=Matrix([arr[i:i+4]for i in range(0,16,4)])
  m=root.matrix_world@m0;m.translation.z+=DZ if enabled else 0.
  o.matrix_world=m;o[MARK]=DZ if enabled else 0.
 c.hide_viewport=not enabled;c.hide_render=not enabled;bpy.context.view_layer.update()
def check(scene,data):
 root,obs=targets(scene);c=scene.collection.children.get(GROUP);assert c and len(c.objects)==1 and not c.hide_render and not c.hide_viewport
 p,=c.objects;assert p.parent==root and p.get(TAG)
 bm=bmesh.new();bm.from_mesh(p.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 from mathutils import Matrix
 for o in obs:
  assert abs(o[MARK]-DZ)<1e-7 and len(o[ORIGINAL])==16
  arr=o[ORIGINAL];m0=Matrix([arr[i:i+4]for i in range(0,16,4)])
  old_world=root.matrix_world@m0
  actual=o.matrix_world;expected=old_world.copy();expected.translation.z+=DZ
  assert max(abs(a-b)for ra,rb in zip(actual,expected)for a,b in zip(ra,rb))<.00004,o.name
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 def bv(q):return BVHTree.FromPolygons([q.matrix_world@v.co for v in q.data.vertices],[tuple(f.vertices)for f in q.data.polygons])
 t=bv(p);z0=Vector((0,0,1));n=0
 for i in range(21):
  x=X0+.07+(X1-X0-.14)*i/20
  for j in range(17):
   y=Y0+.07+(Y1-Y0-.14)*j/16
   a,*_=t.ray_cast(local(data,x,y,TOP+.1),-z0,.3);b,*_=t.ray_cast(local(data,x,y,BOTTOM-.1),z0,.3)
   assert a and b and abs(a.z-local(data,x,y,TOP).z)<.001 and abs(b.z-local(data,x,y,BOTTOM).z)<.001;n+=2
 # Clear physical platform samples not underneath the old cabinet or posts.
 physical=0
 for x,y in ((-1.72,-3.85),(0,-3.85),(1.95,-3.85),(-1.72,-.82),(0,-.82),(1.95,-.82),(2.10,-2.1)):
  ok,hit,_,_,o,_=scene.ray_cast(dg,local(data,x,y,TOP+.10),-z0,distance=.18)
  assert ok and o==p and abs(hit.z-local(data,x,y,TOP).z)<.001,(x,y,o.name if o else None);physical+=1
 # All four column shoes and cabinet actually land on the same plane.
 for x,y in ((-1.20,-1.1),(-1.20,-3.33),(1.20,-1.1),(1.20,-3.33),(-.09,-1.79)):
  a,*_=t.ray_cast(local(data,x,y,TOP+.025),-z0,.05);assert a and abs(a.z-local(data,x,y,TOP).z)<.001;n+=1
 return {'editable_meshes':1,'nominal_area_m2':(X1-X0)*(Y1-Y0),'raised_by_m':DZ,'rigid_original_parts':len(obs),'mesh_rays':n,'physical_surface_rays':physical}
