"""B028 photographed shallow gray north stair eave; only visible exterior slab, no guessed doorway."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm16_north_stair087 import face, ROOT, GROUP as STAIR_GROUP,NAMES as STAIRS,LAND,SUPPER,TOP,D1,check as check_stair
GROUP='学16北侧087 · 外梯上方实景灰檐'
NAME='学16北侧灰檐 · 闭合实体板'
TAG='学16北侧087已见灰檐'
SOURCE='校方087/f近景及独立085/l远景均见学16北外梯平台上方、竖窗轴下的浅灰实心薄檐；右段树遮，保守可见局部模型估配非测绘。'
S0,S1=14.58,16.95;D0=-.0005;D2=1.32;Z0,Z1=3.86,4.15
Z=Vector((0,0,1))
def vertices(f):
 return [f.point(s,d,z)for z in(Z0,Z1)for s,d in((S0,D0),(S1,D0),(S1,D2),(S0,D2))]
def tree(o,dg=None):
 q=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([q.matrix_world@v.co for v in q.data.vertices],[tuple(p.vertices)for p in q.data.polygons])
def mat(k,rgb):
 n='学16北侧灰檐 · '+k;m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=m.diffuse_color;q.inputs['Roughness'].default_value=.79
 return m
def support(scene):
 f=face(scene);root=scene.objects[ROOT];dg=bpy.context.evaluated_depsgraph_get();t=tree(root,dg)
 n=0
 for s in(S0+.04,15.1,15.7,16.3,S1-.04):
  for z in(Z0+.03,(Z0+Z1)/2,Z1-.03):
   p,*_=t.ray_cast(f.point(s,D2+.1,z),-f.out,2.)
   assert p is not None and abs((p-f.a).dot(f.out))<.0002;n+=1
 return f,n
def apply(scene):
 f,n=support(scene);assert scene.collection.children.get(STAIR_GROUP)and not scene.collection.children.get(GROUP)
 dg=bpy.context.evaluated_depsgraph_get()
 for s in(S0+.07,15.2,15.8,16.4,S1-.07):
  for d in(.22,.68,1.10):
   ok,*_=scene.ray_cast(dg,f.point(s,d,Z1+.03),-Z,distance=.36)
   assert not ok,(s,d)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['原墙支持']=n
 c['范围']='北侧窗轴下、外梯平台上方可辨外檐近2.37m；不推定右端遮树长度、门洞、排水管及隐藏支承。'
 me=bpy.data.meshes.new(NAME);me.from_pydata(vertices(f),[],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)));me.update()
 me.materials.append(mat('浅灰面板',(.61,.60,.58)));me.materials.append(mat('底面阴影石灰',(.40,.40,.39)))
 me.polygons[0].material_index=1
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 f,n=support(scene);c=scene.collection.children[GROUP];assert len(c.objects)==1 and c['原墙支持']==n
 o=c.objects[NAME];assert o.get(TAG) and o.visible_get()and not o.hide_render
 assert all((o.matrix_world@v.co-p).length<.00012 for v,p in zip(o.data.vertices,vertices(f)))
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 assert all(v.co.y-.03*v.co.x-26.18>0 for v in o.data.vertices)
 dg=bpy.context.evaluated_depsgraph_get();t=tree(o,dg);num=0
 for s in(S0+.08,15.03,15.44,15.89,16.30,S1-.08):
  for d in(.16,.43,.72,1.,1.22):
   for start,dir,z in ((Z1+.14,-Z,Z1),(Z0-.14,Z,Z0)):
    p,*_=t.ray_cast(f.point(s,d,start),dir,.25);assert p and abs(p.z-(z+f.z))<.0002
    ok,q,_,_,a,_=scene.ray_cast(dg,f.point(s,d,start),dir,distance=.25)
    assert ok and a==o and abs(q.z-(z+f.z))<.0002,(s,d,start,a.name if a else None);num+=2
 for s in(S0+.07,15.2,15.8,16.4,S1-.07):
  p,*_=t.ray_cast(f.point(s,D2+.12,(Z0+Z1)/2),-f.out,.25)
  assert p and abs((p-f.a).dot(f.out)-D2)<.0002;num+=1
 for s in(14.66,15.03,15.53,15.79):
  for d in(.25,.70,1.08):
   # Over the retained landing no invented solid side panel or door.
   ok,p,_,_,a,_=scene.ray_cast(dg,f.point(s,d,2.07),-Z,distance=1.2)
   assert ok and a.name==STAIRS[1] and abs(p.z-TOP)<.0002;num+=1
 # Check all nearby real visible meshes; the only allowed contact is backing root.
 bb=[o.matrix_world@Vector(q)for q in o.bound_box];hits=[];tested=0
 for other in scene.objects:
  if other==o or other.type!='MESH' or other.hide_render or other.hide_viewport:continue
  b=[other.matrix_world@Vector(q)for q in other.bound_box]
  if any(max(x[k]for x in b)<min(x[k]for x in bb)or min(x[k]for x in b)>max(x[k]for x in bb)for k in range(3)):continue
  h=t.overlap(tree(other,dg));tested+=1
  if h:hits.append((other.name,len(h)))
 assert len(hits)==1 and hits[0][0]==ROOT and hits[0][1]>0,hits
 return {'editable_meshes':1,'wall_support_rays':n,'new_geometry_and_landing_rays':num,'model_width_m':round(S1-S0,3),'model_depth_m':D2,'slab_thickness_m':round(Z1-Z0,3),'model_clearance_over_landing_m':round(Z0-TOP,3),'old_mesh_bvh_tested':tested,'wall_contact_pairs':hits[0][1]}
