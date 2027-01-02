"""B105 north two fixed, two-tier display shelters, no copied transient poster text."""
import bpy,bmesh,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches
COL="教14北侧 · 两座实见宣传橱窗"
P="教14北橱窗 · "
POST=P+"三柱"
BASE=P+"支脚底座"
FRAME=P+"双层框"
PANEL=P+"中性内容板"
GLASS=P+"浅反光透明前板"
ROOF=P+"薄挑檐"
SOURCE="校方075/f同时见两座，076/r与076/b分别清楚可核东/西两座金属三柱双层宣传橱窗。海报留空无文字，不推用途。"
WALK="学19南侧 · 南侧浅灰步道"
ROAD="学19南侧 · 连续校准车行铺面"
ANGLE=math.atan(.023)
T=Vector((math.cos(ANGLE),math.sin(ANGLE),0))
V=Vector((-T.y,T.x,0))
# x-axis starts at western post of each, peer boards independently positioned.
SHELTERS=((182.65,267.28),(196.80,268.19))
SPAN=3.80
HEIGHT=3.10
def p(c,t,d,z):return Vector((*c,z))+T*t+V*d
def material(name,col,metal=0.,rough=.5):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get("Principled BSDF");n.inputs["Base Color"].default_value=(*col,1);n.inputs["Metallic"].default_value=metal;n.inputs["Roughness"].default_value=rough;return m
def b(g,c,n,m,t,d,z,w,deep,h):
 g.box(n,m,*p(c,t,d,z),w,deep,h,ANGLE)
def ray_ground(s,q):
 ok,h,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((q.x,q.y,.65)),Vector((0,0,-1)),distance=1.0)
 assert ok and o.name==WALK,(q,o.name if o else None)
 return h.z
def walktree(s):
 ob=s.objects[WALK]
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(q.vertices)for q in ob.data.polygons])
def source_support(tree,q):
 h,*_=tree.ray_cast(Vector((q.x,q.y,1.)),Vector((0,0,-1)),1.5)
 assert h is not None,q;return h.z
def supports(s):
 st=walktree(s);result=[]
 for c in SHELTERS:
  zz=[]
  for t in(0.,SPAN/2,SPAN):
   q=p(c,t,0,0);a=source_support(st,q)
   for du in(-.061,0.,.061):
    for dd in(-.052,0.,.052):
     test=p(c,t+du,dd,0);z=source_support(st,test)
     assert abs(z-a)<.061,(test,a,z)
   zz.append(round(a,6))
  assert max(zz)-min(zz)<.18
  result.append(zz)
 return result
def apply(s,data=None):
 assert COL not in bpy.data.collections
 sup=supports(s)
 for c,zz in zip(SHELTERS,sup):
  for t,z in zip((0.,SPAN/2,SPAN),zz):assert abs(ray_ground(s,p(c,t,0,0))-z)<.005
 group=bpy.data.collections.new(COL);s.collection.children.link(group);group["依据"]=SOURCE;group["原步道实际承托"]=json.dumps(sup)
 m=material(P+"浅暖银棕金属",(.48,.40,.30),.72,.38)
 dark=material(P+"檐底深银灰",(.16,.17,.16),.63,.45)
 frame=material(P+"浅银框",(.64,.60,.49),.69,.33)
 # Render physically reflective panes. Contents are simplified blank tone blocks,
 # not photographed poster images or invented writing.
 glass=material(P+"微反光窗表",(.25,.24,.20),.18,.18)
 bs=glass.node_tree.nodes.get("Principled BSDF");bs.inputs["Transmission Weight"].default_value=.76;bs.inputs["IOR"].default_value=1.46
 amb=material(P+"上部无字暖灰黄",(.46,.33,.12),.02,.67)
 amb2=material(P+"上部无字暗金",(.37,.30,.18),.01,.73)
 low1=material(P+"下部无字冷灰蓝",(.18,.24,.31),.01,.67)
 low2=material(P+"下部无字烟紫灰",(.30,.19,.25),.01,.73)
 g=Batches(group)
 for k,(c,zz) in enumerate(zip(SHELTERS,sup)):
  Z=max(zz);zroof=Z+HEIGHT
  for t,z in zip((0.,SPAN/2,SPAN),zz):
   b(g,c,BASE,m,t,0,z+.020,.205,.18,.065)
   b(g,c,POST,m,t,0,(z+zroof-.03)/2,.145,.16,zroof-.03-z)
  for i in range(2):
   a=i*SPAN/2+.085;b0=(i+1)*SPAN/2-.085;w=b0-a;t=(a+b0)/2
   for z,h,color in((Z+1.12,.78,low1 if k==1 else low2),(Z+2.21,1.08,amb if i==0 else amb2)):
    # Independent four frame sides create genuine physical recess around
    # a blank two-sided panel; no fabricating signs or actual inscriptions.
    b(g,c,PANEL,color,t,0,z,w-.105,.062,h-.105)
    b(g,c,GLASS,glass,t,.061,z,w-.105,.023,h-.105)
    for j in(-1,1):
     b(g,c,FRAME,frame,t+j*(w-.053)/2,0,z,.053,.185,h)
     b(g,c,FRAME,frame,t,0,z+j*(h-.053)/2,w,.185,.053)
  # continuous cap over three posts and two display bays. A small pitch,
  # actual thickness and end drip edge; not a floating texture/flat surface.
  # y outward/north is lower toward the front, no post extends into vehicle lane.
  verts=[p(c,t,d,zroof+(0.035 if d<0 else 0.)+h)for h in(-.045,.045)for t,d in((-.23,-.23),(SPAN+.23,-.23),(SPAN+.23,.23),(-.23,.23))]
  g.surf(ROOF,dark,[tuple(v)for v in verts],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 for o in g.flush():o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s,data)
def check(s,data=None):
 group=bpy.data.collections[COL];sup=supports(s);assert json.loads(group["原步道实际承托"])==sup
 for o in group.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 dg=bpy.context.evaluated_depsgraph_get();n=0
 def sight(c,t,z,what,dd=.4,distance=.6):
  h,q,_,_,o,_=s.ray_cast(dg,p(c,t,dd,z),-V,distance=distance)
  assert h and o.name.startswith(what),(c,t,z,what,o.name if h else None)
  return q
 for c,zz in zip(SHELTERS,sup):
  Z=max(zz)
  for t,z in zip((0.,SPAN/2,SPAN),zz):
   for h in(.24,.50,1.12,2.21,2.84):sight(c,t,z+h,POST);n+=1
   # actual leg top visible in bottom-to-top support ray from sidewalk.
   q=p(c,t,0,z+.11)
   h,hit,_,_,o,_=s.ray_cast(dg,q,Vector((0,0,-1)),distance=.18)
   assert h and o.name.startswith(BASE);n+=1
  for t in(.40,.95,1.50,2.30,2.85,3.40):
   for h in(1.12,2.21):sight(c,t,Z+h,GLASS);n+=1
   for h in(.7565,1.4835,1.6965,2.7235):sight(c,t,Z+h,FRAME);n+=1
   for h in(.37,1.59):
    # Between first tier and ground/center rails there is air, not a wall.
    h0,_,_,_,o,_=s.ray_cast(dg,p(c,t,.30,Z+h),-V,distance=.45)
    assert not h0,(c,t,h,o.name if h0 else None);n+=1
   ok,hit,_,_,o,_=s.ray_cast(dg,p(c,t,0,Z+3.4),Vector((0,0,-1)),distance=.6)
   assert ok and o.name==ROOF;n+=1
 # New roof/frame footprints must not extend onto the actual original road.
 rd=s.objects[ROAD];tree=BVHTree.FromPolygons([rd.matrix_world@v.co for v in rd.data.vertices],[tuple(q.vertices)for q in rd.data.polygons])
 roadcontrols=0
 for c in SHELTERS:
  for i in range(25):
   t=-.23+(SPAN+.46)*i/24
   for d in(-.23,0,.23):
    q=p(c,t,d,1.)
    assert tree.ray_cast(q,Vector((0,0,-1)),1.5)[0] is None,(c,t,d)
    roadcontrols+=1
 return {"editable_closed_meshes":len(group.objects),"real_separate_shelters":2,"grounded_posts":6,"actual_structure_probes":n,"original_walk_support_probes":54,"road_clear_controls":roadcontrols}
