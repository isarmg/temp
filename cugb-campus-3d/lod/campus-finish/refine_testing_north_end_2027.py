"""B025 East wing: north-facing end, six directly visible openings.

Two independent campus sports views (2025 & 2026) resolve staggered axes.
North facade's original generic template is retained but neutralized visually
by a single shallow skin, not removed; unknown is not inferred to be solid.
"""
import bpy
from mathutils import Vector
from refine_testing_nw_2027 import Face,Mesh,panel,frames,MATS

COL="B025 · 测试楼 | 北端短墙六窗"
MARK="B025北端短墙实证"
PREFIX="B025 北端短墙 · "
PHOTO_A="https://ser.cugb.edu.cn/upload/resources/image/2025/04/21/263759.jpeg?r=1745250506133"
PHOTO_B="https://www.cugb.edu.cn/u/cms/www/202611/01142846oc0j.jpg"
PHOTO_C="https://bm.cugb.edu.cn/kxyjy/upload/resources/image/2026/11/27/320538.png"
# s increases from the northeast corner toward the northwest corner;
# dimensions are visual fit to original archival footprint and photo floor pitch.
# Three slim higher staggered slots and three wide lower staggered apertures.
WW=tuple((2.90,1.63,z,1.46) for z in (6.96,10.22,13.48))+tuple(
    (16.14,3.92,z,1.12) for z in (6.27,9.53,12.79))
Z0,Z1=.041,19.55

def reference(scene,layers):
    root,_=frames(scene,layers)
    r,=[a for a in layers["buildings"] if a.get("archive_code")=="B025"]
    q=r["polygon"][0];f=Face(q[0],q[7])
    assert abs(f.w-21.815118)<.001 and f.n.y>.999
    old=scene.objects["B025 · 教11楼 · w338591561 · 示意门窗"]
    assert old.type=="MESH"
    return root,old,f

def own(mesh,name,col,root,mats,kind):
    o=mesh.finish(PREFIX+name,col,root,mats,kind,"north_end")
    o.name=PREFIX+name;o.data.name=PREFIX+name
    if "B025西北墙窗实证" in o:del o["B025西北墙窗实证"]
    o[MARK]=True
    return o

def opening(f,u,w,z,h):
    a,b=u-w/2,u+w/2
    m=Mesh()
    # Real shallow stone returns, not holes through original archive mass.
    m.box(f,a,b,.051,.067,z,z+h,"dark")
    edge=.041
    m.box(f,a,a+edge,.067,.215,z,z+h,"wall")
    m.box(f,b-edge,b,.067,.215,z,z+h,"wall")
    m.box(f,a+edge,b-edge,.067,.215,z+h-.041,z+h,"wall")
    m.box(f,a-.045,b+.045,.049,.28,z-.062,z,"sill")
    fw=.046
    aa,bb=a+.045,b-.045
    m.box(f,aa,aa+fw,.141,.185,z+.024,z+h-.045,"frame")
    m.box(f,bb-fw,bb,.141,.185,z+.024,z+h-.045,"frame")
    for z0,z1 in ((z+.024,z+.024+fw),(z+h-.045-fw,z+h-.045)):
        m.box(f,aa+fw,bb-fw,.141,.185,z0,z1,"frame")
    # No new mullion or indoor fixtures: neither photograph resolves them.
    m.box(f,aa+fw,bb-fw,.103,.127,z+.024+fw,z+h-.045-fw,"glass")
    return m

def apply_testing_north_end_2027(scene,layers):
    if bpy.data.collections.get(COL):return check_testing_north_end_2027(scene,layers)
    root,old,f=reference(scene,layers)
    # Ensure the north face has only the original archive boundary and its
    # generic template, not another detailed window model that would be hidden.
    scene.view_layers[0].update();dg=bpy.context.evaluated_depsgraph_get()
    n_template=0
    for s in (.38,2.,4.5,7.,9.5,12.,14.5,17.,19.5,21.35):
        for z in (2.,5.,8.,11.,14.,15.,18.):
            hit,_,_,_,o,_=scene.ray_cast(dg,f.p(s,.60,z),-f.n,distance=.68)
            assert hit and o in (root,old),(s,z,o and o.name)
            n_template+=o==old
    assert n_template>0
    mats={k:bpy.data.materials.get(v) for k,v in MATS.items()}
    assert all(mats.values())
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col["照片"]=PHOTO_A+" | "+PHOTO_B+" | "+PHOTO_C
    col["范围"]="2025东操场263759；2026秋运会高清图01142846oc0j及11月远景。北短墙独立两错层轴三+三处清晰窗形，其他不开新洞。"
    col["未知面"]="原统一模板不是真实逐窗。中性浅米连贯外皮视觉覆盖原模板，未见区的真实开口状态未知；原楼体、模板及原有各真实细节均不删除、不改。"
    col["应用前示意模板命中"]=n_template
    own(panel(f,.012,f.w-.012,Z0,Z1,WW),"连续中性浅米实墙",col,root,mats,"墙板")
    for i,(s,w,z,h) in enumerate(WW):
        own(opening(f,s,w,z,h),f"可辨暗窗{i+1:02}",col,root,mats,"凹窗")
    # Continuation of the brown north eave is visible on the western half
    # between the tree canopy and north-west corner; only this span modeled.
    m=Mesh()
    m.box(f,8.0,f.w-.012,-.015,.38,19.09,19.33,"brown")
    m.box(f,8.0,f.w-.012,-.015,.48,19.33,19.53,"sill")
    own(m,"可辨西段棕檐肩浅滴水",col,root,mats,"檐边")
    scene.view_layers[0].update()
    return check_testing_north_end_2027(scene,layers)

def check_testing_north_end_2027(scene,layers):
    root,old,f=reference(scene,layers)
    col=bpy.data.collections[COL];obs=list(col.objects)
    assert len(obs)==8 and all(o.type=="MESH" and o.parent==root and o.get(MARK) for o in obs)
    assert col["应用前示意模板命中"]>0
    dg=bpy.context.evaluated_depsgraph_get()
    def cast(s,z,expected):
        hit,p,n,i,o,m=scene.ray_cast(dg,f.p(s,.60,z),-f.n,distance=.68)
        assert hit and o.get(MARK),(s,z,hit,o and o.name)
        assert o.data.materials[o.data.polygons[i].material_index].name in [MATS[k] for k in expected],(s,z,o.name,i)
        return 1
    ng=nf=ns=ne=0
    for s,w,z,h in WW:
        for off in (-w*.25,0,w*.25):
            for dz in (.30*h,.72*h):
                ng+=cast(s+off,z+dz,("glass",))
        nf+=cast(s-w/2+.068,z+.5*h,("frame",))
        ns+=cast(s,z-.03,("sill",))
    unknown=0
    for s in (.4,5.8,9.4,12.4,19.8,21.3):
        for z in (1.,4.,8.2,15.9,17.7):
            unknown+=cast(s,z,("wall",))
    for s in (8.8,14.,20.9):
        ne+=cast(s,19.2,("brown",));ne+=cast(s,19.4,("sill",))
    ev=root.evaluated_get(dg);inv=ev.matrix_world.inverted()
    support=0
    for s,w,z,h in WW:
        hit,p,n,i=ev.ray_cast(inv@f.p(s,.8,z+h*.5),inv.to_3x3()@(-f.n),distance=1.6)
        assert hit and abs(f.loc(ev.matrix_world@p)[1])<.004,(s,z,p)
        support+=1
    return {"new_meshes":len(obs),"observed_openings":len(WW),
            "native_glass":ng,"native_frames":nf,"native_sills":ns,
            "unobserved_neutral_probes":unknown,"native_eaves":ne,"old_mass_support":support,
            "prior_generic_template_probe_hits":col["应用前示意模板命中"]}
