"""B025 external visible roof-edge return shapes; no inferred connections."""
import bpy,bmesh
from mathutils import Vector
from refine_testing_nw_2027 import frames
COL='B025 · 测试楼 | 西檐外露下返轮廓'
MARK='B025西檐实见下返'
MAT='测试楼 · 西檐外露浅灰轮廓'
# tuple: left u, right u, top z, left bottom z, right bottom z, projected width
RUNS=((10.82,15.02,20.20,18.48,17.35,.30),
      (17.34,19.86,20.23,18.50,18.10,.30))
D0,D1=.475,.775
SOURCE='校方2026年10月29–30日秋运会原片01142846oc0j.jpg（6592×4395）；可辨两组倒U浅灰外露轮廓，端点止于照片可见部分。'
def _path(row):
 a,b,z,lo,hi,w=row
 return ((a,lo),(a,z),(b,z),(b,hi))
def _profile(row):
 a,b,z,lo,hi,w=row;h=w/2
 # one continuous concave profile of four connected segments, no overlapping primitive boxes
 return ((a-h,lo),(a+h,lo),(a+h,z-h),(b-h,z-h),(b-h,hi),
          (b+h,hi),(b+h,z+h),(a-h,z+h))
def apply_testing_west_return_runs(scene,layers):
 if bpy.data.collections.get(COL):return check_testing_west_return_runs(scene,layers)
 root,faces=frames(scene,layers);f=faces['east_leg']
 assert bpy.data.collections.get('B025 · 测试楼 | 东翼西面顶排末段实见双窗'), 'apply after latest west top extension'
 dep=bpy.context.evaluated_depsgraph_get()
 for row in RUNS:
  for u in row[:2]:
   hit,p,_,_,ob,_=scene.ray_cast(dep,f.p(u,1.,19.43),-f.n,distance=1.)
   assert hit and ob.get('B025西北墙窗实证') and ob.get('范围类别')=='檐边' and .477<f.loc(p)[1]<.483,(u,ob.name if hit else None)
 c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c)
 c['来源']=SOURCE;c['范围']='两组照片直接可见浅色下返外轮廓；深度、截面、安装方式为展示估计；不定义功能、不连接设备、不推测不可见管段。'
 m=bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
 m.diffuse_color=(.66,.70,.70,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.74
 for i,row in enumerate(RUNS,1):
  q=_profile(row);n=len(q)
  verts=[f.p(u,d,z) for d in (D0,D1) for u,z in q]
  anchor=sum(verts,Vector())/len(verts)
  faces0=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
  name=f'测试楼西檐 · 实见浅灰下返轮廓 {i:02d}'
  mesh=bpy.data.meshes.new(name);mesh.from_pydata([v-anchor for v in verts],[],faces0);mesh.materials.append(m);mesh.update()
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
  o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.location=anchor
  o[MARK]=True;o['序号']=i;o['证据范围']='可见投影端部，不解释实际截断或连接'
 bpy.context.view_layer.update()
 return check_testing_west_return_runs(scene,layers)
def check_testing_west_return_runs(scene,layers):
 root,faces=frames(scene,layers);f=faces['east_leg'];c=bpy.data.collections[COL];assert len(c.objects)==2
 dep=bpy.context.evaluated_depsgraph_get();n=0;eave=0;clear=0
 def hit(u,z,expect):
  ok,p,_,_,ob,_=scene.ray_cast(dep,f.p(u,1.,z),-f.n,distance=1.)
  assert ok and ((ob==expect and abs(f.loc(p)[1]-D1)<.002) if expect else not ob.get(MARK)),(u,z,ob.name if ok else None)
 for o in c.objects:
  row=RUNS[o['序号']-1];a,b,z,lo,hi,w=row
  assert o.type=='MESH' and o.parent==root and o.get(MARK) and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert len(bm.verts)==16 and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  q=[f.loc(o.matrix_world@v.co) for v in o.data.vertices]
  assert all(a-w/2-.002<=u<=b+w/2+.002 and D0-.002<=d<=D1+.002 and min(lo,hi)-.002<=zz<=z+w/2+.002 for u,d,zz in q)
  for u in (a+.15,(a+b)/2,b-.15):
   hit(u,z,o);n+=1
  for u,low in ((a,lo),(b,hi)):
   for zz in (low+.12,(z+low)/2,19.43):
    hit(u,zz,o);n+=1
   # existing outer eave contacts shallow back edge; near parallel outside legs remains open
   hit(u-.25 if u==a else u+.25,19.43,None);clear+=1
   eave_ob=[p for p in root.children if p.get('范围类别')=='檐边' and p.get('立面方向')=='east_leg']
   assert len(eave_ob)==1
   item=eave_ob[0].evaluated_get(dep);inv=item.matrix_world.inverted()
   ok,p,_,_=item.ray_cast(inv@f.p(u,1.,19.43),inv.to_3x3()@(-f.n),distance=1.)
   assert ok and abs(f.loc(item.matrix_world@p)[1]-.48)<.002;eave+=1
  # U remains open inside, no artificial broad panel at top-window height.
  hit((a+b)/2,18.80,None);clear+=1
 return {'visible_west_edge_returns':2,'closed_editable_meshes':2,'scene_visible_shape_probes':n,'existing_eave_contact_probes':eave,'open_interior_and_clear_side_probes':clear}
