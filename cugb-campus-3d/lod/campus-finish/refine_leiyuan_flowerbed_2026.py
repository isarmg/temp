"""Retained Leiyuan low planted bed west of the verified shade pavilion.
Photograph-supported footprint is conservative, not a surveyed planting plan.
"""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="磊园 · 黄廊西侧花圃实体2026"
NAMES=("磊园黄廊西侧 · 花圃土面","磊园黄廊西侧 · 可见浅石边","磊园黄廊西侧 · 连续低植被带")
TAG="leiyuan_flowerbed_20260102"
GRASS="冬日广场 · 原边界草皮"
OLD="磊园中部 · 连续可编辑石铺步道及廊基"
SAT="S2B_50TMK_20260923_0_L2A"
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820836/imgs/"
SOURCE=SRC+"mobile_b.jpg；"+SRC+"mobile_r.jpg；https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314545.jpg；https://www.cugb.edu.cn/xynews/45983.jhtml"
POLY=[(54.7,88.4),(55.6,87.05),(61.95,87.10),(62.20,91.95),(61.20,92.60),(55.0,92.50)]
BOTTOM=.0235;SOIL=.055
# Deliberately conservative area; never infer whole flowerbed or exact crop rows.
ROWS=((87.65,55.9,61.45,.31),(88.55,55.45,61.55,.34),(89.45,55.15,61.65,.35),(90.35,55.3,61.7,.33),(91.25,55.40,61.55,.32),(92.08,55.70,61.1,.24))
RIM=[(55.80,87.06),(61.72,87.11),(61.72,87.23),(55.80,87.18)]
def inside(x,y):
 return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(POLY,POLY[1:]+POLY[:1]))%2==1
class Parts:
 def __init__(self):self.v=[];self.f=[]
 def slab(self,p,b,t):
  n=len(p);i=len(self.v)
  self.v.extend((x,y,z)for z in (b,t)for x,y in p)
  self.f.extend([tuple(i+j for j in reversed(range(n))),tuple(i+n+j for j in range(n))])
  self.f.extend((i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j)for j in range(n))
 def row(self,y,x0,x1,width):
  # Closed low green mass with rounded ends, irregular ridge, and bevel-like
  # shoulders. This is a representative planted band, not individual plants.
  ring=[]
  for j in range(7):
   a=math.pi/2+j*math.pi/6;ring.append((x0+.24*math.cos(a),y+width*math.sin(a)))
  for j in range(7):
   a=-math.pi/2+j*math.pi/6;ring.append((x1+.24*math.cos(a),y+width*math.sin(a)))
  # ring CCW; thin topographic envelope, not a literal block or hedge.
  n=len(ring);i=len(self.v)
  self.v.extend((x,q,SOIL+.0005)for x,q in ring)
  self.v.extend((x,q,.085+.006*math.sin(x*7+q*13))for x,q in ring)
  cx=(x0+x1)/2
  hub=len(self.v);self.v.append((cx,y,.142+.007*math.sin(y*12)))
  self.f.append(tuple(i+j for j in reversed(range(n))))
  self.f.extend((i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j)for j in range(n))
  self.f.extend((i+n+j,i+n+(j+1)%n,hub)for j in range(n))
def geometry():
 a,b,c=Parts(),Parts(),Parts();a.slab(POLY,BOTTOM,SOIL);b.slab(RIM,SOIL+.0002,.105)
 for row in ROWS:c.row(*row)
 return a,b,c
def material(name,c0,c1,scale,roughness=.9):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c0,1);m.use_nodes=True
 ns=m.node_tree.nodes;ls=m.node_tree.links;p=ns["Principled BSDF"];p.inputs["Roughness"].default_value=roughness
 geo=ns.new("ShaderNodeNewGeometry");noise=ns.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=scale
 ls.new(geo.outputs["Position"],noise.inputs["Vector"]);r=ns.new("ShaderNodeValToRGB")
 r.color_ramp.elements[0].position=.24;r.color_ramp.elements[0].color=(*c0,1);r.color_ramp.elements[1].position=.76;r.color_ramp.elements[1].color=(*c1,1)
 ls.new(noise.outputs["Fac"],r.inputs["Fac"]);ls.new(r.outputs["Color"],p.inputs["Base Color"])
 bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.48;bump.inputs["Distance"].default_value=.012
 ls.new(noise.outputs["Fac"],bump.inputs["Height"]);ls.new(bump.outputs["Normal"],p.inputs["Normal"])
 return m
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def hit(t,x,y):
 return t.ray_cast(Vector((x,y,.27)),Vector((0,0,-1)),.4)[0]
def samples():
 for i in range(36):
  x=54.75+i*.20
  for j in range(27):
   y=87.12+j*.20
   if inside(x,y):yield x,y
def pre(s):
 old=s.objects[OLD];assert old.type=="MESH" and min((old.matrix_world@v.co-Vector((62.65,85.10,.065))).length for v in old.data.vertices)<.0002
 grass=s.objects[GRASS];dg=bpy.context.evaluated_depsgraph_get();g=tree(grass,dg);n=0
 for x,y in samples():
  q=hit(g,x,y);assert q is not None and abs(q.z-.024)<.00015,(x,y,q);n+=1
 return n
def apply(s):
 assert bpy.data.collections.get(GROUP) is None;pre(s)
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c["依据"]=SOURCE
 c["范围"]="仅依据2023与2026都存在的黄廊西侧片区花圃；估配可见部分边界与低覆盖绿量，非精确苗种、株数或季节花色还原。"
 mats=(material(NAMES[0]+"材质",(.18,.12,.07),(.29,.22,.14),26),material(NAMES[1]+"材质",(.50,.48,.43),(.65,.63,.56),40),material(NAMES[2]+"材质",(.11,.20,.055),(.32,.46,.12),44))
 for name,g,mat in zip(NAMES,geometry(),mats):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(g.v,[],g.f);mesh.update();o=bpy.data.objects.new(name,mesh);c.objects.link(o);mesh.materials.append(mat);o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 n=pre(s);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 obs=[s.objects[name]for name in NAMES];gs=geometry();dg=bpy.context.evaluated_depsgraph_get();ts=[]
 for o,g in zip(obs,gs):
  assert o.get(TAG) and o.visible_get()
  assert len(o.data.vertices)==len(g.v) and all((o.matrix_world@v.co-Vector(p)).length<.0001 for v,p in zip(o.data.vertices,g.v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
  ts.append(tree(o,dg))
 # Every visible ground point must hit newly modeled soil, rim, or low greenery.
 ray=0
 for x,y in samples():
  h,q,_,_,o,_=s.ray_cast(dg,Vector((x,y,.27)),Vector((0,0,-1)),distance=.27)
  assert h and o in obs,(x,y,o.name if h else None);ray+=1
 fixed=0
 for y,x0,x1,w in ROWS:
  for k in range(1,10):
   x=x0+(x1-x0)*k/10;q=hit(ts[2],x,y);assert q and .085<q.z<.16;fixed+=1
 for x in (56.2,57.3,58.5,59.6,60.8,61.2):
  q=hit(ts[1],x,87.18);assert q and abs(q.z-.105)<.0001;fixed+=1
 control=0
 for x,y in ((54.3,90),(62.35,90),(58,86.9),(58,92.75),(63,90),(60.0,93.95)):
  h,q,_,_,o,_=s.ray_cast(dg,Vector((x,y,.27)),Vector((0,0,-1)),distance=.27)
  assert not h or o not in obs;control+=1
 near=seat=refs=0
 for o,t,g in zip(obs,ts,gs):
  lo=[min(p[k]for p in g.v)for k in range(3)];hi=[max(p[k]for p in g.v)for k in range(3)]
  for old in s.objects:
   if old in obs or old.type!="MESH" or old.hide_render or old.hide_viewport:continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if old.name==SAT:assert satellite_overlay(old);refs+=1;continue
   ov=t.overlap(tree(old,dg))
   if old.name==GRASS and o==obs[0]:assert all(abs((old.matrix_world@v.co).z-.024)<.00015 for v in old.data.vertices);seat+=1
   else:assert not ov,(o.name,old.name,len(ov));near+=1
 assert seat==1 and not ts[0].overlap(ts[1]) and not ts[0].overlap(ts[2])and not ts[1].overlap(ts[2])
 a=abs(sum(x*y1-x1*y for (x,y),(x1,y1) in zip(POLY,POLY[1:]+POLY[:1]))/2)
 return {"new_meshes":3,"estimated_bed_area_m2":round(a,3),"representative_low_bands":len(ROWS),"actual_grass_rays":n,"actual_scene_rays":ray,"rim_and_green_probes":fixed,"outside_control_rays":control,"ordinary_neighbor_checks":near,"actual_grass_seating":seat,"reference_pairs":refs}
