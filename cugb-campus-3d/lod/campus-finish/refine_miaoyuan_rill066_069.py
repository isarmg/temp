"""Observed rill between the existing pavilion 066 and circular rock bed 069.
Relative photo fit only; no unknown hydraulic topology, depth, or flow.
"""
import bpy,math
from mathutils import Vector
from refine_miaoyuan_platform067 import ccw,mat,solid_batch
from refine_miaoyuan_platform068 import bvh,_mesh_check
COL='淼园 · 066–069廊坛间实见曲渠'
BED='淼园066–069 · 深灰弧槽承体';COPING='淼园066–069 · 双侧深灰石压沿';WATER='淼园066–069 · 实见水面表现'
SRC='校方066/r廊架内对向069圆景石坛、独立069/r反向同一连续槽及回弯；现有廊/坛为相对落位约束，2022建设说明仅证明水系，非测绘。'
# 066/r 1250 square: visible intervals, other intervals confirmed from opposite 069/r.
PIX=((30,738),(130,733),(250,728),(360,725),(455,723),(550,722),(680,719),(785,715),(850,709),(895,700),(916,691))
WIDTHS=(.78,.80,.83,.82,.80,.81,.85,.89,.94,.99,1.02)
H=1.55;START=complex(383.4,250.2);END=complex(398.3,253.4)
def pixel(uv):
 u,v=uv;return complex((u-625)*H/(v-625),625*H/(v-625))
A=(END-START)/(pixel(PIX[-1])-pixel(PIX[0]));B=START-A*pixel(PIX[0])
# Old scenery was already visually placed (not surveyed); a small localized
# placement trim within photo-registration uncertainty keeps the original tree.
KNOTS=[]
for uv,w in zip(PIX,WIDTHS):
 p=A*pixel(uv)+B;trim=.48*math.exp(-((p.real-386.92)/1.53)**2)
 KNOTS.append((p.real,p.imag-trim,w))
LOW=.026;BOTTOM=.043;WATER_Z=.064;TOP=.132;PAD=.13

def trace():
 v=[Vector(p) for p in KNOTS];result=[]
 for i in range(len(v)-1):
  p0=v[max(0,i-1)];p1=v[i];p2=v[i+1];p3=v[min(i+2,len(v)-1)]
  for j in range(8):
   t=j/8;result.append(tuple(.5*(2*p1+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
 result.append(tuple(v[-1]));return result
TRACK=trace()
def edge(f):
 p=[Vector(t[:2]) for t in TRACK];n=[]
 for x,y in zip(p,p[1:]):
  d=(y-x).normalized();n.append(Vector((-d.y,d.x)))
 res=[]
 for i,v in enumerate(p):
  if i==0:q=n[0];fac=1.
  elif i==len(p)-1:q=n[-1];fac=1.
  else:q=(n[i-1]+n[i]).normalized();fac=min(1.20,1/max(.80,q.dot(n[i])))
  res.append(tuple(v+(f-.5)*TRACK[i][2]*fac*q))
 return res

def band(lo,hi):return ccw(edge(lo)+edge(hi)[::-1])

def apply(scene):
 assert not scene.collection.children.get(COL)
 for name in ('花园 · 原边界草皮','淼园 · 接地浅灰铺装底座','淼园069 · 圆弧灰石花坛壁','淼园069 · 实见近侧弧形铺路'):assert scene.objects.get(name),name
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC;c['范围']='只补066/069间确见局部长槽和回弯；端部在可见范围截止，不宣称实际水系终点或连接。原园地、廊、坛、其它曲渠及所有树保留。'
 solid_batch(c,BED,[band(0,1)],LOW,BOTTOM,mat('淼园066–069 · 深灰渠体',(.041,.043,.043)))
 solid_batch(c,COPING,[band(0,PAD),band(1-PAD,1)],BOTTOM,TOP,mat('淼园066–069 · 深灰石沿',(.16,.16,.145)))
 m=mat('淼园066–069 · 棕绿暗反光水面',(.14,.155,.10));p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.17;p.inputs['Coat Weight'].default_value=.35
 solid_batch(c,WATER,[band(PAD,1-PAD)],BOTTOM,WATER_Z,m);bpy.context.view_layer.update();return c

def check(scene):
 c=scene.collection.children.get(COL);assert c and len(c.objects)==3
 for o in c.objects:_mesh_check(o)
 bed,stone,water=[bvh(c.objects[n]) for n in (BED,COPING,WATER)];new=(bed,stone,water);garden=bvh(scene.objects['花园 · 原边界草皮'])
 def down(t,p,z=.7):return t.ray_cast(Vector((*p,z)),Vector((0,0,-1)),z+.1)[0]
 n=sc=0;dg=bpy.context.evaluated_depsgraph_get()
 for f,t,h,nm in ((.5,water,WATER_Z,WATER),(PAD/2,stone,TOP,COPING),(1-PAD/2,stone,TOP,COPING)):
  p=edge(f)
  for i,(a,b) in enumerate(zip(p,p[1:])):
   q=tuple((u+v)/2 for u,v in zip(a,b));r=down(t,q);assert r is not None and abs(r.z-h)<.0001 and down(garden,q) is not None,(f,q,r);n+=1
   if i%5==0:
    hit,j,_,_,o,_=scene.ray_cast(dg,Vector((*q,h+.04)),Vector((0,0,-1)),distance=.06);assert hit and o==scene.objects[nm],(f,q,o.name if o else None);sc+=1
 # Old paving, planter, original landscape trees and previous independent rills
 # must remain visible and not intersect or become covered by this new parcel.
 nearby=[];lowfaces=0
 for o in scene.objects:
  if o.type!='MESH' or o.hide_render or o.name in c.objects:continue
  include=o.name.startswith(('树干 ','淼园','校园长椅')) or o.name in ('自然分枝树干','分段绿篱（非逐株定位）')
  if not include:continue
  bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
  if max(x)<382 or min(x)>400 or max(y)<249 or min(y)>255:continue
  bv=bvh(o)
  for t in new:assert not t.overlap(bv),('old mesh overlap',o.name)
  if o.name.startswith('淼园') or o.name.startswith(('树干 ','校园长椅')) or o.name=='自然分枝树干':
   # A ground footprint may cross without a 3D overlap if its top is slightly
   # above the new water. Check actual low old vertices and candidate samples.
   for v in o.data.vertices:
    p=o.matrix_world@v.co
    if 382<=p.x<=400 and 249<=p.y<=255 and p.z<.30:
     assert down(bed,(p.x,p.y)) is None,('old ground footprint',o.name,tuple(p));lowfaces+=1
  nearby.append(o.name)
 old_surface={n:bvh(scene.objects[n]) for n in ('淼园 · 接地浅灰铺装底座','淼园069 · 实见近侧弧形铺路','淼园069 · 圆弧灰石花坛壁','淼园069 · 抬高种植土')}
 for v in c.objects[BED].data.vertices:
  p=tuple(v.co[:2]);assert down(garden,p) is not None
  for old,tree in old_surface.items():
   assert down(tree,p) is None,('existing path or bed covered',old,p)
 length=sum(math.dist(a[:2],b[:2]) for a,b in zip(TRACK,TRACK[1:]))
 return {'editable_meshes':3,'estimated_rill_length_m':round(length,3),'new_mesh_probes':n,'actual_scene_rays':sc,'nearby_unchanged_meshes_checked':len(nearby),'low_original_vertices_checked':lowfaces,'supported_vertices':len(c.objects[BED].data.vertices),'nominal_width_range_m':[round(min(WIDTHS),2),round(max(WIDTHS),2)]}
