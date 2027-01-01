"""Observed B030 east-edge short spur, three same-location aerial epochs; no invented door."""
import bpy,bmesh,hashlib,math,json
from mathutils import Vector
COL='新生代广场 · 西缘短支径实景'
NAME='新生代广场西支径 · 连续浅石铺面'
TURF='新生代广场 · 原边界草皮';ROAD='新生代广场 · 连续曲径';GROUND='OSM 校园地表';HEDGE='分段绿篱（非逐株定位）';TREE='自然分枝树干'
X0,X1=-75.02,-70.42
Y0,Y1=273.03,274.03
BOTTOM=-.036

def sig(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(r) for r in o.matrix_world)).encode());h.update(str((len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def protected(s):
 p={o.name:sig(o) for o in s.objects if o.type=='MESH' and (o.name.startswith('B030实景 · ') or o.name in (TURF,ROAD,GROUND,HEDGE,TREE))}
 for o in s.objects:
  if o.type!='MESH' or not any(k in o.name for k in ('树干','自然分叉','乔木','树冠')):continue
  q=[o.matrix_world@Vector(v)for v in o.bound_box];x=[v.x for v in q];y=[v.y for v in q];z=[v.z for v in q]
  if max(x)>=X0-2 and min(x)<=X1+2 and max(y)>=Y0-2 and min(y)<=Y1+2 and min(z)<3.5:p[o.name]=sig(o)
 return p

def instances(s):
 a=[]
 for i in bpy.context.evaluated_depsgraph_get().object_instances:
  if i.is_instance and i.parent and i.parent.name==HEDGE:
   p=i.matrix_world.translation
   if X0-2<=p.x<=X1+2 and Y0-3<=p.y<=Y1+3:a.append(tuple(round(v,6)for r in i.matrix_world for v in r))
 return sorted(a)
def ray(s,x,y,z=1.76):return s.ray_cast(bpy.context.view_layer.depsgraph,Vector((x,y,z)),Vector((0,0,-1)),distance=2.)
def nm(h):return h[4].name if h[0] else None
def z_at(x):return .005+.049*min(1.,max(0.,(x-X0)/1.1))
def material():
 m=bpy.data.materials.new(NAME);m.diffuse_color=(.58,.56,.51,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(.58,.56,.51,1);p.inputs['Roughness'].default_value=.91
 uv=n.new('ShaderNodeTexCoord');b=n.new('ShaderNodeTexNoise');b.inputs['Scale'].default_value=45.;b.inputs['Detail'].default_value=2.;l.new(uv.outputs['UV'],b.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.50,.48,.44,1);r.color_ramp.elements[1].color=(.65,.63,.59,1);l.new(b.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],p.inputs['Base Color']);return m

def apply(scene=None):
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None
 safe=protected(s);assert {TURF,ROAD,GROUND,HEDGE,TREE}.issubset(safe) and len(safe)>30
 ins=instances(s);assert len(ins)>=3,ins
 n=0
 for i in range(161):
  x=X0+(X1-X0)*i/160
  for j in range(11):
   y=Y0+(Y1-Y0)*j/10;h=ray(s,x,y)
   assert nm(h) in (TURF,GROUND),(x,y,nm(h),h[1].z if h[0] else None)
   assert abs(h[1].z-(.024 if nm(h)==TURF else -.02))<.005,(x,y,h[1].z)
   # Where the ground is grass, top must not disappear beneath original turf.
   assert z_at(x)>h[1].z-.001,(x,y,z_at(x),h[1].z);n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原几何']=json.dumps(safe,ensure_ascii=False,sort_keys=True);c['原实况绿篱']=json.dumps(ins);c['原地支撑']=n;c['实见长度 m']=X1-X0;c['名义宽 m']=1.
 xs=(X0,X0+1.1,X1);vs=[];fs=[]
 for x in xs:vs.extend(((x,Y0,BOTTOM),(x,Y1,BOTTOM),(x,Y1,z_at(x)),(x,Y0,z_at(x))))
 for i in range(2):
  for j in range(4):fs.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
 fs.extend([tuple(reversed(range(4))),tuple(range(8,12))]);m=bpy.data.meshes.new(NAME);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(material());uv=m.uv_layers.new(name='米制浅石')
 for p in m.polygons:
  for q in p.loop_indices:
   v=m.vertices[m.loops[q].vertex_index].co;uv.data[q].uv=(v.x,v.y)
 o['依据']='Esri Wayback 12718、41468、49999（同位三期）；B030实际东边界、原草皮和原有绿篱缺口；不推断铺面精确质地或对应出入口。';bpy.context.view_layer.update();return check(s)

def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];o=s.objects[NAME];assert protected(s)==json.loads(c['原几何']);assert instances(s)==[tuple(q)for q in json.loads(c['原实况绿篱'])]
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.30;bm.free()
 n=0
 for i in range(81):
  x=X0+.014+(X1-X0-.028)*i/80
  for j in range(7):
   y=Y0+.014+(Y1-Y0-.028)*j/6;h=ray(s,x,y);assert nm(h)==NAME and abs(h[1].z-z_at(x))<.006,(x,y,nm(h),h[1].z if h[0] else None);n+=1
  for y in (Y0-.08,Y1+.08):
   h=ray(s,x,y);assert nm(h)!=NAME,(x,y,nm(h));n+=1
 for x in (X0-.05,X1+.05):
  for y in (Y0+.15,(Y0+Y1)/2,Y1-.15):
   assert nm(ray(s,x,y))!=NAME;n+=1
 print('XINSHENGDAI west spur',n,'new and boundary probes',c['原地支撑'],'true prior ground probes',len(protected(s)),'prior meshes',len(instances(s)),'unchanged evaluated hedge instances');return n
