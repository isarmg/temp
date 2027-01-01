"""Small east soccer: native multi-date line registration, north goal visible net."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_courts import source_perimeter
from refine_east_small_field import BASE,COL as OLD_COL,site as old_site,within,GOAL,pos as old_pos
COL='东操场西侧 · 小场线门影像再配准'
MARK='东小足球实证再配准'
CENTER=(287.093,23.559);A=.032;W=19.82;L=39.80;Z=.15;LW=.115
P=L/2;H=2.03;D=.84;CAP=.30;ZH=Z+H;ZB=Z+.045;ZT=ZH-.13
WHITE='小足球场 · 磨白真实弧线';GOAL_MAT='小足球场 · 浅灰白框';NET='东小足球 · 北门浅色网绳'
SOURCE='Esri current/Wayback 34007 原生19/198505–506/431582多期白线相对拟合；校工会2021图106651、106653及体育学院2026图317676同位照片北门网。'
def pos(x,y,z=Z):
 c,s=math.cos(A),math.sin(A);return Vector((CENTER[0]+c*x-s*y,CENTER[1]+s*x+c*y,z))
def make_mesh(name,verts,faces,mat,col,kind):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.materials.append(mat);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);col.objects.link(o);o[MARK]=True;o['类别']=kind;return o
def strip(name,points,mat,c,closed=False):
 q=[Vector(p) for p in points]
 if closed and (q[0]-q[-1]).length<1e-5:q.pop()
 n=len(q);assert n>=2
 offsets=[]
 for i,p in enumerate(q):
  if i==0 and not closed:
   t=(q[1]-p).normalized();offsets.append(Vector((-t.y,t.x))*LW/2);continue
  if i==n-1 and not closed:
   t=(p-q[i-1]).normalized();offsets.append(Vector((-t.y,t.x))*LW/2);continue
  u=(p-q[(i-1)%n]).normalized();v=(q[(i+1)%n]-p).normalized();a=Vector((-u.y,u.x));b=Vector((-v.y,v.x));m=(a+b).normalized();offsets.append(m*(LW/2)/m.dot(a))
 vv=[pos(*(q0+i*off),z) for q0,off in zip(q,offsets) for i,z in ((-1,Z+.0008),(1,Z+.0008),(-1,Z+.004),(1,Z+.004))]
 fs=[]
 for j in range(n if closed else n-1):
  a4=j*4;b4=((j+1)%n)*4
  for a0,b0 in ((0,1),(1,3),(3,2),(2,0)):fs.append((a4+a0,b4+a0,b4+b0,a4+b0))
 if not closed:fs.extend(((0,1,3,2),(4*n-4,4*n-2,4*n-1,4*n-3)))
 return make_mesh(name,vv,fs,mat,c,'标线')
class Tubes:
 def __init__(self):self.v=[];self.f=[]
 def add(self,a,b,r,n=8):
  a,b=pos(*a),pos(*b);t=(b-a).normalized();u=t.cross(Vector((0,0,1)))
  if u.length<1e-6:u=t.cross(Vector((0,1,0)))
  u.normalize();w=t.cross(u);k=len(self.v)
  self.v.extend(a0+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w) for a0 in (a,b) for i in range(n))
  self.f.extend(tuple(k+j for j in f) for f in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 def path(self,v,r,n=8):
  for a,b in zip(v,v[1:]):
   if (Vector(a)-Vector(b)).length>1e-6:self.add(a,b,r,n)
 def finish(self,name,mat,c,kind):return make_mesh(name,self.v,self.f,mat,c,kind)
def rear(t):return (P+D+(CAP-D)*t, ZB+(ZT-ZB)*t)
def net_mat():
 m=bpy.data.materials.get(NET) or bpy.data.materials.new(NET);m.diffuse_color=(.78,.80,.75,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.82;return m
def sring(layers,key):
 q,=[x for x in layers['area_surfaces'] if x['key']==key];return q['polygon'][0]
def check_extent(scene,layers,objects):
 a=sring(layers,'w992619539');b=sring(layers,'w992619538');c=sring(layers,'w171762250')
 n=0
 for o in objects:
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   assert within(p.x,p.y,a) and not within(p.x,p.y,b) and not within(p.x,p.y,c),(o.name,p)
   n+=1
 return n
def apply_east_small_field_registration(scene,parent,layers):
 if bpy.data.collections.get(COL):return check_east_small_field_registration(scene,layers)
 from refine_east_small_field import check_east_small_field
 check_east_small_field(scene,layers)
 old=bpy.data.collections[OLD_COL];assert len(old.objects)==17 and all(not o.hide_render and not o.hide_viewport for o in old.objects)
 c=bpy.data.collections.new(COL);parent.children.link(c);c['证据']=SOURCE;c['范围']='同场原白线实际宽长与两端白框重新定位；仅北端明确实景网及外侧斜轮廓。原场面、周边、围栏排除区域不改。'
 white=bpy.data.materials[WHITE];goal=bpy.data.materials[GOAL_MAT];net=net_mat()
 a,b=W/2,L/2
 strip('小场配准 · 四边白线',[(-a,-b),(a,-b),(a,b),(-a,b)],white,c,True)
 strip('小场配准 · 中线',[(-a,0),(a,0)],white,c)
 strip('小场配准 · 中央圆',[(3.1*math.cos(i*math.tau/96),3.1*math.sin(i*math.tau/96)) for i in range(96)],white,c,True)
 for side,label in ((-1,'南'),(1,'北')):
  r=6.25;q0=[(-GOAL/2-r*math.cos(i*math.pi/96),side*(b-r*math.sin(i*math.pi/96))) for i in range(49)]
  q1=[(GOAL/2+r*math.cos(i*math.pi/96),side*(b-r*math.sin(i*math.pi/96))) for i in range(48,-1,-1)]
  strip('小场配准 · '+label+'弧线',q0+q1,white,c)
  def tube(name,p,q):
   t=Tubes();t.add(p,q,.043,12);t.finish('小场配准 · '+label+name,goal,c,'白框')
  for s,key in ((-1,'左'),(1,'右')):
   x=s*GOAL/2
   tube(key+'立柱',(x,side*b,Z),(x,side*b,ZH))
   tube(key+'后脚',(x,side*b,ZB),(x,side*(b+D),ZB))
  tube('横梁',(-GOAL/2,side*b,ZH),(GOAL/2,side*b,ZH))
  tube('后横边',(-GOAL/2,side*(b+D),ZB),(GOAL/2,side*(b+D),ZB))
 # North only. Side outline is directly visible in photo, no mechanical claim.
 for s,key in ((-1,'左'),(1,'右')):
  x=s*GOAL/2;t=Tubes();t.path([(x,P,ZH),(x,P+CAP,ZT),(x,P+D,ZB)],.032,12)
  t.finish('小场配准 · 北'+key+'斜外轮廓',goal,c,'北端斜轮廓')
 # Open-front net. The nominal cells and depth conform to retained frame,
 # not surveyed knot pitches. Slightly bowed middle cords approximate visible slack.
 nx,nz=24,16;r=.006
 def back(x,t):
  y,z=rear(t);return (x,y+.045*math.sin(math.pi*t)*math.cos(math.pi*x/GOAL),z)
 t=Tubes()
 for i in range(nx+1):
  x=-GOAL/2+GOAL*i/nx;t.path([back(x,j/nz) for j in range(nz+1)],r)
 for j in range(nz+1):t.path([back(-GOAL/2+GOAL*i/nx,j/nz) for i in range(nx+1)],r)
 t.finish('小场配准 · 北门斜背网',net,c,'北端网')
 # roof panel from front crossbar to upper rear line
 t=Tubes()
 for i in range(nx+1):
  x=-GOAL/2+GOAL*i/nx;t.add((x,P,ZH),(x,P+CAP,ZT),r)
 for j in range(1,3):
  a=j/3;t.add((-GOAL/2,P+a*CAP,ZH+a*(ZT-ZH)),(GOAL/2,P+a*CAP,ZH+a*(ZT-ZH)),r)
 t.finish('小场配准 · 北门浅顶网',net,c,'北端网')
 for s,key in ((-1,'左'),(1,'右')):
  x=s*GOAL/2;t=Tubes()
  # lateral net has open goal face; side depth transitions with height.
  for j in range(nz+1):
   a=j/nz;y,z=rear(a);z0=ZB+(ZH-ZB)*a;t.add((x,P,z0),(x,y,z),r)
  for i in range(1,7):
   u=i/7;t.path([(x,P+(rear(j/nz)[0]-P)*u,(ZB+(ZH-ZB)*j/nz)*(1-u)+rear(j/nz)[1]*u) for j in range(nz+1)],r)
  t.finish('小场配准 · 北门'+key+'侧网',net,c,'北端网')
 check_extent(scene,layers,c.objects)
 for o in old.objects:o.hide_render=o.hide_viewport=True
 bpy.context.view_layer.update()
 return check_east_small_field_registration(scene,layers)
def check_east_small_field_registration(scene,layers):
 c=bpy.data.collections[COL];old=bpy.data.collections[OLD_COL];assert len(c.objects)==23 and len(old.objects)==17
 assert all(o.hide_render and o.hide_viewport for o in old.objects)
 assert len([o for o in c.objects if o['类别']=='标线'])==5
 assert len([o for o in c.objects if o['类别']=='白框'])==12
 assert len([o for o in c.objects if o['类别']=='北端网'])==4
 for o in c.objects:
  assert o.type=='MESH' and o[MARK] and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 pts=check_extent(scene,layers,c.objects);src=scene.objects[BASE];ring=source_perimeter(src)
 for o in c.objects:
  assert all(within(*(o.matrix_world@v.co)[:2],ring) for v in o.data.vertices)
 dep=bpy.context.evaluated_depsgraph_get();support=0;mark=0;archive=0
 for x,y in ((0,0),(-W/2,8),(W/2,-8),(2,L/2),(-2,-L/2),(3.1,0),(0,L/2-6.25),(0,-L/2+6.25)):
  h,p,_,_,o,_=scene.ray_cast(dep,pos(x,y,.8),Vector((0,0,-1)),distance=.8)
  assert h and o.get(MARK) and o['类别']=='标线' and abs(p.z-(Z+.004))<.001,(x,y,o.name if h else None);mark+=1
 for x,y in ((-W/2+.5,-18),(-W/2+.5,18),(W/2-.5,-18),(W/2-.5,18),(1,17),(-1,-17)):
  h,p,_,_,o,_=scene.ray_cast(dep,pos(x,y,.8),Vector((0,0,-1)),distance=.8)
  assert h and o==src and abs(p.z-Z)<.001,(x,y,o.name if h else None);support+=1
 for y in (-12,-6,6,12):
  h,p,_,_,o,_=scene.ray_cast(dep,old_pos(24.1/2,y,.8),Vector((0,0,-1)),distance=.8)
  assert h and o==src,(y,o.name if h else None);archive+=1
 # Scene first-hit checks for north open mouth then actual net at known cord.
 # .5 height cord center at x=0 meets sloping rear panel, not a fabricated front plane.
 t=.5;_,zz=rear(t);direction=(pos(0,P+1,zz)-pos(0,P-.5,zz)).normalized()
 h,p,_,_,o,_=scene.ray_cast(dep,pos(0,P-.5,zz),direction,distance=2.)
 assert h and o.get(MARK) and o.name.startswith('小场配准 · 北门斜背网')
 assert (p-pos(*back_point(t))).length<.02
 # Neighbor hole sample: cannot hit front mesh or rear net between crossings.
 hh,pp,_,_,oo,_=scene.ray_cast(dep,pos(.0625,P-.15,zz+.5*(ZT-ZB)/16),direction,distance=.65)
 assert not hh or not oo.get(MARK),(oo.name if hh else None)
 return {'active_editable_closed_meshes':23,'old_17_meshes_archived_unchanged':17,'actual_mark_length_m':L,'actual_mark_width_m':W,'actual_marked_area_m2':round(W*L,3),'in_scope_not_neighbor_vertex_probes':pts,'actual_mark_scene_hits':mark,'grass_scene_hits':support,'old_east_line_now_grass_hits':archive,'north_back_net_scene_hit':1,'north_goal_mouth_open_probe':1}
def back_point(t):
 y,z=rear(t);return 0,y+.045*math.sin(math.pi*t),z
