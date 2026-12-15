"""Remove full-size icosphere silhouettes from Senyuan's remaining 18 proxies.

No tree moves: original linked mesh data and transforms stay live; disabling the
new GN modifier restores a proxy. Geometry-only forms, no species inference.
"""
from collections import Counter
import bpy,math,random
from mathutils import Vector
from build_east_gate import Batches,noise_mat
from refine_east_tree_crowns import _instances
from refine_diagonal_grove import LIB as SPRAYS,UP,_mid
from refine_senyuan_ginkgos import SEN,PLAN,ring,TURF
from refine_dongxu_sward import signed_clearance

GROUP="森园 · 树冠透空与林下接地"
LIB="森园 · 可编辑折叶点母版"
STAMP="森园 · 以分枝替换球冠"
IDS=tuple(i for i in range(41,61) if i not in PLAN)
# The survey confirms contrasting cover types across the grove, not site labels.
FORMS={41:"展",43:"展",44:"阔",45:"阔",46:"紫",47:"阔",49:"展",
       50:"阔",51:"阔",52:"锥",53:"阔",54:"阔",55:"展",56:"锥",57:"阔",
       58:"阔",59:"阔",60:"阔"}

def _purple(lib):
    proto=bpy.data.objects["斜路阔 · 连枝折叶 1"]
    mesh=proto.data.copy();mesh.name="森园 · 暗紫叶与铜绿新叶"
    for j,(dark,light) in enumerate((("311d21","5b3035"),("482328","794443"),
                ("5d2a2d","9e4c3d"),("513531","86614b"))):
        mesh.materials[j]=noise_mat(f"森园 · 紫叶层{j}",dark,light,.78,3.6,85,.001)
    ob=bpy.data.objects.new(mesh.name,mesh);lib.objects.link(ob)
    return ob

def _caps(scene):
    return [scene.objects[f"树冠 {i:03d}"] for i in IDS]

def _high_stems(scene,polygon):
    o=scene.objects['自然分枝树干'];pts=[o.matrix_world@v.co for v in o.data.vertices]
    for j in range(0,len(pts),16):
        a=_mid(pts[j:j+8])
        if signed_clearance(a.x,a.y,polygon)<0:continue
        b=_mid(pts[j+8:j+16])
        yield a,b,(pts[j]-a).length

def _replace_proxy(cap,base,pts,lib,form):
    """Use a source point mesh for GN, not the old 42 proxy vertices."""
    source=_instances("森园原位 · "+cap.name+" · 可编辑叶点",pts,base,lib)
    ng=source.modifiers[0].node_group
    mod=cap.modifiers.new(STAMP,"NODES");mod.node_group=ng
    source.modifiers.remove(source.modifiers[0])
    nodes=ng.nodes;links=ng.links
    info=nodes.new("GeometryNodeObjectInfo")
    info.transform_space="ORIGINAL";info.inputs["Object"].default_value=source
    info.inputs['As Instance'].default_value=False;info.label="枝端采样点"
    inst,=[n for n in nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"]
    links.new(info.outputs["Geometry"],inst.inputs["Points"])
    cap[STAMP]=len(pts);cap['森园冠型']=form

def apply_senyuan_canopy(scene,parent=None,data=None):
    assert GROUP not in bpy.data.collections and SEN in bpy.data.collections and SPRAYS in bpy.data.collections
    view=scene.view_layers[0];view.update()
    polygon=ring(scene)
    col=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(col)
    lib=bpy.data.collections.new(LIB);lib.use_fake_user=True
    col["资料"]="https://www.cugb.edu.cn/pano/qjxy/b/ 012/6664906 b：森园蓝牌后的针叶、暗紫和明绿阔叶、开敞下部。"
    col["边界"]="18 个已有示意冠改用折叶实例，原球网格保留在可关闭的节点下。冠形、位置对应仅理想化，不将树种绑定到单株。"
    p=_purple(lib);bark=bpy.data.materials["浅沟棕灰树皮"]
    wood=Batches(col)
    for i,cap in zip(IDS,_caps(scene)):
        stem=scene.objects[f"树干 {i:03d}"];form=FORMS[i]
        assert len(cap.data.vertices)==42 and not cap.modifiers and cap["source"]=="概念绿化"
        assert (cap.location.xy-stem.location.xy).length<.0001
        base=p if form=="紫" else bpy.data.objects[f"斜路{form} · 连枝折叶 {1+i%2}"]
        rng=random.Random(6664906+i*101)
        inv=cap.matrix_world.inverted();spots=[]
        start=stem.matrix_world@Vector((0,0,max(v.co.z for v in stem.data.vertices)))
        assert signed_clearance(start.x,start.y,polygon)>3.3
        height=max(start.z+2.59,cap.location.z+cap.scale.z+rng.uniform(.16,.78))
        radius=rng.uniform(1.62,2.22) if form!="锥" else 1.38
        tip=Vector((start.x+rng.uniform(-.19,.23),start.y+rng.uniform(-.18,.19),height))
        start.z-=.035
        fork=start.lerp(tip,.47)+Vector((.12,-.08,.04))
        tag=f"森园 {i:03d} · 接原树的渐细分枝"
        def branch(a,b,r0,r1,sides=6):
            wood.tube(tag,bark,a,b,r0,r1,sides)
        def spray(a,d):
            direction=inv.to_3x3()@d.normalized()
            direction.normalize();sc=rng.uniform(.81,1.21)/max(cap.scale)
            rot=(rng.uniform(-1.57,1.6),-math.asin(max(-1,min(1,direction.z))),math.atan2(direction.y,direction.x))
            spots.append((inv@a,(sc,sc*1.13,sc*1.04),rot))
        branch(start,fork,.147,.076,10);branch(fork,tip,.076,.013,9)
        for j in range(18):
            t=.11+.85*((j+rng.uniform(.13,.85))/18)
            u=start.lerp(fork,t/.47) if t<.47 else fork.lerp(tip,(t-.47)/.53)
            ang=i+j*2.39996+rng.uniform(-.27,.28)
            along=Vector((math.cos(ang),math.sin(ang),0));side=along.cross(UP)
            amp=(1-.85*t**1.67) if form=="锥" else (.40+.57*math.sin(math.pi*t))
            reach=radius*amp*rng.uniform(.74,1.04)
            rise=(.16 if form=="展" else .41)+rng.uniform(.10,.45)
            end=u+along*reach+UP*rise
            mid=u.lerp(end,.38)+side*rng.uniform(-.13,.13)-UP*.10
            branch(u,mid,.049*(1.-.48*t),.023)
            branch(mid,end,.023,.006)
            for k in range(4):
                q=mid.lerp(end,(k+.36)/4);sgn=1 if k%2 else -1
                d=along*rng.uniform(.15,.46)+side*rng.uniform(.26,.59)*sgn+UP*rng.uniform(.09,.38)
                terminal=q+d
                branch(q,terminal,.015,.004,5)
                for k0 in range(6):
                    origin=q.lerp(terminal,(k0+.07)/5.25)
                    direction=d+along*rng.uniform(-.29,.65)+side*rng.uniform(-.51,.64)+UP*rng.uniform(-.32,.41)
                    spray(origin,direction)
        _replace_proxy(cap,base,spots,lib,form)
    # Ground the pre-existing tall trees under the canopy without replacing,
    # reassigning, moving or shrinking the 17 mature crown point sets.
    n=0
    for a,b,r in _high_stems(scene,polygon):
        q=a.copy();q.z=.008
        wood.tube("森园 · 旧分枝树干接草皮",bark,q,a.lerp(b,.019),r*1.21,r*.991,10)
        n+=1
    assert n==17
    wood.flush();col["补接原树颈"]=n
    view.update()
    return col

def check_senyuan_canopy(scene,data=None):
    col=bpy.data.collections[GROUP];lib=bpy.data.collections[LIB]
    assert len(col.objects)==len(IDS)+1 and len(lib.objects)==len(IDS)+1
    assert all(not o.hide_render for o in col.objects)
    polygon=ring(scene);names={ob.name:ob for ob in _caps(scene)}
    view=scene.view_layers[0];view.update()
    actual=Counter();gap=100.
    for ob in names.values():
        assert not ob.hide_render and not ob.hide_get(view_layer=view)
        assert len(ob.data.vertices)==42 and ob.modifiers[STAMP].type=="NODES"
        assert ob[STAMP]==432
        ev=ob.evaluated_get(view.depsgraph)
        assert not ev.data.polygons
    for entry in view.depsgraph.object_instances:
        if not entry.is_instance or not entry.parent:continue
        key=entry.parent.original.name
        if key not in names:continue
        actual[key]+=1;m=entry.matrix_world;v=m.translation
        # All source sprays are shorter than .80 m along any axis.
        gap=min(gap,signed_clearance(v.x,v.y,polygon)-.8*max(m.to_scale()))
    assert actual==Counter({key:o[STAMP] for key,o in names.items()})
    assert gap>.38,gap
    from check_diagonal_grove import _bvh
    old=list(_high_stems(scene,polygon))
    turf=_bvh([scene.objects[TURF]])
    collars=_bvh([scene.objects["森园 · 旧分枝树干接草皮"]])
    assert len(old)==17
    for a,b,r in old:
        q=a.copy();q.z=-.10
        h=collars.ray_cast(q,UP,.28)[0];t=turf.ray_cast(q,UP,.28)[0]
        assert h and t and h.z<t.z
    return dict(proxy_canopies_reworked=len(names),new_sprigs=sum(actual.values()),
                old_tree_bases_grounded=len(old),turf_margin_lower_bound_m=round(gap,3))
