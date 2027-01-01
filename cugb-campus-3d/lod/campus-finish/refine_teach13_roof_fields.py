"""B011 three stable rooftop silhouettes from two dated aerial images.
Dimensions, low height and material are nominal visual fit, not measurement.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B011 · 教13楼实见屋面凸体'
ROOT='B011 · 综合教学楼（教13楼） · w244249221'
NW=Vector((300.436,258.028));NE=Vector((336.221,258.52));SW=Vector((300.861,227.534))
U=(NE-NW).normalized();V=(SW-NW).normalized()
FIELDS=(
 ('教13屋面 · 东侧纵长灰色凸体',(29.0,34.3,3.6,26.1),.76,(.31,.32,.31)),
 ('教13屋面 · 西北方形凸体',(1.8,5.0,4.0,7.7),.54,(.38,.39,.38)),
 ('教13屋面 · 西南方形凸体',(2.0,5.2,24.2,27.9),.54,(.38,.39,.38)),
)
def coord(u,v,z):
 q=NW+U*u+V*v;return Vector((q.x,q.y,z))
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def ray(t,u,v):
 return t.ray_cast(coord(u,v,48),Vector((0,0,-1)),48)[0]
def base(scene):
 o=scene.objects.get(ROOT);assert o and o.get('档案编号')=='B011' and len(o.data.vertices)==8 and not o.hide_render
 return bvh(o)
def material(name,rgb):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=m.diffuse_color;q.inputs['Roughness'].default_value=.76
 return m
def mesh(c,name,a,z,h,rgb):
 u0,u1,v0,v1=a
 vs=[coord(u,v,t) for t in (z,z+h)for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
 fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();m.materials.append(material(name+' · 名义灰色',rgb))
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);c.objects.link(o);o['实景来源']='Wayback actual LG02 2025-04-23 and WV02 2026-01-11; relative roof anchor, nominal geometry.'
 return o
def apply(scene):
 assert COL not in bpy.data.collections
 r=base(scene);c=bpy.data.collections.new(COL);scene.collection.children.link(c)
 c['说明']='仅两期稳定可见长条与两方凸体；不用倾斜影像绝对像素或阴影推真实高度，不确定用途、材料、内部未建。'
 for name,extent,h,color in FIELDS:
  a,b,f,g=extent;hh=[ray(r,u,v).z for u in (a,b)for v in (f,g)]
  assert all(abs(z-33.54)<.002 for z in hh)
  mesh(c,name,extent,max(hh),h,color)
 bpy.context.view_layer.update()
 return check(scene)
def live_ray(scene,d,u,v):
 ok,p,no,idx,obj,_=scene.ray_cast(d,coord(u,v,48),Vector((0,0,-1)),distance=48)
 if ok and obj.name=='B011 · 屋顶编号':
  low=min((obj.matrix_world@Vector(v)).z for v in obj.bound_box)-.003
  ok,p,no,idx,obj,_=scene.ray_cast(d,coord(u,v,low),Vector((0,0,-1)),distance=low)
 return ok,p,obj
def check(scene):
 r=base(scene);c=bpy.data.collections[COL];assert len(c.objects)==3
 d=bpy.context.evaluated_depsgraph_get();support=0;live=0;outside=0
 for name,extent,h,rgb in FIELDS:
  o=c.objects[name];t=bvh(o)
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  a,b,f,g=extent
  for i in range(9):
   for j in range(13):
    u=a+(b-a)*(i+.5)/9;v=f+(g-f)*(j+.5)/13
    orig=ray(r,u,v);hit=ray(t,u,v)
    assert orig and hit and abs(orig.z-33.54)<.003 and abs(hit.z-33.54-h)<.003
    support+=1
    if i in (1,4,7)and j in (1,6,11):
     ok,p,obj=live_ray(scene,d,u,v);assert ok and obj.name==name,(name,u,v,obj.name if obj else None)
     live+=1
 for u,v in ((8,5),(10,14),(15,4),(20,19),(25,3),(25,9),(25,17),(25,22),(25,27),(7,28),(8,14),(20,27)):
  ok,p,obj=live_ray(scene,d,u,v);assert ok and obj.name==ROOT and abs(p.z-33.54)<.003,(u,v,obj.name if obj else None)
  outside+=1
 res={'editable_meshes':3,'actual_support_and_top_probes':support,'native_scene_roof_probes':live,'original_open_roof_probes':outside}
 print('B011 actual roof silhouettes',res,flush=True);return res
