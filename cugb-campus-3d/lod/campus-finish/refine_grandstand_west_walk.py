"""B095 documented western approach paving, only the northern observed strip."""
import bpy,bmesh,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_grandstand_west_north_openings import frame
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
COL='B095 · 看台西侧北段实景灰石铺面'
NAME='B095西侧 · 北端连续灰石通行带'
ROAD='中北路';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A'
WALL='B095 西侧浅色连续墙'
SOURCE='校方69064699/r、b保卫处近景及69066646/b体育场门口独立站；北端棚柱与中北路西侧街景定位。三期航片34007/49999/12718核对北端明露浅色硬地；保守保留停车、树及近墙花池位置；尺寸为现有模型轴系估配，非实测。'
BOTTOM=-.025;TOP=.067
# The model strip is inset from both road-side parking and the near-wall
# planter zone. Only the exposed northern approach, clipped short of canopy-shadowed ground; no conjectured entrance,
# curb, fence, individual planted bed or camera-specific temporary vehicle.
D0,D1=4.00,9.75
def road_edge(scene,y):
 o=scene.objects[ROAD];vs=[o.matrix_world@v.co for v in o.data.vertices]
 xs=[a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y) for e in o.data.edges for a,b in ((vs[e.vertices[0]],vs[e.vertices[1]]),) if min(a.y,b.y)<=y<max(a.y,b.y)]
 assert len(xs)>=2
 return min(xs),max(xs)
def stations(scene):
 _,a,u,n,ss=frame(scene)
 return (a+u*(ss[1]+1.80)).y,a.y+4.05
def vertices(scene):
 y0,y1=stations(scene);assert 67.0<y0<67.7 and 79.2<y1<79.8
 # Actual native road edges are independently read at both endpoints; their
 # common straight section is verified again at all support stations.
 r0=road_edge(scene,y0)[1];r1=road_edge(scene,y1)[1]
 return [Vector((e+d,y,z))for z in (BOTTOM,TOP) for e,y,d in ((r0,y0,D0),(r0,y0,D1),(r1,y1,D1),(r1,y1,D0))]
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def sig(o):
 h=hashlib.sha256(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,tuple(m.name for m in o.data.materials))).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for f in o.data.polygons:h.update(repr((tuple(f.vertices),f.material_index)).encode())
 return h.hexdigest()
def samples(scene):
 v=vertices(scene);y0,y1=v[0].y,v[2].y
 for i in range(40):
  y=y0+(y1-y0)*(i+.5)/40
  _,x=road_edge(scene,y)
  expect=v[0].x-D0+(v[3].x-v[0].x)*(y-y0)/(y1-y0)
  assert abs(x-expect)<.002
  for j in range(12):yield (x+D0+(D1-D0)*(j+.5)/12,y)
def cast(s,dg,x,y,z=.25):
 ok,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=.45)
 return (o,p) if ok else (None,None)
def tree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons])
 finally:ev.to_mesh_clear()
def pre(scene,scenerays):
 dg=bpy.context.evaluated_depsgraph_get();g=scene.objects[GROUND];b=tree(g,dg);cnt=0
 if scene.objects.get(SAT):assert satellite_overlay(scene.objects[SAT])
 for x,y in samples(scene):
  q=b.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.45)[0]
  assert q is not None and abs(q.z+.02)<.0001,(x,y,q)
  if scenerays:
   o,p=cast(scene,dg,x,y);assert o==g and abs(p.z+.02)<.0001,(x,y,o and o.name,p)
  cnt+=1
 return cnt
def material(scene):
 m=bpy.data.materials.new('B095北西路 · 灰色矩形错缝石板');m.use_nodes=True;m.diffuse_color=(.48,.49,.49,1)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.89
 brick=n.new('ShaderNodeTexBrick');brick.offset=.5;brick.offset_frequency=2
 for k,v in {'Scale':1.,'Brick Width':.92,'Row Height':.57,'Mortar Size':.004,'Mortar Smooth':.0015,'Color1':(.44,.45,.45,1),'Color2':(.54,.55,.55,1),'Mortar':(.26,.27,.27,1)}.items():brick.inputs[k].default_value=v
 uv=n.new('ShaderNodeUVMap');uv.uv_map='米制沿原路石板';l.new(uv.outputs['UV'],brick.inputs['Vector']);l.new(brick.outputs['Color'],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.invert=True;b.inputs['Distance'].default_value=.003;b.inputs['Strength'].default_value=.22;l.new(brick.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
def apply(scene):
 assert not bpy.data.collections.get(COL)
 n=pre(scene,True);v=vertices(scene);assert all(inside(q) for q in v)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['实景依据']=SOURCE;c['初始实际地表探针']=n
 for k in (ROAD,GROUND,WALL):c['原签名·'+k]=sig(scene.objects[k])
 m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],FACES);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);o['依据']=SOURCE;m.materials.append(material(scene))
 _,a,u,n,_=frame(scene);uv=m.uv_layers.new(name='米制沿原路石板')
 for f in m.polygons:
  for k in f.loop_indices:
   p=m.vertices[m.loops[k].vertex_index].co-a;uv.data[k].uv=(p.dot(n),p.dot(u))
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 c=bpy.data.collections[COL];o=c.objects[NAME];v=vertices(scene)
 assert len(c.objects)==1 and o.visible_get() and len(o.data.vertices)==8 and len(o.data.polygons)==6
 assert all((o.matrix_world@p.co-q).length<.00008 and inside(q) for p,q in zip(o.data.vertices,v))
 for k in (ROAD,GROUND,WALL):assert c['原签名·'+k]==sig(scene.objects[k]),k
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 n=pre(scene,False);assert n==c['初始实际地表探针'];dg=bpy.context.evaluated_depsgraph_get();new=tree(o,dg);g=scene.objects[GROUND];assert new.overlap(tree(g,dg))
 for x,y in samples(scene):
  h,p=cast(scene,dg,x,y);assert h==o and abs(p.z-TOP)<.0001,(x,y,h and h.name,p)
 y0,y1=stations(scene);outside=0
 for y in (y0+.14,(y0+y1)/2,y1-.14):
  x=road_edge(scene,y)[1]
  for d in (D0-.05,D1+.05):
   h,p=cast(scene,dg,x+d,y);assert h!=o;outside+=1
  h,p=cast(scene,dg,x-.10,y);assert h==scene.objects[ROAD] and .04<p.z<.07;outside+=1
 for y in (y0-.05,y1+.05):
  for d in (D0+.2,(D0+D1)/2,D1-.2):
   x=road_edge(scene,y)[1]+d;h,p=cast(scene,dg,x,y);assert h!=o;outside+=1
 # Every actual visible physical mesh bounding pair is retained. The sole
 # intended geometric intersection is the buried terrain support already
 # verified above; z=.32 optical plane cannot intersect this low slab.
 lo=[min(p[k]for p in v)for k in range(3)];hi=[max(p[k]for p in v)for k in range(3)];near=0
 for old in scene.objects:
  if old in (g,o) or old.type!='MESH' or old.hide_render or not old.visible_get():continue
  bb=[old.matrix_world@Vector(q)for q in old.bound_box]
  if any(max(p[k]for p in bb)<lo[k] or min(p[k]for p in bb)>hi[k] for k in range(3)):continue
  assert not new.overlap(tree(old,dg)),old.name;near+=1
 area=(y1-y0)*(D1-D0)
 return {'current_closed_solids':1,'nominal_length_m':round(y1-y0,3),'nominal_width_m':D1-D0,'estimated_area_m2':round(area,3),'actual_preexisting_terrain_rays':n,'actual_scene_surface_rays':n,'actual_road_and_outside_controls':outside,'other_visible_mesh_bbox_pairs':near}
