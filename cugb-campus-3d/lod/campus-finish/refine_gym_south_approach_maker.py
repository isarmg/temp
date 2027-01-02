"""Photographed gray hardscape joining B005 actual southeast stair to east parking apron."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_gym_southeast_stair_maker import frame,TOE,W0,W1,PREFIX as STAIRS
from refine_gym_east_paving import SLAB as OLD_SLAB
GROUP='B005体育馆 · 东南入口实景连续石铺面'
PREFIX='B005东南入口 · '
TAG='B005 southeast approach maker'
BASE='闭合石坪基层';SKIN='错缝灰石板'
GROUND='OSM 校园地表';ROAD='service · w658100016'
SOURCE='校方创客站10221974/69255118 f/l/r/b实见入口灰色错缝长石板；独立2021体育馆校方照片92829.jpg从东侧反看南端灰铺面、球形路障及彩阶；范围保守模型拟合，非测绘。'
Y1=60.;X1=32.8;BOT=-.019
def geom(s):
 _,pt,_,_=frame(s);a=pt(TOE-1.34,W1+.08,-.006);b=pt(TOE-1.34,W0-.08,-.006)
 assert 43.7<a.y<43.9 and 46.6<b.y<46.9 and abs(a.z-.034)<.001 and abs(b.z-.034)<.001
 def x0(y):
  if y<=b.y:return a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
  if y<=48:return b.x+(22.-b.x)*(y-b.y)/(48-b.y)
  return 22.-.1*(y-48)/(Y1-48)
 def height(x,y):
  # Seam at surveyed-in-model lower stair apron and old north east slab.
  edge_h=.034+.021*max(0,min(1,(y-b.y)/(48-b.y)))
  side=edge_h+(.055-edge_h)*min(1,max(0,(x-x0(y))/.65))
  return side+(.052-side)*max(0,min(1,(y-59.4)/.6))
 return a.y,b.y,x0,height
def mat(name,color):
 n=PREFIX+name;m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.83
 return m
def emit(c,k,vs,fs,mats,ids):
 n=PREFIX+k;m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update()
 for a in mats:m.materials.append(a)
 for p,i in zip(m.polygons,ids):p.material_index=i
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 o=bpy.data.objects.new(n,m);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE
 return o
def rows(a,b,step):
 return sorted(set([a,b,48.,59.4,Y1]+[a+step*j for j in range(1,math.ceil((Y1-a)/step)) if a+step*j<Y1]))
def probes(s):
 a,b,x0,h=geom(s)
 for i in range(100):
  y=a+(Y1-a)*(i+.5)/100
  for j in range(40):
   x=x0(y)+(X1-x0(y))*(j+.5)/40
   yield x,y,h(x,y)
def apply(s):
 assert not s.collection.children.get(GROUP)
 a,b,x0,h=geom(s);d=bpy.context.evaluated_depsgraph_get()
 for x,y,z in probes(s):
  ok,p,n,_,o,_=s.ray_cast(d,Vector((x,y,.11)),Vector((0,0,-1)),distance=.2)
  assert ok and o.name in (GROUND,ROAD),(x,y,o.name if o else None)
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c['依据']=SOURCE;c['范围']='仅南端近彩阶东侧至既有y60停车石坪保守连续局部；旧车行中心、所有树及球形路障定位未改，不推断完整外边或车位。'
 c['原支持射线']=4000
 ys=rows(a,b,.3);vs=[];fs=[]
 for y in ys:
  for z in (0,1):
   for x in (x0(y),x0(y)+.65,X1):vs.append((x,y,h(x,y)-.001 if z else BOT))
 for j in range(len(ys)-1):
  k=6*j;l=k+6
  for i in (0,1):
   fs.extend(((k+i,k+i+1,l+i+1,l+i),(k+i+3,l+i+3,l+i+4,k+i+4)))
  fs.extend(((k,l,l+3,k+3),(k+2,k+5,l+5,l+2)))
 for k in (0,len(vs)-6):
  for i in (0,1):fs.append((k+i,k+i+3,k+i+4,k+i+1))
 emit(c,BASE,vs,fs,[mat('基层',(.43,.43,.41))],[0]*len(fs))
 # Rows use real rectangular staggered pavers. End pieces are clipped
 # against the conservative footprint; slots are shallow material joints.
 vs=[];fs=[];ids=[];yy=rows(a,b,.35)
 for j,(y0,y1)in enumerate(zip(yy,yy[1:])):
  y0+=.003;y1-=.003
  if y1-y0<.020:continue
  for i in range(30,65):
   left=(i+.5*(j%2))*.66+.003;right=left+.654
   p=[(max(left,x0(y0)+.003),y0),(min(right,X1-.003),y0),(min(right,X1-.003),y1),(max(left,x0(y1)+.003),y1)]
   if min(p[1][0]-p[0][0],p[2][0]-p[3][0])<.018:continue
   k=len(vs);vs.extend([(x,y,h(x,y)+z)for z in (-.0015,.004)for x,y in p])
   fs.extend(tuple(k+t for t in f)for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)));ids.extend([(i*7+j*13)%5]*6)
 emit(c,SKIN,vs,fs,[mat('石板'+str(i),tuple(k*a for a in (.53,.52,.50)))for i,k in enumerate((.90,.95,1,1.03,1.07))],ids)
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=s.collection.children[GROUP];assert len(c.objects)==2 and c['原支持射线']==4000
 obs={o.name[len(PREFIX):]:o for o in c.objects};assert set(obs)=={BASE,SKIN}
 for o in obs.values():
  assert o.get(TAG) and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  assert all(v.co.y-.03*v.co.x-26.18>0 for v in o.data.vertices)
 d=bpy.context.evaluated_depsgraph_get();n=0
 for x,y,z in probes(s):
  ok,p,_,_,o,_=s.ray_cast(d,Vector((x,y,.13)),Vector((0,0,-1)),distance=.15)
  assert ok and o.name in c.objects and z-.003<p.z<z+.006,(x,y,z,p,o.name if o else None);n+=1
 a,b,x0,h=geom(s)
 for y in (a+.3,(a+b)/2,b-.3):
  x=x0(y)
  for dx,expect in ((-.035,STAIRS+'入口近端石坪'),(.035,None)):
   ok,p,_,_,o,_=s.ray_cast(d,Vector((x+dx,y,.12)),Vector((0,0,-1)),distance=.2)
   assert ok and (o.name==expect if expect else o.name in c.objects) and abs(p.z-.034)<.009,(x,y,dx,p,o.name)
 for x in (23,25,27,29,31):
  for y,old in ((Y1-.03,False),(Y1+.03,True)):
   ok,p,_,_,o,_=s.ray_cast(d,Vector((x,y,.15)),Vector((0,0,-1)),distance=.2)
   assert ok and (o.name.startswith('体育馆东侧 · ') if old else o.name in c.objects) and abs(p.z-.052)<.01,(x,y,p,o)
 area=sum((X1-(x0(y)+x0(z))/2)*(z-y)for y,z in zip((a,b,48),(b,48,Y1)))
 return {'editable_meshes':2,'old_ground_probes':4000,'new_surface_probes':n,'seam_probes':16,'model_area_m2':round(area,3)}
