"""B018 west court: real continuous grey stone missing between old road and admin paving."""
import bpy,bmesh,hashlib,math,json
from mathutils import Vector
COL='行政楼西院 · 实景连续石坪'
NAME='行政楼西院 · 连续灰石接续面'
GROUND='OSM 校园地表'
ROAD='service · w1478721524'
BASE='政楼 · 内院 · 院坪灰缝'
STONE='政楼 · 内院 · 花岗岩拼地'
OLD=(GROUND,ROAD,BASE,STONE,'B018 · 综合办公楼 · w299166714','政楼 · 内院 · 树池土面','政楼 · 内院 · 树池土面.001','政楼 · 西翼 · 院坪灰缝','自然分枝树干','分段绿篱（非逐株定位）','校史馆东院 · 连续灰石沿墙前坪','校史馆东院 · 四段草面','校史馆东院 · 四段浅灰石缘','校史馆东院 · 两座深灰方形灯柱','校史馆东院 · 灯柱乳白竖面')
Y0,Y1=159.0,195.0
SRC='2023校方057/f,r及独立058/f,l；2022校园建设处明确校史馆周边道路铺装；仅行政楼内院与现旧服务路之间实证硬地，尺寸为模型拟配。'
def sig(o):
 h=hashlib.sha256()
 for row in o.matrix_world:h.update(repr(tuple(row)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(repr(tuple(p.vertices)).encode())
 return h.hexdigest()
def cross(o,y):
 vs=[o.matrix_world@v.co for v in o.data.vertices];xs=[]
 for p in o.data.polygons:
  q=[vs[i]for i in p.vertices]
  for a,b in zip(q,q[1:]+q[:1]):
   if min(a.y,b.y)<=y<max(a.y,b.y):
    xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
 assert xs,(o.name,y)
 return min(xs),max(xs)
def edge(s,y):
 a=cross(s.objects[ROAD],y)[1];b=cross(s.objects[BASE],y)[0]
 assert 9.<b-a<12.,(y,a,b)
 return a,b
def rows(s):
 yv=[Y0,Y1,Y0+.55,Y1-.55]+[Y0+i*.25 for i in range(1,144)]+[Y0+i*.025 for i in range(1,22)]+[Y1-i*.025 for i in range(1,22)]
 for n in (ROAD,BASE):
  o=s.objects[n];yv.extend(float((o.matrix_world@v.co).y)for v in o.data.vertices if Y0<(o.matrix_world@v.co).y<Y1)
 return sorted(set(yv))
def top(x,y,a,b):
 middle=-.020+.083*min(1.,(y-Y0)/.55,(Y1-y)/.55)
 if x<a+.55:return .049+(middle-.049)*(x-a)/.55
 if x>b-.55:return .063+(middle-.063)*(b-x)/.55
 return middle
def material():
 m=bpy.data.materials.new(NAME+' · 轻暖灰石材');m.diffuse_color=(.50,.49,.46,1);m.use_nodes=True
 t=m.node_tree;n=t.nodes;l=t.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.86
 g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorRotate');v.rotation_type='Z_AXIS';v.inputs['Angle'].default_value=math.atan2(.78,38.93)
 l.new(g.outputs['Position'],v.inputs['Vector']);b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2;b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=1.05;b.inputs['Row Height'].default_value=.74;b.inputs['Mortar Size'].default_value=.003;b.inputs['Mortar Smooth'].default_value=.001
 b.inputs['Color1'].default_value=(.50,.49,.46,1);b.inputs['Color2'].default_value=(.56,.55,.52,1);b.inputs['Mortar'].default_value=(.36,.35,.33,1)
 l.new(v.outputs['Vector'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color']);q=n.new('ShaderNodeBump');q.invert=True;q.inputs['Strength'].default_value=.16;q.inputs['Distance'].default_value=.0012;l.new(b.outputs['Fac'],q.inputs['Height']);l.new(q.outputs['Normal'],p.inputs['Normal'])
 return m
def make(s,c):
 rr=rows(s);v=[];p=[];width=4
 for y in rr:
  a,b=edge(s,y)
  xx=(a,a+.55,b-.55,b)
  v.extend((x,y,-.027) for x in xx);v.extend((x,y,top(x,y,a,b)) for x in xx)
 # 4 columns each row, bottom then top. Side faces are exact shared boundaries.
 for j in range(len(rr)-1):
  a=j*8;b=(j+1)*8
  for k in range(3):
   p.extend(((a+k,b+k,b+k+1,a+k+1),(a+k+4,a+k+5,b+k+5),(a+k+4,b+k+5,b+k+4)))
  p.extend(((a,a+4,b+4,b),(a+3,b+3,b+7,a+7)))
 for a,sign in ((0,1),((len(rr)-1)*8,-1)):
  for k in range(3):
   face=(a+k,a+k+1,a+k+5,a+k+4)
   p.append(face if sign>0 else tuple(reversed(face)))
 me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],p);me.update();assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(NAME,me);c.objects.link(ob);me.materials.append(material());ob['依据']=SRC;return ob
def ray(s,x,y):
 h,z,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,1.7)),Vector((0,0,-1)),distance=1.8)
 assert h,(x,y)
 return o.name,z.z
def probes(s,post):
 n=0
 for y0,y1 in zip(rows(s),rows(s)[1:]):
  y=(y0+y1)/2;a,b=edge(s,y)
  for x in (a+.015,a+.25,a+.54,a+.60,*(a+(b-a)*i/16 for i in range(1,16)),b-.54,b-.20,b-.015):
   name,z=ray(s,x,y)
   if post:assert name==NAME and abs(z-top(x,y,a,b))<.003,(x,y,name,z,top(x,y,a,b))
   else:assert name==GROUND and abs(z+.02)<.003,(x,y,name,z)
   n+=1
  name,z=ray(s,a-.035,y);assert name==ROAD and abs(z-.049)<.003,(y,name,z);n+=1
  name,z=ray(s,b+.045,y);assert name in (BASE,STONE) and .045<z<.066,(y,name,z);n+=1
 for y,side in ((Y0-.04,Y0),(Y1+.04,Y1)):
  a,b=edge(s,side)
  for f in (.15,.30,.50,.70,.85):
   x=a+(b-a)*f;name,z=ray(s,x,y);assert name==GROUND and abs(z+.02)<.003,(x,y,name,z);n+=1
 return n
def apply(s):
 bpy.context.window.scene=s;assert COL not in bpy.data.collections
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 for n in OLD:c['old_'+n]=sig(s.objects[n])
 c['原支承探针']=probes(s,False);make(s,c);bpy.context.view_layer.update();c['依据']=SRC;return check(s)
def check(s):
 c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={NAME}
 for n in OLD:assert sig(s.objects[n])==c['old_'+n],n
 o=c.objects[NAME];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 n=probes(s,True);r=rows(s)
 area=sum(((edge(s,b)[1]-edge(s,b)[0])+(edge(s,a)[1]-edge(s,a)[0]))*(b-a)/2 for a,b in zip(r,r[1:]))
 return {'editable_meshes':1,'continuous_paving_m2':round(area,2),'length_m':Y1-Y0,'cross_sections':len(r),'old_support_probes':c['原支承探针'],'physical_probes':n,'preserved_old_signatures':len(OLD)}
