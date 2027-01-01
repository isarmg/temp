"""B016 public exterior signs and the visible shallow frontage at south steps."""
import math,json,hashlib
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix
from refine_library_east import frame

COL='B016 · 图书馆 | 南大阶两侧服务标识与浅门面'
PREFIX='B016南台标识 · '
L,R=15.03,17.46
D=10.830
BOTTOM,TOP=2.187,2.562
FONT=Path(__file__).resolve().with_name('LibrarySouthServiceSans.otf')

def ctx(s):
 root,u,v,x,y=frame(s)
 def p(a,d,z):return root.matrix_world@(u*a-v*(y+d)+Vector((0,0,z)))
 return root,p
def sig(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(r)for r in o.matrix_world)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 if o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks:
   h.update(str((k.name,k.value)).encode())
   for v in k.data:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def protect(s):
 return {o.name:sig(o)for o in s.objects if o.type=='MESH' and o.name.startswith('B016') and not o.name.startswith(PREFIX)}
def mat(n,c,rough=.55):
 m=bpy.data.materials.new(PREFIX+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
def mesh(c,n,vs,fs,m):
 o=bpy.data.objects.new(PREFIX+n,bpy.data.meshes.new(PREFIX+n));o.data.from_pydata(vs,[],fs);o.data.update();bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.materials.append(m);c.objects.link(o);return o
def box(c,p,n,a,b,d0,d1,z0,z1,m):
 a,b=sorted((a,b));vs=[p(x,d,z)for z in(z0,z1)for x,d in((a,d0),(b,d0),(b,d1),(a,d1))]
 return mesh(c,n,vs,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),m)
def ray(s,p,a,d,z,dest):
 st=p(a,d,z);ed=p(a,dest,z);return s.ray_cast(bpy.context.view_layer.depsgraph,st,(ed-st).normalized(),distance=(ed-st).length)
def nm(h):return h[4].name if h[0] else None
def text_obj(s,c,p,n,body,a,z,w,h,d,m,font):
 f=bpy.data.curves.new(PREFIX+n,'FONT');f.body=body;f.font=font;f.size=1.;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.002
 o=bpy.data.objects.new(PREFIX+n,f);c.objects.link(o);f.materials.append(m)
 # Plane x is campus-east, y vertical and normal south. Convert evaluated glyphs
 # into a self-contained editable mesh; no runtime font availability is required.
 q=p(a,d,z);u=(p(a+1,d,z)-q).normalized();v=Vector((0,0,1));nrm=u.cross(v)
 o.matrix_world=Matrix(((u.x,v.x,nrm.x,q.x),(u.y,v.y,nrm.y,q.y),(u.z,v.z,nrm.z,q.z),(0,0,0,1)))
 bpy.context.view_layer.update();dims=o.dimensions;factor=min(w/max(dims.x,dims.y,1e-4),h/max(dims.z,1e-4));o.scale=(factor,factor,1)
 bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.view_layer.depsgraph);me=bpy.data.meshes.new_from_object(ev);tr=o.matrix_world.copy();bpy.data.objects.remove(o,do_unlink=True)
 ob=bpy.data.objects.new(PREFIX+n,me);ob.matrix_world=tr;c.objects.link(ob);ob['铭文']=body
 return ob
def samples(sign):
 for a in range(11):
  for z in range(5):
   yield L+.04+(R-L-.08)*a/10,BOTTOM+.035+(TOP-BOTTOM-.07)*z/4,sign
def apply(scene=None):
 s=scene or bpy.context.scene;assert not bpy.data.collections.get(COL);root,p=ctx(s);old=protect(s);assert len(old)>100
 n=0
 for side,code in ((-1,'西'),(1,'东')):
  for a,z,k in samples(side):
   h=ray(s,p,side*a,D+.35,z,D-.15);assert nm(h)==f'B016台 · {code}梯侧石墙' and (h[1]-p(side*a,D,z)).length<.003,(side,a,z,nm(h));n+=1
 # Only a shallow external face: no access claim behind the original terrace.
 for i in range(9):
  for j in range(11):
   a=15.48+1.56*i/8;z=.19+1.69*j/10
   h=ray(s,p,a,D+.36,z,D-.15);assert nm(h)=='B016台 · 东梯侧石墙',(a,z,nm(h));n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原实体签名']=json.dumps(old,sort_keys=True,ensure_ascii=False);c['原石墙支撑']=n;c['依据']='2022-10-31校方原图及2026-11-07同位原照；复原可见外观，与原楼梯、侧门和内部不连通。'
 green=mat('牌绿色',(.015,.36,.29));white=mat('暖白',(.85,.88,.87));ink=mat('文字深色',(.015,.034,.047));yellow=mat('黄圆',(.73,.67,.024));glass=mat('浅门深蓝灰玻璃',(.047,.093,.11),.29);steel=mat('浅灰金属',(.40,.44,.43),.34);hood=mat('玻璃挑檐蓝灰',(.21,.32,.33),.29)
 g=bpy.data.fonts.load(str(FONT),check_existing=True)
 # West green panel + yellow round mark. Unknown adjacent blue signage not extrapolated.
 box(c,p,'西绿牌',-R,-L,D-.003,D+.042,BOTTOM,TOP,green)
 cx=-R+.31;cz=(BOTTOM+TOP)/2;r=.135
 vs=[p(cx+r*math.cos(i*math.tau/36),d,cz+r*math.sin(i*math.tau/36))for d in (D+.043,D+.049)for i in range(36)]
 fs=[tuple(reversed(range(36))),tuple(range(36,72))]+[(i,(i+1)%36,36+(i+1)%36,36+i)for i in range(36)]
 mesh(c,'西黄圆',vs,fs,yellow)
 text_obj(s,c,p,'西圆字','24h',cx,cz,.20,.105,D+.052,white,g)
 text_obj(s,c,p,'西牌字','自助银行',-16.00,cz,1.45,.225,D+.047,white,g)
 # Eastern panel remains white with green end border in the 2026 photo.
 box(c,p,'东绿底牌',L,R,D-.003,D+.042,BOTTOM,TOP,green)
 box(c,p,'东白面',L+.055,R-.155,D+.041,D+.050,BOTTOM+.038,TOP-.038,white)
 text_obj(s,c,p,'东牌字','ABC 中国农业银行',(L+R-.12)/2,cz,2.04,.218,D+.055,ink,g)
 # Known visible dark double-door frontage below the east board, not a new usable door.
 box(c,p,'东浅门面',15.48,17.04,D-.001,D+.025,.12,1.930,glass)
 for a in (15.45,16.26,17.07):box(c,p,'东门竖框 '+str(a),a-.035,a+.035,D+.022,D+.056,.10,1.96,steel)
 for z in (.12,1.54,1.93):box(c,p,'东门横框 '+str(z),15.415,17.105,D+.022,D+.056,z-.025,z+.025,steel)
 box(c,p,'东薄挑檐',15.30,17.23,D+.018,D+.38,2.006,2.037,hood)
 for a in (15.33,17.20):box(c,p,'东薄棚边 '+str(a),a-.024,a+.024,D+.018,D+.40,1.997,2.048,steel)
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];root,p=ctx(s)
 assert protect(s)==json.loads(c['原实体签名'])
 assert len(c.objects)==17,len(c.objects)
 for n in ('西圆字','西牌字','东牌字'):
  o=s.objects[PREFIX+n];assert o.type=='MESH' and len(o.data.vertices)>40
 for o in c.objects:
  if o.name.endswith('字'):continue
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),(o.name,'open');bm.free()
 cnt=0
 for side,code in ((-1,'西'),(1,'东')):
  for a,z,k in samples(side):
   h=ray(s,p,side*a,D+.35,z,D-.15);assert nm(h) and nm(h).startswith(PREFIX+code),(side,a,z,nm(h));cnt+=1
 for i in range(9):
  for j in range(11):
   a=15.48+1.56*i/8;z=.19+1.69*j/10;h=ray(s,p,a,D+.36,z,D-.15)
   assert nm(h) and nm(h).startswith(PREFIX+'东'),(a,z,nm(h));cnt+=1
 # Outside the fitted face both central approach and original stone still have same geometry.
 for a in (-14.,14.,-17.55,17.55):
  h=ray(s,p,a,D+.35,2.31,D-.16)
  assert not (nm(h) or '').startswith(PREFIX),(a,nm(h));cnt+=1
 print('B016 south service frontage:',len(c.objects),'new meshes;',c['原石墙支撑'],'original wall supports;',cnt,'visible and boundary probes;',len(protect(s)),'protected B016 meshes');return cnt
