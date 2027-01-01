"""B008 west facade: documented continuous grey-paved walkway, without conjectural rocks or trees."""
import bpy,bmesh,hashlib,math,json
from mathutils import Vector
COL='教3外西墙 · 实景连续灰砖步道'
NAME='教3外西墙 · 连续灰砖及浅石缘'
GROUND='OSM 校园地表'
A=Vector((436.571,150.182,0));Q=Vector((436.039,176.537,0))
V=(Q-A).normalized();N=Vector((0,0,1)).cross(V)
L=(Q-A).length
U0=.02;U1=L-.02;D0=.40;D1=3.10;CW=.16
ANCHORS=(GROUND,'自然分枝树干','分段绿篱（非逐株定位）','教3西 · 通长深色石基','教3西 · 整面暖砖外皮','教3西 · 暗灰落水明管','南正立面（全景019） · 低位深灰台基')
def xyz(u,d,z):return A+V*u+N*d+Vector((0,0,z))
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co)for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def anchors(s):
 o,=[o for o in s.objects if o.get('档案编号')=='B008'];return tuple(sorted(set(ANCHORS+(o.name,)+tuple(o.name for o in s.objects if o.type=='MESH' and o.get('B008西端窗墙实景')))))
def factor(u):return min(1,max(0,(u-U0)/.40),max(0,(U1-u)/.40))
def top(u,d):
 rise=max(0,min(1,(d-(D1-CW))/.015))
 return .025+(.085+.025*rise)*factor(u)
def sample(s):
 for i in range(240):
  u=U0+(U1-U0)*(i+.5)/240
  for j in range(10):yield u,D0+(D1-D0)*(j+.5)/10
def ray(s,dg,u,d):
 h,p,_,_,o,_=s.ray_cast(dg,xyz(u,d,.8),Vector((0,0,-1)),distance=.99);assert h,(u,d);return o.name,p.z
def material():
 m=bpy.data.materials.new('教3外西道 · 灰砖错缝');m.diffuse_color=(.38,.40,.39,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Roughness'].default_value=.87
 t=n.new('ShaderNodeTexBrick');t.offset=.5;t.inputs['Scale'].default_value=1.;t.inputs['Brick Width'].default_value=.22;t.inputs['Row Height'].default_value=.11;t.inputs['Mortar Size'].default_value=.002
 t.inputs['Color1'].default_value=(.38,.40,.39,1);t.inputs['Color2'].default_value=(.43,.445,.43,1);t.inputs['Mortar'].default_value=(.24,.255,.245,1)
 g=n.new('ShaderNodeNewGeometry');l.new(g.outputs['Position'],t.inputs['Vector']);l.new(t.outputs['Color'],b.inputs['Base Color'])
 k=bpy.data.materials.new('教3外西道 · 浅石缘');k.diffuse_color=(.53,.54,.50,1);k.roughness=.91
 return m,k
def build(s,c):
 rr=sorted(set([U0,U0+.4,U1-.4,U1]+[U0+(U1-U0)*i/267 for i in range(1,267)]));dd=(D0,D1-CW,D1-CW+.015,D1);vs=[];fs=[];ids=[]
 for u in rr:
  vs.extend(tuple(xyz(u,d,-.021))for d in dd);vs.extend(tuple(xyz(u,d,top(u,d)))for d in dd)
 def face(q,m=0):fs.append(q);ids.append(m)
 for j in range(len(rr)-1):
  a=8*j;b=a+8
  for i in range(3):
   face((a+i,b+i,b+i+1,a+i+1));face((a+i+4,a+i+5,b+i+5),int(i>0));face((a+i+4,b+i+5,b+i+4),int(i>0))
  face((a,a+4,b+4,b));face((a+3,b+3,b+7,a+7),1)
 for a,rev in ((0,False),((len(rr)-1)*8,True)):
  for i in range(3):
   q=(a+i,a+i+1,a+i+5,a+i+4);face(tuple(reversed(q))if rev else q,int(i>0))
 me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],fs);me.update();assert not me.validate()
 for m in material():me.materials.append(m)
 for p,k in zip(me.polygons,ids):p.material_index=k
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o['依据']='2022竣工209133、独立2023 015/b 与017/b；只补外西墙紧邻可辨连续灰砖，未知外草坪、题刻石及地图坪不做。';return o
def apply(s):
 assert not bpy.data.collections.get(COL)
 keys=anchors(s);old={n:sig(s.objects[n])for n in keys};dg=bpy.context.evaluated_depsgraph_get();count=0
 for u,d in sample(s):
  n,z=ray(s,dg,u,d);assert n==GROUND and abs(z+.02)<.001,(u,d,n,z);count+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);build(s,c)
 c['原签名JSON']=json.dumps(old,ensure_ascii=False,sort_keys=True)
 c['原对象数量']=len(old);c['原裸地探点']=count
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];o=c.objects[NAME];assert len(c.objects)==1
 ks=anchors(s);assert len(ks)==c['原对象数量']
 old=json.loads(c['原签名JSON']);assert set(ks)==set(old)
 for n in ks:assert sig(s.objects[n])==old[n],n
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;vol=bm.calc_volume(signed=True);bm.free()
 dg=bpy.context.evaluated_depsgraph_get();count=curb=negative=0
 for u,d in sample(s):
  n,z=ray(s,dg,u,d);assert n==NAME and abs(z-top(u,d))<.0015,(u,d,n,z);count+=1
 for i in range(70):
  u=U0+.45+(U1-U0-.9)*(i+.5)/70
  for d in (D1-CW-.025,D1-.025):
   n,z=ray(s,dg,u,d);assert n==NAME and abs(z-top(u,d))<.0015,(u,d,n,z);curb+=1
  for d in (D0-.045,D1+.045):
   n,z=ray(s,dg,u,d);assert n==GROUND and abs(z+.02)<.001,(u,d,n,z);negative+=1
 for u in (U0-.055,U1+.055):
  for d in (.6,1.0,1.7,2.5,3.0):
   n,z=ray(s,dg,u,d);assert n==GROUND and abs(z+.02)<.001,(u,d,n,z);negative+=1
 return {'closed_meshes':1,'paved_m2':round((U1-U0)*(D1-D0),3),'length_m':round(U1-U0,3),'width_m':round(D1-D0,3),'volume_m3':round(vol,4),'old_signatures':len(ks),'before_ground':c['原裸地探点'],'new_surface_points':count,'curb_points':curb,'outside_ground_controls':negative}
