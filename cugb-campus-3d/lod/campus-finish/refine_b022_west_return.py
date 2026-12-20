"""B022: refine only the actually visible southwest short return. No full west or north claim."""
import math
import bpy
from mathutils import Vector
from build_blender import collection
from build_east_gate import Batches
from facade_landmarks import Block
from refine_canteens import window,clerestory,louvres
CODE="B022"
OSM="w299166891"
COL="B022 · 西南折面 | 教工餐厅"
REF="098/6664820/r · 101/6664817/l · 102/6664816/l"
TAG="B022西南折面"
RUN=8.05
WINDOWS=((1.60,.92,1),(4.03,1.31,2),(6.42,.94,1))
PILASTERS=(2.76,5.30)
def frame(layers):
    rec,=(r for r in layers["buildings"] if r["archive_code"]==CODE)
    assert rec["key"]==OSM
    a,r,rb,ab=[Vector((*rec["polygon"][0][i],.066)) for i in (3,2,1,0)]
    length=((rb-r).length+(ab-a).length)/2
    north=a.lerp(ab,RUN/length)
    g=Block.__new__(Block)
    g.id=CODE
    g.c=(a+north)/2
    g.u=(a-north).normalized()
    g.v=Vector((-g.u.y,g.u.x,0))
    g.w=(north-a).length
    g.rot=math.atan2(g.u.y,g.u.x)
    assert g.v.x>.99 and g.u.y<-.99
    return g
def apply_b022_west_return(scene,parent,layers):
    g=frame(layers)
    g.root,=(o for o in scene.objects if o.get("档案编号")==CODE)
    assert g.root.get("地图ID")==OSM and not g.root.get(TAG)
    g.col=collection(COL,parent)
    g.col["参考站号及立方体面"]=REF
    g.col["做法"]="只做西南翼西向短段，估设三窗和柱间装饰；保留原屋檐、路面与南门。"
    # Share the main hall's exact established palette; do not create material duplicates.
    palette={"carbon":"底槽","light":"浅色分缝板","louvre":"水平百叶","sash":"深色窗框",
             "glass":"冷灰玻璃","soffit":"檐板","ramp":"防滑坡板"}
    g.mat={k:bpy.data.materials["双餐厅 · "+n] for k,n in palette.items()}
    g.b=Batches(g.col)
    h=g.w/2
    for d,width,n in WINDOWS:window(g,"西南折面窄窗",h-d,0,2.02,width,1.44,n=n)
    for d in PILASTERS:clerestory(g,"西南折面石柱",h-d,0,3.76)
    # Continuation on the perpendicular face; connects at the existing south
    # blade edge rather than introducing a second/free-standing full column there.
    g.box("西南转角百叶回边暗芯","carbon",h-.35,.01,1.83,.46,.11,3.62)
    for i in range(1,40):
        g.box("西南转角百叶回边","louvre",h-.395,.012,.092*i,.35,.173,.054)
    louvres(g,"西南翼北端西向百叶",h-7.71,-.04,3.64)
    obs=g.b.flush()
    for o in obs:
        o.data.transform(g.root.matrix_world.inverted())
        o.parent=g.root
        o[TAG]=True
    g.root[TAG]=REF
    return len(obs)
def check_b022_west_return(scene,layers):
    root,=(o for o in scene.objects if o.get("档案编号")==CODE)
    assert root.get("地图ID")==OSM and root.get(TAG)==REF
    g=frame(layers)
    col=bpy.data.collections[COL];obs=set(col.objects)
    assert col["参考站号及立方体面"]==REF
    assert len(obs)>=11
    assert all(o.parent==root and o.get(TAG) and o.type=="MESH" and o.data.polygons and not o.hide_render for o in obs)
    assert not any(o.type=="FONT" for o in obs)
    h=g.w/2
    assert bpy.context.window.scene==scene
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    cases=[(d+width*((i+.5)/n-.5),2.18,"西南折面窄窗 · 窗面") for d,width,n in WINDOWS for i in range(n)]
    cases += [(d+.13,1.88,"西南折面石柱 · 浅石挂面") for d in PILASTERS]
    cases += [(.38,.092*i,"西南转角百叶回边") for i in (5,20,31)]
    cases += [(7.71,.092*i,"西南翼北端西向百叶 · 百叶包柱") for i in (7,29)]
    for d,z,tag in cases:
        hit,_,_,_,o,_=scene.ray_cast(dg,g.p(h-d,-.60,z),g.v,distance=.69)
        assert hit and o in obs and o.name==CODE+" · "+tag,(d,z,tag,o.name if o else None)
    for d in (9.5,12.5,16.0):
        hit,_,_,_,o,_=scene.ray_cast(dg,g.p(h-d,-.50,1.8),g.v,distance=.83)
        assert hit and o not in obs and o.parent==root,(d,o.name if o else None)
    return {"visible_new_rays":len(cases),"retained_long_wall_rays":3,
            "editable_meshes":len(obs),"windows":len(WINDOWS),"pale_dividers":len(PILASTERS)}
