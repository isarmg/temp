"""B031 the long lower brick wing's actual red-brown hipped roof, 3 independent aerials."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B031 · 校医院砖翼真实红棕坡屋面'
BODY='校医院 · 原砖翼体量和屋面'; CAP='校医院 · 幕墙顶端封盖'
Q=tuple(Vector((x,y,0)) for x,y in ((-165.309,251.29),(-164.715,238.166),(-120.176,240.178),(-120.77,253.291)))
# Exactly the original east glazed return separation, not new OSM boundaries.
T=(Q[3]-Q[2]).normalized(); EN=Vector((T.y,-T.x,0)); W0=Q[2]-4.95*EN; W1=Q[3]-4.95*EN
L=((W0-Q[1]).length+(W1-Q[0]).length)/2; WIDTH=((Q[0]-Q[1]).length+(W1-W0).length)/2
EAVE=8.715; BASE=8.506; PEAK=10.145; WEST_RUN=4.35; EAST_RUN=5.55
Z=Vector((0,0,1));SRC='校方2021医院近照与2023北侧全景低檐/东玻璃；Esri Wayback 34007、41468、49999三期砖翼双坡中脊及东端斜收；2026冬片阴影不作形态测绘'
def p(u,v,z):return Q[1].lerp(W0,u/L).lerp(Q[0].lerp(W1,u/L),v/WIDTH)+z*Z

def root(scene):
 o,=[o for o in scene.objects if o.get('档案编号')=='B031' and o.get('地图ID')=='w436059505']
 assert all(min((o.matrix_world@v.co-q).xy.length for v in o.data.vertices)<.002 for q in Q)
 b=scene.objects[BODY];c=scene.objects[CAP];assert b.parent==c.parent==o
 roof=[b.matrix_world@v.co for v in b.data.vertices]; top=[v for v in roof if v.z>8.51]
 assert len(top)==4 and all(min((q.xy-u.xy).length for u in top)<.003 for q in (Q[0],Q[1],W0,W1))
 assert abs(max(v.z for v in roof)-8.52)<.002
 return o

def mat():
 n='B031坡屋面 · 红棕瓦视觉材质';m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(.34,.145,.104,1);m.use_nodes=True;nt=m.node_tree;nodes=nt.nodes;links=nt.links;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.80
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=15;tex.inputs['Detail'].default_value=2.0
 coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Generated'],tex.inputs['Vector']);r=nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.22;r.color_ramp.elements[0].color=(.23,.084,.055,1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(.43,.205,.145,1);links.new(tex.outputs['Fac'],r.inputs[0]);links.new(r.outputs['Color'],bs.inputs['Base Color']);return m

def capmat():
 n='B031坡屋面 · 深红棕脊线';m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(.29,.106,.072,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.84;return m

def mesh(c,o,name,v,f,ma):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(ma);ob.parent=o;ob.matrix_parent_inverse=o.matrix_world.inverted();ob['依据']=SRC;ob['档案关联']='B031/w436059505';return ob

def outline():
 return [p(0,0,EAVE),p(L,0,EAVE),p(L,WIDTH,EAVE),p(0,WIDTH,EAVE),p(WEST_RUN,WIDTH/2,PEAK),p(L-EAST_RUN,WIDTH/2,PEAK)]
TOP=[(0,1,5),(0,5,4),(1,2,5),(2,3,4),(2,4,5),(3,0,4)]
def apply(scene):
 o=root(scene);assert not scene.collection.children.get(COL)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC;c['范围']='只补原砖翼顶，原8.52m砖翼/11.20m玻璃顶保留；坡度、脊高与西坡收口视觉估配，非测绘'
 v=outline()+[p(0,0,BASE),p(L,0,BASE),p(L,WIDTH,BASE),p(0,WIDTH,BASE)]
 f=TOP+[(9,8,7,6),(0,6,7,1),(1,7,8,2),(2,8,9,3),(3,9,6,0)]
 mesh(c,o,'B031坡屋面 · 整体闭合红棕四坡',v,f,mat())
 # Narrow continuous ridge, read as actual line; no unverified rooftop equipment.
 a=p(WEST_RUN+.07,WIDTH/2,PEAK);b=p(L-EAST_RUN-.07,WIDTH/2,PEAK);u=(b-a).normalized();n=Z.cross(u);w=.074
 v=[x+y*n+z*Z for x in (a,b) for y,z in ((-w,-.035),(w,-.035),(w*.76,.045),(-w*.76,.045))]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh(c,o,'B031坡屋面 · 连续中脊瓦',v,f,capmat());bpy.context.view_layer.update();return c

def check(scene):
 o=root(scene);c=scene.collection.children.get(COL);assert c and len(c.objects)==2
 roof=scene.objects['B031坡屋面 · 整体闭合红棕四坡'];ridge=scene.objects['B031坡屋面 · 连续中脊瓦']
 def world(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
 def bv(ob):return BVHTree.FromPolygons(world(ob),[tuple(f.vertices) for f in ob.data.polygons])
 for ob in c.objects:
  assert ob.parent==o and ob.type=='MESH' and not ob.hide_render and not ob.hide_viewport
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,ob.name;bm.free()
  assert max(v.z for v in world(ob))<10.21
 assert abs(max(v.z for v in world(roof))-PEAK)<.001
 v=outline();ref=BVHTree.FromPolygons(v,TOP);mesh_bv=bv(roof);n=0
 for i in range(31):
  u=.095+(L-.19)*i/30
  for j in range(17):
   w=.095+(WIDTH-.19)*j/16
   a=p(u,w,10.6);target,*_=ref.ray_cast(a,-Z,3.0);h,*_=mesh_bv.ray_cast(a,-Z,3.0);l,*_=mesh_bv.ray_cast(p(u,w,8.40),Z,.3)
   assert all(x is not None for x in (target,h,l)) and (target-h).length<.00045 and abs(l.z-BASE)<.00045,(u,w,target,h,l);n+=2
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=0
 for u in (2.1,6.5,12,17,23,29,L-6,L-2):
  for w in (1.05,WIDTH*.25,WIDTH*.75,WIDTH-1.05):
   a=p(u,w,10.6);target,*_=ref.ray_cast(a,-Z,3.0);hit,q,_,_,ob,_=scene.ray_cast(dg,a,-Z,distance=3.0)
   assert hit and ob==roof and (q-target).length<.001,(u,w,ob.name if ob else None);sc+=1
 # Untouched glass roof cap (actual object geometry) remains at old 11.2.
 cap=scene.objects[CAP];assert abs(max(v.z for v in world(cap))-11.20)<.002
 return {'editable_roof_meshes':len(c.objects),'estimated_length_m':round(L,3),'estimated_width_m':round(WIDTH,3),'nominal_eave_m':EAVE,'nominal_peak_m':PEAK,'actual_roof_mesh_rays':n,'actual_scene_rays':sc,'existing_glass_top_m':11.2}
