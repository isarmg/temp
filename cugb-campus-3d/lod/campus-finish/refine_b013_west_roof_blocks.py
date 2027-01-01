"""B013 three persistent west-wing rooftop white forms. No guessed uses or internals."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm18_eave import ROOF_Z,SWITCH,_toggle_new,set_enabled
COL='B013 · 学18楼西翼三实见屋面体'
TAG='B013 west roof 4 aerials'
Q0=Vector((-163.902,296.012,0));Q1=Vector((-163.392,269.202,0));Q7=Vector((-152.980,296.220,0));U=(Q1-Q0).normalized();N=Vector((-U.y,U.x,0));Z=Vector((0,0,1));
# s from north wing end, d inward from west roof edge. Aerial relative fit.
BLOCKS=((4.10,6.40,3.45,3.18,1.05),(8.08,6.40,3.18,3.22,1.05),(13.12,6.35,3.38,3.08,.84))
ROOF_EDGE=.17; SRC='四期Esri Wayback 41468/34007/49999/12718同一高楼相对屋边配准；西翼三浅色永久屋面形体，不认用途，尺寸视觉估配非测绘'
def p(s,d,z):return Q0+s*U+d*N+z*Z
def root_of(scene):
 r,=[o for o in scene.objects if o.get('档案编号')=='B013' and o.get('地图ID')=='w244249223'];assert r[SWITCH]==1
 v=[r.matrix_world@v.co for v in r.data.vertices];assert all(min((a-q).xy.length for a in v)<.002 for q in (Q0,Q1,Q7));return r

def mat(name,rgb):
 key='B013西屋面 · '+name;m=bpy.data.materials.get(key)
 if m:return m
 m=bpy.data.materials.new(key);m.diffuse_color=(*rgb,1);m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.78;return m

def box(k,s0,s1,d0,d1,z0,z1):
 assert s0<s1 and d0<d1 and z0<z1
 v=[p(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1))]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return v,f

def mesh(c,r,name,v,f,ma):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(ma);o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();_toggle_new(o,r);o[TAG]=True;o['依据']=SRC;return o

def apply(scene):
 r=root_of(scene);assert not scene.collection.children.get(COL)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC;c['范围']='西翼北端起4.10/8.08/13.12m三个实见浅色体；低沿仅西翼近北边和西边；不补未知南部暗带、内庭、设备用途，不改变原档案檐高。'
 light=mat('浅色上盖',(.71,.73,.70));sides=mat('浅灰侧面',(.47,.49,.48));edge=mat('西翼屋缘浅灰',(.58,.60,.57))
 for i,(s,d,ws,wd,h) in enumerate(BLOCKS,1):
  v,f=box('',s-ws/2,s+ws/2,d-wd/2,d+wd/2,ROOF_Z-.014,ROOF_Z+h-.095)
  mesh(c,r,f'B013西屋面 · {i:02d}浅灰外体',v,f,sides)
  v,f=box('',s-ws/2-.035,s+ws/2+.035,d-wd/2-.035,d+wd/2+.035,ROOF_Z+h-.095,ROOF_Z+h)
  mesh(c,r,f'B013西屋面 · {i:02d}浅色盖',v,f,light)
 # White rim seen in four images. Only low band at verified outer west and north tip;
 # no claim of a complete guard/parapet or exact height. Join corner without overlap.
 v1,f1=box('',.12,.42,.12,10.44,ROOF_Z-.010,ROOF_Z+ROOF_EDGE)
 v2,f2=box('',.42,18.20,.12,.42,ROOF_Z-.010,ROOF_Z+ROOF_EDGE)
 mesh(c,r,'B013西屋面 · 北端浅色低沿',v1,f1,edge);mesh(c,r,'B013西屋面 · 西侧浅色低沿',v2,f2,edge)
 bpy.context.view_layer.update();return c

def check(scene):
 r=root_of(scene);c=scene.collection.children.get(COL);assert c and len(c.objects)==8
 obs=list(c.objects);assert all(o.parent==r and o.get(TAG) and not o.hide_render and not o.hide_viewport for o in obs)
 def world(o):return [o.matrix_world@v.co for v in o.data.vertices]
 def bv(o):return BVHTree.FromPolygons(world(o),[tuple(f.vertices) for f in o.data.polygons])
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  for q in world(o):
   v=q-Q0;assert -.001<=v.dot(U)<=18.201 and -.001<=v.dot(N)<=10.441 and ROOF_Z-.016<=q.z<=ROOF_Z+1.051,(o.name,q)
 # Actual original evaluated high hull supports the entire new bases/edges.
 dg=bpy.context.evaluated_depsgraph_get();er=r.evaluated_get(dg);hull=BVHTree.FromPolygons([er.matrix_world@v.co for v in er.data.vertices],[tuple(f.vertices) for f in er.data.polygons])
 n=sc=0
 for i,(s,d,ws,wd,h) in enumerate(BLOCKS,1):
  top=scene.objects[f'B013西屋面 · {i:02d}浅色盖'];body=scene.objects[f'B013西屋面 · {i:02d}浅灰外体'];tb=bv(top);bb=bv(body)
  for i0 in range(5):
   for j0 in range(5):
    a=s+ws*(i0/5-.4);b=d+wd*(j0/5-.4);start=p(a,b,ROOF_Z+h+.15);q,*_=tb.ray_cast(start,-Z,.25);f,*_=bb.ray_cast(p(a,b,ROOF_Z+h-.07),-Z,.25);g,*_=hull.ray_cast(p(a,b,ROOF_Z+.09),-Z,.18)
    assert q and f and g and abs(q.z-(ROOF_Z+h))<.001 and abs(f.z-(ROOF_Z+h-.095))<.001 and abs(g.z-ROOF_Z)<.001;n+=3
  hit,q,_,_,o,_=scene.ray_cast(dg,p(s,d,ROOF_Z+h+.14),-Z,distance=.24);assert hit and o==top;sc+=1
 for name,points in (('B013西屋面 · 北端浅色低沿',[(.27,d) for d in (.25,1.8,3.4,5.,6.5,8.,10.2)]),('B013西屋面 · 西侧浅色低沿',[(s,.27) for s in (.6,2,4,6,8,10,12,14,16,18)])):
  o=scene.objects[name];vb=bv(o)
  for a,b in points:
   q,*_=vb.ray_cast(p(a,b,ROOF_Z+.35),-Z,.4);g,*_=hull.ray_cast(p(a,b,ROOF_Z+.09),-Z,.18);assert q and g and abs(q.z-(ROOF_Z+ROOF_EDGE))<.001 and abs(g.z-ROOF_Z)<.001;(hit,j,_,_,k,_)=scene.ray_cast(dg,p(a,b,ROOF_Z+.3),-Z,distance=.20);assert hit and k==o;n+=2;sc+=1
 try:
  set_enabled(scene,r,False);dg=bpy.context.evaluated_depsgraph_get();assert all(len(o.evaluated_get(dg).data.polygons)==0 for o in obs)
 finally:set_enabled(scene,r,True)
 dg=bpy.context.evaluated_depsgraph_get();assert all(len(o.evaluated_get(dg).data.polygons)>0 for o in obs)
 return {'editable_meshes':len(obs),'west_roof_forms':len(BLOCKS),'actual_BVH_rays':n,'actual_scene_rays':sc,'existing_eave_m':ROOF_Z,'archive_toggle_works':True}
