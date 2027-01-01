"""B014 rear courtyard: two actual vertical dual-unit columns, no guessed units."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_rear_awnings104 import A,B,U,N,UP,L,PITCH,AXES,ROWS,pt,old as old_rear
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学14凹庭后墙 · 两列实景双外机2025';TAG='学14后墙2025实见双机'
MASK='学14后墙三处误设机 · 可逆显示遮罩'
SOURCE='https://www.cugb.edu.cn/u/cms/www/202503/26182105smc3.jpg'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820823/imgs/mobile_b.jpg'
THIRD='https://www.cugb.edu.cn/u/cms/www/202603/24085558081v.jpg'
WALL='庭院墙体 · 暖红砖薄壳';GLASS='庭内离散矩形墙窗 · 玻璃';SAT='S2B_50TMK_20260923_0_L2A'
OLDPREFIX='庭面可见外机 · 布点估设 · '
OLDNAMES={OLDPREFIX+k:n for k,n in (('象牙白壳体',3),('暗色圆扇后腔',3),('风扇面板横栅',42),('锚固斜架',6),('外露回路线示意',6))}
NAMES=tuple('学14后墙2025 · '+k for k in('十六台白壳','十六圆风扇面','外机横栅','双支架'))
# Directly preserve existing modeled window axes, locate new equipment only
# in the two real brick gaps observed in 2023/2025/2026.
CENTERS=((AXES[0]+AXES[1])/2,(AXES[2]+AXES[3])/2)
OFF=(-.33,.25)
MISPLACED=((17.981,6.680),(21.076,12.500),(24.171,3.770))
def local(q):
 q=q-A;return q.dot(U),q.dot(N),q.z
def components(o):
 adj=[set()for v in o.data.vertices]
 for e in o.data.edges:
  a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 left=set(range(len(adj)))
 while left:
  a=left.pop();todo=[a];part=[a]
  while todo:
   for j in adj[todo.pop()]&left:left.remove(j);todo.append(j);part.append(j)
  yield part
def selections(scene):
 old_rear(scene);out={}
 for name,num in OLDNAMES.items():
  o=scene.objects[name];p=[local(o.matrix_world@v.co)for v in o.data.vertices];ids=set();count=0
  for c in components(o):
   q=[p[i]for i in c];lo=[min(v[i]for v in q)for i in range(3)];hi=[max(v[i]for v in q)for i in range(3)]
   if any(lo[0]>s-.370 and hi[0]<s+.505 and lo[2]>z-.425 and hi[2]<z+.255 for s,z in MISPLACED)and lo[1]>.10 and hi[1]<.615:
    ids.update(c);count+=1
  fp={p.index for p in o.data.polygons if all(v in ids for v in p.vertices)}
  assert count==num and fp and all(not any(v in ids for v in p.vertices)or p.index in fp for p in o.data.polygons),(name,count,num)
  out[name]=(ids,fp,count)
 return out
def faces(me,polys):
 return sorted((tuple(sorted(tuple(round(x,6)for x in me.vertices[v].co)for v in p.vertices)),p.material_index)for p in polys)
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in q)for q in f)
 def box(self,s0,s1,d0,d1,z0,z1):
  self.add([pt(s,d,z)for z in(z0,z1)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1))],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 def disc(self,s,z,r,d0,d1,n=32):
  v=[pt(s+r*math.cos(i*math.tau/n),d,z+r*math.sin(i*math.tau/n))for d in(d0,d1)for i in range(n)]
  self.add(v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)])
 def emit(self,c,n,m):
  me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o[TAG]=True;o['依据']=SOURCE+' ; '+PANO+' ; '+THIRD
def geometry():
 units,holes,slats,brackets=[Mesh()for _ in NAMES]
 for s in CENTERS:
  for row in ROWS:
   for off in OFF:
    z=row+off
    units.box(s-.355,s+.355,.185,.515,z-.23,z+.23)
    holes.disc(s-.045,z,.178,.514,.531)
    for i in range(11):
     h=-.15+i*.03;w=math.sqrt(.165**2-h*h);slats.box(s-.045-w,s-.045+w,.531,.546,z+h-.007,z+h+.007)
    for dx in(-.25,.25):
     brackets.box(s+dx-.023,s+dx+.023,.0895,.510,z-.275,z-.229)
 return units,holes,slats,brackets
def pre(scene):
 old_rear(scene);dg=bpy.context.evaluated_depsgraph_get();w=tree(scene.objects[WALL],dg);g=tree(scene.objects[GLASS],dg);n=0
 for s in CENTERS:
  for row in ROWS:
   for off in OFF:
    z=row+off
    for dx in(-.25,.25):
     p=w.ray_cast(pt(s+dx,.75,z-.25),-N,1)[0];assert p is not None and abs(local(p)[1]-.09)<.002
     assert g.ray_cast(pt(s+dx,.75,z),-N,1)[0]is None;n+=2
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);data=selections(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE+' ; '+PANO+' ; '+THIRD;c['范围']='只移除显示三处被实见照片否定的旧窗前单机估设（可逆），保留旧原数据；两列四层竖双机十六台，尺寸按旧窗间实墙估配，不猜额外机及隐蔽线路。'
 for n,(sel,fp,count)in data.items():
  o=scene.objects[n];assert not o.vertex_groups.get(MASK)and not o.modifiers
  g=o.vertex_groups.new(name=MASK);g.add(sorted(sel),1.0,'REPLACE');m=o.modifiers.new(MASK,'MASK');m.vertex_group=g.name;m.invert_vertex_group=True;m.show_viewport=m.show_render=True
 mats=[scene.objects[OLDPREFIX+n].data.materials[0]for n in('象牙白壳体','暗色圆扇后腔','风扇面板横栅','锚固斜架')]
 for p,n,m in zip(geometry(),NAMES,mats):p.emit(c,n,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n=pre(scene);data=selections(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 dg=bpy.context.evaluated_depsgraph_get();pieces=removed=remain=0
 for name,(sel,fp,count)in data.items():
  o=scene.objects[name];g=o.vertex_groups[MASK];m=o.modifiers[MASK]
  assert len(o.modifiers)==1 and m.type=='MASK'and m.invert_vertex_group and m.show_viewport and m.show_render and m.vertex_group==g.name
  assert {v.index for v in o.data.vertices if any(a.group==g.index and a.weight>.5 for a in v.groups)}==sel
  e=o.evaluated_get(dg).data
  assert len(e.vertices)==len(o.data.vertices)-len(sel)and len(e.polygons)==len(o.data.polygons)-len(fp)
  assert faces(e,e.polygons)==faces(o.data,[p for p in o.data.polygons if p.index not in fp]),name
  pieces+=count;removed+=len(fp);remain+=len(e.polygons)
 parts=geometry();obs=[scene.objects[k]for k in NAMES];ts=[]
 for o,q in zip(obs,parts):
  assert o.get(TAG)and o.visible_get()and len(o.data.vertices)==len(q.v)and all((o.matrix_world@v.co-p).length<.0001 for v,p in zip(o.data.vertices,q.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();ts.append(tree(o,dg))
 rays=0;g=tree(scene.objects[GLASS],dg);w=tree(scene.objects[WALL],dg)
 for s in CENTERS:
  for row in ROWS:
   for off in OFF:
    z=row+off
    for i,dx,d in((0,.19,.515),(1,-.045,.531),(2,-.045,.546)):
     h=ts[i].ray_cast(pt(s+dx,.8,z),-N,1)[0];assert h is not None and abs(local(h)[1]-d)<.001;rays+=1
    for dx in(-.25,.25):
     h=ts[3].ray_cast(pt(s+dx,.8,z-.25),-N,1)[0];assert h is not None and abs(local(h)[1]-.51)<.0002
     h=w.ray_cast(pt(s+dx,.8,z-.25),-N,1)[0];assert h is not None and abs(local(h)[1]-.09)<.002;rays+=2
    for d in(-.10,.10):
     h,p,_,_,o,_=scene.ray_cast(dg,pt(s+d,.8,z),-N,distance=1);assert h and o in obs[:3];rays+=1
   for k in(-1,1):
    q=s+k*PITCH/2;h=g.ray_cast(pt(q,.75,row),-N,1)[0];assert h is not None
    assert all(t.ray_cast(pt(q,.75,row),-N,1)[0]is None for t in ts);rays+=1
 # Old misplaced single centres now expose actual original window glass or
 # frame, not a new unit; no adjacent old component gets masked.
 exposed=0
 for s,z in MISPLACED:
  for h0 in(z+.16,z+.20):
   assert all(tree(scene.objects[name],dg).ray_cast(pt(s,.7,h0),-N,1)[0]is None for name in data)
   h,p,_,_,o,_=scene.ray_cast(dg,pt(s,.7,h0),-N,distance=1);assert h and o not in obs and o.name not in data;exposed+=1
 refs=contacts=zero=0
 bounds=[([min(q[k]for q in p.v)for k in range(3)],[max(q[k]for q in p.v)for k in range(3)])for p in parts]
 for o in scene.objects:
  if o in obs or o.type!='MESH'or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,(lo,hi)in enumerate(bounds):
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   ov=ts[i].overlap(tree(o,dg))
   if o.name==WALL and i==3:
    assert ov and abs(min(local(q)[1]for q in parts[i].v)-.0895)<1e-5;contacts+=1
   else:assert not ov,(NAMES[i],o.name,len(ov));zero+=1
 assert contacts==1
 mods=[scene.objects[k].modifiers[MASK]for k in data]
 try:
  for m in mods:m.show_viewport=False
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();restored=0
  for name in data:
   o=scene.objects[name];e=o.evaluated_get(dg).data
   assert len(e.vertices)==len(o.data.vertices)and faces(e,e.polygons)==faces(o.data,o.data.polygons);restored+=len(e.polygons)
 finally:
  for m in mods:m.show_viewport=True
  bpy.context.view_layer.update()
 return {'new_meshes':4,'verified_vertical_pair_columns':2,'new_units':16,'masked_old_single_units':3,'masked_components':pieces,'masked_old_faces':removed,'unchanged_evaluated_old_faces':remain,'restorable_old_faces':restored,'wall_support_rays':n,'new_entity_and_old_glass_rays':rays,'old_wrong_units_absent_rays':exposed,'physical_zero':zero,'exact_wall_mount_contacts':contacts,'reference_pairs':refs}
