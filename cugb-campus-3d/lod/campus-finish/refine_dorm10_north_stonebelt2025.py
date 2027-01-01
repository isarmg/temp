"""B015 central north long wall: wide pale panel belt observed in independent 2025/2026 photos."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm10_north_blank114 import check as east_blank_check
GROUP='B015 · 学10北长墙2025-26 · 双排灰石板裙带'
TAG='学10北长墙双排灰石板'
ROOT='B015 · 学10楼 · w244249226'
WALL='北面暖砖墙薄壳';BEAM='浅灰腰线 · 层梁';COLS='浅灰立筋 · 砖面网架';SILL='红砖框格内灰窗 · 外挑窗台';GLASS='红砖框格内灰窗 · 玻璃'
P1='https://www.cugb.edu.cn/u/cms/www/202509/26173902n5p7.jpg'
P2='https://www.cugb.edu.cn/u/cms/www/202603/240857454f9k.jpg'
P3='https://www.cugb.edu.cn/u/cms/www/202603/24085746ns2n.jpg'
A=Vector((-64.235,154.007,0));B=Vector((2.391,155.911,0));U=(B-A).normalized();N=Vector((-U.y,U.x,0));Z=Vector((0,0,1));L=(B-A).length
LOW=(11.50,11.6425);UP=(11.8575,12.897);JOIN=12.375
BACK=.1015;BED=.306;FRONT=.3165;SIDEGAP=.004;JOINT=.006
NAMES=tuple('学10北长墙灰板 · '+k for k in ('上带闭合贴墙基层','两排错缝浅灰板','原腰梁下窄灰衔接'))
def pt(s,d,z):return A+U*s+N*d+Z*z
def local(p):return ((p-A).dot(U),(p-A).dot(N),p.z)
def components(o):
 links=[set()for v in o.data.vertices]
 for e in o.data.edges:
  a,b=e.vertices;links[a].add(b);links[b].add(a)
 left=set(range(len(links)))
 while left:
  a=left.pop();todo=[a];out=[a]
  while todo:
   for j in links[todo.pop()]&left:left.remove(j);todo.append(j);out.append(j)
  yield out
def bounds(o):
 vs=[local(o.matrix_world@v.co)for v in o.data.vertices]
 for comp in components(o):
  p=[vs[i]for i in comp];yield tuple(v for axis in range(3)for v in(min(q[axis]for q in p),max(q[axis]for q in p)))
def spans(scene):
 r=scene.objects[ROOT];assert (r.get('档案编号'),r.get('地图ID'))==('B015','w244249226')
 for a in(A,B):assert min((Vector((q.x,q.y,0))-a).length for q in [r.matrix_world@v.co for v in r.data.vertices])<.003
 col=sorted(q for q in bounds(scene.objects[COLS])if -.3<q[0] and q[1]<L+.2 and .035<q[2]<.038 and .334<q[3]<.338 and q[4]<2 and q[5]>15)
 assert len(col)==21 and all(abs(q[1]-q[0]-.27)<.001 for q in col)
 old=[q for q in bounds(scene.objects[BEAM])if -.01<q[0] and abs(q[1]-L)<.003 and abs(q[4]-11.6475)<.001]
 assert len(old)==1 and abs(old[0][5]-11.8525)<.001 and abs(old[0][3]-.3185)<.001
 return tuple((a[1]+SIDEGAP,b[0]-SIDEGAP)for a,b in zip(col,col[1:]))
def mesh(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def pre(scene):
 bays=spans(scene);dg=bpy.context.evaluated_depsgraph_get();wt=mesh(scene.objects[WALL],dg);bt=mesh(scene.objects[BEAM],dg);ct=mesh(scene.objects[COLS],dg);st=mesh(scene.objects[SILL],dg);n=0
 for a,b in bays:
  for s in(a+.08,(a+b)/2,b-.08):
   for z in(11.57,12.02,12.59,12.84):
    p=wt.ray_cast(pt(s,.9,z),-N,1)[0];assert p is not None and abs(local(p)[1]-.102)<.001
    assert ct.ray_cast(pt(s,.9,z),-N,1)[0] is None and bt.ray_cast(pt(s,.9,z),-N,1)[0] is None;n+=3
   p=bt.ray_cast(pt(s,.9,11.75),-N,1)[0];assert p is not None and abs(local(p)[1]-.3185)<.001;n+=1
  q=st.ray_cast(pt((a+b)/2,.9,12.948),-N,1)[0];assert q is not None and abs(local(q)[1]-.3575)<.001;n+=1
 return bays,n
class Box:
 def __init__(self):self.v=[];self.f=[]
 def add(self,a,b,d0,d1,z0,z1):
  k=len(self.v);self.v.extend(pt(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1)))
  self.f.extend(tuple(k+i for i in f)for f in((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
 def emit(self,c,name,material):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(material);o[TAG]=True;o['依据']=P1+' ; '+P2+' ; '+P3;return o
def geometry(scene):
 bays=spans(scene);bed,tiles,low=Box(),Box(),Box();num=0
 for a,b in bays:
  bed.add(a,b,BACK,BED,*UP);low.add(a,b,BACK,FRONT,*LOW)
  # Two broad staggered rows, visible shallow joints over pale original-material backing.
  for z0,z1,cuts in((UP[0],JOIN-JOINT/2,(0,.52,1)),(JOIN+JOINT/2,UP[1],(0,.24,.75,1))):
   for i,(u,v)in enumerate(zip(cuts,cuts[1:])):
    aa=a+(b-a)*u+(JOINT/2 if i else 0);bb=a+(b-a)*v-(JOINT/2 if i<len(cuts)-2 else 0)
    tiles.add(aa,bb,BED,FRONT,z0,z1);num+=1
 return (bed,tiles,low),num
def apply(scene):
 assert not bpy.data.collections.get(GROUP);bays,n=pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=P1+' ; '+P2+' ; '+P3;c['范围']='中段北向66.65m原楼墙21柱之间20轴：仅补真实上部宽灰石板裙；旧窗、梁、柱、屋面和另段东翼首跨楼牌全部不改。板缝名义估配非测绘。'
 m=scene.objects[BEAM].data.materials[0];parts,num=geometry(scene);c['板件数']=num
 for p,name in zip(parts,NAMES):p.emit(c,name,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 bays,old=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 dg=bpy.context.evaluated_depsgraph_get();parts,num=geometry(scene);trees=[]
 for name,p in zip(NAMES,parts):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00009 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free();trees.append(mesh(o,dg))
 n=0
 def actual(s,z):
  ok,p,_,_,o,_=scene.ray_cast(dg,pt(s,.72,z),-N,distance=.8);assert ok;return o.name,local(p)[1]
 for a,b in bays:
  for s in(a+.06,a+.19*(b-a),a+.38*(b-a),a+.63*(b-a),b-.06):
   for z,j in((11.57,2),(12.06,1),(12.62,1)):
    p=trees[j].ray_cast(pt(s,.75,z),-N,1)[0];assert p is not None and abs(local(p)[1]-FRONT)<.001
    # Scene-level actual front-most surface, no overlap with old window/beam.
    name,d=actual(s,z);assert name==NAMES[j] and abs(d-FRONT)<.001,(s,z,name,d);n+=2
  for s,z in((a+.52*(b-a),12.08),(a+.24*(b-a),12.62),(a+.75*(b-a),12.62),((a+b)/2,JOIN)):
   assert trees[1].ray_cast(pt(s,.75,z),-N,1)[0] is None
   p=trees[0].ray_cast(pt(s,.75,z),-N,1)[0];assert p is not None and abs(local(p)[1]-BED)<.001;n+=2
  s=(a+b)/2
  for z in(11.75,12.95,13.45):
   assert all(t.ray_cast(pt(s,.75,z),-N,1)[0] is None for t in trees);n+=1
 # Actual old physical BVH collision gate. Exactly old warm brick support for
 # backed panels may intentionally share its outer skin <=0.5mm, validated in pre().
 collisions=contacts=0
 qb=[(o,[o.matrix_world@Vector(v)for v in o.bound_box])for o in c.objects]
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  ob=[o.matrix_world@Vector(q)for q in o.bound_box]
  for no,bb in qb:
   if any(max(p[i]for p in ob)<min(p[i]for p in bb)or min(p[i]for p in ob)>max(p[i]for p in bb)for i in range(3)):continue
   other=mesh(o,dg);x=trees[NAMES.index(no.name)].overlap(other)
   if o.name==WALL and no.name in (NAMES[0],NAMES[2]):
    assert x and min(local(no.matrix_world@p.co)[1]for p in no.data.vertices)>.1014;contacts+=1
   else:assert not x,(o.name,no.name,len(x));collisions+=1
 assert contacts==2
 # Preserve prior east-wing blank/number module, which occupies another face.
 ec=east_blank_check(scene)
 return {'new_meshes':3,'between_original_columns':len(bays),'actual_gray_panel_count':num,'projected_wall_span_m':round(L,3),'actual_bay_width_sum_m':round(sum(b-a for a,b in bays),3),'old_support_rays':old,'new_panel_and_joint_rays':n,'old_physical_bvh':collisions,'expected_wall_microcontact':contacts,'old_east_blank_check':ec}
