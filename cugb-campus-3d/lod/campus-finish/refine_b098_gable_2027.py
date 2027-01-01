"""B098 long retained building: observed whole dual-slope roof, same estimated peak."""
import bpy,bmesh
from mathutils import Vector
from ground_rough_masses import terrain_geometry,samples,INSERT
from refine_b100_gable_2027 import check_b100_gable_2027
from refine_b099_roof_tone_2027 import check_b099_roof_tone_2027
COL='B098 · 保留匿名窄屋 | 实见双坡屋面'
MARK='B098双坡屋面实证'
MASK='B098原平顶体量可逆保留'
SOURCE='Esri current、49999、34007、41468 原生19/198501/431585同位窄屋双坡连续中轴；既有用户明确保留七根，名称未知。'
TOP=7.54
EAVE=6.90
RIDGE=.52
BOTTOM=-.027
def ref(scene,layers):
 root,=[o for o in scene.objects if o.get('档案编号')=='B098']
 row,=[r for r in layers['buildings'] if r['archive_code']=='B098']
 assert root.get('地图ID')==row['key']=='w1046074494' and row['campus']
 qq=[Vector((*p,0)) for p in row['polygon'][0]];assert len(qq)==4
 # Source archive may start at any corner: select south-west, then north-west.
 k=min(range(len(qq)),key=lambda i:qq[i].x+qq[i].y);qq=qq[k:]+qq[:k]
 if abs(qq[1].x-qq[0].x)>abs(qq[1].y-qq[0].y):qq=[qq[0],qq[3],qq[2],qq[1]]
 w=[root.matrix_world@v.co for v in root.data.vertices]
 assert len(w)==8 and abs(min(p.z for p in w)-BOTTOM)<.001 and abs(max(p.z for p in w)-TOP)<.001
 assert all(min((p.xy-v.xy).length for v in w)<.002 for p in qq)
 assert not root.hide_render and not root.hide_viewport
 assert all(abs((b-a).length-x)<.12 for (a,b),x in zip(zip(qq,qq[1:]+qq[:1]),(13.66,6.72,13.66,6.72)))
 return root,qq
def point(q,u,v,z):
 p=q[0].lerp(q[1],u).lerp(q[3].lerp(q[2],u),v)
 return Vector((p.x,p.y,z))
def mat():
 key='B098 · 实见浅灰双坡屋面';m=bpy.data.materials.get(key) or bpy.data.materials.new(key);m.diffuse_color=(.60,.62,.59,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.82;return m
def apply_b098_gable_2027(scene,layers):
 if bpy.data.collections.get(COL):return check_b098_gable_2027(scene,layers)
 root,q=ref(scene,layers);assert not root.modifiers.get(MASK)
 oldtemp,=[o for o in root.children if '示意门窗' in o.name]
 assert max((oldtemp.matrix_world@p.co).z for p in oldtemp.data.vertices)<EAVE-.1
 group=bpy.data.collections.new(COL);root.users_collection[0].children.link(group);group['来源']=SOURCE
 group['范围']='既有整窄屋同足迹真实双坡视觉修正；旧最高估高不抬升；屋脊横向相对位置有影像，檐/脊高差仅展示估配；不认定建筑名、用途、实测高度和门窗。'
 # Closed one-piece volume, not a raised roof pasted above an unchanged flat top.
 v=[Vector((p.x,p.y,z)) for z in (BOTTOM,EAVE) for p in q]+[point(q,0,RIDGE,TOP),point(q,1,RIDGE,TOP)]
 faces=((3,2,1,0),(0,1,5,4),(1,2,6,9,5),(2,3,7,6),(3,0,4,8,7),(4,5,9,8),(8,9,6,7))
 name='B098 · 窄屋双坡真实体量'
 anchor=sum(v,Vector())/len(v)
 m=bpy.data.meshes.new(name);m.from_pydata([p-anchor for p in v],[],faces);m.materials.append(root.data.materials[0]);m.materials.append(mat());m.update()
 for p in m.polygons:p.material_index=1 if p.index>=5 else 0
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);group.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.location=anchor;o[MARK]=True
 grp=root.vertex_groups.new(name=MASK);grp.add(list(range(len(root.data.vertices))),1.,'REPLACE')
 mod=root.modifiers.new(MASK,'MASK');mod.vertex_group=grp.name;mod.invert_vertex_group=True;mod.use_smooth=False
 bpy.context.view_layer.update()
 return check_b098_gable_2027(scene,layers)
def check_b098_gable_2027(scene,layers):
 root,q=ref(scene,layers);group=bpy.data.collections[COL];o,=group.objects
 assert o.type=='MESH' and o.parent==root and o[MARK] and not o.hide_render
 dp=bpy.context.evaluated_depsgraph_get();mod=root.modifiers[MASK];grp=root.vertex_groups[MASK]
 assert mod.type=='MASK' and mod.vertex_group==grp.name and mod.invert_vertex_group and mod.show_viewport and mod.show_render
 assert not root.evaluated_get(dp).data.vertices and len(root.data.vertices)==8
 assert all(any(g.group==grp.index and g.weight==1 for g in p.groups) for p in root.data.vertices)
 bm=bmesh.new();bm.from_mesh(o.data);assert len(bm.verts)==10 and len(bm.faces)==7 and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 vs=[o.matrix_world@p.co for p in o.data.vertices]
 assert abs(min(p.z for p in vs)-BOTTOM)<.001 and abs(max(p.z for p in vs)-TOP)<.001
 assert {(round(p.x,3),round(p.y,3)) for p in vs if abs(p.z-BOTTOM)<.001}=={(round(p.x,3),round(p.y,3)) for p in q}
 roof_faces=[p for p in o.data.polygons if p.material_index==1];assert len(roof_faces)==2 and all(len(p.vertices)==4 and abs(p.normal.z)<.999 for p in roof_faces)
 terr=terrain_geometry(scene);supports=list(samples(terr,root,BOTTOM))
 assert supports and all(abs(z-BOTTOM-INSERT)<.0001 for z in supports)
 rays=0
 # From below the historical roof-ID overlay, ray intersects only new sloped solid.
 for u in (.08,.22,.40,.56,.75,.92):
  for v in (.08,.20,.36,RIDGE,.70,.86,.94):
   z=EAVE+(TOP-EAVE)*(v/RIDGE if v<=RIDGE else (1-v)/(1-RIDGE))
   q0=point(q,u,v,TOP+.035)
   hit,p,_,i,ob,_=scene.ray_cast(dp,q0,Vector((0,0,-1)),distance=1.0)
   assert hit and ob==o and abs(p.z-z)<.002 and o.data.polygons[i].material_index==1,(u,v,p,ob.name if hit else None)
   rays+=1
 # Opposed roof normals have real positive slope, not a color-only texture.
 ns=[(o.matrix_world.to_3x3()@p.normal).normalized() for p in roof_faces]
 assert all(n.z>.95 for n in ns) and ns[0].xy.dot(ns[1].xy)<-.02
 controls=0
 for code in ('B096','B097','B099','B100','B101','B102'):
  ob,=[b for b in scene.objects if b.get('档案编号')==code]
  assert not ob.get(MARK) and not ob.modifiers.get(MASK)
  controls+=1
 old100=check_b100_gable_2027(scene,layers);old99=check_b099_roof_tone_2027(scene,layers)
 # Recover historical mesh temporarily; prove no geometry/placement edits.
 try:
  mod.show_viewport=False;o.hide_set(True);bpy.context.view_layer.update();assert len(root.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)==8
 finally:
  mod.show_viewport=True;o.hide_set(False);bpy.context.view_layer.update()
 return {'prior_B100':old100,'prior_B099':old99,'visible_gable_meshes':1,'source_archived_flat_vertices':8,'source_peak_kept_m':TOP,'estimated_eave_m':EAVE,'nominal_roof_covered_area_m2':91.88,'actual_roof_slope_rays':rays,'source_ground_probe_count':len(supports),'other_six_retained_roots':controls,'no_new_building_code':True}
