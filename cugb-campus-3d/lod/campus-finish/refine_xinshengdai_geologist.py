"""Existing Beijing CUGB geologist statue: photo-registered campus-scale solid sculpture."""
import bpy,bmesh,math,hashlib,struct,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_xinshengdai_paths import FLOOR,check as old_path_check
from refine_xinshengdai_fossilwood import check as old_fossil_check
from refine_xinshengdai_east_rock import check as old_rock_check
COL='新生代广场 · 地质工作者实见石像'
PREFIX='新生代地质工作者 · '
GROUND='新生代广场 · 原边界草皮'
TREE='自然分枝树干'; HEDGE='分段绿篱（非逐株定位）'
LEAF='原位乔木 063 · 中脊折叶'
HIGH_LEAF_PROBES={(18,15),(18,16)}
MIN_HIGH_HIT=3.30
MIN_STATUE_VERTICAL_GAP=.05
X,Y=-48.47,246.28
YAW=math.radians(72); C,S=math.cos(YAW),math.sin(YAW);Z=.024
NAMES=('低灰白整石基座','不对称双层岩石支撑','连贯衣身与人物体量','左手所持矿石','右手下垂地质锤')

def world(x,y,z):return Vector((X+C*x-S*y,Y+S*x+C*y,Z+z))
def signature(o):
 h=hashlib.sha256(str((tuple(tuple(r) for r in o.matrix_world),len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
 return h.hexdigest()
def preserved(s):
 return {o.name:signature(o) for o in s.objects if o.type=='MESH' and ((o.name.startswith('新生代') and not o.name.startswith(PREFIX)) or o.name in (TREE,HEDGE,LEAF,'OSM 校园地表'))}
def world_bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def evaluated_leaf(s,d):
 # The full campus contains this independently retained foliage mesh.
 o=s.objects.get(LEAF)
 if o is None:return None,None
 e=o.evaluated_get(d);vs=[e.matrix_world@v.co for v in e.data.vertices]
 assert vs and min(v.z for v in vs)>=Z+2.39+MIN_STATUE_VERTICAL_GAP,(LEAF,'leaf below sculpture envelope')
 return BVHTree.FromPolygons(vs,[tuple(p.vertices)for p in e.data.polygons]),min(v.z for v in vs)
def high_leaf_ground(s,d,p,i,j):
 h=s.ray_cast(d,p,Vector((0,0,-1)),distance=3.55)
 if h[0] and h[4].name==LEAF:
  # Known high canopy only at the two recorded border-grid points, not a generic exemption.
  assert (i,j) in HIGH_LEAF_PROBES and h[1].z>=MIN_HIGH_HIT,(i,j,h[4].name,h[1].z)
  q=h[1]+Vector((0,0,-.0005))
  second=s.ray_cast(d,q,Vector((0,0,-1)),distance=q.z-(Z-.05))
  assert second[0] and second[4].name==GROUND and abs(second[1].z-Z)<.0001,(i,j,second[4].name if second[0] else None)
  return True
 assert h[0] and h[4].name==GROUND,(i,j,h[4].name if h[0] else None)
 return False
def hedge(s):
 d=bpy.context.evaluated_depsgraph_get();o=s.objects[HEDGE];vs=[];fs=[];ms=[]
 for i in d.object_instances:
  if not i.is_instance or not i.parent or i.parent.original!=o:continue
  p=i.matrix_world.translation
  if abs(p.x-X)>5 or abs(p.y-Y)>5:continue
  k=len(vs);vs.extend(i.matrix_world@v.co for v in i.object.data.vertices);fs.extend(tuple(k+j for j in poly.vertices) for poly in i.object.data.polygons);ms.append(tuple(round(x,8) for row in i.matrix_world for x in row))
 assert len(ms)>=4 and len(vs)>100
 return BVHTree.FromPolygons(vs,fs),hashlib.sha256(str(sorted(ms)).encode()).hexdigest()
def material():
 m=bpy.data.materials.new(PREFIX+'浅灰白颗粒岩石');m.diffuse_color=(.64,.65,.62,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.91
 geo=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=47;t.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],t.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.38,.40,.39,1);r.color_ramp.elements[1].color=(.76,.77,.73,1);l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs['Color'],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.004;b.inputs['Strength'].default_value=.3;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);return m
class Solid:
 def __init__(self):self.v=[];self.f=[]
 def rings(self,rings):
  k=len(self.v);n=len(rings[0]);self.v.extend(world(*v) for ring in rings for v in ring);self.f.append(tuple(k+j for j in reversed(range(n))))
  for i in range(len(rings)-1):
   a=k+i*n;self.f.extend((a+j,a+(j+1)%n,a+n+(j+1)%n,a+n+j) for j in range(n))
  a=k+(len(rings)-1)*n;self.f.append(tuple(a+j for j in range(n)))
 def loft(self,rows,n=24,fold=.025,corner=2):
  q=[]
  for k,(z,x,y,rx,ry) in enumerate(rows):
   v=[]
   for i in range(n):
    a=math.tau*i/n;c=math.cos(a);s=math.sin(a);j=1+fold*math.sin(5*a+k*.8);v.append((x+rx*j*math.copysign(abs(c)**(2/corner),c),y+ry*j*math.copysign(abs(s)**(2/corner),s),z))
   q.append(v)
  self.rings(q)
 def sweep(self,rows,n=18):
  q=[];ps=[Vector(r[:3]) for r in rows]
  for k,(p,row) in enumerate(zip(ps,rows)):
   d=(ps[min(k+1,len(ps)-1)]-ps[max(0,k-1)]).normalized();a=d.cross(Vector((0,1,0))).normalized()
   if a.length<.1:a=d.cross(Vector((1,0,0))).normalized()
   b=d.cross(a).normalized();rx,ry=row[3:];q.append([tuple(p+a*(rx*math.cos(math.tau*i/n))+b*(ry*math.sin(math.tau*i/n))) for i in range(n)])
  self.rings(q)
 def finish(self,c,name,m,smooth=False):
  mesh=bpy.data.meshes.new(PREFIX+name);mesh.from_pydata(self.v,[],self.f);mesh.update();o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o)
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free();mesh.materials.append(m)
  if smooth:
   for p in mesh.polygons:p.use_smooth=True
  return o

def apply(scene):
 assert not bpy.data.collections.get(COL);s=scene;c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原对象']=json.dumps(preserved(s),sort_keys=True,ensure_ascii=False);hb,hs=hedge(s);c['绿篱实例']=hs
 d=bpy.context.evaluated_depsgraph_get();gb=world_bvh(s.objects[GROUND]);tb=world_bvh(s.objects[TREE]);pb=world_bvh(s.objects[FLOOR]);pre=0; high=[];leaf,leaf_min=evaluated_leaf(s,d)
 for i in range(19):
  for j in range(17):
   p=world(-.50+i/18.,-.42+j*.84/16,3.5);g=gb.ray_cast(p,Vector((0,0,-1)),4)[0];assert g and abs(g.z-Z)<.0001
   for b in (hb,tb,pb):assert b.ray_cast(p,Vector((0,0,-1)),3.55)[0] is None,(i,j,'original obstruction')
   if high_leaf_ground(s,d,p,i,j):high.append([i,j])
   pre+=1
 c['原投影净空']=pre;c['高位原乔木投影']=json.dumps(high);c['高位叶片原最低标高']=leaf_min if leaf_min is not None else -1;m=material()
 base=Solid();base.loft([(-.008,0,0,.42,.34),(.015,0,0,.44,.36),(.18,0,0,.44,.36),(.22,0,0,.418,.334)],n=28,fold=0,corner=7);base.finish(c,NAMES[0],m)
 rock=Solid();rock.loft([(.213,0,0,.38,.29),(.25,-.01,.01,.37,.29),(.30,.005,.01,.35,.27),(.34,.01,.008,.33,.25)],n=20,fold=.07,corner=3.2)
 rock.loft([(.327,-.15,-.10,.20,.19),(.38,-.15,-.12,.19,.17),(.48,-.15,-.12,.175,.16),(.52,-.15,-.12,.145,.14)],n=18,fold=.075,corner=3);rock.finish(c,NAMES[1],m)
 b=Solid()
 # Raised right shoe and bent right knee; other leg more straight. Local front is -Y.
 b.loft([(.503,-.155,-.16,.082,.132),(.53,-.155,-.16,.086,.138),(.57,-.155,-.14,.078,.12),(.605,-.155,-.085,.062,.075)],corner=3.2)
 b.loft([(.324,.15,.025,.082,.133),(.35,.15,.022,.088,.139),(.397,.15,.048,.078,.11),(.425,.15,.105,.061,.068)],corner=3.2)
 b.loft([(.58,-.15,-.075,.073,.075),(.67,-.15,-.072,.08,.083),(.80,-.17,-.12,.095,.10),(.93,-.15,-.10,.103,.111),(1.06,-.13,-.042,.112,.12),(1.16,-.112,.02,.12,.124),(1.30,-.106,.025,.12,.118)],fold=.043)
 b.loft([(.40,.15,.09,.071,.075),(.54,.15,.085,.075,.083),(.70,.15,.07,.079,.092),(.83,.14,.057,.086,.098),(1.0,.125,.040,.103,.113),(1.16,.105,.027,.114,.122),(1.30,.10,.025,.12,.118)],fold=.043)
 b.loft([(1.09,0,.035,.218,.143),(1.14,0,.04,.238,.153),(1.27,0,.034,.224,.155),(1.43,0,.035,.227,.148),(1.58,.008,.029,.235,.156),(1.73,.006,.020,.255,.157),(1.84,.005,.020,.248,.148),(1.91,.006,.018,.180,.113),(1.95,.006,.01,.099,.079)],fold=.026,n=32)
 # Right sleeve hangs down with hand holding short hammer; left elbow bent to inspect stone.
 b.sweep([(-.225,.025,1.79,.101,.105),(-.29,.008,1.63,.089,.095),(-.302,-.020,1.45,.078,.082),(-.315,-.050,1.30,.063,.067),(-.315,-.09,1.19,.053,.058),(-.315,-.109,1.10,.043,.047)])
 b.sweep([(.228,.016,1.79,.101,.104),(.291,-.008,1.64,.087,.091),(.318,-.035,1.48,.075,.081),(.329,-.091,1.52,.066,.071),(.324,-.184,1.63,.063,.065),(.313,-.258,1.76,.047,.053),(.312,-.285,1.80,.045,.049)])
 b.loft([(1.88,.006,.012,.077,.069),(1.98,.018,-.002,.077,.069),(2.02,.02,-.017,.071,.06)],n=20)
 # Head faces mildly toward raised rock. Coarse stone portrait volume, no invented facial likeness.
 b.loft([(2.00,.018,-.035,.070,.065),(2.045,.025,-.044,.089,.078),(2.10,.025,-.039,.101,.088),(2.17,.025,-.025,.108,.099),(2.25,.016,-.012,.105,.091),(2.32,.009,-.004,.092,.081),(2.37,.006,.0,.068,.060),(2.39,.005,.002,.034,.030)],n=32,fold=.014)
 # Conservative nose silhouette and collar/lapels, all part of a single carved mass.
 b.sweep([(.025,-.082,2.17,.039,.025),(.030,-.124,2.135,.028,.023),(.031,-.132,2.12,.024,.022)])
 b.sweep([(-.095,-.085,1.90,.041,.035),(-.050,-.123,1.80,.031,.035),(-.035,-.130,1.64,.023,.024)])
 b.sweep([(.108,-.085,1.90,.041,.035),(.062,-.134,1.79,.032,.035),(.041,-.14,1.64,.022,.025)])
 body=b.finish(c,NAMES[2],m,True)
 # Unified remeshed stone, not disconnected balls. Keep source parametric in script.
 mod=body.modifiers.new('连贯石雕实体','REMESH');mod.mode='VOXEL';mod.voxel_size=.014;mod.use_smooth_shade=True
 bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());new=bpy.data.meshes.new_from_object(ev);old=body.data;body.modifiers.remove(mod);body.data=new;bpy.data.meshes.remove(old)
 bm=bmesh.new();bm.from_mesh(new);bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.22,use_axis_x=True,use_axis_y=True,use_axis_z=True);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(new);bm.free()
 if not new.materials:new.materials.append(m)
 sample=Solid();sample.loft([(1.76,.32,-.29,.046,.043),(1.81,.32,-.30,.067,.055),(1.865,.315,-.30,.057,.048),(1.89,.30,-.29,.035,.031)],n=9,fold=.08,corner=2.8);sample.finish(c,NAMES[3],m)
 ham=Solid();ham.sweep([(-.315,-.119,1.16,.019,.019),(-.33,-.135,1.09,.019,.019),(-.35,-.17,.96,.018,.018)],n=12);ham.sweep([(-.40,-.16,1.10,.033,.031),(-.337,-.137,1.10,.040,.036),(-.26,-.113,1.11,.03,.027)],n=8);ham.finish(c,NAMES[4],m)
 c['依据']='校方099/l全身，100/b侧面，2024国家地理北京校园地质工作者近照，2025校方活动远景。照片估配，非精确人脸与铭刻。'
 bpy.context.view_layer.update();return check(s)

def check(scene):
 s=scene;c=bpy.data.collections[COL];original=json.loads(c['原对象']);current=preserved(s)
 assert all(current.get(k)==v for k,v in original.items()),'preserved prior mesh missing or modified'
 extra=set(current)-set(original)
 hb,hs=hedge(s);assert hs==c['绿篱实例'];tb=world_bvh(s.objects[TREE]);pb=world_bvh(s.objects[FLOOR]);gb=world_bvh(s.objects[GROUND])
 assert set(o.name for o in c.objects)=={PREFIX+n for n in NAMES};objs=[s.objects[PREFIX+n] for n in NAMES];bvs=[world_bvh(o) for o in objs]
 if extra:
  # One later independently evidenced B030 west spur is outside this statue's
  # area. Preserve every recorded original signature and reject all other extras.
  from refine_xinshengdai_west_spur import COL as SPUR_COL,NAME as SPUR_NAME,X0,X1,Y0,Y1
  spurcol=bpy.data.collections.get(SPUR_COL);assert extra=={SPUR_NAME} and spurcol and {o.name for o in spurcol.objects}=={SPUR_NAME}
  sp=s.objects[SPUR_NAME];assert sp.type=='MESH' and not sp.hide_render and not sp.hide_viewport
  vertices=[sp.matrix_world@v.co for v in sp.data.vertices]
  assert all(X0-.005<=v.x<=X1+.005 and Y0-.005<=v.y<=Y1+.005 for v in vertices)
  assert min((v-Vector((X,Y,v.z))).length for v in vertices)>20
  sb=world_bvh(sp);assert all(not sb.overlap(b) for b in bvs),'west spur overlaps statue'

 leaf,leaf_min=evaluated_leaf(s,bpy.context.evaluated_depsgraph_get());recorded=json.loads(c['高位原乔木投影'])
 if leaf is not None:
  assert abs(leaf_min-c['高位叶片原最低标高'])<.00001
  top=max((o.matrix_world@v.co).z for o in objs for v in o.data.vertices)
  assert leaf_min-top>=MIN_STATUE_VERTICAL_GAP,(leaf_min,top)
  assert all(not leaf.overlap(b) for b in bvs),'original foliage and statue overlap'
  for i,j in recorded:
   assert high_leaf_ground(s,bpy.context.evaluated_depsgraph_get(),world(-.50+i/18.,-.42+j*.84/16,3.5),i,j)
  print('Retained exact leaf minimum',leaf_min,'statue maximum',top,'vertical gap',leaf_min-top,'high canopy and underlying ground',recorded,flush=True)
 else:assert recorded==[] and c['高位叶片原最低标高']==-1
 for o,b in zip(objs,bvs):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
  for q in (hb,tb,pb):assert not q.overlap(b),(o.name,'old collision')
 # Check source ground and complete evaluated hedge expanded footprint again.
 n=0;d=bpy.context.evaluated_depsgraph_get()
 for i in range(19):
  for j in range(17):
   p=world(-.50+i/18.,-.42+j*.84/16,3.5);assert gb.ray_cast(p,Vector((0,0,-1)),4)[0] is not None
   for b in (hb,tb,pb):assert b.ray_cast(p,Vector((0,0,-1)),3.55)[0] is None
   n+=1
 # Foot positions and base supporting overlaps, no floating parts.
 for x,y,h in ((-.155,-.12,.52),(.15,.06,.34)):
  p=world(x,y,3.5);g=bvs[1].ray_cast(p,Vector((0,0,-1)),4)[0];assert g and abs(g.z-(Z+h))<.04
  assert bvs[2].ray_cast(p,Vector((0,0,-1)),4)[0] is not None;n+=1
 assert bvs[0].overlap(bvs[1]) and bvs[1].overlap(bvs[2]) and bvs[2].overlap(bvs[3]) and bvs[2].overlap(bvs[4])
 print('Old path',old_path_check(s),'old fossil',old_fossil_check(s),'old rock',old_rock_check(s))
 print('Geologist statue',n,'actual support and evaluated hedge clearance probes',len(preserved(s)),'old objects unchanged; 4 physical joint overlaps');return n
