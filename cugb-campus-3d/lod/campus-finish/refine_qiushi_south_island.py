"""Separate southern grass island east of B016, verified via two panoramas and old boundaries."""
import bpy,bmesh,math,hashlib,json
from mathutils import Vector
COL='秋时广场东南 · 实景独立南草岛'
P='秋时东南岛 · '
PAVE=P+'外侧连续灰石铺面'
GRASS=P+'连续草面'
CURB=P+'四边浅灰石缘'
LAMP=P+'实见椭圆罩灰杆庭灯'
GROUND='OSM 校园地表';ROAD='residential · w437731465'
OLD=(GROUND,ROAD,'自然分枝树干','分段绿篱（非逐株定位）','秋时草缘 · 东前','秋时草缘 · 东后','秋时草带 · 东前','秋时草带 · 东后','秋时灰石板 · 东侧横向步道','秋时实叶短草 · 东前','秋时实叶短草 · 东后','B016东铺面 · 侧门外石板通行带','B016东花床 · 连续浅石缘','B016 · 中国地质图书馆 · w244249227')
SRC='校方010/r,b与独立011/l；010北向元数据及原B016东南墙角透视拟合。只建不占原路的独立南草岛，北带与原东坪/路冲突未建。'
Y0,Y1=139.1,155.9;WEST=287.45
A,B=140.,154.7;WIDTH=4.45;CW=.11
LX,LY=292.60,151.65
def sig(o):
 h=hashlib.sha256()
 for r in o.matrix_world:h.update(repr(tuple(r)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(repr(tuple(p.vertices)).encode())
 return h.hexdigest()
def edge(s,y):
 o=s.objects[ROAD];vs=[o.matrix_world@v.co for v in o.data.vertices];xs=[]
 for p in o.data.polygons:
  q=[vs[i]for i in p.vertices]
  for a,b in zip(q,q[1:]+q[:1]):
   if min(a.y,b.y)<=y<max(a.y,b.y):xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
 assert xs and 293.7<min(xs)<294.6,(y,xs)
 return min(xs)
def rows(s):
 ys=[Y0,Y1,Y0+.5,Y1-.5]+[Y0+i*.20 for i in range(1,84)if Y0+i*.20<Y1]+[Y0+i*.025 for i in range(1,20)]+[Y1-i*.025 for i in range(1,20)]
 o=s.objects[ROAD]
 ys.extend(float((o.matrix_world@v.co).y)for v in o.data.vertices if Y0<(o.matrix_world@v.co).y<Y1)
 return sorted(set(round(y,6)for y in ys))
def top(x,y,e):
 z=-.020+.072*min(1.,(y-Y0)/.50,(Y1-y)/.50)
 if x<WEST+.45:return .027+(z-.027)*(x-WEST)/.45
 if x>e-.45:return .052+(z-.052)*(e-x)/.45
 return z
def east(y):return 293.25-.020*(y-140.)
def west(y):return east(y)-WIDTH
def ray(s,d,x,y,z=1.5,dist=1.65):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=dist)
 assert h,(x,y,z)
 return o.name,p.z
def mat(name,c,tile=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 t=m.node_tree;n=t.nodes;l=t.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.85
 if tile:
  g=n.new('ShaderNodeNewGeometry');b=n.new('ShaderNodeTexBrick');b.offset=.5;b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.74;b.inputs['Row Height'].default_value=.46;b.inputs['Mortar Size'].default_value=.0025
  b.inputs['Color1'].default_value=(.48,.47,.43,1);b.inputs['Color2'].default_value=(.54,.53,.50,1);b.inputs['Mortar'].default_value=(.34,.33,.31,1)
  l.new(g.outputs['Position'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color'])
 return m
def mesh(c,name,vs,fs,mats,ids=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();assert not me.validate()
 for m in mats:me.materials.append(m)
 if ids:
  for f,i in zip(me.polygons,ids):f.material_index=i
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);c.objects.link(o);o['依据']=SRC;return o
def floor(s,c):
 rr=rows(s);v=[];fs=[]
 for y in rr:
  e=edge(s,y);xx=(WEST,WEST+.45,e-.45,e)
  v.extend((x,y,-.027)for x in xx);v.extend((x,y,top(x,y,e))for x in xx)
 for j in range(len(rr)-1):
  a=8*j;b=a+8
  for k in range(3):
   fs.extend(((a+k,b+k,b+k+1,a+k+1),(a+k+4,a+k+5,b+k+5),(a+k+4,b+k+5,b+k+4)))
  fs.extend(((a,a+4,b+4,b),(a+3,b+3,b+7,a+7)))
 for a,sign in ((0,1),((len(rr)-1)*8,-1)):
  for k in range(3):
   f=(a+k,a+k+1,a+k+5,a+k+4);fs.append(f if sign>0 else tuple(reversed(f)))
 return mesh(c,PAVE,v,fs,[mat(PAVE+'材',(.51,.5,.47),True)])
def rect(inset):
 a,b=A+inset,B-inset
 return [(west(a)+inset,a),(east(a)-inset,a),(east(b)-inset,b),(west(b)+inset,b)]
def grass(c):
 inn=rect(CW);out=rect(0)
 v=[(x,y,z)for z in (.052,.105)for x,y in inn]
 f=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 mesh(c,GRASS,v,f,[mat(GRASS+'材',(.22,.37,.10))])
 v=[(x,y,z)for z in (.051,.125)for ring in (out,inn)for x,y in ring];f=[]
 for i in range(4):
  j=(i+1)%4;f.extend(((i,j,4+j,4+i),(8+i,12+i,12+j,8+j),(i,8+i,8+j,j),(4+i,4+j,12+j,12+i)))
 mesh(c,CURB,v,f,[mat(CURB+'材',(.61,.59,.55))])
def lamp(c):
 # Actual late-20C style oblong cream diffuser with gray tapered base.
 # All one physically connected lathed shell, no electrical/power assertion.
 profile=((.105,.085),(.23,.085),(.24,.056),(2.51,.041),(2.58,.065),(2.69,.105),(2.78,.122),(2.94,.123),(3.05,.106),(3.12,.055),(3.13,.017))
 n=24;v=[];fs=[];ids=[]
 for z,r in profile:v.extend((LX+r*math.cos(i*math.tau/n),LY+r*math.sin(i*math.tau/n),z)for i in range(n))
 fs.append(tuple(reversed(range(n))));ids.append(0)
 for j in range(len(profile)-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n));ids.append(1 if j>=6 else 0)
 fs.append(tuple((len(profile)-1)*n+i for i in range(n)));ids.append(1)
 mesh(c,LAMP,v,fs,[mat(LAMP+'灰杆材',(.34,.36,.35)),mat(LAMP+'淡黄罩材',(.72,.69,.49))],ids)
def expect(x,y):
 if A-1e-6<=y<=B+1e-6 and west(y)-1e-6<=x<=east(y)+1e-6:
  if A+CW+1e-6<y<B-CW-1e-6 and west(y)+CW+1e-6<x<east(y)-CW-1e-6:
   if math.hypot(x-LX,y-LY)<.085:return LAMP,None
   return GRASS,.105
  return CURB,.125
 return PAVE,None
def probes(s,post):
 d=bpy.context.evaluated_depsgraph_get();n=0;rr=rows(s)
 for a,b in zip(rr,rr[1:]):
  y=(a+b)/2;e=edge(s,y)
  assert e-WEST>6.15
  for x in (WEST+.015,WEST+.25,*(WEST+(e-WEST)*i/20 for i in range(1,20)),e-.015):
   name,z=ray(s,d,x,y)
   if post:
    ex,h=expect(x,y)
    if ex==PAVE:h=top(x,y,e)
    assert name==ex and (h is None or abs(z-h)<.003),(x,y,name,z,ex,h)
   else:assert name==GROUND and abs(z+.02)<.004,(x,y,name,z)
   n+=1
  name,z=ray(s,d,e+.035,y);assert name==ROAD and abs(z-.052)<.003,(y,name,z);n+=1
  name,z=ray(s,d,WEST-.035,y);assert name==GROUND and abs(z+.02)<.004,(y,name,z);n+=1
 # Physical curb ring and genuine low open lawn; sample centers all along each edge.
 for y in (A+.055,B-.055):
  for i in range(1,10):
   x=west(y)+WIDTH*i/10;n0,z=ray(s,d,x,y)
   assert n0==(CURB if post else GROUND),(x,y,n0);n+=1
 for i in range(1,35):
  y=A+(B-A)*i/35
  for x in (west(y)+.055,east(y)-.055):
   name,z=ray(s,d,x,y);assert name==(CURB if post else GROUND),(x,y,name);n+=1
 for dx in (-.035,0,.035):
  for dy in (-.035,0,.035):
   name,z=ray(s,d,LX+dx,LY+dy,3.5,3.55)
   assert name==(LAMP if post else GROUND),(dx,dy,name,z);n+=1
 return n
def apply(s):
 bpy.context.window.scene=s;assert COL not in bpy.data.collections
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 for n in OLD:c['old_'+n]=sig(s.objects[n])
 c['旧支撑']=probes(s,False);floor(s,c);grass(c);lamp(c);bpy.context.view_layer.update();c['依据']=SRC;return check(s)
def check(s):
 c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={PAVE,GRASS,CURB,LAMP}
 for n in OLD:assert sig(s.objects[n])==c['old_'+n],n
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 from mathutils.bvhtree import BVHTree
 def bv(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
 assert not bv(s.objects['自然分枝树干']).overlap(bv(c.objects[LAMP])),'new lamp intersects original tree'
 n=probes(s,True);rr=rows(s);area=sum((edge(s,a)+edge(s,b)-2*WEST)*(b-a)/2 for a,b in zip(rr,rr[1:]))
 return {'editable_meshes':4,'gross_island_and_apron_m2':round(area,2),'curbed_grass_m2':round((B-A)*WIDTH,2),'permanent_lamps':1,'old_support':c['旧支撑'],'physical_probes':n,'preserved_old_signatures':len(OLD)}
