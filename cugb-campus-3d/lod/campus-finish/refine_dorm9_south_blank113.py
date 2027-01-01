"""Correct the visible blank B024 southwest first window axis without deleting original mesh."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_south_plaque113 import check as plaque_check
GROUP='B024 · 学9南墙113 · 西端首跨空砖校正'
MASK='学9南墙113实见首跨 · 可恢复窗件遮罩'
ROOT='B024 · 学9楼 · w312370921'
OLD='31 · 学9楼 · 主路所见南长墙'
SOURCE='校方113/6664805 b、115/6664803 b独立机位；仅清楚可辨学9南墙西首窗轴空砖，原牌与梁柱不动'
A=Vector((51.05,129.634,0));B=Vector((111.681,131.362,0));U=(B-A).normalized();Z=Vector((0,0,1));N=U.cross(Z)
SHAPES={'离散旧窗 · 阴口':4,'离散旧窗 · 玻璃':4,'离散旧窗 · 米灰立框':12,'离散旧窗 · 米灰横框':12,'下翻旧窗台':4,'一层外窗直栏':9,'一层外窗交叉细格':64,'一层外窗横栏':3}
def pt(s,d,z):return A+U*s+N*d+Z*z
def prior(scene):
 r=scene.objects[ROOT];assert (r.get('档案编号'),r.get('地图ID'))==('B024','w312370921')
 for a in(A,B):assert min((Vector((v.x,v.y,0))-a).length for v in [r.matrix_world@q.co for q in r.data.vertices])<.003
 c=bpy.data.collections[OLD];assert all(n in c.all_objects for n in SHAPES)
 wall=scene.objects['南面微凸暖砖'];assert wall.parent==r
 return r,wall
def components(o):
 links=[set()for v in o.data.vertices]
 for e in o.data.edges:
  a,b=e.vertices;links[a].add(b);links[b].add(a)
 left=set(range(len(links)))
 while left:
  a=left.pop();todo=[a];comp=[a]
  while todo:
   for j in links[todo.pop()]&left:left.remove(j);comp.append(j);todo.append(j)
  yield comp
def selections(scene):
 prior(scene);out={}
 for name,wanted in SHAPES.items():
  o=scene.objects[name];pts=[o.matrix_world@v.co-A for v in o.data.vertices];sel=set();count=0
  for comp in components(o):
   v=[pts[i]for i in comp];s=[p.dot(U)for p in v];d=[p.dot(N)for p in v];z=[p.z for p in v]
   if min(s)>1.98 and max(s)<4.05 and min(d)>.045 and max(d)<.36 and min(z)>1.40 and max(z)<11.57:
    sel.update(comp);count+=1
  fp={p.index for p in o.data.polygons if all(v in sel for v in p.vertices)}
  assert count==wanted and fp and all(not any(v in sel for v in p.vertices)or p.index in fp for p in o.data.polygons),(name,count)
  out[name]=(sel,fp,count)
 return out
def bvh(o,dg=None):
 b=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([b.matrix_world@v.co for v in b.data.vertices],[tuple(p.vertices)for p in b.data.polygons])
def faces(mesh,polys):
 return sorted((tuple(sorted(tuple(round(x,6)for x in mesh.vertices[v].co)for v in p.vertices)),p.material_index)for p in polys)
def apply(scene):
 assert not bpy.data.collections.get(GROUP)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['限制']='只掩旧首轴4组窗/窗台及一层透空栏；首轴旁树影处旧外机按既有估设保留，未确认其实际位置，不新增。无新网格，不改原楼牌和梁柱。'
 for name,(sel,fp,count)in selections(scene).items():
  o=scene.objects[name];assert not o.modifiers and not o.vertex_groups.get(MASK)
  g=o.vertex_groups.new(name=MASK);g.add(sorted(sel),1.0,'REPLACE')
  mod=o.modifiers.new(MASK,'MASK');mod.vertex_group=g.name;mod.invert_vertex_group=True;mod.show_viewport=True;mod.show_render=True
 bpy.context.view_layer.update()
 return check(scene)
def check(scene):
 r,wall=prior(scene);c=bpy.data.collections[GROUP];assert c['依据']==SOURCE and not c.objects
 data=selections(scene);dg=bpy.context.evaluated_depsgraph_get();pieces=removed=remain=0
 for name,(sel,fp,count)in data.items():
  o=scene.objects[name];g=o.vertex_groups[MASK];m=o.modifiers[MASK]
  assert len(o.modifiers)==1 and m.type=='MASK' and m.invert_vertex_group and m.show_render and m.show_viewport and m.vertex_group==g.name
  raw={v.index for v in o.data.vertices if any(a.group==g.index and a.weight>.5 for a in v.groups)}
  assert raw==sel
  ev=o.evaluated_get(dg).data
  assert len(ev.vertices)==len(o.data.vertices)-len(sel) and len(ev.polygons)==len(o.data.polygons)-len(fp)
  assert faces(ev,ev.polygons)==faces(o.data,[p for p in o.data.polygons if p.index not in fp]),name
  pieces+=count;removed+=len(fp);remain+=len(ev.polygons)
 wt=bvh(wall);trees={n:bvh(scene.objects[n],dg)for n in data}
 def actual(s,z):
  ok,p,_,_,o,_=scene.ray_cast(dg,pt(s,.65,z),-N,distance=.80);assert ok
  return o.name,(p-A).dot(N)
 blank=adj=0
 for s in (2.15,2.50,3.05,3.55,3.80):
  for z in (1.85,2.4,2.87,4.4,4.9,5.48,7.40,7.89,8.45,10.35,10.79,11.32):
   q=wt.ray_cast(pt(s,.65,z),-N,.80)[0];assert q is not None and abs((q-A).dot(N)-.086)<.002
   assert all(t.ray_cast(pt(s,.65,z),-N,.80)[0] is None for t in trees.values())
   n,d=actual(s,z);assert n==wall.name and abs(d-.086)<.003,(s,z,n,d);blank+=1
 for s in (5.80,6.1,6.65,7.0):
  for z in (1.85,2.4,4.42,4.85,7.4,7.89,10.35,10.79):
   q=trees['离散旧窗 · 玻璃'].ray_cast(pt(s,.65,z),-N,.80)[0];assert q is not None and abs((q-A).dot(N)-.144)<.002,(s,z,q);adj+=1
 # Exact previous plaque verifier retains its full original raw/physical support and legibility.
 pc=plaque_check(scene)
 # Every original vertex remains and disabling only these independent masks
 # recovers the original evaluated face set exactly; finally restore flags.
 mods=[scene.objects[n].modifiers[MASK]for n in data]
 try:
  for m in mods:m.show_viewport=False
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  restored=0
  for name in data:
   o=scene.objects[name];ev=o.evaluated_get(dg).data
   assert len(ev.vertices)==len(o.data.vertices) and faces(ev,ev.polygons)==faces(o.data,o.data.polygons)
   restored+=len(ev.polygons)
 finally:
  for m in mods:m.show_viewport=True
  bpy.context.view_layer.update()
 return {'new_meshes':0,'local_masked_objects':len(data),'masked_components':pieces,'masked_faces':removed,'unchanged_evaluated_faces':remain,'restored_faces':restored,'actual_blank_wall_rays':blank,'adjacent_original_glass_rays':adj,'old_plaque':pc}
