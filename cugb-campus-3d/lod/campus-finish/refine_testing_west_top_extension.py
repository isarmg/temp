"""B025 west-facing east wing: two additional clearly observed end bays in the top row."""
import bpy,bmesh
from mathutils import Vector
from refine_testing_nw_2027 import frames,Mesh,panel,window_mesh,MATS,MARK,ELEV
COL='B025 · 测试楼 | 东翼西面顶排末段实见双窗'
LABEL='东翼西面顶排末段'
SOURCE='校方2026-10-29/30秋运会6592×4395原片01142846oc0j.jpg，西向东翼顶排末两窗；2025-04-15原片263760.jpeg侧证整列延续。旧13窗及屋面保留。'
S0,S1=17.28,23.65
Z0,Z1=16.42,19.08
WINS=((18.96,1.86,ELEV[3],1.25),(22.13,1.91,ELEV[3],1.25))

def support(scene,f,root,dep):
 owner=root.evaluated_get(dep);inv=owner.matrix_world.inverted();count=0
 for s in (S0+.10,(S0+S1)/2,S1-.10):
  for z in (Z0+.12,(Z0+Z1)/2,Z1-.12):
   hit,p,_,_=owner.ray_cast(inv@f.p(s,.5,z),inv.to_3x3()@(-f.n),distance=.8)
   assert hit and abs(f.loc(owner.matrix_world@p)[1])<.005,(s,z,'old building support');count+=1
 return count

def apply_testing_west_top_extension(scene,layers):
 if bpy.data.collections.get(COL):return check_testing_west_top_extension(scene,layers)
 root,fs=frames(scene,layers);f=fs['east_leg'];assert S1<f.w
 deps=bpy.context.evaluated_depsgraph_get();support(scene,f,root,deps)
 # Unclaimed span only: verify no existing detailed skin (old generic wall/panes may show).
 for u,w,z,h in WINS:
  for q in (u-w*.24,u,u+w*.24):
   ok,p,_,_,ob,_=scene.ray_cast(deps,f.p(q,.33,z+h*.49),-f.n,distance=.39)
   assert ok and not ob.get(MARK) and f.loc(p)[1]<.10,(q,z,ob.name if ok else None,'old detailed window already there')
 mats={k:bpy.data.materials.get(v) for k,v in MATS.items()};assert all(mats.values())
 c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c);c['照片']=SOURCE
 # Same external wall skin profile and material as verified prior 4-window top row. No change to old template.
 panel(f,S0,S1,Z0,Z1,WINS).finish(LABEL+' · 实体浅米墙',c,root,mats,'墙板','east_leg')
 for i,(u,w,z,h) in enumerate(WINS):window_mesh(f,u,w,z,h).finish(LABEL+f' · 可辨末窗{i+1:02}',c,root,mats,'凹窗','east_leg')
 b=Mesh()
 for z,h in ((ELEV[3]-.19,.075),(ELEV[3]-.40,.062)):b.box(f,S0,S1,.215,.272,z,z+h,'brown')
 b.finish(LABEL+' · 双浅棕横腰线',c,root,mats,'腰线','east_leg')
 bpy.context.view_layer.update();return check_testing_west_top_extension(scene,layers)

def check_testing_west_top_extension(scene,layers):
 root,fs=frames(scene,layers);f=fs['east_leg'];c=bpy.data.collections[COL];assert len(c.objects)==4
 for o in c.objects:
  assert o.type=='MESH' and o.parent==root and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  for v in o.data.vertices:
   s,d,z=f.loc(o.matrix_world@v.co);assert S0-.002<=s<=S1+.002 and Z0-.002<=z<=Z1+.002 and d<.30,(o.name,s,d,z)
 deps=bpy.context.evaluated_depsgraph_get();n=0;wall=0;belts=0
 def hit(q,z,kind,mat,dmin,dmax):
  ok,p,_,i,o,_=scene.ray_cast(deps,f.p(q,.33,z),-f.n,distance=.34)
  assert ok and o in c.objects.values() and o['范围类别']==kind and o.data.materials[o.data.polygons[i].material_index].name==MATS[mat],(q,z,kind,o.name if ok else None)
  assert dmin<f.loc(p)[1]<dmax
 for u,w,z,h in WINS:
  for q,mat in ((u-w*.24,'glass'),(u+w*.24,'glass2')):
   hit(q,z+h*.49,'凹窗',mat,.124,.128);n+=1
  hit(u,z+h*.49,'凹窗','frame',.186,.192);n+=1
  hit(u-w/2-.05,z+h*.49,'墙板','wall',.213,.217);wall+=1
 for x in (S0+.03,(S0+S1)/2,S1-.05):
  for z in (ELEV[3]-.19+.035,ELEV[3]-.40+.03):hit(x,z,'腰线','brown',.270,.274);belts+=1
 # Old top-row patch must meet the new wall/stripe without an uncontrolled gap.
 for s in (S0-.03,S0+.03):
  hit0,p,_,_,o,_=scene.ray_cast(deps,f.p(s,.33,18.78),-f.n,distance=.34)
  assert hit0 and o.get(MARK) and o['范围类别']=='墙板' and .213<f.loc(p)[1]<.217
 return {'additional_west_top_windows':2,'closed_editable_meshes':4,'native_glass_frame_probes':n,'native_wall_probes':wall,'native_belt_probes':belts,'old_source_support_probes':support(scene,f,root,deps),'old_new_skin_seam_probes':2}
