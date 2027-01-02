"""B031 south entrance glass canopy: extend the existing western segment along the documented glass return."""
import bpy,bmesh,hashlib,json,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
COL='B031 · 校医院南入口连续玻璃罩';OLD='校医院南侧 · 窄玻璃罩';SCOPE='B031 · 中国地质大学（北京）社区卫生服务中心';NORTH='57b · 校医院 B031 · 北侧三排红砖窗';ROOF='B031 · 校医院砖翼真实红棕坡屋面'
A=Vector((-164.715,238.166,0));Q=Vector((-120.176,240.178,0));V=(Q-A).normalized();N=V.cross(Vector((0,0,1)));Z=Vector((0,0,1));L=(Q-A).length
GLASS='B031入口实景 · 连续玻璃续片';METAL='B031入口实景 · 铝框与纵托';SIGN='B031入口实景 · 绿底横牌';TEXT='B031入口实景 · 白色院名';BODY='中国地质大学北京社区卫生服务中心'
SRC='校医院2021近照172666与校方102/b，砖翼至南玻璃折返下连续透明雨罩、绿底白院名；原窄罩保留，不补照片遮挡的门洞。'
def p(u,d,z):return A+V*u+N*d+Z*z
def local(v):return (float((v-A).dot(V)),float((v-A).dot(N)),v.z)
def signature(o,exclude=()):
 if o.type=='MESH':d=([tuple(v.co)for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons]);m=tuple(x.name for x in o.data.materials)
 elif o.type=='FONT':d=(o.data.body,o.data.font.name,o.data.size,o.data.extrude);m=tuple(x.name for x in o.data.materials)
 else:d=();m=()
 return hashlib.sha256(repr((d,m,tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,tuple((x.name,x.type,x.show_render,x.show_viewport)for x in o.modifiers if x.name not in exclude))).encode()).hexdigest()
def anchors(s):return tuple(sorted({o.name for n in (SCOPE,NORTH,ROOF)for o in bpy.data.collections[n].all_objects}))
def ref(s):
 old=s.objects[OLD];o,=[o for o in s.objects if o.get('档案编号')=='B031'and o.get('地图ID')=='w436059505'];assert old.parent==o
 coords=[local(old.matrix_world@v.co)for v in old.data.vertices];b=tuple((min(q[i]for q in coords),max(q[i]for q in coords))for i in range(3));assert abs(b[0][1]-(L-4.985))<.003 and abs(b[0][1]-b[0][0]-2.31)<.003 and abs(b[1][0]-.105)<.003 and abs(b[1][1]-1.495)<.003 and abs(b[2][0]-2.5855)<.001 and abs(b[2][1]-2.6545)<.001,b
 return o,b

def material(name,color,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=m.diffuse_color;q.inputs['Roughness'].default_value=rough;return m
class Builder:
 def __init__(self,c,o):self.c=c;self.o=o;self.v=[];self.f=[]
 def box(self,u0,u1,d0,d1,z0,z1):
  assert u1>u0 and d1>d0 and z1>z0;a=len(self.v);self.v += [tuple(p(u,d,z))for z in(z0,z1)for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1))];self.f += [tuple(a+i for i in f)for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
 def finish(self,name,m):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new(name,me);self.c.objects.link(o);o.parent=self.o;o.matrix_parent_inverse=self.o.matrix_world.inverted();o['依据']=SRC;self.v=[];self.f=[];return o

def plan(b):
 u0=b[0][1];u1=L-.10;d0=.255;d1=b[1][1];z0=b[2][0];z1=b[2][1];axes=[u0+(u1-u0)*i/3 for i in range(4)];return u0,u1,d0,d1,z0,z1,axes

def roof_probes(b):
 u0,u1,d0,d1,z0,z1,axes=plan(b)
 for i in range(3):
  for j in range(11):
   u=axes[i]+.04+(axes[i+1]-axes[i]-.08)*(j+.5)/11
   for k in range(7):yield u,d0+.05+(d1-d0-.10)*(k+.5)/7

def ray(s,dg,u,d,z,direction=-Z,distance=.30):
 h,q,_,_,o,_=s.ray_cast(dg,p(u,d,z),direction,distance=distance);return (o.name,tuple(round(x,5)for x in q))if h else ('',())
def old_controls(s,b):
 dg=bpy.context.evaluated_depsgraph_get();out=[]
 for i in range(7):
  u=b[0][0]+.1+(b[0][1]-b[0][0]-.2)*i/6
  for d in (.35,.75,1.12):
   r=ray(s,dg,u,d,2.79);assert r[0]==OLD,(u,d,r);out.append(r)
 for u,d in ((b[0][0]-.15,.7),(L-.02,.7),(L-1.1,1.85),(L-4,1.85)):
  out.append(ray(s,dg,u,d,2.79))
 return out

def apply(s):
 assert not bpy.data.collections.get(COL);o,b=ref(s);ks=anchors(s);old={n:signature(s.objects[n])for n in ks};controls=old_controls(s,b);u0,u1,d0,d1,z0,z1,ax=plan(b);dg=bpy.context.evaluated_depsgraph_get();n=0
 for u,d in roof_probes(b):
  r=ray(s,dg,u,d,2.79);assert not r[0],(u,d,r);n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);g=Builder(c,o);ma=s.objects[OLD].data.materials[0];metal=s.objects['校医院南侧 · 玻璃罩铝撑'].data.materials[0]
 for i in range(3):g.box(ax[i]+(.008 if i else 0),ax[i+1]-(.008 if i<2 else 0),d0,d1,z0,z1)
 g.finish(GLASS,ma)
 for u in ax[1:]:g.box(u-.026,u+.026,d0,d1,2.5565,2.6315)
 for d in (d0+.015,d1):g.box(u0,u1,d-.032,d+.032,2.5525,2.6315)
 g.finish(METAL,metal)
 left=u0+.12;right=u1-.08;g.box(left,right,d1+.010,d1+.050,2.2325,2.5525);g.finish(SIGN,material('B031入口 · 深绿横牌',(.025,.285,.225),.66))
 font=next(x.data.font for x in bpy.data.collections[SCOPE].all_objects if x.type=='FONT');assert font.packed_file;f=bpy.data.curves.new(TEXT,'FONT');f.body=BODY;f.font=font;f.size=.29;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.0015;ob=bpy.data.objects.new(TEXT,f);c.objects.link(ob);pose=Matrix((V,Z,N)).transposed().to_4x4();pose.translation=p((left+right)/2,d1+.054,2.393);ob.matrix_world=pose;ob.parent=o;ob.matrix_parent_inverse=o.matrix_world.inverted();f.materials.append(material('B031入口 · 暖白院名',(.91,.93,.88),.74));bpy.context.view_layer.update();xx=[v[0]for v in ob.bound_box];yy=[v[1]for v in ob.bound_box];ob.scale.x=min(1,(right-left-.15)/(max(xx)-min(xx)));ob.scale.y=min(1,.25/(max(yy)-min(yy)));ob['依据']=SRC+' 原子集字库不含括号和英文，本版不冒称原字形。';c['原签名JSON']=json.dumps(old,sort_keys=True,ensure_ascii=False);c['原控制JSON']=json.dumps(controls,ensure_ascii=False);c['原无罩射线']=n;bpy.context.view_layer.update();return check(s)
def check(s):
 o,b=ref(s);c=bpy.data.collections[COL];ks=anchors(s);old=json.loads(c['原签名JSON']);assert set(ks)==set(old)
 # A later evidence-bound south window module installs six exact, independently
 # authenticated reversible modifiers. Preserve the complete old signature
 # for all other mesh data and modifier fields; live canopy rays stay unchanged.
 from b031_south_upper_reveals import authenticated_modifiers
 excluded=authenticated_modifiers(s)
 for n in ks:assert signature(s.objects[n],excluded.get(n,()))==old[n],n
 assert len(c.objects)==4 and all(q.parent==o for q in c.objects);u0,u1,d0,d1,z0,z1,ax=plan(b)
 for name in (GLASS,METAL,SIGN):
  q=c.objects[name];bm=bmesh.new();bm.from_mesh(q.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,name;bm.free()
 q=c.objects[GLASS];coords=[local(q.matrix_world@v.co)for v in q.data.vertices];assert abs(min(x[0]for x in coords)-b[0][1])<.0003;assert abs(max(x[0]for x in coords)-u1)<.0003
 dg=bpy.context.evaluated_depsgraph_get();n=0
 for u,d in roof_probes(b):
  r=ray(s,dg,u,d,2.79);assert r[0]==GLASS and abs(r[1][2]-z1)<.001,(u,d,r);n+=1
 for u in ax[1:]:
  r=ray(s,dg,u,.7,2.50,Z,.15);assert r[0]==METAL,(u,r)
 for u in (u0+.24,u1-.20):
  r=ray(s,dg,u,d1+.20,2.27,-N,.30);assert r[0]==SIGN,(u,r)
 controls=old_controls(s,b);assert json.dumps(controls,ensure_ascii=False)==c['原控制JSON'];t=c.objects[TEXT];assert t.data.body==BODY and t.data.font.packed_file and (t.matrix_world.to_3x3()@Z).normalized().dot(N)>.999
 ev=t.evaluated_get(dg);me=ev.to_mesh();assert len(me.polygons)>48;verts=[local(ev.matrix_world@v.co)for v in me.vertices];ev.to_mesh_clear();assert min(x[0]for x in verts)>u0+.12 and max(x[0]for x in verts)<u1-.08 and min(x[2]for x in verts)>2.2325 and max(x[2]for x in verts)<2.5525
 return {'new_objects':4,'closed_meshes':3,'editable_sign_runs':1,'added_canopy_m':round(u1-u0,3),'combined_canopy_m':round(u1-b[0][0],3),'old_signatures':len(old),'before_clear':c['原无罩射线'],'new_glass_rays':n,'old_controls':len(controls),'new_frame_sign_rays':5}
