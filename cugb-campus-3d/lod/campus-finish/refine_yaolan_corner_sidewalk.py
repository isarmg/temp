"""Photo-proven paved NW turn at the Yaolan north branch; retain the old road/wayfinding patch."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
COL='摇篮路北支 · 导览牌街角连续灰砖'
NAME='摇篮路北支街角 · 灰砖与浅石缘'
GROUND='OSM 校园地表';BASE='residential · w437731460';EXT='摇篮路北支 · 西侧已见连续灰铺面';OLD='导览牌旁 · 灰砖 东段'
Y0=132.85;Y1=145.40;TURN=135.55;END=138.85;W=2.15;X0=398.15;CW=.14;MAX=.117
ANCHORS=(GROUND,BASE,EXT,OLD,'摇篮路东段 · 东段连续沥青双向轴','摇篮路东段 · 五处支路近地接驳','摇篮路东段 · 分段低缘石，入口平降','摇篮路树池 2 · 连续浅石框','摇篮路树池 2 · 真实卵石','摇篮路树池 2 · 卵石垫层','摇篮路高杨 · 树皮','自然分枝树干','分段绿篱（非逐株定位）','导览牌 · 封闭蓝色薄箱')
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co)for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def edge(s,y):
 xs=[]
 for name in (BASE,EXT):
  o=s.objects[name];vs=[o.matrix_world@v.co for v in o.data.vertices]
  for p in o.data.polygons:
   q=[vs[i] for i in p.vertices]
   for a,b in zip(q,q[1:]+q[:1]):
    if min(a.y,b.y)<=y<max(a.y,b.y):xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
 assert xs and 397.5<min(xs)<402,(y,xs)
 return min(xs)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def west(y,e):return X0+(e-W-X0)*smooth((y-TURN)/(END-TURN))
def rows(s):
 yy=[Y0,TURN,END,Y1]+[Y0+i*.10 for i in range(1,130)if Y0+i*.10<Y1]
 for n in (BASE,EXT):
  o=s.objects[n];yy.extend((o.matrix_world@v.co).y for v in o.data.vertices if Y0<(o.matrix_world@v.co).y<Y1)
 return sorted(set(round(y,6)for y in yy))
def top(x,y,l,e):
 # Old wayfinding patch ramp ends at Z=.004; the new joined model rises smoothly.
 # Its northern termination is a modelling boundary, not evidence of a physical ramp.
 t=1-smooth((y-TURN)/.95)
 z=MAX-(MAX-.004)*t*max(0,1-(x-l)/.55)
 z=.052+(z-.052)*min(1,max(0,(Y1-y)/.40))
 if x>e-CW+.00001:z+=.010*min(1,max(0,(Y1-y)/.40))
 return z
def sections(s,y):
 e=edge(s,y);l=west(y,e);assert e-l>1.35,(y,e,l)
 return l,l+.55,e-CW,e
def probe(s,d,x,y,z=.6):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=z+.15)
 assert h,(x,y,z)
 return o.name,p.z
def grid(s):
 for y in [Y0+.035+i*.085 for i in range(148)if Y0+.035+i*.085<Y1-.025]:
  l,_,_,e=sections(s,y)
  for t in (.025,.10,.22,.40,.60,.78,.9,.96,.985):yield l+(e-l)*t,y

def build(s,c):
 rr=rows(s);v=[];f=[];ids=[]
 old=s.objects[OLD].data.materials[0]
 stone=bpy.data.materials.new(NAME+' · 浅石缘');stone.diffuse_color=(.53,.53,.49,1);stone.roughness=.9
 for y in rr:
  xx=sections(s,y);l,e=xx[0],xx[-1];v.extend((x,y,-.021)for x in xx);v.extend((x,y,top(x,y,l,e))for x in xx)
 def face(q,m=0):f.append(q);ids.append(m)
 for j in range(len(rr)-1):
  a,b=j*8,(j+1)*8
  for i in range(3):
   face((a+i,b+i,b+i+1,a+i+1));face((a+i+4,a+i+5,b+i+5),int(i==2));face((a+i+4,b+i+5,b+i+4),int(i==2))
  face((a,a+4,b+4,b));face((a+3,b+3,b+7,a+7),1)
 for a,flip in ((0,False),((len(rr)-1)*8,True)):
  for i in range(3):
   q=(a+i,a+i+1,a+i+5,a+i+4);face(tuple(reversed(q))if flip else q,int(i==2))
 me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();assert not me.validate();me.materials.append(old);me.materials.append(stone)
 for p,m in zip(me.polygons,ids):p.material_index=m
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o['证据']='校方独立 018/r 与 041/b、l 同位，040/l 复核已有东端。新几何只补实际旧路间裸地；照片非测量。'
 return o

def apply(s):
 assert not bpy.data.collections.get(COL);old={n:sig(s.objects[n])for n in ANCHORS};d=bpy.context.evaluated_depsgraph_get();count=0
 for x,y in grid(s):
  n,z=probe(s,d,x,y)
  assert n==GROUND and abs(z+.02)<.001,(x,y,n,z)
  count+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);o=build(s,c)
 for n,h in old.items():c['旧签名:'+n]=h
 c['施工前裸底探点']=count;c['说明']='实际西侧路缘，共边旧导览牌灰砖；保守北向局部，灯、岩石、低石池无精确定位不新增。'
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];o=c.objects[NAME];assert len(c.objects)==1
 for n in ANCHORS:assert sig(s.objects[n])==c['旧签名:'+n],n
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;vol=bm.calc_volume(signed=True);bm.free()
 d=bpy.context.evaluated_depsgraph_get();count=0
 for x,y in grid(s):
  n,z=probe(s,d,x,y);l,_,_,e=sections(s,y)
  assert n==NAME and abs(z-top(x,y,l,e))<.012,(x,y,n,z,top(x,y,l,e));count+=1
 # Retain exact old face and 2019 widening vehicle surface. Physical shared edges, no overlap.
 old=road=outside=0
 for y in [Y0+.1+i*.18 for i in range(14)]:
  for x,expected in ((X0-.015,OLD),(X0+.015,NAME)):
   n,z=probe(s,d,x,y);assert n==expected and z>0,(x,y,n,z);old+=1
 for y in [Y0+.08+i*.16 for i in range(79)if Y0+.08+i*.16<Y1-.03]:
  l,_,_,e=sections(s,y)
  n,z=probe(s,d,e-.015,y);assert n==NAME,(e,y,n,z)
  n,z=probe(s,d,e+.025,y);assert n in (BASE,EXT)and abs(z-.051)<.002,(e,y,n,z);road+=2
  if y>TURN+.15:
   n,z=probe(s,d,l-.08,y);assert n==GROUND and abs(z+.02)<.001,(l,y,n,z);outside+=1
 area=sum((sections(s,a)[-1]-sections(s,a)[0]+sections(s,b)[-1]-sections(s,b)[0])*(b-a)/2 for a,b in zip(rows(s),rows(s)[1:]))
 return {'closed_meshes':1,'width_m':W,'total_paving_m2':round(area,3),'north_span_m':round(Y1-Y0,3),'volume_m3':round(vol,4),'old_signatures':len(ANCHORS),'old_surface_probes':c['施工前裸底探点'],'new_surface_probes':count,'old_paving_seam':old,'road_seam':road,'outside_controls':outside}
