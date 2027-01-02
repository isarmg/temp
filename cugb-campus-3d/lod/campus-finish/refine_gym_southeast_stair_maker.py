"""B005 actual southeast maker stair along south end; old perpendicular stair reversible."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP='B005 · 东南彩阶 | 实景南墙贴梯'
PREFIX='B005 · 实景东南彩阶 · '
TAG='B005 actual southeast maker stair'
MASK='东南彩阶 · 遮示意低窗'
LEGACY=tuple('B005 · '+k for k in ('彩阶平台','彩阶背板','彩阶上层入口','东南彩阶','东南彩阶扶手','东南彩阶立杆'))+tuple('B005 · 彩阶色带'+(f'.{j:03d}'if j else '')for j in range(15))
WINDOWS=('B005 · 南翼窗带 · 示意','B005 · 南翼铝梃 · 示意')
SRC='校方创客站10221974/69255118 f正对彩阶、r同站东长幕墙方向；独立2012、2020、2021东侧外景均见南端阶；2022校方篮球馆东南出口。模型拟合，非测绘'
TOE=-.46;GRAY=3;N=24;STEP=.275;RISE=3.61;RUN=TOE+N*STEP;END=RUN+1.42
INNER=.24;OUTER=2.83;W0=.28;W1=3.07;LAND_END=END+.23
BASE=-.06
MAT={'石阶':(.50,.49,.47),'台面':(.53,.54,.52),'围护银灰':(.48,.50,.51),'门侧暗面':(.12,.15,.15),'金属':(.67,.70,.70),'面板分缝':(.26,.28,.29)}
COLORS=('399a9a','49a7a6','65b4b7','87c1ca','9ac3ce','9dc8d0','bac7bd','d3cfac','d9d7b8','a3cbd1','70b6c9','cfb9b7','dfaeb2','c4b2cf','a4a0d1','90b6d4','79c1da','8bc4c7','a5cba5','c7d48b','d6dac6')
def frame(scene):
 r,=[o for o in scene.objects if o.get('档案编号')=='B005' and o.get('地图ID')=='w171762248']
 p=[r.matrix_world@v.co for v in r.data.vertices];z=min(v.z for v in p)
 ring=sorted((v for v in p if abs(v.z-z)<.005),key=lambda v:v.y)[:2]
 w,A=sorted(ring,key=lambda v:v.x);U=(w-A).normalized();V=Vector((-U.y,U.x,0))
 assert (w-A).length>120 and U.x<-.99 and V.y<-.99
 def pt(s,d,h):return A+U*s+V*d+Vector((0,0,h))
 return r,pt,U,V
def material(k):
 name=PREFIX+k;m=bpy.data.materials.get(name)
 if m:return m
 rgb=MAT[k] if k in MAT else tuple(int(k[i:i+2],16)/255 for i in (0,2,4))
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.39 if k=='金属' else .78
 if k=='金属':p.inputs['Metallic'].default_value=.73
 return m
class Meshes:
 def __init__(self,pt):self.pt=pt;self.parts={}
 def emit_geom(self,k,v,f,mat=None):
  a,b,c=self.parts.setdefault(k,([],[],[]));off=len(a);a.extend(v);b.extend(tuple(off+i for i in q)for q in f);c.extend([mat or k]*len(f))
 def prism(self,k,profile,d0,d1,mat=None):
  assert d0<d1;L=len(profile);v=[self.pt(s,d,z)for d in (d0,d1)for s,z in profile]
  f=[tuple(range(L)),tuple(range(L,2*L)[::-1])]
  f.extend((i,(i+1)%L,(i+1)%L+L,i+L)for i in range(L));self.emit_geom(k,v,f,mat)
 def box(self,k,s0,s1,d0,d1,z0,z1,mat=None):
  assert s0<s1 and z0<z1;self.prism(k,[(s0,z0),(s1,z0),(s1,z1),(s0,z1)],d0,d1,mat)
 def tube(self,k,a,b,r,mat='金属',segments=12):
  a,b=self.pt(*a),self.pt(*b);axis=(b-a).normalized();t=axis.cross(Vector((0,0,1)))
  if t.length<.001:t=axis.cross(Vector((0,1,0)))
  t.normalize();w=axis.cross(t)
  v=[p+r*(math.cos(i*math.tau/segments)*t+math.sin(i*math.tau/segments)*w)for p in (a,b)for i in range(segments)]
  f=[tuple(range(segments)),tuple(range(segments,2*segments)[::-1])]
  f.extend((i,(i+1)%segments,(i+1)%segments+segments,i+segments)for i in range(segments))
  self.emit_geom(k,v,f,mat)
 def steps(self,k,i0,i1,d0,d1):
  s0=TOE+STEP*i0;s1=TOE+STEP*i1
  profile=[(s0,BASE),(s1,BASE),(s1,i1*RISE/N)]
  for i in range(i1-1,i0-1,-1):
   s=TOE+i*STEP;profile.append((s,(i+1)*RISE/N))
   if i>i0:profile.append((s,i*RISE/N))
  self.prism(k,profile,d0,d1,'石阶')
 def emit(self,col,r):
  for k,(v,f,keys)in self.parts.items():
   name=PREFIX+k;me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
   unique=list(dict.fromkeys(keys));idx={a:i for i,a in enumerate(unique)}
   for a in unique:me.materials.append(material(a))
   for q,a in zip(me.polygons,keys):q.material_index=idx[a]
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
   o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o[TAG]=True;o['依据']=SRC
def window_selection(scene,o):
 r,pt,U,V=frame(scene);A=pt(0,0,0);verts=[o.matrix_world@v.co-A for v in o.data.vertices]
 assert len(verts)==352
 sel=set()
 for i in range(0,len(verts),8):
  group=verts[i:i+8];s=sum(v.dot(U)for v in group)/8;z=sum(v.z for v in group)/8
  if 1.0<s<6.0 and 2.0<z<3.0:sel.update(range(i,i+8))
 assert len(sel)==8,(o.name,len(sel))
 return sel
def set_active(scene,enabled):
 c=scene.collection.children[GROUP]
 for n in LEGACY:
  o=scene.objects[n];o.hide_viewport=enabled;o.hide_render=enabled
 for n in WINDOWS:
  m=scene.objects[n].modifiers[MASK];m.show_viewport=enabled;m.show_render=enabled
 c.hide_viewport=not enabled;c.hide_render=not enabled;bpy.context.view_layer.update()
def apply(scene):
 r,pt,U,V=frame(scene);assert not scene.collection.children.get(GROUP)
 for n in LEGACY:
  o=scene.objects[n];assert o.parent==r and not o.hide_viewport and not o.hide_render
 for n in WINDOWS:
  o=scene.objects[n];assert not o.modifiers.get(MASK) and not o.vertex_groups.get(MASK)
  ids=window_selection(scene,o);g=o.vertex_groups.new(name=MASK);g.add(sorted(ids),1.,'REPLACE')
  m=o.modifiers.new(MASK,'MASK');m.vertex_group=g.name;m.invert_vertex_group=True
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SRC;c['范围']='仅原体育馆东南短梯及浅侧入口可见末端；实际沿南墙向西，原东侧错向梯可逆遮蔽；旧下窗仅首跨一组示意窗和铝梃遮蔽。'
 p=Meshes(pt)
 p.box('入口近端石坪',TOE-1.34,TOE,W0-.08,W1+.08,BASE,-.006,'台面')
 p.steps('三道宽灰石阶',0,GRAY,W0,W1)
 p.steps('彩阶主体',GRAY,N,INNER,OUTER)
 for j,col in enumerate(COLORS,GRAY):
  s=TOE+j*STEP;z=j*RISE/N
  p.box('可见彩色立面',s-.008,s+.006,INNER+.045,OUTER-.045,z+.006,z+RISE/N-.013,col)
 p.box('上部平台',RUN,LAND_END,INNER,OUTER,BASE,RISE,'台面')
 p.box('平台内侧连接条',RUN,LAND_END,-.008,INNER,RISE-.18,RISE,'台面')
 # A narrow projecting gray return is visible in the head view, not a
 # surveyed full stair tower. Keep the rest of the south wall and roof.
 p.box('上端浅灰回墙面',END,LAND_END,INNER,OUTER,RISE,7.26,'围护银灰')
 for z in (4.93,6.13):
  p.box('回墙分板',END-.007,END,INNER+.02,OUTER-.02,z-.008,z+.008,'面板分缝')
 # The dark side return is visible behind the last rise; no claimed door
 # opening or internal access. Only an outward-facing shallow panel.
 p.box('平台内侧暗面',RUN+.22,END-.16,-.015,.12,RISE,RISE+2.05,'门侧暗面')
 for d in (INNER+.07,OUTER-.07):
  s0=TOE+STEP*GRAY-.09;z0=GRAY*RISE/N
  p.tube('双侧不锈钢扶手',(s0,d,z0+.91),(RUN-.045,d,RISE+.91),.034)
  p.tube('双侧不锈钢扶手',(RUN-.045,d,RISE+.91),(END-.19,d,RISE+.91),.034)
  p.tube('密排金属竖杆',(s0,d,z0),(s0,d,z0+.91),.022)
  for j in range(GRAY,N):
   s=TOE+STEP*(j+.48);z=(j+1)*RISE/N
   zt=z0+.91+(RISE-z0)*(s-s0)/(RUN-.045-s0)
   p.tube('密排金属竖杆',(s,d,z),(s,d,zt),.018)
  for s in (RUN+.20,RUN+.70,END-.20):p.tube('密排金属竖杆',(s,d,RISE),(s,d,RISE+.91),.018)
 p.emit(c,r);set_active(scene,True);return check(scene)
def bvh(o,evaluated=False):
 if evaluated:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def check(scene):
 r,pt,U,V=frame(scene);c=scene.collection.children[GROUP];assert not c.hide_render and not c.hide_viewport
 obs={o.name[len(PREFIX):]:o for o in c.objects};keys={'入口近端石坪','三道宽灰石阶','彩阶主体','可见彩色立面','上部平台','平台内侧连接条','上端浅灰回墙面','回墙分板','平台内侧暗面','双侧不锈钢扶手','密排金属竖杆'};assert set(obs)==keys
 for o in obs.values():
  assert o.parent==r and o.get(TAG) and not o.hide_viewport and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  for v in o.data.vertices:
   q=o.matrix_world@v.co
   assert q.y-.030*q.x-26.18>0,q
 assert all(scene.objects[n].hide_render and scene.objects[n].hide_viewport for n in LEGACY)
 for n in WINDOWS:
  o=scene.objects[n];m=o.modifiers[MASK];assert m.invert_vertex_group and m.show_viewport and m.show_render
  assert len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)==len(o.data.polygons)-6
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();down=Vector((0,0,-1));phys=0;clear=0
 def hit(p,d,dist):return scene.ray_cast(dg,p,d,distance=dist)
 for j in range(N):
  s=TOE+(j+.52)*STEP;z=(j+1)*RISE/N;key='三道宽灰石阶'if j<GRAY else '彩阶主体'
  for d in (.47,.89,1.32,1.76,2.21,2.56):
   ok,q,n,_,o,_=hit(pt(s,d,z+.11),down,.22)
   assert ok and o==obs[key] and n.z>.99 and abs(q.z-pt(s,d,z).z)<.001,(j,d,o.name if o else None);phys+=1
  for d in (.83,2.23):
   ok,*_=hit(pt(s,d,z+.73),U,.16)
   assert not ok,(j,d);clear+=1
 for s in (RUN+.14,RUN+.54,RUN+1.05):
  for d in (.52,1.16,1.94,2.55):
   ok,q,n,_,o,_=hit(pt(s,d,RISE+.12),down,.25)
   assert ok and o==obs['上部平台'] and abs(q.z-pt(s,d,RISE).z)<.001,(s,d,o.name if o else None);phys+=1
 for j in range(GRAY,N):
  s=TOE+j*STEP;z=(j+.45)*RISE/N
  q,*_=bvh(obs['可见彩色立面']).ray_cast(pt(s-.04,1.45,z),U,.08)
  assert q and abs((q-pt(s-.008,1.45,z)).dot(U))<.001;phys+=1
 for d in (.49,1.42,2.58):
  for z in (4.01,5.33,6.65):
   q,*_=bvh(obs['上端浅灰回墙面']).ray_cast(pt(END-.1,d,z),U,.2)
   assert q and abs((q-pt(END,d,z)).dot(U))<.001;phys+=1
 for s in (TOE-1.15,TOE-.61):
  for d in (.45,1.2,2.52):
   ok,q,n,_,o,_=hit(pt(s,d,.12),down,.3);assert ok and o==obs['入口近端石坪'];phys+=1
 return {'editable_meshes':len(obs),'legacy_stair_objects':len(LEGACY),'masked_template_components':2,'physical_and_mesh_rays':phys,'clear_lane_rays':clear,'model_clear_width_m':round(OUTER-INNER-.14-.068,3),'model_rise_m':RISE,'ascent_world_deg':round(math.degrees(math.atan2(U.x,U.y))%360,3),'scope_inside':True}
