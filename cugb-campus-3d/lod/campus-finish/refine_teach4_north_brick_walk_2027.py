"""Add only the independently photographed small-brick walkway beside B029 north road."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
COL='B029 · 教4楼北凹院 · 连续小灰砖步带 2027'
ROAD='residential · w627111140'
GROUND='OSM 校园地表'
NAMES=('教4北凹院 · 小灰砖步带','教4北凹院 · 临路低浅石缘','教4北凹院 · 临草低浅石缘')
X0,X1=319.0,344.3
# Conservative internal run only, not a claim of surveyed width or full end positions.
# Distances are south of the already existing actual road boundary.
SPANS=((.135,1.455,.1428),(.005,.135,.1518),(1.455,1.575,.1668))
BOTTOM=-.035
SRC='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/'
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_viewport,o.hide_render)).encode()).hexdigest()
def south(road,x):
 vs=[road.matrix_world@v.co for v in road.data.vertices];a=[]
 for p,q in zip(vs,vs[1:]+vs[:1]):
  if min(p.x,q.x)<=x<max(p.x,q.x):a.append(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x))
 assert len(a)==2 and abs(max(a)-min(a)-5.00327)<.004,(x,a)
 return min(a)
def ray(s,x,y,g):
 hit,p,_,_,o,_=s.ray_cast(g,Vector((x,y,.45)),Vector((0,0,-1)),distance=.70)
 return (o,p.z) if hit else (None,None)
def checks(s,o,d,expect,top):
 n=0;g=bpy.context.evaluated_depsgraph_get()
 for i in range(1,102):
  x=X0+(X1-X0)*i/102.; y=south(o,x)
  for f in (.18,.5,.82):
   zoff=d[0]+(d[1]-d[0])*f;h,z=ray(s,x,y-zoff,g)
   assert h and h.name==expect and abs(z-top)<.0003,(x,y-zoff,h.name if h else None,z,expect,top)
   n+=1
 return n
def material(name,colors,brick=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*colors[0],1);t=m.node_tree
 bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.88;bs.inputs['Specular IOR Level'].default_value=.23
 geo=t.nodes.new('ShaderNodeNewGeometry');sep=t.nodes.new('ShaderNodeTexNoise');sep.inputs['Scale'].default_value=90;sep.inputs['Detail'].default_value=2;t.links.new(geo.outputs['Position'],sep.inputs[0]);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.001;t.links.new(sep.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 if brick:
  tex=t.nodes.new('ShaderNodeTexBrick');tex.name='小砖交错铺装（视觉估配）';tex.offset=.5;tex.offset_frequency=2;tex.inputs['Scale'].default_value=1;tex.inputs['Brick Width'].default_value=.21;tex.inputs['Row Height'].default_value=.105;tex.inputs['Mortar Size'].default_value=.0025;tex.inputs['Mortar Smooth'].default_value=.0006
  tex.inputs['Color1'].default_value=(*colors[0],1);tex.inputs['Color2'].default_value=(*colors[1],1);tex.inputs['Mortar'].default_value=(.21,.22,.22,1);t.links.new(geo.outputs['Position'],tex.inputs['Vector']);t.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
  q=t.nodes.new('ShaderNodeBump');q.invert=True;q.inputs['Strength'].default_value=.24;q.inputs['Distance'].default_value=.0016;t.links.new(tex.outputs['Fac'],q.inputs['Height']);t.links.new(b.outputs['Normal'],q.inputs['Normal']);t.links.new(q.outputs['Normal'],bs.inputs['Normal'])
 else:
  bs.inputs['Base Color'].default_value=(*colors[0],1)
 return m
def slab(c,name,road,d,m):
 lo,hi,z=d; r=[(X0,south(road,X0)-hi),(X1,south(road,X1)-hi),(X1,south(road,X1)-lo),(X0,south(road,X0)-lo)];verts=[(x,y,h)for h in (BOTTOM,z)for x,y in r];faces=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4)for j in range(4)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();me.materials.append(m);o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def apply_teach4_north_brick_walk_2027(scene,layers=None):
 assert not bpy.data.collections.get(COL)
 road=scene.objects[ROAD];assert road.type=='MESH';origin=scene.objects[GROUND];assert origin.type=='MESH'
 n=sum(checks(scene,road,d,GROUND,-.02)for d in SPANS)
 print('Teach4 north walk actual bare-ground probes',n,flush=True)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原道路几何']=sig(road);c['原地表几何']=sig(origin);c['实证']='012/l,013/f,013/l,013/r；同位原生z19树遮仅证建筑与道路轴线';c['限定']='只加原路南侧X319..344.3保守内带，独立灰砖/两侧细石缘；原路宽、草地树与所有楼体保持。不称测绘。';c['原裸地采样']=n
 mats=(material('教4北步带 · 暖灰小灰砖',((.25,.27,.27),(.37,.38,.37)),True),material('教4北步带 · 浅灰石缘',((.50,.51,.48),(.58,.59,.56))))
 for j,(name,d) in enumerate(zip(NAMES,SPANS)):slab(c,name,road,d,mats[0 if j==0 else 1])
 bpy.context.view_layer.update();return c
def check_teach4_north_brick_walk_2027(scene,layers=None):
 c=bpy.data.collections[COL];road=scene.objects[ROAD];origin=scene.objects[GROUND];assert len(c.objects)==3 and sig(road)==c['原道路几何'] and sig(origin)==c['原地表几何']
 n=0;vol=0.;controls=0;seams=0;g=bpy.context.evaluated_depsgraph_get()
 for name,d in zip(NAMES,SPANS):
  o=c.objects[name];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;vol+=bm.calc_volume(signed=True);bm.free();n+=checks(scene,road,d,name,d[2])
 for i in range(1,52):
  x=X0+(X1-X0)*i/52.; y=south(road,x)
  for f in (.02,.15,.75):
   h,z=ray(scene,x,y+f,g);assert h and h.name==ROAD and abs(z-.0528)<.0003,(x,y+f,h.name if h else None,z);seams+=1
  h,z=ray(scene,x,y-1.70,g);assert h and h.name not in NAMES,(x,y-1.70,h.name if h else None,z);controls+=1
 for x in (X0-.16,X1+.16):
  y=south(road,x)
  for d in (.05,.8,1.50):
   h,z=ray(scene,x,y-d,g);assert h and h.name not in NAMES;controls+=1
 return {'closed_meshes':3,'length_m':round(math.hypot(X1-X0,south(road,X1)-south(road,X0)),2),'new_footprint_m2':round((X1-X0)*(SPANS[-1][1]-SPANS[1][0]),2),'preexisting_bare_ground_probes':c['原裸地采样'],'new_surface_probes':n,'original_road_seam_probes':seams,'outside_controls':controls,'volume_m3':round(vol,4)}
