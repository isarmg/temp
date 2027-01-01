"""Senyuan south grass perimeter: fixed granite curb, three visible connected sides only."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
COL='森园 · 南缘连续石条与双转角'
NAME='森园南缘 · 浅灰石路缘'
GROUND='小花园 · 原边界草皮'
R=.46; HALF=.07; BOT=-.026; TOP=.105

def geometry(s):
 g=s.objects[GROUND]; p=[g.matrix_world@v.co for v in g.data.vertices];assert len(p)==4 and (p[2]-Vector((300.958,171.091,.024))).length<.005
 a,b,c=p[2],p[3],p[1]; e=(b-a).normalized();n=Vector((-e.y,e.x,0));L=(b-a).length
 def xy(x,y):q=a+e*x+n*y;q.z=0;return q
 # Inward quarter-circle corner returns; in exact polygon frame, deviation of side slopes is <.03m.
 points=[(0,8),(0,R)]
 points += [(R+R*math.cos(math.pi+j*math.pi/2/12),R+R*math.sin(math.pi+j*math.pi/2/12)) for j in range(1,13)]
 points += [(L-R,0)]
 points += [(L-R+R*math.cos(-math.pi/2+j*math.pi/2/12),R+R*math.sin(-math.pi/2+j*math.pi/2/12)) for j in range(1,13)]
 points += [(L,5)]
 centers=[xy(x,y) for x,y in points]; sides=[]
 for i,q in enumerate(centers):
  d=(centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]).normalized();v=Vector((-d.y,d.x,0));sides.append((q-v*HALF,q+v*HALF))
 return centers,sides

def sig(o):
 h=hashlib.sha256(str((tuple(tuple(row) for row in o.matrix_world),len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def ray(s,p,z=1.):return s.ray_cast(bpy.context.view_layer.depsgraph,Vector((p.x,p.y,z)),Vector((0,0,-1)),distance=2)
def probes(s):
 c,ss=geometry(s)
 for i,(a,b) in enumerate(zip(c,c[1:])):
  d=(b-a).normalized();n=Vector((-d.y,d.x,0));k=max(1,math.ceil((b-a).length/.20))
  for j in range(k):
   q=a.lerp(b,(j+.5)/k);yield q,n

def apply(scene=None):
 import json
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 protected=[s.objects[n] for n in (GROUND,'OSM 校园地表','自然分枝树干')]
 c['保留几何']=json.dumps({o.name:sig(o) for o in protected},ensure_ascii=False,sort_keys=True)
 # Existing turf and ground support both curb edges; actual original track must remain clear.
 supports=0
 for q,n in probes(s):
  for p in (q-n*.055,q+n*.055,q-n*.25,q+n*.25):
   hit=ray(s,p);assert hit[0] and hit[4].name in (GROUND,'OSM 校园地表'),(tuple(p),hit[4].name if hit[0] else None);supports+=1
 c['实际地面探针']=supports
 centers,sides=geometry(s);vs=[];faces=[]
 for a,b in sides:
  vs.extend([(a.x,a.y,BOT),(b.x,b.y,BOT),(b.x,b.y,TOP),(a.x,a.y,TOP)])
 for i in range(len(sides)-1):
  for j in range(4):faces.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
 faces.extend([(3,2,1,0),tuple(4*(len(sides)-1)+j for j in range(4))]);m=bpy.data.meshes.new(NAME);m.from_pydata(vs,[],faces);m.update();o=bpy.data.objects.new(NAME,m);c.objects.link(o)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free()
 mat=bpy.data.materials.new(NAME);mat.diffuse_color=(.43,.43,.40,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color;mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.91;m.materials.append(mat)
 o['资料']='校方全景011/r、012/b、012/r、013/b；仅南缘及短返回，旧草地边界保留，无全园外推';o['照片估计']='宽0.14m，露出地面0.125m，双转角R0.46m；非现场测量'
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 import json
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];o=s.objects[NAME];assert set(c.objects)=={o}
 for name,h in json.loads(c['保留几何']).items():assert sig(s.objects[name])==h,name
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
 count=0
 for q,n in probes(s):
  for p in (q,q-n*.035,q+n*.035):
   h=ray(s,p);assert h[0] and h[4]==o and abs(h[1].z-TOP)<1e-4,(tuple(p),h[4].name if h[0] else None);count+=1
  for p in (q-n*.25,q+n*.25):
   h=ray(s,p);assert h[0] and h[4].name in (GROUND,'OSM 校园地表'),(tuple(p),h[4].name if h[0] else None);count+=1
 print('Senyuan curb',count,'clearance/geometry probes',c['实际地面探针'],'original support probes');return count
