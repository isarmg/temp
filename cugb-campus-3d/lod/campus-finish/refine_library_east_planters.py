"""Photo-registered B016 east edge flowerbeds. Existing geometry is never altered."""
import bpy,bmesh,hashlib,random,math
from mathutils import Vector
from refine_library_east import frame,DOOR
from functools import lru_cache
@lru_cache(maxsize=2)
def local_frame(s): return frame(s)
COL='B016 · 图书馆 | 东南侧低石缘花床'
PREFIX='B016东花床 · '
# Only main east wall between the southeast corner and the old side door;
# north fragment visibly separated by the old opening. Coordinates in existing local frame.
RANGES=((-26.05,-12.35),(-8.32,-5.20))
A,B=.36,1.62
Z0=-.065; EDGE=.095; SOIL=.045
LABELS=('连续浅石缘','整片种植土','低灌木群示意')
def world(s,d,y,z):
 r,u,v,x,_=local_frame(s);return r.matrix_world@(u*(x+d)+v*y+Vector((0,0,z)))
def sig(o):
 h=hashlib.sha256(); h.update(str(tuple(tuple(row) for row in o.matrix_world)).encode());h.update(str((len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def protected(s):
 return {o.name:sig(o) for o in s.objects if o.type=='MESH' and (o.name.startswith(('B016东 · ','B016东侧 · ')) or o.name in ('自然分枝树干','OSM 校园地表'))}
def ray(s,d,y,z=1.5):
 return s.ray_cast(bpy.context.view_layer.depsgraph,world(s,d,y,z),Vector((0,0,-1)),distance=3)
def make(s,c,label,verts,faces,rgba):
 name=PREFIX+label; m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update(); o=bpy.data.objects.new(name,m);c.objects.link(o)
 mat=bpy.data.materials.new(name);mat.diffuse_color=rgba;mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgba;bs.inputs['Roughness'].default_value=.84;m.materials.append(mat)
 o['取证']='校方全景010/b、012/r；尺寸为现有楼体相对估计，未视作2026现场复测';return o
def box(s,vs,fs,a,b,c,d,lo,hi):
 i=len(vs);vs.extend(world(s,x,y,z) for z in (lo,hi) for x,y in ((a,c),(b,c),(b,d),(a,d)));fs.extend(tuple(i+k for k in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def apply(scene=None):
 s=scene or bpy.context.scene
 assert not bpy.data.collections.get(COL)
 old=protected(s); assert '自然分枝树干' in old and len(old)>25
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 import json;c['原几何签名']=json.dumps(old,ensure_ascii=False,sort_keys=True)
 supports=[]
 for lo,hi in RANGES:
  for j in range(math.ceil((hi-lo)/.25)):
   y=lo+.12+(hi-lo-.24)*j/max(1,math.ceil((hi-lo)/.25)-1)
   for d in (.50,1.02,1.55):
    hit=ray(s,d,y); assert hit[0] and hit[4].name=='OSM 校园地表' and abs(hit[1].z+.02)<.015,(d,y,hit[4].name if hit[0] else None)
    supports.append((d,y))
 c['原地面承托数']=len(supports)
 ev,ef,sv,sf=[],[],[],[]
 for lo,hi in RANGES:
  box(s,ev,ef,B-.12,B,lo,hi,Z0,EDGE)
  box(s,ev,ef,A,B-.12,lo,lo+.12,Z0,EDGE)
  box(s,ev,ef,A,B-.12,hi-.12,hi,Z0,EDGE)
  box(s,sv,sf,A,B-.12,lo+.12,hi-.12,Z0,SOIL)
 make(s,c,LABELS[0],ev,ef,(.37,.345,.30,1));make(s,c,LABELS[1],sv,sf,(.105,.075,.045,1))
 # Low planted volume, not individual identifiable roses or seasonal flower census.
 bm=bmesh.new();rng=random.Random(1626)
 for lo,hi in RANGES:
  n=math.ceil((hi-lo-.65)/.46)
  for j in range(n):
   yy=lo+.325+(hi-lo-.65)*j/max(1,n-1)
   ret=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); vv=ret['verts']
   cx=rng.uniform(.91,1.02); sz=rng.uniform(.23,.33); cy=yy+rng.uniform(-.045,.045)
   for vert in vv:
    q=vert.co; f=1+rng.uniform(-.12,.12); vert.co=world(s,cx+q.x*.39*f,cy+q.y*.31*f,SOIL+sz+q.z*sz*f)
 mesh=bpy.data.meshes.new(PREFIX+LABELS[2]);bm.to_mesh(mesh);bm.free();o=bpy.data.objects.new(PREFIX+LABELS[2],mesh);c.objects.link(o)
 mat=bpy.data.materials.new(PREFIX+LABELS[2]);mat.diffuse_color=(.105,.18,.095,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color;mesh.materials.append(mat)
 c['范围']='东南翼侧门南北两处固定低石缘种植条；精确季节色彩和南转角未恢复'
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 import json
 s=scene or bpy.context.scene;c=bpy.data.collections[COL]; old=json.loads(c['原几何签名']);assert protected(s)==old
 names={PREFIX+x for x in LABELS};assert set(o.name for o in c.objects)==names
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 count=0
 for lo,hi in RANGES:
  assert hi<DOOR-1.75 or lo>DOOR+1.75
  for n in range(math.ceil((hi-lo)/.18)):
   y=lo+.14+(hi-lo-.28)*n/max(1,math.ceil((hi-lo)/.18)-1)
   hit=ray(s,B-.06,y);assert hit[0] and hit[4].name==PREFIX+LABELS[0],(y,hit[4].name if hit[0] else None)
   hit=ray(s,.58,y);assert hit[0] and hit[4].name in names,(y,hit[4].name if hit[0] else None)
   hit=ray(s,1.84,y);assert hit[0] and hit[4].name not in names and '树干' not in hit[4].name,(y,hit[4].name if hit[0] else None)
   count+=3
 # The doorway and existing stair tread bundle must retain original visibility.
 for y in (DOOR-.8,DOOR,DOOR+.8):
  for d in (1.25,1.57,1.88,2.25,2.65):
   hit=ray(s,d,y);assert hit[0] and hit[4].name not in names,(d,y);count+=1
 print('B016 east bed checks',count,'original preserved',len(old));return count
