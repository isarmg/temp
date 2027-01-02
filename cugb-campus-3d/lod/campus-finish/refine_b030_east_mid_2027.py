"""B030 east: two visible adjacent larger window bays and three shallow pillars.
Independent 099/l, 2025 context; no inferred side entry or obscured further bays."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b030_low_hall import at,W,L,WALL,D0,P as OLD_P,check as check_old
COL='B030 · 东长墙实见两窗及浅石柱';MARK='B030eastmid2027'
MOD='B030东回面两窗 · 原长段砖墙可逆遮罩';PREFIX='B030东中实景 · '
WINDOWS=((16.85,19.12),(20.52,22.84));PILLARS=((15.23,15.77),(19.83,20.33),(23.38,23.88))
Z0,Z1=.95,2.65
SRC='校方099/l原生图石像后两个可辨东窗与三浅石柱，2025海洋文化节268002同位暗玻璃/灰柱背景及100/b东向语境；保守照片估配，不猜门、遮挡窗或真实精测尺寸。'
def apply(s):
 root,=[o for o in s.objects if o.get('档案编号')=='B030'];assert root.get('地图ID')=='w436059504' and not bpy.data.collections.get(COL)
 old=s.objects[OLD_P+'东回面砖体'];assert old.parent==root and len(old.data.vertices)==32 and not old.modifiers.get(MOD)
 check_old(s)
 # Only the actual long box after the existing near-corner window.
 extent=(W-.53,W-.25,D0+4.,L-.32,.18,WALL)
 q=[Vector(at(x,d,z))for z in extent[4:]for x,d in ((extent[0],extent[2]),(extent[1],extent[2]),(extent[1],extent[3]),(extent[0],extent[3]))]
 match=[i for i in range(0,len(old.data.vertices),8)if all(any((old.matrix_world@old.data.vertices[i+j].co-p).length<.00015 for j in range(8))for p in q)]
 assert len(match)==1,match
 vg=old.vertex_groups.new(name=MOD);vg.add(list(range(match[0],match[0]+8)),1.,'REPLACE');m=old.modifiers.new(MOD,'MASK');m.vertex_group=MOD;m.invert_vertex_group=True;m.use_smooth=False
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SRC;c['范围']='东长面内两中窗及三浅石柱，旧近角窗及北遮挡、其他面和东小门不动。'
 mats={k:bpy.data.materials[OLD_P+v]for k,v in {'frame':'深灰铝合金框','glass':'深灰蓝玻璃','light':'淡灰石柱及浅门框','brick':'暖红砖墙'}.items()}
 data={}
 def box(name,mat,x0,x1,a,b,z0,z1):
  # x is inward distance from east archived wall, not west decoration mirror.
  assert x1>x0 and b>a and z1>z0
  v,f=data.setdefault((name,mat),([],[]));i=len(v)
  v.extend(at(W-x,d,z)for z in(z0,z1)for x,d in((x0,a),(x1,a),(x1,b),(x0,b)))
  f.extend(tuple(i+j for j in t)for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 d=extent[2]
 for a,b in WINDOWS:
  box('原长段实体开窗砖墙','brick',.25,.53,d,a,.18,WALL)
  box('原长段实体开窗砖墙','brick',.25,.53,a,b,.18,Z0)
  box('原长段实体开窗砖墙','brick',.25,.53,a,b,Z1,WALL);d=b
 box('原长段实体开窗砖墙','brick',.25,.53,d,L-.32,.18,WALL)
 for i,(a,b)in enumerate(WINDOWS,1):
  p=f'第{i}组 · '
  box(p+'凹窗玻璃','glass',.276,.327,a+.07,b-.07,Z0+.075,Z1-.075)
  for u,v in ((a,a+.073),(b-.073,b),((a+b)/2-.027,(a+b)/2+.027)):
   box(p+'实体窗框','frame',.219,.282,u,v,Z0,Z1)
  for z,h in ((Z0,Z0+.073),(Z1-.073,Z1),(Z1-.43,Z1-.377)):
   box(p+'实体窗框','frame',.219,.282,a+.073,b-.073,z,h)
  box(p+'浅石窗台','light',.155,.335,a-.045,b+.045,Z0-.06,Z0)
 for i,(a,b)in enumerate(PILLARS,1):box(f'独立浅石柱{i}','light',.10,.265,a,b,.18,WALL)
 for (n,k),(v,f)in data.items():
  me=bpy.data.meshes.new(PREFIX+n);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free();me.materials.append(mats[k])
  o=bpy.data.objects.new(PREFIX+n,me);c.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o[MARK]=True;o['依据']=SRC
 bpy.context.view_layer.update();return check(s)
def check(s):
 root,=[o for o in s.objects if o.get('档案编号')=='B030'];old=s.objects[OLD_P+'东回面砖体'];c=bpy.data.collections[COL]
 assert old.modifiers[MOD].type=='MASK' and old.modifiers[MOD].invert_vertex_group and old.modifiers[MOD].vertex_group==MOD
 vg=old.vertex_groups[MOD];assert sum(any(g.group==vg.index and g.weight==1. for g in p.groups)for p in old.data.vertices)==8
 obs=list(c.objects);assert len(obs)==10 and all(o.get(MARK) and o.parent==root for o in obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 dep=bpy.context.evaluated_depsgraph_get();ev=old.evaluated_get(dep);repl=s.objects[PREFIX+'原长段实体开窗砖墙']
 def volume(me):
  bm=bmesh.new();bm.from_mesh(me);v=bm.calc_volume(signed=True);bm.free();return v
 removed=volume(old.data)-volume(ev.data)-volume(repl.data)
 assert abs(removed-.28*(Z1-Z0)*sum(b-a for a,b in WINDOWS))<.008,removed
 vs=[];fs=[]
 for o in (ev,repl):
  i=len(vs);vs.extend(o.matrix_world@q.co for q in o.data.vertices);fs.extend(tuple(i+j for j in f.vertices)for f in o.data.polygons)
 wall=BVHTree.FromPolygons(vs,fs)
 def ray(x,d,z):
  a=Vector(at(W-x,d,z));v=Vector(at(W-x-1,d,z))-a;return a,v.normalized()
 def cast(x,d,z,word,lo,hi):
  a,v=ray(x,d,z);ok,p,n,k,o,_=s.ray_cast(dep,a,v,distance=.60);assert ok and word in o.name,(d,z,o and o.name)
  a0=Vector(at(W,d,z));a1=Vector(at(W-1,d,z));u=(p-a0).dot(a1-a0)/(a1-a0).length_squared
  assert lo<u<hi,(u,o.name)
 op=gl=fr=wr=pr=0
 for i,(a,b)in enumerate(WINDOWS,1):
  for d in (a+(b-a)*.26,a+(b-a)*.74):
   for z in (1.35,1.95):
    p,v=ray(.20,d,z);q,*_=wall.ray_cast(p,v,.40);assert q is None,(d,z,q);op+=1
    cast(.04,d,z,f'第{i}组 · 凹窗玻璃',.274,.278);gl+=1
  cast(.04,(a+b)/2,1.55,f'第{i}组 · 实体窗框',.217,.222);fr+=1
  for z in (.43,3.15):
   p,v=ray(.19,(a+b)/2,z);q,*_=wall.ray_cast(p,v,.30);assert q is not None;wr+=1
 for a,b in PILLARS:
  for z in (.36,1.7,3.31):cast(.02,(a+b)/2,z,'独立浅石柱',.098,.103);pr+=1
 for d in (3.9,6.48,11.55,14.9,20.,24.5,27.,30.,33.):
  p,v=ray(.19,d,1.5);q,*_=wall.ray_cast(p,v,.32);assert q is not None,(d,q);wr+=1
 return {'visible_closed_meshes':len(obs),'old_masked_solids':1,'native_opening_rays':op,'glass_rays':gl,'frame_rays':fr,'original_wall_retained':wr,'stone_pillar_rays':pr,'native_removed_wall_m3':round(removed,4),'old_lowhall':check_old(s)}
