"""B032 south return: five photographed high windows east of red pilaster; no guessed western/ground face."""
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from refine_b032_street_two_storeys import axes,point,make_boxes,objects,TOP,MARK as OLD_MARK
COL='B032 · 海业楼 | 东南折返五组高窗'
MARK='B032南折返实景'
P=((459.494,308.24),(507.428,309.976))
GROUPS=((.49,1.73,5.10,7.72,True),(3.36,4.66,6.12,7.72,False),(6.60,8.18,6.12,7.72,False),(10.34,11.82,6.12,7.72,False),(13.86,15.16,6.12,7.72,False))
LOW=4.75;EXTENT=16.0
SRC='2020学院路辅路0900220012200311101744224HG与2023南车道0900220012230106100556574AP同见东南转角至红柱五组上窗。非现测，保守只补可辨段。'
def coords():
 L=axes(P)[-1]
 return [(L-b,L-a,z0,z1,k)for a,b,z0,z1,k in reversed(GROUPS)]
def apply(scene):
 root,templ,roof,label=objects(scene)
 assert abs(max((root.matrix_world@v.co).z for v in root.data.vertices)-TOP)<.001 and COL not in bpy.data.collections
 L=axes(P)[-1];assert 47.95<L<48
 c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c);c['证据']=SRC;c['范围']='仅东端16m长墙、中上部4.75–9.30m，保留未见首层、西段、红柱及原东面。'
 blue=bpy.data.materials['B032街面实景 · 蓝色外墙'];glass=bpy.data.materials['B032街面实景 · 灰蓝玻璃'];dark=bpy.data.materials['B032街面实景 · 深灰窗框']
 white=bpy.data.materials['海业东短面 · 米白铝框']
 skin=[];back=[];glz=[];frames=[];panels=[];last=L-EXTENT
 for u,v,z0,z1,tall in coords():
  skin.extend(((last,u,LOW,TOP,-.015,.16),(u,v,LOW,z0,-.015,.16),(u,v,z1,TOP,-.015,.16)));last=v
  back.append((u,v,z0,z1,.07,.115))
  if tall:
   glz.extend(((u+.04,v-.04,z0+.035,5.88,.12,.146),(u+.04,v-.04,6.57,z1-.045,.12,.146)))
   panels.append((u+.04,v-.04,5.90,6.55,.12,.146))
   frames.append(((u+v)/2-.025,(u+v)/2+.025,6.57,z1,.146,.18))
   levels=(z0+.025,5.89,6.56,z1-.025)
  else:
   glz.append((u+.04,v-.04,z0+.04,z1-.04,.12,.146))
   frames.append(((u+v)/2-.025,(u+v)/2+.025,z0,z1,.146,.18))
   levels=(z0+.025,z0+(z1-z0)*.63,z1-.025)
  for x in (u+.027,v-.027):frames.append((x-.025,x+.025,z0,z1,.146,.18))
  for z in levels:frames.append((u,v,z-.025,z+.025,.146,.18))
 skin.append((last,L-.045,LOW,TOP,-.015,.16))
 for title,mat,parts in [('蓝色连续实墙',blue,skin),('窗洞暗止口',dark,back),('内退玻璃',glass,glz),('米白窗框与梃',white,frames),('近角纵窗米白中裙',white,panels)]:
  o=make_boxes(c,'B032南折返 · '+title,P,parts,mat);del o[OLD_MARK];o[MARK]=title
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 root,templ,roof,label=objects(scene);c=bpy.data.collections[COL];objs=list(c.objects);assert len(objs)==5
 a,t,n,L=axes(P)
 def tree(o):
  return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
 old=tree(root);supports=0;vv=[];ff=[]
 for o in objs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
  off=len(vv);vs=[o.matrix_world@v.co for v in o.data.vertices];vv.extend(vs)
  ff.extend(tuple(off+i for i in p.vertices)for p in o.data.polygons)
  for v in vs:
   q=v-a;u=q.dot(t);d=q.dot(n);z=q.z
   assert L-EXTENT-.002<u<L-.042 and -.02<d<.19 and LOW-.002<z<TOP+.002
   if z<TOP-.003:
    p,*_=old.ray_cast(point(P,u,z,.6),-n);assert p is not None and abs((p-a).dot(n))<.006;supports+=1
 new=BVHTree.FromPolygons(vv,ff);dg=bpy.context.evaluated_depsgraph_get()
 def hit(u,z,k,d,tol=.004):
  ok,q,_,_,o,_=scene.ray_cast(dg,point(P,u,z,.55),-n,distance=.65)
  assert ok and o.get(MARK)==k and abs((q-a).dot(n)-d)<tol,(u,z,k,o.name if o else None,q)
 rays=0
 for u,v,z0,z1,tall in coords():
  for x in(u+(v-u)*.25,u+(v-u)*.75):
   for z in((5.4,7.12) if tall else (6.45,7.45)):
    hit(x,z,'内退玻璃',.146);rays+=1
  for x,z in((u+.028,(z0+z1)/2),((u+v)/2,z1-.025)):
   hit(x,z,'米白窗框与梃',.18);rays+=1
  if tall:
   hit((u+v)/2,6.22,'近角纵窗米白中裙',.146);rays+=1
 for distance in(.22,2.5,5.6,9.1,12.75,15.65):
  for z in(4.95,6.95,8.85):hit(L-distance,z,'蓝色连续实墙',.16);rays+=1
 for dist in(.6,4,7,11,15):
  assert new.ray_cast(point(P,L-dist,3.7,.55),-n)[0] is None
 for dist in(16.2,20,30,40):
  assert new.ray_cast(point(P,L-dist,6.9,.55),-n)[0] is None
 return {'editable_meshes':len(objs),'five_high_windows':5,'visible_blue_wall_m2':round((EXTENT-.045)*(TOP-LOW),2),'original_wall_support_rays':supports,'actual_glass_frame_wall_rays':rays,'unmodified_ground_west_controls':9}
