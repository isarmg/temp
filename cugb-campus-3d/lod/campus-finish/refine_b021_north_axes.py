"""B021 north i11 wall: six photo-visible horizontal axes, no vertical or roof revision."""
import json
import bpy
import bmesh
from mathutils import Vector
from refine_dorm17_north import (SCOPE, FLOORS, BAYS, frame, root_of, get_mats,
                                  pane, louvres, check_dorm17_north)
from refine_priority_dorms import attach_meshes, dependencies
from refine_dorm19_arcades import geometry_signature, _surface

ARCHIVE="B021 北长墙 · 原七轴原始网格（仅存档不显示）"
NEW_BAYS=6
PREFIX="北高层 · "
NOTE="2023两端街景、2021独立街景及校方全景同证北长墙六宽轴五窄道；仅修横向窗轴。照片只可清辨12水平阳台带，14名义z带沿用原模型，无实测楼层数/顶部高度主张；不改原根、屋缘、东折芯、门厅、基座。"


def _snapshot(o):
    return dict(geom=geometry_signature(o),mesh=o.data.name,
                matrix=[round(v,7) for row in o.matrix_world for v in row],
                material=[m.name for m in o.data.materials],parent=o.parent.name)


def _groups(col):
    return [o for o in col.objects if o.name.startswith(PREFIX)]


def _legacy(scene,data,arc):
    # The original exact native objects and mesh IDs are reinstated, not recreated.
    col=bpy.data.collections[SCOPE]
    active=[(o,o.name) for o in _groups(col)]
    old=[(o,o.name,o["B021原七轴物体名"]) for o in arc.objects]
    try:
        for i,(o,n) in enumerate(active):
            o.name=f"B021_NORTH6_ACTIVE_TEMP_{i:02d}"
            col.objects.unlink(o)
        for o,n,original in old:
            o.name=original;assert o.name==original
            col.objects.link(o)
        scene.view_layers[0].update()
        return check_dorm17_north(scene,data)
    finally:
        for o,n,original in old:
            col.objects.unlink(o);o.name=n;assert o.name==n
        for o,n in active:
            o.name=n;assert o.name==n
            col.objects.link(o)
        scene.view_layers[0].update()


def six_balconies(f,g,m,bays=BAYS,equipment_bays=(4,5)):
    u0,u1=1.0,f.w-1.15
    p=(u1-u0)/bays
    for row in range(FLOORS):
        z=5.03+row*3.09
        for j in range(bays):
            u=u0+p*(j+.5)
            pw=p-1.08
            open_u=u+p*.455
            f.box(g,"北高层 · 凸阳台浅混凝土承板",m["slab"],u,.403,z,pw+.11,.935,.189)
            f.box(g,"北高层 · 暖棕封阳台窗裙",m["band"],u,.829,z+.417,pw,.182,.736)
            for k in range(3):
                f.box(g,"北高层 · 连续三道暖棕腰棱",m["band"],u,.948,z+.254+k*.184,pw+.055,.070,.055)
            for off in (-pw/2+.051,pw/2-.051):
                f.box(g,"北高层 · 阳台侧收边",m["band"],u+off,.436,z+.44,.104,.83,.69)
                f.box(g,"北高层 · 封窗回折青玻",m["glass"],u+off,.470,z+1.758,.043,.714,1.884)
            lw=pw*.262
            pane(f,g,m,"北高层 · 深灰框青玻封窗",u-lw*.34,.899,z+1.780,pw-lw-.10,1.955,
                 "glass2" if (j+row)%7 in (1,3) else "glass",2)
            louvres(f,g,m,"北高层 · 窄条深百叶",u+pw*.5-lw*.52,.901,z+1.753,lw-.082,1.845,15)
            if j<bays-1:
                f.box(g,"北高层 · 阳台间低挑板",m["slab"],open_u,.307,z,p*.184,.66,.159)
                f.box(g,"北高层 · 狭窄设备壁龛",m["shadow"],open_u,.163,z+1.396,p*.128,.106,2.26)
                for n in range(3):
                    f.box(g,"北高层 · 矮栏杆",m["frame"],open_u,.642,z+.285+n*.249,p*.183,.034,.023)
                for off in (-.43,.43):
                    f.box(g,"北高层 · 栏杆立杆",m["frame"],open_u+off*p*.18,.641,z+.573,.027,.034,.91)
                if row in (0,2) and j in equipment_bays:
                    f.box(g,"北高层 · 少量可见设备体",m["silver"],open_u,.359,z+.534,.66,.346,.490)
                    g.tube("北高层 · 设备深风口",m["shadow"],
                           f.p(open_u,.535,z+.535),f.p(open_u,.556,z+.535),.157,.157,16)


def apply_b021_north_axes(scene,parent,data):
    assert BAYS==7 and FLOORS==14 and not bpy.data.collections.get(ARCHIVE)
    col=bpy.data.collections[SCOPE];root=root_of(scene);f,_=frame(data)
    scene.view_layers[0].update()
    before=check_dorm17_north(scene,data)
    old=sorted(_groups(col),key=lambda o:o.name)
    assert len(old)>10 and all(len(o.users_collection)==1 for o in old)
    unchanged={o.name:_snapshot(o) for o in col.objects if o not in old}
    arc=bpy.data.collections.new(ARCHIVE)
    arc.use_fake_user=True
    # Collection is intentionally NOT in any scene tree, so originals cannot draw,
    # raycast, or export even if object visibility state is preserved.
    arc["范围"]=NOTE
    arc["B021原七轴历史检查"]=json.dumps(before,ensure_ascii=False,sort_keys=True)
    arc["B021未改北墙签名"]=json.dumps(unchanged,ensure_ascii=False,sort_keys=True)
    arc["B021原根签名"]=geometry_signature(root)
    for j,o in enumerate(old):
        snap=_snapshot(o)
        o["B021原七轴物体名"]=o.name
        o["B021原七轴签名"]=json.dumps(snap,ensure_ascii=False,sort_keys=True)
        o.name=f"B021_NORTH7_ORIGINAL_{j:02d}"
        arc.objects.link(o);col.objects.unlink(o)
    _,Batches,_,_=dependencies()
    g=Batches(col)
    six_balconies(f,g,get_mats(),bays=NEW_BAYS,equipment_bays=(3,4))
    attach_meshes(g,root)
    col["北墙横向轴更正"]=NOTE
    scene.view_layers[0].update()
    return check_b021_north_axes(scene,data)


def check_b021_north_axes(scene,data):
    col=bpy.data.collections[SCOPE];arc=bpy.data.collections[ARCHIVE]
    root=root_of(scene);f,_=frame(data);view=scene.view_layers[0];view.update()
    assert arc.use_fake_user and all(o.name not in scene.objects for o in arc.objects)
    assert geometry_signature(root)==arc["B021原根签名"]==col["原体量签名"]
    assert len(root.data.vertices)==24 and root["高度 m"]==49.95
    unchanged={o.name:_snapshot(o) for o in col.objects if not o.name.startswith(PREFIX)}
    assert unchanged==json.loads(arc["B021未改北墙签名"])
    groups=_groups(col)
    old={o["B021原七轴物体名"]:o for o in arc.objects}
    assert set(old)=={o.name for o in groups},(set(old)-{o.name for o in groups},{o.name for o in groups}-set(old))
    for name,o in old.items():
        assert tuple(o.users_collection)==(arc,)
        assert _snapshot(o)==json.loads(o["B021原七轴签名"])
    historical=_legacy(scene,data,arc)
    assert historical==json.loads(arc["B021原七轴历史检查"])
    # The six new axes use the same mesh palette, extrusion direction and z-band
    # bounds as the historical geometry, with no extension to adjacent corners.
    for o in groups:
        assert o.parent==root and o.type=="MESH" and not o.hide_render and not o.hide_viewport
        assert len(o.data.materials)==1 and o.data.materials[0]==old[o.name].data.materials[0]
        points=[o.matrix_world@v.co for v in o.data.vertices]
        prev=[old[o.name].matrix_world@v.co for v in old[o.name].data.vertices]
        oo=lambda ps,axis: (min(p.dot(axis) for p in ps),max(p.dot(axis) for p in ps))
        # the original material distribution across rows was intentionally retained
        assert all(abs(a-b)<.0002 for ax in (f.n,Vector((0,0,1))) for a,b in zip(oo(points,ax),oo(prev,ax))),o.name
        us=[(p-f.a).dot(f.v) for p in points]
        assert min(us)>=0 and max(us)<=f.w
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges),o.name
        finally:bm.free()
    deps=view.depsgraph
    bvh={o.name:_surface(o,deps) for o in col.objects}
    def hit(u,z):
        a=f.p(u,2.8,z);b=f.p(u,0,z)
        hits=[]
        for n,tree in bvh.items():
            p,normal,idx,dist=tree.ray_cast(a,(b-a).normalized(),(a-b).length)
            if p is not None:hits.append((dist,n))
        return min(hits)[1]
    p=(f.w-2.15)/NEW_BAYS
    counts={"glazing":0,"parapet":0,"equipment_gap":0,"scene_glazing":0}
    for row in range(FLOORS):
        z=5.03+row*3.09
        for j in range(NEW_BAYS):
            u=1+p*(j+.5)
            assert hit(u-.53,z+1.81).startswith(PREFIX+"深灰框青玻封窗"),(row,j)
            counts["glazing"]+=1
            assert hit(u,z+.36).startswith(PREFIX+"暖棕封阳台窗裙"),(row,j)
            counts["parapet"]+=1
            a=f.p(u-.53,2.8,z+1.81);b=f.p(u-.53,0,z+1.81)
            ok,pt,_,_,obj,_=scene.ray_cast(deps,a,(b-a).normalized(),distance=(b-a).length)
            assert ok and obj.name.startswith(PREFIX+"深灰框青玻封窗"),(row,j,obj.name if obj else None)
            counts["scene_glazing"]+=1
            if j<NEW_BAYS-1:
                # Narrow dark equipment zone between wide axes; clear of side returns.
                u+=p*.455
                assert hit(u,z+1.396).startswith(PREFIX+"狭窄设备壁龛"),(row,j,hit(u,z+1.396))
                counts["equipment_gap"]+=1
    assert counts=={"glazing":84,"parapet":84,"equipment_gap":70,"scene_glazing":84}
    return dict(horizontal_axes=6,nominal_z_bands_preserved=14,photo_visible_z_bands=12,
                pitch_m=round(p,6),native_archive_objects=len(old),unchanged_north_objects=len(unchanged),
                actual_probes=counts,historical_original=historical)
