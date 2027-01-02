"""Northern U-shaped glazed core and two visible wing-end façades of actual B013."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm18_eave import ROOF_Z,SWITCH,new_floor,_toggle_new,set_enabled

COL="B013 · 学18北退庭中高玻璃及两翼端立面"
TAG="B013 north façade 2020 2023"
SRC="校方学18楼原图（2020网站）及百度成府路2023-01-03独立两站，北U形退墙竖向蓝玻璃，红砖翼端白层带与窄窗列；视觉估配非测绘，未见下层/西侧不补。"
RING=((-163.902,296.012),(-163.392,269.202),(-119.442,270.031),(-119.965,297.418),(-127.718,297.275),(-127.478,284.798),(-152.753,284.319),(-152.980,296.220))
GLASS=(6.60,17.80)
LEVELS=tuple(range(4,15))
GLASS_COLS=(.0,.86,3.11,5.36,7.61,10.34,11.20)
NAMES={"glass":"中庭蓝玻璃面板","grid":"中庭浅色幕墙梃"}
def root_of(s):
 r,=[o for o in s.objects if o.get("档案编号")=="B013" and o.get("地图ID")=="w244249223"]
 assert r[SWITCH]==1 and r["档案檐高 m"]==55.70 and r["档案檐口目标Z m"]==55.68
 pts=[r.matrix_world@v.co for v in r.data.vertices]
 for xy in RING:assert min((q.xy-Vector(xy)).length for q in pts)<.001
 return r

class Face:
 def __init__(self,r,i):
  v=[r.matrix_world@x.co for x in r.data.vertices]
  self.a=Vector((v[i].x,v[i].y,0));b=Vector((v[(i+1)%8].x,v[(i+1)%8].y,0))
  self.L=(b-self.a).length;self.t=(b-self.a).normalized();self.n=Vector((self.t.y,-self.t.x,0))
  assert self.n.y>.99
 def p(self,u,d,z):return self.a+self.t*u+self.n*d+Vector((0,0,z))
 def local(self,p):
  d=p-self.a;return d.dot(self.t),d.dot(self.n),d.z

def plan(r):
 fs={i:Face(r,i) for i in (3,5,7)}
 # name -> (face, material, list of boxes). Entire plan is independently editable closed mesh batches.
 groups={}
 def put(i,name,mat,u0,u1,d0,d1,z0,z1):
  assert .04<u0<u1<fs[i].L-.04 and -.018<=d0<d1<=.25 and 13.5<z0<z1<ROOF_Z-3.2
  groups.setdefault(name,(i,mat,[]))[2].append((u0,u1,d0,d1,z0,z1))
 start=GLASS[0];edges=[start+u for u in GLASS_COLS];assert abs(edges[-1]-GLASS[1])<1e-8
 # Six glass bays; edge bays are narrow in both views. Panes and mullions
 # meet as adjacent physical components without simulating unseen internal spaces.
 for k in LEVELS:
  lo=new_floor(k);hi=new_floor(k+1)
  for l,h in zip(edges[:-1],edges[1:]):
   put(5,NAMES["glass"],"glass",l+.038,h-.038,-.009,.135,lo+.045,hi-.045)
 for x in edges:put(5,NAMES["grid"],"frame",x-.038,x+.038,-.011,.175,new_floor(LEVELS[0])-.045,new_floor(LEVELS[-1]+1)+.045)
 for k in range(LEVELS[0],LEVELS[-1]+2):
  z=new_floor(k)
  for l,h in zip(edges[:-1],edges[1:]):
   put(5,NAMES["grid"],"frame",l+.038,h-.038,-.011,.175,z-.045,z+.045)
 # Two north-facing outer wing ends, no inner side returns or ground entrances.
 for i,label,axis in [(3,"北东翼端",.745),(7,"北西翼端",.18)]:
  L=fs[i].L;x=.13;y=L-.13;s=L*axis;w=.82
  low=s-w/2;high=s+w/2
  for k in LEVELS:
   lo=new_floor(k);hi=new_floor(k+1);z0=lo+.16;z1=hi-.16;wl=lo+.91;wh=lo+2.59
   # exposed brick stops at the edge of the window/frame; do not overlap a sheet behind it.
   for a,b,c,d in [(x,low,z0,z1),(high,y,z0,z1),(low,high,z0,wl),(low,high,wh,z1)]:
    put(i,label+"红砖墙带","brick",a,b,-.009,.070,c,d)
   put(i,label+"窄窗玻璃","glass",low+.05,high-.05,-.010,.050,wl+.055,wh-.055)
   for a,b,c,d in [(low,low+.05,wl,wh),(high-.05,high,wl,wh),(low+.05,high-.05,wl,wl+.055),(low+.05,high-.05,wh-.055,wh)]:
    put(i,label+"窄窗浅框","frame",a,b,-.010,.09,c,d)
  for k in range(LEVELS[0],LEVELS[-1]+2):
   z=new_floor(k)
   put(i,label+"白水平层带","band",x,y,-.01,.108,z-.16,z+.16)
 return fs,groups

def material(kind):
 vals={"brick":(.37,.143,.073),"glass":(.115,.249,.344),"frame":(.60,.64,.66),"band":(.70,.70,.67)}
 name="B013北立面 · "+kind
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(*vals[kind],1);m.use_nodes=True
 b=m.node_tree.nodes.get("Principled BSDF");b.inputs["Base Color"].default_value=m.diffuse_color;b.inputs["Roughness"].default_value=.32 if kind=="glass" else .78
 return m

def mesh(c,r,name,f,kind,boxes):
 vv=[];ff=[]
 for u0,u1,d0,d1,z0,z1 in boxes:
  k=len(vv)
  vv.extend(f.p(u,d,z) for z in(z0,z1) for u,d in((u0,d0),(u1,d0),(u1,d1),(u0,d1)))
  ff.extend(tuple(k+j for j in ix) for ix in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 me=bpy.data.meshes.new(name);me.from_pydata(vv,[],ff);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(material(kind));o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();_toggle_new(o,r);o[TAG]=True;o["依据"]=SRC
 return o

def apply(scene):
 r=root_of(scene);assert not bpy.data.collections.get(COL);fs,groups=plan(r)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
 c["范围"]="仅北退墙u6.60–17.80m、6樘中高层玻璃及两北端窄窗列/白层带；层带4–14，原档案檐口及底层保留。"
 for name,(i,kind,boxes) in groups.items():mesh(c,r,"B013北立面 · "+name,fs[i],kind,boxes)
 bpy.context.view_layer.update();return c

def bvh(o,dg=None):
 if dg:o=o.evaluated_get(dg)
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])

def check(scene):
 r=root_of(scene);fs,groups=plan(r);c=bpy.data.collections.get(COL);assert c and len(c.objects)==len(groups)==10
 obs=list(c.objects);dg=bpy.context.evaluated_depsgraph_get();hull=bvh(r,dg)
 count=body=control=0
 for name,(i,kind,boxes) in groups.items():
  o=scene.objects["B013北立面 · "+name];assert o in obs and o.parent==r and o.get(TAG) and not o.hide_render and not o.hide_viewport
  assert len(o.data.vertices)==8*len(boxes) and len(o.data.polygons)==6*len(boxes)
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  f=fs[i];ob=bvh(o)
  for j,(a,b,d0,d1,z0,z1) in enumerate(boxes):
   pts=[f.local(o.matrix_world@v.co)for v in o.data.vertices[j*8:j*8+8]]
   assert all(abs(l-h)<.001 for l,h in zip((min(p[0]for p in pts),max(p[0]for p in pts),min(p[1]for p in pts),max(p[1]for p in pts),min(p[2]for p in pts),max(p[2]for p in pts)),(a,b,d0,d1,z0,z1))),o.name
   u=(a+b)/2;z=(z0+z1)/2
   p0=f.p(u,.42,z);q,*_=ob.ray_cast(p0,-f.n,.50);base,*_=hull.ray_cast(p0,-f.n,.50)
   assert q and base and abs(f.local(q)[1]-d1)<.001 and abs(f.local(base)[1])<.001,(o.name,j)
   hit,x,_,_,h,_=scene.ray_cast(dg,p0,-f.n,distance=.50)
   assert hit and h==o and abs(f.local(x)[1]-d1)<.001,(o.name,j,h.name if hit else "-")
   count+=1;body+=2
 # genuine unmodeled neighbouring/recess and ground/roof bands still bare.
 for i,f in fs.items():
  uv=[.03,f.L-.03]
  if i==5:uv += [2.0,22.0]
  for u in uv:
   for z in (7,15,35,53):
    hit,x,_,_,h,_=scene.ray_cast(dg,f.p(u,.30,z),-f.n,distance=.4)
    assert hit and h==r and abs(f.local(x)[1])<.001,(i,u,z,h.name if hit else "-")
    control+=1
 try:
  set_enabled(scene,r,False);dg=bpy.context.evaluated_depsgraph_get()
  assert all(len(o.evaluated_get(dg).data.polygons)==0 for o in obs)
 finally:set_enabled(scene,r,True)
 dg=bpy.context.evaluated_depsgraph_get();assert all(len(o.evaluated_get(dg).data.polygons)>0 for o in obs)
 return {"editable_meshes":len(obs),"middle_glass_panes":len(LEVELS)*6,"wing_windows":2*len(LEVELS),"glass_width_m":round(GLASS[1]-GLASS[0],3),"visible_z_m":[round(new_floor(LEVELS[0]),3),round(new_floor(LEVELS[-1]+1),3)],"actual_scene_rays":count,"actual_local_BVH_rays":body,"old_bare_control_rays":control,"archive_toggle_works":True}
