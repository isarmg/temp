"""106/f and 105/l permanent SW Summer Plaza red-bordered notice.
No source-photo texture, logo or cartoon tracing; simple generic dog icon.
"""
import math,ast
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refine_b036_glass_core2026 import signature,matrix_signature
COL='夏日广场西南角 · 固定红边禁犬提示牌'
P='西南禁犬牌106 · '
SRC='校方106/6664812 f近景正面及独立105/6664813 l侧背面；基于原暖石西南角名义定位；非实测，现状年份尚未确认。'
HERE=Path(__file__).resolve().parent
XY=Vector((-42.86248,163.81169,0))
A=math.radians(15)
U=Vector((math.cos(A),-math.sin(A),0));Z=Vector((0,0,1));N=U.cross(Z)
W,H,R,TOP=.66,.775,.057,2.857
FONT='SummerPlazaNoticeSans.otf';LICENSE='OFL-Summer-Plaza-Notice.txt'
GLYPHS=('夏日广场内禁止','养犬、遛犬')
WALL='夏广西缘106 · 连续暖石挡墙';CAP='夏广西缘106 · 石压顶'
def point(zbase,u,d,z):return XY+U*u+N*d+Z*(z+zbase)
def material(name,rgb,rough=.6,metal=0):
 m=bpy.data.materials.get(P+name)or bpy.data.materials.new(P+name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*rgb,1);q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal
 return m
def mesh(c,name,verts,faces,m):
 me=bpy.data.meshes.new(P+name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(P+name,me);c.objects.link(o);me.materials.append(m);o['实景来源']=SRC;return o
def profile(w,h,r):
 z=TOP-H/2;out=[]
 for u,v,angle in ((w/2-r,z+h/2-r,0),(-w/2+r,z+h/2-r,90),(-w/2+r,z-h/2+r,180),(w/2-r,z-h/2+r,270)):
  for i in range(6):
   a=math.radians(angle+90*i/5);out.append((u+r*math.cos(a),v+r*math.sin(a)))
 return out
def prism(c,name,zbase,pr,da,db,m):
 n=len(pr);v=[point(zbase,u,d,z)for d in(da,db)for u,z in pr];fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 return mesh(c,name,v,fs,m)
def ring(c,zbase,outer,inner,m):
 n=len(outer);v=[point(zbase,u,d,z)for d in (.042,.045)for p in (outer,inner)for u,z in p];f=[]
 for i in range(n):
  j=(i+1)%n
  f.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
 return mesh(c,'正面红边框',v,f,m)
def cyl(c,zbase,m):
 n=32;r=.040;z1=TOP-.12
 vs=[XY+Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),zbase+z))for z in (0,z1)for i in range(n)]
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 o=mesh(c,'灰色立杆',vs,faces,m)
 for f in o.data.polygons:
  if len(f.vertices)==4:f.use_smooth=True
 return o
def ground(s,x,y):
 ok,q,n,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,1.3)),Vector((0,0,-1)),distance=3)
 assert ok and n.z>.85,(x,y,o.name if o else None,n)
 return q,o
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 h,base=ground(s,XY.x,XY.y);zbase=h.z;assert -.06<zbase<.20,(base.name,zbase)
 samples=[]
 for i in range(8):
  a=i*math.pi/4;x=XY.x+.036*math.cos(a);y=XY.y+.036*math.sin(a);q,o=ground(s,x,y);assert abs(q.z-zbase)<.009;samples.append((x,y,q.z,o.name))
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['源证据']=SRC;c['底面']=zbase;c['地面采样']=repr(samples);c['原墙及地面签名']=repr({o.name:(signature(o),matrix_signature(o))for o in [s.objects[WALL],s.objects[CAP],base]})
 gray=material('哑光灰色杆',(.43,.44,.43),.58,.25);white=material('暖白哑光提示板',(.77,.78,.735),.57,.08)
 red=material('深红框与文字',(.44,.032,.038),.63);dark=material('通用深色犬图示',(.04,.045,.042),.75)
 cyl(c,zbase,gray)
 outer=profile(W,H,R);inner=profile(W-.052,H-.052,R-.026);border=profile(W-.025,H-.025,R-.012)
 prism(c,'圆角一体灰色背板',zbase,outer,.012,.038,gray)
 prism(c,'圆角一体暖白正面',zbase,outer,.038,.042,white)
 ring(c,zbase,border,inner,red)
 # One original generic side-view standing-dog silhouette, not a tracing
 # of the photographed cartoon. No source-photo bitmap is embedded.
 icon=[(-.125,.022),(-.149,.061),(-.166,.073),(-.169,.103),(-.125,.108),(-.106,.144),(-.075,.157),(-.050,.133),(-.034,.089),(.006,.071),(.072,.080),(.109,.101),(.152,.150),(.161,.134),(.146,.076),(.120,.049),(.118,-.029),(.132,-.062),(.092,-.062),(.066,.017),(.013,.012),(-.017,-.019),(-.028,-.062),(-.065,-.062),(-.055,-.010),(-.071,.025),(-.096,.040)]
 prism(c,'原创通用犬形图示',zbase,[(u,z+TOP-.245)for u,z in icon],.042,.044,dark)
 f=bpy.data.fonts.load(str(HERE/FONT),check_existing=True);f.pack()
 license=bpy.data.texts.new('西南禁犬牌替代字形 · SIL OFL');license.write((HERE/LICENSE).read_text());license.use_fake_user=True
 for i,line in enumerate(GLYPHS):
  cr=bpy.data.curves.new(P+'独立活字'+str(i+1),'FONT');cr.body=line;cr.font=f;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=.075 if i==0 else .081;cr.space_character=1.04 if i==0 else 1.16;cr.extrude=.0008
  o=bpy.data.objects.new(P+'独立文字第'+str(i+1)+'行',cr);c.objects.link(o);cr.materials.append(red);o['实景来源']=SRC
  M=Matrix((U,Z,N)).transposed().to_4x4();M.translation=point(zbase,0,.044,TOP-(.535 if i==0 else .665));o.matrix_world=M
 bpy.context.view_layer.update();return c
def bvh(s,o):
 return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def check(s):
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 c=bpy.data.collections[COL];z=c['底面'];assert len(c.objects)==7
 for n,(h,m)in ast.literal_eval(c['原墙及地面签名']).items():
  o=s.objects[n];assert signature(o)==h and matrix_signature(o)==m,n
 obs=[o for o in c.objects if o.type=='MESH'];assert len(obs)==5
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
  for n in (WALL,CAP):
   q=s.objects[n];assert not bvh(s,o).overlap(bvh(s,q)),(o.name,n)
 txt=sorted((o for o in c.objects if o.type=='FONT'),key=lambda o:o.name)
 assert tuple(o.data.body for o in txt)==GLYPHS and all(o.data.font.packed_file for o in txt)
 assert bpy.data.texts.get('西南禁犬牌替代字形 · SIL OFL')
 # Footprint rays against original terrain recorded before placement.
 rays=0
 pole=s.objects[P+'灰色立杆'];pb=bvh(s,pole)
 for x,y,g,n in ast.literal_eval(c['地面采样']):
  h,*_=bvh(s,s.objects[n]).ray_cast(Vector((x,y,1.3)),-Z,3);assert h is not None and abs(h.z-g)<.0003
  # Pole underside touching actual paving under existing geometry.
  q,*_=pb.ray_cast(Vector((x,y,z-.04)),Z,.10);assert q is not None and abs(q.z-z)<.0003;rays+=2
 # Sample board front and red boundary along the four card edges; check
 # actual physical ray first hits visible sign face, backs remain gray.
 def sight(u,zz,front,fragment):
  nonlocal rays
  q=point(z,u,1 if front else -.20,zz);D=-N if front else N
  ok,h,nn,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),q,D,distance=1.15 if front else .26)
  assert ok and fragment in o.name,(u,zz,fragment,o.name if o else None);rays+=1
 for u,v in ((-.20,TOP-.08),(.20,TOP-.08),(-.20,TOP-.36),(.20,TOP-.36)):
  sight(u,v,True,'暖白正面');sight(u,v,False,'灰色背板')
 for u,v in ((0,TOP-.017),(0,TOP-H+.017),(-W/2+.017,TOP-H/2),(W/2-.017,TOP-H/2)):
  sight(u,v,True,'红边框')
 # Actual packed text glyph surface probes, not just text metadata.
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in txt:
  ev=ob.evaluated_get(dg);me=ev.to_mesh()
  try:
   pts=[ev.matrix_world@v.co for v in me.vertices]
   uu=[(v-XY).dot(U)for v in pts];zz=[v.z-z for v in pts]
   assert min(uu)>-W/2+.038 and max(uu)<W/2-.038 and min(zz)>TOP-H+.032 and max(zz)<TOP-.35,(ob.name,min(uu),max(uu),min(zz),max(zz))
   me.calc_loop_triangles()
   front_faces=[f for f in me.loop_triangles if f.area>1e-8 and (ev.matrix_world.to_3x3()@f.normal).normalized().dot(N)>.95]
   assert len(front_faces)>10
   for k in range(5):
    f=front_faces[int((len(front_faces)-1)*k/4)];q=ev.matrix_world@(sum((me.vertices[j].co for j in f.vertices),Vector())/3)
    ok,h,nn,_,hit,_=s.ray_cast(dg,q+.05*N,-N,distance=.10)
    assert ok and hit==ob,(ob.name,hit.name if hit else None);rays+=1
  finally:ev.to_mesh_clear()
 # Concrete road and warm-brick walk remain unencroached by the pole;
 # x/y relative to exact original wall corner and next road strip.
 assert XY.y<163.94 and XY.x>-43.02
 for xx,yy in ((XY.x-.28,XY.y),(XY.x+.28,XY.y),(XY.x,XY.y-.25)):
  ok,h,n,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((xx,yy,.35)),-Z,distance=.5)
  assert ok and o not in list(c.objects) and h.z<.20,(xx,yy,o.name if o else None);rays+=1
 return {'closed_meshes':len(obs),'editable_text_rows':len(txt),'physical_rays':rays,'ground_z':round(z,5),'no_wall_collision':True,'packed_font':True}
