"""B010 visible simple rooftop forms from two independent dated views."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_research_roof import frame,ZONES
COL='B010 · 科研楼 | 两期实见三屋面凸体'
TAG='B010 rooftop forms 2025 2026'
# (u,v,length,width,height,deck tier); u and v relative to from existing deck frame.
FORMS=((.268,.313,2.75,.82,.51,.58),(.723,.315,2.05,.86,.48,.58),(.600,.210,.72,.61,.42,0.0))
SRC='Esri Wayback 49999、12718不同日期高分影像：中央退台南西/南东浅色长体、下层南屋带单浅色近方体，相对屋边归一化；高度视觉估配，不认设备用途。'
def mat(n,rgb):
 name='B010屋面凸体 · '+n;m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.80;return m

def apply(scene):
 root,deck,pt,z,w,h=frame(scene);assert not scene.collection.children.get(COL)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC;c['范围']='仅三个可辨凸体，原三退台及所有旧压边不改；不计其他不清小物、管线或内部。'
 side=mat('低灰侧面',(.43,.45,.42));top=mat('浅色顶面',(.72,.73,.68))
 for i,(u,v,L,W,H,dz) in enumerate(FORMS,1):
  name='B010屋面实见凸体 · %02d'%i;vtx=[pt(q,r,zz) for zz in (z+dz-.004,z+dz+H) for q,r in ((u-L/2/w,v-W/2/h),(u+L/2/w,v-W/2/h),(u+L/2/w,v+W/2/h),(u-L/2/w,v+W/2/h))]
  fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
  m=bpy.data.meshes.new(name);m.from_pydata(vtx,[],fs);m.update();m.materials.append(side);m.materials.append(top);m.polygons[1].material_index=1
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
  o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o[TAG]=True;o['依据']=SRC
 bpy.context.view_layer.update();return c

def check(scene):
 root,deck,pt,z,w,h=frame(scene);c=scene.collection.children.get(COL);assert c and len(c.objects)==3
 def bv(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
 mid=scene.objects['B010 · 屋面 · 中央屋面'];support={.58:bv(mid),0.0:bv(deck)}
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();n=sc=0
 for i,(u,v,L,W,H,dz) in enumerate(FORMS,1):
  o=scene.objects['B010屋面实见凸体 · %02d'%i];assert o.parent==root and o.get(TAG) and not o.hide_render and len(o.data.vertices)==8
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  b=bv(o)
  for a in (-.4,-.2,0,.2,.4):
   for d in (-.4,-.2,0,.2,.4):
    x=u+a*L/w;y=v+d*W/h;p0=pt(x,y,z+dz+H+.12);p1=pt(x,y,z+dz+.08)
    q,*_=b.ray_cast(p0,Vector((0,0,-1)),.25);g,*_=support[dz].ray_cast(p1,Vector((0,0,-1)),.18)
    assert q is not None and g is not None and abs(q.z-(z+dz+H))<.001 and abs(g.z-(z+dz))<.001; n+=2
  for a in (-.27,0,.27):
   hit,q,_,_,ob,_=scene.ray_cast(dg,pt(u+a*L/w,v,z+dz+H+.12),Vector((0,0,-1)),distance=.25);assert hit and ob==o,(i,ob.name if ob else None);sc+=1
 return {'editable_roof_forms':len(c.objects),'new_actual_mesh_rays':n,'new_actual_scene_rays':sc,'unchanged_original_roof_z':round(z,4),'old_three_tiers_retained':True}
