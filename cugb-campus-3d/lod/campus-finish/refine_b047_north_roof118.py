"""B047's visible north roof silhouette; no inferred roof plan or interior."""
import bpy,bmesh,math
from mathutils import Vector
COL="B047 · 北檐118 · 可见山墙与屋顶栏"
SRC="校方118/6664800 f、r连续两面：北檐小山墙、短方形开口墩及透空金属护栏。单机位造型估配非测绘。"
A=Vector((122.288,32.296,0));B=Vector((49.104,30.350,0));T=(B-A).normalized();N=Vector((T.y,-T.x,0));UP=Vector((0,0,1))
TOP=15.24;X0,X1=84.8,100.05
def pt(x,z,d):return A+T*((x-A.x)/T.x)+z*UP+d*N
def mat(n,c,metal=0):
 m=bpy.data.materials.new(COL+" · "+n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.68;p.inputs['Metallic'].default_value=metal
 return m
class Parts:
 def __init__(self):self.v=[];self.f=[]
 def prism(self,profile,a,b):
  k=len(profile);j=len(self.v)
  self.v.extend(pt(x,z,d) for d in (a,b) for x,z in profile)
  self.f.extend(tuple(j+i for i in f) for f in [tuple(range(k-1,-1,-1)),tuple(range(k,2*k)),*[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]])
 def box(self,x0,x1,z0,z1,a,b):self.prism([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],a,b)
 def strip(self,a,b,w,d0,d1):
  p=Vector(a);q=Vector(b);n=(q-p).normalized();v=Vector((-n.y,n.x))*w/2
  self.prism([tuple(p-v),tuple(q-v),tuple(q+v),tuple(p+v)],d0,d1)
 def install(self,c,root,n,m):
  me=bpy.data.meshes.new(n);inv=root.matrix_world.inverted()
  me.from_pydata([inv@q for q in self.v],[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(COL+" · "+n,me);c.objects.link(o);o.parent=root;o.data.materials.append(m);o["依据"]=SRC
def apply(scene):
 root,=[o for o in scene.objects if o.get("档案编号")=="B047"]
 assert root.get("地图ID")=="w658100015"
 bpy.context.view_layer.update()
 oldtop=max((root.matrix_world@v.co).z for v in root.data.vertices);assert abs(oldtop-TOP)<.0001
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SRC
 cream=mat("偏暖灰米石",(.59,.485,.355));cap=mat("浅灰石压沿",(.66,.60,.49));dark=mat("深灰内壁",(.26,.22,.18));rail=mat("灰蓝金属栏",(.36,.40,.41),.50)
 bodies=Parts();caps=Parts();vents=Parts();rails=Parts();backs=Parts()
 # The original shell/roof is left untouched. The visible near-edge low
 # parapet is only a bounded local segment, not a roof-perimeter hypothesis.
 bodies.box(X0,X1,TOP-.025,TOP+.28,-.34,-.06)
 caps.box(X0,X1,TOP+.25,TOP+.33,-.39,-.015)
 # 118/r's clearly visible broad gable aligns with old window axis 89.20;
 # 118/f shows a smaller crest near 94.16. Retain the visible small rear
 # crest near 85.1, but do not extrapolate the sequence over occluded axes.
 for x,w,h,depth in ((89.20,2.40,1.14,.52),(94.16,1.70,.79,.44),(85.7,1.30,.65,.38)):
  a=x-w/2;b=x+w/2;z=TOP+.20;e=TOP+h*.52;peak=TOP+h
  bodies.prism([(a,z),(b,z),(b,e),(x,peak),(a,e)],-depth,-.07)
  caps.strip((a-.07,e),(x,peak+.045),.12,-depth-.025,-.025)
  caps.strip((x,peak+.045),(b+.07,e),.12,-depth-.025,-.025)
  caps.box(a,b,z,z+.105,-depth,-.04)
 # Two photographed low rectangular openings in fixed roof structures.
 # Real physical open void between side piers, not a dark fake decal.
 for x,w,h in ((90.9,.86,.61),(87.25,.72,.56)):
  a=x-w/2;b=x+w/2;z=TOP+.20;d0,d1=-.75,-.26
  vents.box(a,a+.15,z,z+h,d0,d1)
  vents.box(b-.15,b,z,z+h,d0,d1)
  vents.box(a,b,z,z+.11,d0,d1)
  vents.box(a-.045,b+.045,z+h-.105,z+h+.03,d0-.045,d1+.045)
 # Only the two unobscured rail sections. Keep them physically open.
 for a,b in ((86.05,87.05),(96.9,99.55)):
  d0,d1=-.46,-.40
  rails.box(a,b,TOP+.32,TOP+.38,d0,d1)
  rails.box(a,b,TOP+1.00,TOP+1.055,d0,d1)
  n=math.ceil((b-a)/.25)
  for i in range(n+1):
   x=a+(b-a)*i/n;w=.035 if 0<i<n else .065
   rails.box(x-w/2,x+w/2,TOP+.27,TOP+1.055,d0,d1)
 for p,n,m in [(bodies,"山墙与北檐局部墙体",cream),(caps,"山墙浅色坡压沿",cap),(vents,"开孔短墩",dark),(rails,"分段金属栏杆",rail)]:
  p.install(c,root,n,m)
 bpy.context.view_layer.update()
def check(scene):
 root,=[o for o in scene.objects if o.get("档案编号")=="B047"]
 assert abs(max((root.matrix_world@v.co).z for v in root.data.vertices)-TOP)<.0001
 c=scene.collection.children[COL];assert len(c.objects)==4
 for o in c.objects:
  assert o.parent==root and o.type=="MESH" and o["依据"]==SRC
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
  finally:bm.free()
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=(p-A).dot(N);x=(p-d*N).x
   assert X0-.02<=x<=X1+.02 and 15.20<=p.z<=16.5 and -.82<d<.005,(o.name,p)
 return {"added_editable_meshes":4,"original_shell_roof_m":TOP,"visible_gable_crowns":3,"roof_fixed_openings":2,"railing_sections":2}
