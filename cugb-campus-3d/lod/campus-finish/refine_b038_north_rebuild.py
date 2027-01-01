"""Multi-station full B038 north/east red correction, reversible prior geometry archives.

This module does NOT change the estimated building height, original vertices,
raw illustrative windows, either old MASK, west red corner, south/east/roof.
Call the archival-compatibility check in lieu of direct old north,
northwest-belt and northeast-red checks at final full-scene verification.
"""
import bpy,bmesh,hashlib,json,struct
from mathutils import Vector
from refine_b038_south import Strip
from refine_b038_north_street import axes,get_root,COL as OLD_MID,check_b038_north_street
from refine_b038_northwest_belt import COL as OLD_WEST,check_b038_northwest_belt
from refine_b038_northeast_red import COL as OLD_EAST,check_b038_northeast_red
from refine_b038_west_corner import NORTH_LEN,_tree
COL="B038 · 高三楼 | 北墙多站整体校正十一排"
MARK="B038北墙整体多站实证"
ARCH="B038北墙历史可逆归档"
EAST_END=8.60
END=axes()[3]-NORTH_LEN
RECESSES=((38.40,55.30),(83.50,100.30))
RUNS=((EAST_END,38.4,33),(38.4,55.3,19),(55.3,83.5,31),(83.5,100.3,19),(100.3,END,31))
ZMIN,ZMAX,OVERLAY=3.1,27.78,.068
ROWS=(4.43,6.55,8.8,10.88,13.01,15.11,17.,19.17,21.35,23.59,25.78)
LIMITS=(ZMIN,)+tuple((a+b)/2 for a,b in zip(ROWS,ROWS[1:]))+(26.8,)
REDAX=((1.75,1.55,2),(4.70,1.45,2),(7.60,.76,2))
OLD_COLS=(OLD_MID,OLD_WEST,OLD_EAST)
UP=Vector((0,0,1))
class Face(Strip):
 def __init__(self,c,r):
  super().__init__(c,r);self.a,self.t,self.n,self.w=axes()
 def create(self):
  parts=super().create()
  for o in parts:
   del o["B038南面精化"];o.name="B038北墙十一排 · "+o.name.split(" · ",1)[1];o[MARK]=True
  return parts
def sig(o):
 # matrix_world is not evaluated for viewport-hidden objects upon reopening;
 # hash persistent local transform and parent relationship instead. Root
 # transform and all raw geometry independently signed.
 h=hashlib.sha256(str((o.parent.name if o.parent else None,tuple(tuple(row) for row in o.matrix_basis),tuple(tuple(row) for row in o.matrix_parent_inverse),tuple(m.name for m in o.data.materials),tuple((m.name,m.type,m.show_render,m.show_viewport,getattr(m,"vertex_group","")) for m in o.modifiers),tuple(g.name for g in o.vertex_groups))).encode())
 for v in o.data.vertices:
  h.update(struct.pack("<3f",*v.co))
  for g in v.groups:h.update(struct.pack("<if",g.group,g.weight))
 for f in o.data.polygons:
  h.update(struct.pack("<hh",len(f.vertices),f.material_index));h.update(struct.pack("<"+"i"*len(f.vertices),*f.vertices))
 return h.hexdigest()
def raw_template(root):
 old,=[o for o in root.children if "示意门窗" in o.name]
 assert len(old.data.polygons)==172 and len(old.modifiers)==2
 a,t,n,W=axes();chosen=[]
 for f in old.data.polygons:
  vs=[old.matrix_world@old.data.vertices[i].co-a for i in f.vertices]
  us=[p.dot(t) for p in vs];ds=[p.dot(n) for p in vs]
  if min(us)>0 and max(us)<END and min(ds)>-.13 and max(ds)<.15 and min(p.z for p in vs)>ZMIN:
   assert max(ds)<OVERLAY
   chosen.append(f.index)
 return old,chosen
def set_hidden(o,state):
 r,v,h=state;o.hide_render=bool(r);o.hide_viewport=bool(v);o.hide_set(bool(h))
def archive_objects(scene,c,root):
 archive={}
 for name in OLD_COLS:
  col=bpy.data.collections[name]
  for o in col.objects:
   assert o.type=="MESH" and o.parent==root and not o.hide_render and not o.hide_viewport and not o.hide_get(),o.name
   archive[o.name]=[sig(o),[int(o.hide_render),int(o.hide_viewport),int(o.hide_get())],name]
 assert len(archive)==28,len(archive)
 c["原可逆归档"]=json.dumps(archive,ensure_ascii=False,sort_keys=True)
 for name in archive:
  o=scene.objects[name];o[ARCH]=COL;set_hidden(o,(1,1,1))
 return archive
def apply_b038_north_rebuild(scene,parent,layers):
 bpy.context.view_layer.update();root=get_root(scene,layers);old,ids=raw_template(root)
 assert not bpy.data.collections.get(COL)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c["实景来源"]="2023-01-03成府路4–17站，东西双楼角、多站道路相对点位及中段多方向图；11完整灰行、两下红凹各5轴×5排。"
 c["范围"]="北墙东端0–8.60m红砖及8.60–128.24184m连续灰带，两下红凹u38.4–55.3、83.5–100.3；西北端旧6.9m红砖、未知低位、屋面和南东西短墙保留。"
 c["高度口径"]="原27.8m名义屋顶不动；全北11行归一化至原屋顶，独立实际楼高未测。不声称总楼层数或逐窗尺寸。"
 c["原模板签名"]=sig(old);c["原根签名"]=sig(root);c["原模板上部遮覆面数"]=len(ids)
 archive_objects(scene,c,root)
 names={"white":"B038北 · 灰白连续窗下板","shadow":"B038 · 窗洞及封阳台阴影","frame":"B038 · 银白窗梃","brick":"B038 · 暖赭橙砖","brick_n":"B038北 · 深暖灰赭砖","finish":"B038 · 窗下浅灰白封板","endwall":"B038西北端 · 暖赭红砖整墙","endband":"B038西北端 · 层间浅灰细石线","endshadow":"B038西北端 · 窗暗槽","endframe":"B038西北端 · 银灰窗扇","endglass":"B038西北端 · 青灰玻璃","endsill":"B038西北端 · 浅石窗台"}
 m={k:bpy.data.materials[v] for k,v in names.items()};gl=[bpy.data.materials["B038 · 阳台玻璃 "+str(i)] for i in range(5)]
 s=Face(c,root)
 def box(label,which,u,v,z,Z,d,D):
  if min(v-u,Z-z,D-d)>.001:s.box(label,m[which] if isinstance(which,str) else which,u,v,z,Z,d,D)
 # Continuous opaque cover of old flat raw template. Lower 2.25–3.1 cover
 # is restricted to old middle's prior envelope; no new low openings.
 box("旧北中低位原范围保守底衬","brick_n",28,105,2.25,ZMIN,-.018,.015)
 box("灰带独立不透明底衬","white",EAST_END,END,ZMIN,ZMAX,-.018,OVERLAY)
 box("东红端独立暖砖底衬","endwall",0,EAST_END,ZMIN,ZMAX,-.014,OVERLAY)
 def endwindow(u,w,n,z):
  h=1.05 if w<.8 else 1.14;u0,u1=u-w/2,u+w/2;z0,z1=z-h/2,z+h/2
  box("东红端窗暗衬","endshadow",u0-.048,u1+.048,z0-.045,z1+.045,OVERLAY,.095)
  box("东红端银白窗框","endframe",u0,u1,z0,z1,.091,.118)
  for i in range(n):
   a=u0+(u1-u0)*i/n;b=u0+(u1-u0)*(i+1)/n
   box("东红端青灰玻璃","endglass",a+.043,b-.043,z0+.05,z1-.05,.118,.137)
  box("东红端浅石窗台","endsill",u0-.071,u1+.071,z0-.080,z0-.014,.088,.189)
 for z in (3.19,)+LIMITS[1:-1]+(26.8,):
  box("东红端逐排浅灰线","endband",0,EAST_END,z-.052,z+.052,OVERLAY,.124)
 for z in ROWS:
  for u,w,n in REDAX:endwindow(u,w,n,z)
 def white_run(u,v,N,j):
  z=ROWS[j];lo,hi=LIMITS[j],LIMITS[j+1];l,h=z-.57,z+.57
  box("灰白连续栏板","white",u,v,lo,l,.040,.215)
  box("灰白连续栏板","white",u,v,h,hi,.040,.215)
  box("连续长窗暗衬","shadow",u,v,l,h,.045,.175)
  for i in range(N):
   x=u+(v-u)*i/N;y=u+(v-u)*(i+1)/N
   box("连续蓝灰玻璃",gl[(j*7+i)%5],x+.034,y-.028,l+.045,h-.045,.16,.19)
   box("浅灰密竖窗梃","frame",x,x+.038,l,h,.186,.227)
  box("浅灰密竖窗梃","frame",v-.038,v,l,h,.186,.227)
  box("浅灰长窗横框","frame",u,v,l,l+.039,.185,.235)
  box("浅灰长窗横框","frame",u,v,h-.039,h,.185,.235)
 def redpanel(u,v,j):
  z=ROWS[j];lo,hi=LIMITS[j],LIMITS[j+1]
  box("两凹暖赭砖墙","brick_n",u,v,lo,hi,.030,.075)
  box("两凹浅灰横带","finish",u,v,lo+.035,lo+.13,.075,.096)
  pitch=(v-u)/5
  for i in range(5):
   x=u+pitch*(i+.5);w=(1.50,1.54,1.63,1.46,1.51)[i];l,h=z-.55,z+.55
   box("两凹独立窗暗衬","shadow",x-w/2-.05,x+w/2+.05,l-.04,h+.04,.075,.095)
   box("两凹独立白框","frame",x-w/2,x+w/2,l,h,.095,.119)
   for a,b in ((x-w/2+.043,x-.024),(x+.024,x+w/2-.043)):
    box("两凹独立双扇玻璃",gl[(i+j)%5],a,b,l+.04,h-.04,.119,.139)
   box("两凹浅窗台","finish",x-w/2-.065,x+w/2+.065,l-.075,l-.015,.095,.183)
  for x in (u+.01,v-.10):box("两凹窄浅竖收边","finish",x,x+.085,lo,hi,.075,.161)
 for j in range(11):
  for k,(u,v,N) in enumerate(RUNS):
   if j<5 and k in (1,3):redpanel(u,v,j)
   else:white_run(u,v,N,j)
 for u,v in RECESSES:
  z=LIMITS[5];box("两凹上部连续突出窗带底沿","finish",u,v,z-.065,z+.065,.075,.245)
 box("北墙上缘暖砖收边","brick",EAST_END,END,LIMITS[-1],ZMAX,.035,.145)
 parts=s.create();bpy.context.view_layer.update()
 return check_b038_north_rebuild(scene,layers,check_archive=False)
def archived_info(scene,c):
 data=json.loads(c["原可逆归档"])
 assert len(data)==28
 for name,(expected,state,col) in data.items():
  o=scene.objects[name]
  assert o[ARCH]==COL and sig(o)==expected and o.name in bpy.data.collections[col].objects
  assert o.hide_render and o.hide_viewport and o.hide_get(),name
 return data
def check_archived_b038_north(scene,layers):
 c=bpy.data.collections[COL];archive=archived_info(scene,c);parts=list(c.objects)
 state={o.name:(o.hide_render,o.hide_viewport,o.hide_get()) for o in parts}
 try:
  for o in parts:set_hidden(o,(1,1,1))
  for name,(_,visible,col) in archive.items():set_hidden(scene.objects[name],visible)
  bpy.context.view_layer.update()
  return {"historical_mid":check_b038_north_street(scene,layers),
          "historical_west_belt":check_b038_northwest_belt(scene,layers),
          "historical_east_red":check_b038_northeast_red(scene,layers)}
 finally:
  for name in archive:set_hidden(scene.objects[name],(1,1,1))
  for o in parts:set_hidden(o,state[o.name])
  bpy.context.view_layer.update()
def check_b038_north_rebuild(scene,layers,check_archive=True):
 root=get_root(scene,layers);old,ids=raw_template(root);c=bpy.data.collections[COL];arch=archived_info(scene,c)
 assert sig(old)==c["原模板签名"] and sig(root)==c["原根签名"] and len(ids)==c["原模板上部遮覆面数"]
 parts=list(c.objects);assert all(o.get(MARK) and o.parent==root and not o.hide_render and not o.hide_viewport and not o.hide_get() for o in parts)
 if check_archive:historical=check_archived_b038_north(scene,layers)
 a,t,n,W=axes();dg=bpy.context.evaluated_depsgraph_get();tree,names=_tree(parts)
 for o in parts:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0;bm.free()
  for v in o.data.vertices:
   p=o.matrix_world@v.co-a;assert -.001<p.dot(t)<END+.001 and 2.249<p.z<ZMAX+.001
 hits=actual=panes=redwindows=cover=outside=0
 def ray(u,z,tag,depth,scenecheck=False):
  nonlocal hits,actual
  p=a+t*u+UP*z+.5*n;q,_,i,_=tree.ray_cast(p,-n,.55)
  assert q and tag in names[i] and abs((q-a).dot(n)-depth)<.002,(u,z,tag,names[i] if q else None)
  hits+=1
  if scenecheck:
   ok,v,_,_,o,_=scene.ray_cast(dg,p,-n,distance=.55)
   assert ok and o.get(MARK) and abs((v-a).dot(n)-depth)<.002,(u,z,tag,o.name if o else None)
   actual+=1
 for j,z in enumerate(ROWS):
  lo,hi=LIMITS[j],LIMITS[j+1]
  for k,(u,v,N) in enumerate(RUNS):
   if j<5 and k in (1,3):
    for i in range(5):
     x=u+(v-u)*(i+.5)/5;w=(1.50,1.54,1.63,1.46,1.51)[i]
     for fx in (-.25,.25):ray(x+w*fx,z,"两凹独立双扇玻璃",.139,i in (0,4) and fx==-.25)
     ray(x,z,"两凹独立白框",.119);redwindows+=1
    ray(u+.48,z,"两凹暖赭砖墙",.075,True)
   else:
    for i in range(N):
     x=u+(v-u)*i/N;y=u+(v-u)*(i+1)/N
     ray((x+y)/2,z,"连续蓝灰玻璃",.19,i==N//2)
     ray(x+.019,z,"浅灰密竖窗梃",.227)
     panes+=1
    ray(v-.019,z,"浅灰密竖窗梃",.227)
    ray((u+v)/2,(lo+z-.57)/2,"灰白连续栏板",.215,True)
    ray((u+v)/2,z+.55,"浅灰长窗横框",.235)
  for i,(u,w,_) in enumerate(REDAX):
   ray(u-w*.25,z,"东红端青灰玻璃",.137,i==0)
   ray(u+w*.25,z,"东红端青灰玻璃",.137);ray(u,z,"东红端银白窗框",.118);redwindows+=1
  ray(.2,z,"东红端独立暖砖底衬",OVERLAY)
 # At the NEW lower recess edges, check actual gray and red on both sides,
 # documenting changed geometry, not merely archival old expectation.
 for u,v in RECESSES:
  z=ROWS[2]
  for x in (u-.32,v+.32):ray(x,z,"连续蓝灰玻璃",.19,True)
  for x in (u+.34,v-.34):ray(x,z,"两凹暖赭砖墙",.075,True)
 for i in ids:
  vs=[old.matrix_world@old.data.vertices[j].co-a for j in old.data.polygons[i].vertices];us=[p.dot(t) for p in vs];zs=[p.z for p in vs]
  for fx,fy in ((.5,.5),(.08,.08),(.92,.08),(.08,.92),(.92,.92)):
   p=a+t*(min(us)+(max(us)-min(us))*fx)+UP*(min(zs)+(max(zs)-min(zs))*fy)+.5*n;q,*_=tree.ray_cast(p,-n,.55)
   assert q and (q-a).dot(n)>=OVERLAY-.002;cover+=1
 for u,z in ((-0.2,10),(END+.15,5),(END+.25,25),(W-.3,16),(1,2.6),(8,2.9),(10,2.8),(120,2.9)):
  p=a+t*u+UP*z+.5*n;q,*_=tree.ray_cast(p,-n,.55);assert q is None;outside+=1
 result={"editable_new_meshes":len(parts),"archived_preserved_meshes":len(arch),"east_red_extent_m":EAST_END,"gray_extent_m":round(END-EAST_END,5),"observed_gray_rows":11,"lower_recesses":2,"lower_recess_axes_each":5,"gray_panes":panes,"red_windows":redwindows,"BVH_surface_probes":hits,"scene_surface_probes":actual,"raw_template_covered_probes":cover,"outside_probes":outside}
 if check_archive:result["historical_rollback_checks"]=historical
 return result
