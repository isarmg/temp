"""Three west-field northern basketball courts verified in old registered aerials + Nov 2026 blue photograph."""
import math,json,hashlib
import bpy,bmesh
from mathutils import Vector
COL='西运动场北侧 · 三片蓝色实景篮球场'
FLOOR='西场北蓝场 · 连续蓝色面层'
PREFIX='西场北蓝场 · '
# Measured model map in metre coordinates: median of three aerial versions; not survey.
CX,CY=172.0,95.9
TH=.022
PITCH=32.4
U0,U1=-15.9,80.85
V0,V1=-8.05,7.6
L,W=14.,7.0
TOP=.054;BOT=-.035
GROUND='OSM 校园地表'
TRACK='西场 · 不压原球场的连续橡胶跑道'

def world(u,v,z):return Vector((CX+math.cos(TH)*u-math.sin(TH)*v,CY+math.sin(TH)*u+math.cos(TH)*v,z))
def local(p):return ((p.x-CX)*math.cos(TH)+(p.y-CY)*math.sin(TH),-(p.x-CX)*math.sin(TH)+(p.y-CY)*math.cos(TH))
def sig(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(r)for r in o.matrix_world)).encode());h.update(str((len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def protected(s):
 p={}
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(PREFIX):continue
  if o.name in (GROUND,TRACK,'分段绿篱（非逐株定位）','自然分枝树干') or o.name.startswith(('西场 · ','西场两端','B095 · ','B095','北入口花床','金石坪 · 操场侧')):p[o.name]=sig(o);continue
  q=[o.matrix_world@Vector(v)for v in o.bound_box];u=[local(v)[0]for v in q];v=[local(v)[1]for v in q]
  if max(u)>=U0-2 and min(u)<=U1+2 and max(v)>=V0-2 and min(v)<=V1+2 and any(k in o.name for k in ('花床','围网','树干','自然分叉','树冠','栏','草','路','场')):p[o.name]=sig(o)
 return p

def assert_protected(s,current,recorded):
 # Preserve every original key AND its exact original mesh signature. The
 # old selection spans lexical prefixes and therefore includes a handful of
 # independently evidenced later modules. Only those exact complete groups
 # are permitted additions; their own geometric checks remain mandatory in
 # verify_integrated. No arbitrary name/prefix or spatial exclusion.
 missing=set(recorded)-set(current)
 modified={name for name in set(recorded)&set(current) if recorded[name]!=current[name]}
 assert not missing and not modified,('original protected meshes missing/changed',sorted(missing),sorted(modified))
 extra=set(current)-set(recorded)
 if not extra:return
 from refine_grandstand_west_walk import COL as WC,NAME as WN,SOURCE as WS
 from refine_west_field_outer_apron import GROUP as AC,NAME as AN,SOURCE as AS
 allowed=set()
 def exact(group,names,source_key,source,parent=None,marker=None,obj_source=None):
  if not extra.intersection(names):return
  c=bpy.data.collections.get(group);assert c is not None and set(o.name for o in c.objects)==names and c.get(source_key)==source,('unrecognized later group',group)
  for name in names:
   o=s.objects.get(name);assert o is not None and c.objects.get(name)==o and o.type=='MESH' and o.parent==parent and not o.hide_render and not o.hide_viewport and o.visible_get(),('later mesh identity',name)
   if marker:assert o.get(marker)==True,name
   if obj_source:assert o.get(obj_source)==source,name
  allowed.update(names)
 exact(WC,{WN},'实景依据',WS,obj_source='依据')
 exact(AC,{AN},'实景',AS)
 if bpy.data.collections.get('B095 · 东正面南翼十五护栏窗'):
  from refine_grandstand_south_front_cages import GROUP as SC,NAMES as SN,SOURCE as SS,MARK as SM
  root=s.objects.get('B095 · 未标名建筑 · w1046049776')
  if extra.intersection(SN):
   assert root and root.get('档案编号')=='B095' and root.get('地图ID')=='w1046049776'
  exact(SC,SN,'证据',SS,parent=root,marker=SM)
 assert extra<=allowed,('unexpected new meshes in original protected selection',sorted(extra-allowed))

def ray(s,u,v,z=4.2):return s.ray_cast(bpy.context.view_layer.depsgraph,world(u,v,z),Vector((0,0,-1)),distance=z+.12)
def nm(h):return h[4].name if h[0] else None

def solid(c,name,vs,fs,mat):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();o=bpy.data.objects.new(name,m);c.objects.link(o);m.materials.append(mat);return o

def simple(name,rgb,rough=.6):
 m=bpy.data.materials.new(PREFIX+name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;return m

def painted():
 m=simple('蓝橡胶与白场线',(.055,.24,.48),.88);nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
 uv=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],sep.inputs[0])
 def mathn(op,a,b=0,label=''):
  q=n.new('ShaderNodeMath');q.operation=op;q.label=label
  for i,p in enumerate((a,b)):
   if isinstance(p,(float,int)):q.inputs[i].default_value=p
   else:l.new(p,q.inputs[i])
  return q.outputs[0]
 A=lambda a,b:mathn('ADD',a,b);S=lambda a,b:mathn('SUBTRACT',a,b);M=lambda a,b:mathn('MULTIPLY',a,b);ABS=lambda a:mathn('ABSOLUTE',a);LT=lambda a,b:mathn('LESS_THAN',a,b);GT=lambda a,b:mathn('GREATER_THAN',a,b);MAX=lambda a,b:mathn('MAXIMUM',a,b)
 near=lambda a,b,t=.038:LT(ABS(S(a,b)),t)
 x=S(mathn('FLOORED_MODULO',A(sep.outputs['X'],PITCH/2),PITCH),PITCH/2);y=sep.outputs['Y'];ax=ABS(x);ay=ABS(y)
 inside=M(LT(ax,L+.055),LT(ay,W+.055));outside_edge=MAX(near(ax,L),near(ay,W));center=near(x,0)
 r=mathn('SQRT',A(M(x,x),M(y,y)));circle=near(r,1.8)
 lane_x=GT(ax,8.2);lane=MAX(M(near(ay,2.45),lane_x),M(near(ax,8.2),LT(ay,2.46)))
 d=S(ax,8.2);fr=mathn('SQRT',A(M(d,d),M(y,y)));free=M(near(fr,1.8),LT(ax,8.22))
 q=S(ax,12.425);three_r=mathn('SQRT',A(M(q,q),M(y,y)));arc=M(near(three_r,6.75),LT(ax,12.45));# Court corners extend the arc to each baseline.
 straight=M(near(ay,6.75),GT(ax,12.425));three=MAX(arc,straight)
 line=M(inside,MAX(MAX(MAX(outside_edge,center),circle),MAX(MAX(lane,free),three)))
 # All white paint takes maximum mask, so exact joints cannot overlap or flicker.
 color=n.new('ShaderNodeMixRGB');color.blend_type='MIX';l.new(line,color.inputs[0]);color.inputs[1].default_value=(.055,.24,.48,1);color.inputs[2].default_value=(.81,.85,.86,1);l.new(color.outputs[0],bs.inputs['Base Color']);m['局部坐标']=f'3个中心间距{PITCH}m；线宽0.076m，材料表达不做多余面片；未复刻未读清中心图形。';return m

def add_box(vs,fs,uc,vc,zc,a,b,h):
 i=len(vs);vs.extend(world(uc+du,vc+dv,zc+dz)for dz in(-h/2,h/2) for du,dv in((-a/2,-b/2),(a/2,-b/2),(a/2,b/2),(-a/2,b/2)));fs.extend(tuple(i+k for k in q)for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def add_tube(vs,fs,points,r=.06,n=12):
 pts=[world(*p) for p in points];i=len(vs)
 for j,p in enumerate(pts):
  t=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();a=t.cross(Vector((0,1,0))).normalized()
  if a.length<.5:a=t.cross(Vector((0,0,1))).normalized()
  b=t.cross(a).normalized()
  vs.extend(p+r*(a*math.cos(2*math.pi*k/n)+b*math.sin(2*math.pi*k/n))for k in range(n))
 for j in range(len(pts)-1):
  for k in range(n):fs.append(tuple(i+t for t in (j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)))
 fs.extend([tuple(i+k for k in reversed(range(n))),tuple(i+(len(pts)-1)*n+k for k in range(n))])

def hoop(c,idx,centre,s,blue,glass,frame,ring):
 # Back-to-back blue stanchions, curved top arm and simple white framed boards.
 base=centre+s*15.1;board=centre+s*12.72
 v,f=[],[];add_tube(v,f,[(base,0,TOP-.008),(base,0,2.46),(base-s*.08,0,2.73),(base-s*.27,0,2.97),(base-s*.60,0,3.12),(board,0,3.12)],.092,16)
 add_tube(v,f,[(base-s*.61,0,3.10),(board+s*.12,0,3.79),(board,0,3.79)],.035,9)
 o=solid(c,PREFIX+f'蓝色弯架 {idx}',v,f,blue);o['支柱坐标']=(base,0)
 v,f=[],[];add_box(v,f,board,0,3.55,.055,1.80,1.05);solid(c,PREFIX+f'篮板 {idx}',v,f,glass)
 v,f=[],[]
 for yy in (-.906,.906):add_box(v,f,board,yy,3.55,.07,.043,1.09)
 for z in (3.015,4.085):add_box(v,f,board,0,z,.07,1.85,.043)
 # White inner target rectangle on the playing side.
 for yy in (-.295,.295):add_box(v,f,board-s*.037,yy,3.31,.015,.035,.43)
 for z in (3.095,3.525):add_box(v,f,board-s*.037,0,z,.015,.62,.035)
 solid(c,PREFIX+f'白边框 {idx}',v,f,frame)
 v,f=[],[];n,m=28,8;cx=board-s*.27;z=3.105
 for i in range(n):
  a=2*math.pi*i/n
  for j in range(m):
   b=2*math.pi*j/m;r=.225+.010*math.cos(b);v.append(world(cx+r*math.cos(a),r*math.sin(a),z+.010*math.sin(b)))
 for i in range(n):
  for j in range(m):f.append((i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j))
 add_tube(v,f,[(board-s*.027,0,z),(cx+s*.218,0,z)],.018,8);solid(c,PREFIX+f'篮圈 {idx}',v,f,ring)

def apply(scene=None):
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None
 old=protected(s);assert GROUND in old and TRACK in old and len(old)>20
 # Floor on actual naked ground; preserve old green spaces, roads, fencing, track.
 n=0
 for i in range(math.ceil((U1-U0)/1.0)+1):
  u=U0+(U1-U0)*i/math.ceil((U1-U0)/1.0)
  for j in range(math.ceil((V1-V0)/1.0)+1):
   v=V0+(V1-V0)*j/math.ceil((V1-V0)/1.0);h=ray(s,u,v,1.75)
   assert nm(h)==GROUND and abs(h[1].z+.02)<.006,(u,v,tuple(world(u,v,0)),nm(h),h[1].z if h[0] else None);n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原实体签名']=json.dumps(old,sort_keys=True,ensure_ascii=False);c['旧地支撑']=n;c['实见球场']=3;c['场长与宽 m']=(2*L,2*W);c['面积㎡']=(U1-U0)*(V1-V0)
 vs=[world(u,v,z)for z in(BOT,TOP)for u,v in((U0,V0),(U1,V0),(U1,V1),(U0,V1))];fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7));o=solid(c,FLOOR,vs,fs,painted());uv=o.data.uv_layers.new(name='米制场地坐标')
 for p in o.data.polygons:
  for i in p.loop_indices:uv.data[i].uv=local(o.data.vertices[o.data.loops[i].vertex_index].co)
 o['依据']='2026-11-07校方74周年原照蓝色场面；12718、41468、49999同位三期旧标线布局；仅视觉估配。'
 blue=simple('球架蓝钢',(.025,.17,.34),.42);glass=simple('浅蓝灰篮板',(.46,.64,.73),.26);frame=simple('篮板白边',(.83,.86,.87),.55);ring=simple('篮圈暖暗色',(.42,.11,.035),.52)
 for i in range(3):
  for j,sign in enumerate((-1,1)):hoop(c,2*i+j+1,i*PITCH,sign,blue,glass,frame,ring)
 bpy.context.view_layer.update();return check(s)

def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];current=protected(s);recorded=json.loads(c['原实体签名']);assert_protected(s,current,recorded);assert len(c.objects)==25
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),(o.name,'open');bm.free()
 cnt=0
 for i in range(3):
  for j in range(15):
   u=i*PITCH-L+.12+(2*L-.24)*j/14
   for k in range(7):
    v=-W+.12+(2*W-.24)*k/6
    h=ray(s,u,v,1.5);assert nm(h)==FLOOR and abs(h[1].z-TOP)<.004,(u,v,nm(h));cnt+=1
  for j,sgn in enumerate((-1,1)):
   b=i*PITCH+sgn*15.1;idx=2*i+j+1;start=world(b,-.4,1.2);direction=(world(b,.4,1.2)-start).normalized();h=s.ray_cast(bpy.context.view_layer.depsgraph,start,direction,distance=.8);assert nm(h)==PREFIX+f'蓝色弯架 {idx}' and abs((h[1]-start).length-.308)<.015,(b,nm(h));cnt+=1
   board=i*PITCH+sgn*12.72;p=world(board-sgn*2,0,3.55);d=(world(board,0,3.55)-p).normalized();h=s.ray_cast(bpy.context.view_layer.depsgraph,p,d,distance=3.)
   assert nm(h) in (PREFIX+f'篮板 {idx}',PREFIX+f'白边框 {idx}'),(idx,nm(h));cnt+=1
 print('West north blue basketball courts:',cnt,'new court and hoop probes,',c['旧地支撑'],'prior ground supports,',len(recorded),'protected prior meshes; area',round(c['面积㎡'],2));return cnt
