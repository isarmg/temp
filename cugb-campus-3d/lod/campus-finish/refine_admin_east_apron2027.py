"""Conservative, photographed B018 east courtyard continuation, preserving all old geometry."""
import bpy,bmesh,hashlib,json,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
COL='B018政楼东院 · 实景连续灰石续缘'
NAME='政楼东院 · 原灰石院坪向东续面'
ROOT='B018 · 综合办公楼 · w299166714'
PAVE='政楼 · 东 · 花岗岩拼地';JOINT='政楼 · 东 · 院坪灰缝'
LIB='B016 · 中国地质图书馆 · w244249227';STAIR='B016西 · 短踏步'
GROUND='OSM 校园地表';ROAD='residential · w437731463'
Y0,Y1,X1=165.,194.,221.35
Z=.067;BOT=-.028
SRC='校方2023全景003/r、004/l、004/b及005/l交叉确认综合办公楼与图书馆间连续灰石院地；只补原灰石边外保守裸地，不猜车位、绿地最终边界或标线。'
def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def limits(s):
 root,j,p,lib,st=[s.objects[n]for n in (ROOT,JOINT,PAVE,LIB,STAIR)]
 assert root.get('档案编号')=='B018' and root.get('地图ID')=='w299166714' and j.parent==root and p.parent==root
 assert lib.get('档案编号')=='B016' and st.parent==lib and len(st.data.vertices)==24
 assert len(j.data.vertices)==8 and len(p.data.vertices)==7344 and len(p.data.polygons)==5508
 world=[j.matrix_world@v.co for v in j.data.vertices]; assert abs(max(q.z for q in world)-.052)<.0001
 a,b=sorted([v for v in world if v.z>.05 and v.x>218],key=lambda q:q.y);assert abs(a.x-219.07913)<.002 and abs(b.x-218.38113)<.002
 def edge(y):return a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)+.006
 return edge
def top(y): return Z # matches the existing stone top, not original grout recess
def cast(s,d,x,y):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,.20)),Vector((0,0,-1)),distance=.32)
 return (o.name,p.z) if h else None
def probes(edge):
 for j in range(232):
  y=Y0+(Y1-Y0)*(j+.5)/232;a=edge(y)
  for k in range(12):yield a+(X1-a)*(k+.5)/12,y
def bv(o,d=None):
 o=o.evaluated_get(d)if d else o
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False) if o.data.polygons else None
def overlap(s,d,new):
 tree=bv(new);count=0
 def near(p):return not(min(q.x for q in p)>X1 or max(q.x for q in p)<218.3 or min(q.y for q in p)>Y1 or max(q.y for q in p)<Y0 or min(q.z for q in p)>Z or max(q.z for q in p)<BOT)
 for old in s.objects:
  if old.type!='MESH' or old==new or old.name==GROUND or old.hide_viewport or old.hide_render or old.hide_get():continue
  if old.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(old);continue
  if not near([old.matrix_world@Vector(q)for q in old.bound_box]):continue
  t=bv(old,d)
  if t:assert not tree.overlap(t),(new.name,old.name);count+=1
 for i in d.object_instances:
  if not i.is_instance or i.object.type!='MESH':continue
  o=i.object
  if not near([i.matrix_world@Vector(q)for q in o.bound_box])or not o.data.polygons:continue
  t=BVHTree.FromPolygons([i.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
  assert not tree.overlap(t),(new.name,o.name,'instance');count+=1
 return count
def material(old):
 # Copy original world-space stone noise, and retain it as the colour source.
 # Overlay only the visually observed ordinary narrow slab joints on new material.
 m=old.copy();m.name='政楼东院 · 原暖灰石与连续米制灰缝'
 n=m.node_tree.nodes;l=m.node_tree.links
 bs=n.get('Principled BSDF');orig=bs.inputs['Base Color'].links[0].from_socket
 uv=n.new('ShaderNodeTexCoord');br=n.new('ShaderNodeTexBrick');br.offset=0.;br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=1.15;br.inputs['Row Height'].default_value=.79;br.inputs['Mortar Size'].default_value=.004;br.inputs['Mortar Smooth'].default_value=.0005
 l.new(uv.outputs['UV'],br.inputs['Vector'])
 mix=n.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.25,.25,.225,1);l.new(br.outputs['Fac'],mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 return m
def apply(s):
 assert COL not in bpy.data.collections
 edge=limits(s);d=bpy.context.evaluated_depsgraph_get();q=list(probes(edge))
 for x,y in q:
  p=cast(s,d,x,y);assert p and p[0]==GROUND and abs(p[1]+.02)<.0001,(x,y,p)
 names={ROOT,LIB,ROAD,GROUND,'自然分枝树干','分段绿篱（非逐株定位）'}
 names|={o.name for o in s.objects if o.type=='MESH' and o.parent in (s.objects[ROOT],s.objects[LIB])}
 old={n:sig(s.objects[n])for n in names}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧裸底']=len(q)
 v=[];f=[];N=290
 for i in range(N+1):
  y=Y0+(Y1-Y0)*i/N;a=edge(y);assert X1-a>2.5
  assert all(inside(Vector((x,y,Z)))for x in (a,X1))
  v.extend([(a,y,BOT),(X1,y,BOT),(X1,y,Z),(a,y,Z)])
  if i:
   j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
 f.extend([(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)])
 me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 uv=me.uv_layers.new(name='连续米制石板')
 for p in me.polygons:
  for i in p.loop_indices:
   q=me.vertices[me.loops[i].vertex_index].co;uv.data[i].uv=(q.y-Y0,q.x-X1)
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o.data.materials.append(material(s.objects[PAVE].data.materials[0]))
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];assert len(c.objects)==1 and c['实景']==SRC;o=c.objects[NAME];assert o.type=='MESH' and not o.hide_render and not o.library and len(o.data.uv_layers)==1
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 edge=limits(s);d=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 count=overlap(s,d,o);q=list(probes(edge));assert len(q)==c['旧裸底']
 for x,y in q:
  h=cast(s,d,x,y);assert h and h[0]==NAME and abs(h[1]-Z)<.0005,(x,y,h)
 seam=0
 for j in range(58):
  y=Y0+(Y1-Y0)*(j+.5)/58;a=edge(y)
  for x,names in ((a-.04,(PAVE,JOINT)),(a+.04,(NAME,)),(X1-.04,(NAME,)),(X1+.04,(GROUND,))):
   h=cast(s,d,x,y);assert h and h[0]in names,(x,y,h,names);seam+=1
 r={'area_m2':(Y1-Y0)*(X1-(edge(Y0)+edge(Y1))/2),'old_support':len(q),'new_surface':len(q),'seam_rays':seam,'old_signatures':len(json.loads(c['旧签名'])),'nearby_bvh_or_instance':count}
 print(r,flush=True);return r
