"""The visible dual-white-globe courtyard lamp at the south of B028's west apron."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="学16西庭118 · 双球庭院灯"
SOURCE="校方118/6664800 f：学16西庭南段固定双球灯。机位、灯脚比例及模型铺面估配，非测绘。"
ROAD="residential · w1478721486"
def m(n,col,metal=0,rough=.65):
 a=bpy.data.materials.new(COL+" · "+n);a.use_nodes=True;a.diffuse_color=(*col,1)
 p=a.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return a
def locate(scene):
 assert any(o.get('档案编号')=='B028' for o in scene.objects)
 o=scene.objects[ROAD];dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(o,dg)
 inv=o.matrix_world.inverted()
 # Fit within ~2m visual location uncertainty, keep the foot entirely on existing
 # paved apron. No new pad, no encroachment into the garden.
 for x,y in ((86.2,59.2),(86.5,59.4),(86.9,60.0),(87.,61.0)):
  hits=[]
  for dx,dy in ((0,0),(-.14,-.14),(-.14,.14),(.14,-.14),(.14,.14)):
   p=inv@Vector((x+dx,y+dy,.5));d=inv.to_3x3()@Vector((0,0,-1))
   h=tree.ray_cast(p,d,.8)[0]
   if h is None:break
   hits.append((o.matrix_world@h).z)
  if len(hits)==5 and all(.045<z<.055 for z in hits):return Vector((x,y,sum(hits)/5))
 raise AssertionError("B028 lamp footprint lacks original paved support")
class Part:
 def __init__(self):self.v=[];self.f=[]
 def add(self,bm):
  bm.verts.index_update();k=len(self.v)
  self.v.extend(v.co.copy() for v in bm.verts);self.f.extend(tuple(v.index+k for v in f.verts) for f in bm.faces);bm.free()
 def cub(self,p,d):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:v.co=Vector(p)+Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
  self.add(bm)
 def sphere(self,p,r):
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r)
  for v in bm.verts:v.co+=Vector(p)
  self.add(bm)
 def tube(self,a,b,r,seg=12):
  a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,1,0)))
  if u.length<.0001:u=axis.cross(Vector((1,0,0)))
  u.normalize();v=axis.cross(u).normalized();k=len(self.v)
  for p in (a,b):
   for i in range(seg):
    t=i*2*math.pi/seg;self.v.append(p+r*(u*math.cos(t)+v*math.sin(t)))
  self.f.extend([tuple(k+i for i in range(seg-1,-1,-1)),tuple(k+seg+i for i in range(seg)),*[(k+i,k+(i+1)%seg,k+(i+1)%seg+seg,k+i+seg)for i in range(seg)]])
 def install(self,c,n,ma):
  me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(COL+" · "+n,me);c.objects.link(o);me.materials.append(ma);o["依据"]=SOURCE;return o
def apply(scene):
 q=locate(scene);c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SOURCE;c["灯脚坐标"]=list(q)
 steel=m("深灰喷涂金属",(.10,.105,.11),.38);white=m("乳白球罩",(.88,.88,.83),0,.38)
 base=Part();post=Part();globes=Part();cups=Part()
 base.cub(q+Vector((0,0,.029)),(.28,.25,.058))
 base.cub(q+Vector((0,0,.28)),(.14,.12,.48))
 post.tube(q+Vector((0,0,.45)),q+Vector((0,0,2.74)),.042)
 # two offset dark curved arms. Both globes are opaque white in day;
 # do not create lights/electrical or night simulation assumptions.
 horizontal=Vector((.64,-.77,0))
 for side,z in ((-1,3.23),(1,3.04)):
  def p(u,h):return q+horizontal*(side*u)+Vector((0,0,h))
  chain=[p(0,1.9 if side==1 else 2.13),p(.07,2.38),p(.12,z-.14),p(.28,z-.35),p(.44,z-.32),p(.49,z-.22)]
  for a,b in zip(chain,chain[1:]):post.tube(a,b,.025)
  for a in chain[1:-1]:post.sphere(a,.025)
  cups.tube(p(.49,z-.22),p(.49,z-.14),.065,20)
  globes.sphere(p(.49,z+.005),.185)
 for part,n,ma in ((base,"地脚与下段柱",steel),(post,"双曲臂与立杆",steel),(cups,"球罩托座",steel),(globes,"两枚乳白球罩",white)):
  part.install(c,n,ma)
 bpy.context.view_layer.update()
def check(scene):
 c=scene.collection.children[COL];assert len(c.objects)==4
 q=locate(scene);assert (q-Vector(c["灯脚坐标"])).length<.0002
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
  finally:bm.free()
 return {"added_meshes":4,"two_globes":True,"lamp_support_original_apron":True,"nominal_height_m":3.42}
