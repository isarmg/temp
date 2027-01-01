"""Reversible actual grass gaps through the visually confirmed east stepping-stone section."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_xinshengdai_paths import FLOOR,check as check_old_path
from refine_xinshengdai_fossilwood import signature,check as check_old_fossil
from refine_xinshengdai_east_rock import check as check_old_rock
COL='新生代广场 · 东支实见草缝'
CUT='东支园路 · 草缝刀体（隐藏）'
MOD='东支实见草缝 · 可逆差集'
GRASS='新生代广场 · 原边界草皮'
# Horizontal registration to the existing east branch. Gap width conservative:
# not a survey or inferred exact count along unobservable extents. Seam excluded.
GAPS=((-9.512,-9.420),(-9.106,-9.018),(-8.770,-8.686),(-8.424,-8.352),
      (-8.048,-7.972),(-7.661,-7.589),(-6.967,-6.889),(-6.652,-6.580),
      (-6.433,-6.366),(-6.172,-6.066),(-5.804,-5.671),(-5.408,-5.287),
      (-5.016,-4.874),(-4.620,-4.516),(-4.228,-4.139),(-3.852,-3.733),
      (-3.436,-3.360),(-3.103,-2.997))
Y0,Y1=253.35,255.08
Z0,Z1=-.08,.10
UP=Vector((0,0,1))
def evaluated(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();bm=bmesh.new();bm.from_mesh(me)
 assert all(ed.is_manifold for ed in bm.edges);vol=bm.calc_volume(signed=True);bm.free()
 tree=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons])
 e.to_mesh_clear();return tree,vol
def protect(s):return {n:signature(s.objects[n]) for n in (FLOOR,GRASS,'新生代广场','OSM 校园地表','自然分枝树干','分段绿篱（非逐株定位）')}
def hit(tree,x,y):return tree.ray_cast(Vector((x,y,.4)),-UP,.6)[0]
def apply(scene):
 root=scene.objects[FLOOR];assert MOD not in root.modifiers and not bpy.data.collections.get(COL)
 bpy.context.view_layer.update();old,vol=evaluated(root);assert vol>1
 c=bpy.data.collections.new(COL);scene.collection.children.link(c)
 c['说明']='官方2022鑫园近景及2023全景098/f,r、099/f同场地证据；仅东支直段可辨草缝，原曲径中心线、高度、分岔、地表、树和展品保持。'
 c['原签名']=str(protect(scene));c['原修改器']=list(q.name for q in root.modifiers);c['原体积']=vol
 vv=[];ff=[]
 for x0,x1 in GAPS:
  offs=len(vv);vv.extend((x,y,z) for z in (Z0,Z1) for x,y in ((x0,Y0),(x1,Y0),(x1,Y1),(x0,Y1)))
  ff.extend(tuple(i+offs for i in face) for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
  for y in (253.84,254.12,254.40,254.62):
   p=hit(old,(x0+x1)/2,y);assert p is not None and abs(p.z-.05969)<.001,(x0,x1,y,p)
 m=bpy.data.meshes.new(CUT);m.from_pydata(vv,[],ff);m.update()
 cut=bpy.data.objects.new(CUT,m);c.objects.link(cut);cut.display_type='WIRE';cut.hide_render=True;bpy.context.view_layer.update();cut.hide_set(True)
 mod=root.modifiers.new(MOD,'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.context.view_layer.update()
 return check(scene)
def check(scene,check_old=True):
 root=scene.objects[FLOOR];c=bpy.data.collections[COL];mod=root.modifiers[MOD];cut=mod.object
 assert len(c.objects)==1 and cut.name==CUT and cut.hide_get() and cut.hide_render,(len(c.objects),cut.name,cut.hide_get(),cut.hide_render)
 assert str(protect(scene))==c['原签名'] and [q.name for q in root.modifiers if q!=mod]==list(c['原修改器'])
 assert mod.operation=='DIFFERENCE' and mod.solver=='EXACT' and mod.show_viewport and mod.show_render
 bm=bmesh.new();bm.from_mesh(cut.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0 and len(bm.verts)==8*len(GAPS);bm.free()
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tree,vol=evaluated(root);assert .075<c['原体积']-vol<.22
 grass=BVHTree.FromObject(scene.objects[GRASS],dg)
 gaps=slabs=ret=restored=0
 for x0,x1 in GAPS:
  for x in (x0+.015,(x0+x1)/2,x1-.015):
   for y in (253.84,254.12,254.40,254.62):
    assert hit(tree,x,y) is None
    g=hit(grass,x,y);assert g is not None and abs(g.z-.024)<.001
    ok,p,_,_,ob,_=scene.ray_cast(dg,(x,y,.15),-UP,distance=.20)
    assert ok and ob.name==GRASS and abs(p.z-.024)<.001,(x,y,p,ob.name if ob else None);gaps+=1
 for (a,b),(d,e) in zip(GAPS,GAPS[1:]):
  for x in (b+.025,(b+d)/2,d-.025):
   for y in (253.84,254.12,254.40,254.62):
    p=hit(tree,x,y);assert p is not None and abs(p.z-.05969)<.001
    ok,q,_,_,ob,_=scene.ray_cast(dg,(x,y,.15),-UP,distance=.20)
    assert ok and ob==root and abs(q.z-.05969)<.001,(x,y,q,ob.name if ob else None);slabs+=1
 # Entire old path away from local cuts: nominal control points with original mesh.
 for x,y in ((-53.905,243.1),(-47.404,254.762),(-36.804,263.579),(-51.38,274.408),(-27.206,260.999),(-17.129,261.153),(-14.588,264.099),(-13.281,254.966),(-10.3,254.23),(-2.5,254.23),(1.825,253.942)):
  p=hit(tree,x,y);assert p is not None and abs(p.z-.05969)<.001,(x,y,p);ret+=1
 mod.show_viewport=False
 try:
  bpy.context.view_layer.update();old,v0=evaluated(root);assert abs(v0-c['原体积'])<.0002
  for a,b in GAPS:
   for y in (253.84,254.12,254.40,254.62):
    p=hit(old,(a+b)/2,y);assert p is not None and abs(p.z-.05969)<.001;restored+=1
 finally:mod.show_viewport=True;bpy.context.view_layer.update()
 old={}
 if check_old:
  old=dict(path=check_old_path(scene),fossil=check_old_fossil(scene),rock=check_old_rock(scene))
 return dict(new_hidden_editable_cutter=1,open_grass_gaps=len(GAPS),visible_nominal_section_m=round(GAPS[-1][1]-GAPS[0][0],3),gap_scene_rays=gaps,retained_slab_scene_rays=slabs,retained_other_path_rays=ret,reversible_historical_surface_rays=restored,actual_removed_volume_m3=round(c['原体积']-vol,5),old=old)
