"""B038 north-east red end verified from Jan 2023 road stations 4/5/7."""
import bpy,bmesh
from mathutils import Vector
from refine_b038_south import Strip,material
from refine_b038_north_street import axes,get_root
from refine_b038_west_corner import _tree
COL="B038 · 高三楼 | 北墙东端三轴红砖"
MARK="B038东北红端实景"
END=6.90
ZMIN,ZMAX,OVERLAY=3.10,27.78,.068
CENTERS=(4.43,6.55,8.80,10.88,13.01,15.11,17.00,19.17,21.35,23.59,25.78)
WINDOWS=((1.40,1.44,2),(3.89,1.22,2),(6.03,.70,2))
class Face(Strip):
 def __init__(self,c,root):
  super().__init__(c,root);self.a,self.t,self.n,self.w=axes()
 def create(self):
  parts=super().create()
  for o in parts:
   del o["B038南面精化"]
   o.name="B038东北红端 · "+o.name.split(" · ",1)[1];o[MARK]=True
  return parts
def legacy(root):
 old,=[o for o in root.children if "示意门窗" in o.name]
 assert len(old.data.polygons)==172 and len(old.modifiers)==2
 a,t,n,w=axes();chosen=[]
 for f in old.data.polygons:
  v=[old.matrix_world@old.data.vertices[i].co-a for i in f.vertices]
  u=[q.dot(t) for q in v];d=[q.dot(n) for q in v]
  if min(d)>-.13 and max(d)<.15 and min(u)>0 and max(u)<w and min(q.z for q in v)>ZMIN and min(u)<END:
   assert max(u)<END and max(d)<OVERLAY
   chosen.append(f.index)
 assert chosen==[33,34,35,37,38,39],chosen
 return old,chosen
def apply_b038_northeast_red(scene,parent,layers):
 bpy.context.view_layer.update()
 root=get_root(scene,layers);legacy(root);assert not bpy.data.collections.get(COL)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c["实景来源"]="百度成府路2023-01-03，4/5/7独立街景站；东北红砖3轴11可见窗排，转折宽约6.2–6.85m。"
 c["范围"]="仅北墙东端u0–6.90m红砖带。3.10m以下、邻灰白窗带行数及分段尚待统一复核；不改既有东山墙、中北和西北。"
 c["尺寸性质"]="名义视觉估配，非逐窗测绘；不增空调、住户、门。"
 names={"wall":"B038西北端 · 暖赭红砖整墙","band":"B038西北端 · 层间浅灰细石线","shadow":"B038西北端 · 窗暗槽","frame":"B038西北端 · 银灰窗扇","glass":"B038西北端 · 青灰玻璃","sill":"B038西北端 · 浅石窗台"}
 m={k:bpy.data.materials[v] for k,v in names.items()};s=Face(c,root)
 def box(label,which,u,v,z,Z,d,D):s.box(label,m[which],u,v,z,Z,d,D)
 box("暖砖独立覆面","wall",0,END,ZMIN,ZMAX,-.014,OVERLAY)
 for z in [3.19]+[(a+b)/2 for a,b in zip(CENTERS,CENTERS[1:])]+[26.8]:
  box("逐排浅灰水平细带","band",0,END,z-.055,z+.055,OVERLAY,.124)
 for z in CENTERS:
  for u,w,n in WINDOWS:
   h=1.04 if w<.8 else 1.13
   u0,u1=u-w/2,u+w/2;z0,z1=z-h/2,z+h/2
   box("暗衬","shadow",u0-.048,u1+.048,z0-.045,z1+.045,OVERLAY,.095)
   box("银白窗框","frame",u0,u1,z0,z1,.091,.118)
   for k in range(n):
    a=u0+(u1-u0)*k/n;b=u0+(u1-u0)*(k+1)/n
    box("青灰玻璃","glass",a+.042,b-.042,z0+.05,z1-.05,.118,.137)
   box("浅石窗台","sill",u0-.071,u1+.071,z0-.080,z0-.014,.088,.189)
 out=s.create();bpy.context.view_layer.update()
 return check_b038_northeast_red(scene,layers)
def check_b038_northeast_red(scene,layers):
 root=get_root(scene,layers);old,ids=legacy(root);parts=list(bpy.data.collections[COL].objects)
 assert len(parts)==6 and all(o.parent==root and o.get(MARK) and o.type=="MESH" for o in parts)
 a,t,n,W=axes();up=Vector((0,0,1));dg=bpy.context.evaluated_depsgraph_get();tree,names=_tree(parts)
 for o in parts:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0;bm.free()
  for v in o.data.vertices:
   p=o.matrix_world@v.co-a;assert -.001<p.dot(t)<END+.001 and ZMIN-.001<p.z<ZMAX+.001
 hits=actual=cover=negative=0
 def ray(u,z,tag,depth,scenecheck=True):
  nonlocal hits,actual
  origin=a+t*u+up*z+.5*n
  q,_,i,_=tree.ray_cast(origin,-n,.55)
  assert q and tag in names[i] and abs((q-a).dot(n)-depth)<.002,(u,z,names[i] if q else None)
  hits+=1
  if scenecheck:
   ok,p,_,_,o,_=scene.ray_cast(dg,origin,-n,distance=.55)
   assert ok and o.get(MARK) and abs((p-a).dot(n)-depth)<.002,(u,z,o.name if o else None)
   actual+=1
 for j,z in enumerate(CENTERS):
  for u,w,_ in WINDOWS:
   ray(u-w*.25,z,"青灰玻璃",.137);ray(u+w*.25,z,"青灰玻璃",.137)
   ray(u,z,"银白窗框",.118)
   h=1.04 if w<.8 else 1.13
   ray(u,z-h/2-.04,"浅石窗台",.189,False)
  ray(.20,z,"暖砖独立覆面",OVERLAY)
 for z in [3.19]+[(a+b)/2 for a,b in zip(CENTERS,CENTERS[1:])]+[26.8]:
  ray(4.9,z,"逐排浅灰水平细带",.124)
 for i in ids:
  vs=[old.matrix_world@old.data.vertices[j].co-a for j in old.data.polygons[i].vertices]
  us=[q.dot(t) for q in vs];zs=[q.z for q in vs];u0,u1=min(us),max(us);z0,z1=min(zs),max(zs)
  for fx,fy in ((.5,.5),(.08,.08),(.92,.08),(.08,.92),(.92,.92)):
   p=a+t*(u0+(u1-u0)*fx)+up*(z0+(z1-z0)*fy)+.5*n;q,_,j,_=tree.ray_cast(p,-n,.55)
   assert q and (q-a).dot(n)>=OVERLAY-.002;cover+=1
 for u,z in ((7.0,4.4),(7.5,13),(8.0,25),(10,14),(25,4),(2,1.9),(4,2.95),(6.5,2.8),(-.2,8)):
  o=a+t*u+up*z+.5*n;q,*_=tree.ray_cast(o,-n,.55);assert q is None
  negative+=1
 return {"editable_meshes":len(parts),"red_extent_m":END,"observed_rows":11,"observed_axes":3,"actual_window_elements":33,"BVH_probes":hits,"scene_probes":actual,"old_quad_cover_probes":cover,"out_of_scope_probes":negative}
