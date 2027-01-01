"""B006 observed west court's northern wing south-facing short return.

2022 school photo two top openings and one next-row opening; 2026 photo
confirms overall unchanged wing geometry, not these individual windows.
Only a locally recessed outer skin is added; no through-wall opening claimed.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teaching_5 import frame,INNER,REAR,FIRST,PITCH,H
from refine_testing_nw_2027 import Face,Mesh,panel,window_mesh

COL="B006 · 教5楼 | 西北翼内折返可辨窗"
MARK="B006西北翼内折返实证"
PREFIX="教5西北翼内折返 · "
PHOTO_A="https://ser.cugb.edu.cn/upload/resources/image/2022/04/08/200224.jpeg?r=1649386857785"
PHOTO_B="https://ser.cugb.edu.cn/upload/resources/image/2022/04/08/200225.jpeg?r=1649386857785"
PHOTO_C="https://www.cugb.edu.cn/u/cms/www/202612/071723283eyc.jpg"
OLD="B006 · 西侧凹口估设"
S0,S1=.012,5.068
Z0,Z1=.003,18.812
# Photo A: near-corner two top-row windows and clearly seen lower first
# opening. The lower other axis vanishes behind branches; not extrapolated.
WW=((1.24,.93,FIRST+2*PITCH,H),(1.24,.93,FIRST+3*PITCH,H),
    (2.90,.94,FIRST+3*PITCH,H))
MATS={
    "wall":"教5楼 · 浅墙侧面", "sill":"教5楼 · 石材收口",
    "brown":"教5楼 · 红棕窗裙", "dark":"教5楼 · 室内与下口",
    "glass":"教5楼 · 青灰窗 01","glass2":"教5楼 · 青灰窗 03",
    "frame":"教5楼 · 灰铝窗框",
}

def reference(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B006"]
    assert root.get("地图ID")=="w171762249"
    old=scene.objects[OLD];assert old.parent==root
    orig,u,v=frame(layers)
    pts=[old.matrix_world@p.co for p in old.data.vertices]
    bounds=[((p-orig).dot(u),(p-orig).dot(v),p.z) for p in pts]
    # The original combined two return wall boxes are not removed/masked.
    xx=[q[0] for q in bounds if q[0]>0]
    assert len(set(round(q,3) for q in xx))==2
    assert abs(min(xx)-(INNER-.015))<.001
    assert abs(max(xx)-(INNER+.435))<.001
    assert abs(min(q[1] for q in bounds)-REAR)<.001
    assert abs(max(q[1] for q in bounds)+16.70)<.001
    a=orig+u*(INNER-.015)+v*REAR
    b=orig+u*(INNER-.015)+v*(-16.70)
    f=Face(a.xy,b.xy)
    assert f.n.dot(-u)>.99999 and abs(f.w-5.08)<.001
    return root,old,f

def finish(mesh,name,col,root,mats,kind):
    # Reuse the same tested closed box mesh implementation as B025, but give
    # every new object its own namespace and source metadata.
    obj=mesh.finish(PREFIX+name,col,root,mats,kind,"north_return_south")
    obj.name=PREFIX+name
    obj.data.name=PREFIX+name
    if "B025西北墙窗实证" in obj:del obj["B025西北墙窗实证"]
    obj[MARK]=True
    return obj

def apply_teach5_north_return_2027(scene,layers):
    if bpy.data.collections.get(COL):return check_teach5_north_return_2027(scene,layers)
    root,old,f=reference(scene,layers)
    # Check the extended plain lower face really is the existing unmodeled slab,
    # not a previously modeled door/window that would be covered.
    scene.view_layers[0].update();dg=bpy.context.evaluated_depsgraph_get()
    for s in (.34,1.24,2.90,4.6):
        for z in (1.0,4.0,8.0,10.5):
            hit,_,_,_,ob,_=scene.ray_cast(dg,f.p(s,.6,z),-f.n,distance=.7)
            assert hit and ob==old,(s,z,ob.name if hit else None)
    mats={k:bpy.data.materials.get(v) for k,v in MATS.items()}
    assert all(mats.values())
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col["照片"]=PHOTO_A+" | "+PHOTO_B+" | "+PHOTO_C
    col["范围"]="2022年3月23日东操场两机位。西北翼朝南折返，顶排两个、次顶排一处明确窗。2026雪景复核总体翼部；逐窗现状未独立验证。"
    col["边界"]="仅局部浅凹窗外皮，尺寸视觉估配。不推断较低窗、树遮区域或内部；老楼体、原屋顶和既有窗口不修改。"
    finish(panel(f,S0,S1,Z0,Z1,WW),"浅米实体墙",col,root,mats,"墙板")
    for i,(s,w,z,h) in enumerate(WW):
        finish(window_mesh(f,s,w,z,h),f"实景凹窗{i+1:02}",col,root,mats,"凹窗")
        m=Mesh()
        m.box(f,s-w/2-.02,s+w/2+.02,.215,.25,z-.99,z-.082,"brown")
        finish(m,f"红棕窗裙{i+1:02}",col,root,mats,"窗裙")
    scene.view_layers[0].update()
    return check_teach5_north_return_2027(scene,layers)

def check_teach5_north_return_2027(scene,layers):
    root,old,f=reference(scene,layers)
    col=bpy.data.collections[COL]
    obs=list(col.objects)
    assert len(obs)==7 and all(o.get(MARK) and o.parent==root and o.type=="MESH" for o in obs)
    dg=bpy.context.evaluated_depsgraph_get()
    def cast(s,z,expected):
        hit,p,n,i,o,m=scene.ray_cast(dg,f.p(s,.6,z),-f.n,distance=.7)
        assert hit and o.get(MARK),(s,z,hit,o and o.name)
        assert o.data.materials[o.data.polygons[i].material_index].name in [MATS[k] for k in expected],(s,z,o.name,i)
        return 1
    glass=frame_n=skirts=solid=0
    for s,w,z,h in WW:
        for du in (-w*.25,w*.25):
            for dz in (.43,1.05):
                glass+=cast(s+du,z+dz,("glass","glass2"))
        frame_n+=cast(s,z+.8,("frame",))
        skirts+=cast(s,z-.44,("brown",))
    for s,z in ((.34,15.02),(4.60,16.80),(4.5,13.24),(2.90,FIRST+2*PITCH+.8),(2.05,15.8)):
        solid+=cast(s,z,("wall",))
    for s in (.34,1.24,2.90,4.6):
        for z in (1.0,4.0,8.0,10.5):solid+=cast(s,z,("wall",))
    # Source wall remains behind skin and is not removed by a Boolean or mask.
    # Only ray against original mesh to establish supporting actual geometry.
    ev=old.evaluated_get(dg);inv=ev.matrix_world.inverted()
    for s,z in ((1.24,8.),(2.90,8.),(4.3,8.),(1.24,16.7),(2.90,16.7)):
        hit,p,n,i=ev.ray_cast(inv@f.p(s,.8,z),inv.to_3x3()@(-f.n),distance=1.8)
        assert hit and abs(f.loc(ev.matrix_world@p)[1])<.005
    return {"new_meshes":len(obs),"observed_windows":len(WW),
            "native_glass":glass,"native_frames":frame_n,"native_skirts":skirts,
            "solid_unknown":solid,"old_support":5}
