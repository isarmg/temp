"""Reopen an assembled Blender file and validate B036 identity/visible detailing."""
import bpy
from mathutils import Vector

def check(scene):
    originals=[o for o in scene.objects if o.get("档案编号")=="B036"]
    assert len(originals)==1 and originals[0]["地图ID"]=="w627109330"
    parent=originals[0]
    assert parent["校方地上楼层"]==4
    group=next(c for c in scene.collection.children_recursive if c.name.startswith("11 · B036 餐饮中心"))
    detail=list(group.all_objects)
    assert all(o.parent==parent and not o.hide_render and not o.get("档案编号") and
               not o.get("地图ID") and not o.animation_data for o in detail)
    legacy=[o for o in parent.children_recursive if o not in detail and o.type=="MESH"]
    assert len(legacy)==group["替换旧罩面网格数"] and legacy
    assert all(o.hide_render and o.hide_viewport for o in legacy)
    new_signs=sorted((o for o in detail if o.type=="FONT"),
                     key=lambda o:o.matrix_world.translation.x,reverse=True)
    assert "".join(o.data.body for o in new_signs)=="地大餐饮中心"
    assert all(o.data.font.packed_file and o.matrix_world.translation.y>221.86 for o in new_signs)
    assert bpy.data.texts.get("B036 字牌替代字形 · SIL OFL")
    assert all(o.data.body not in ("学一餐厅","学二餐厅") for o in new_signs)
    def coords(o):
        return [o.matrix_world@Vector(v.co) for v in o.data.vertices]
    steps=next(o for o in detail if o.name.startswith("北门 · 四级石板踏步"))
    levels=sorted({round(v.z,2) for v in coords(steps)})
    assert levels==[0,.14,.28,.42,.56]
    assert min(v.y for v in coords(steps))>221.75 and max(v.y for v in coords(steps))<224.1
    # A later evidence-based re-registration relocates the originally misplaced
    # arcade from the straight east edge to the actual southeast curved OSM
    # boundary. Keep the previous check for every prior release; for the
    # corrected version use equivalent counts, contact rays and perimeter bounds.
    from refine_b036_southeast_arc import COL as relocated, PREFIX, check as check_relocated
    if relocated in bpy.data.collections:
        check_relocated(scene)
        curve=scene.objects[PREFIX+'曲面上部连续浅石罩面']
        vertices=coords(curve)
        assert -75<min(v.x for v in vertices)<-70 and 165<min(v.y for v in vertices)<170
        plaza=next(o for o in scene.objects if o.name.startswith("错缝花岗岩板 · "))
        assert max(v.x for v in vertices)<min(v.x for v in coords(plaza))
        columns=scene.objects[PREFIX+'三根圆柱']
        stair=scene.objects[PREFIX+'三阶整体石踏步']
        wall=scene.objects[PREFIX+'后退暖石围护']
        cv=coords(columns)
        assert len(cv)==3*56
        assert {round(v.z,3) for v in cv}=={.345,3.528}
        assert {round(v.z,3) for v in coords(stair)}=={0,.115,.23,.345}
        assert {round(v.z,3) for v in coords(wall)}=={.25,3.51}
        return {"retained_map_id":parent["地图ID"],"storeys":4,
                "new_meshes":sum(o.type=="MESH" for o in detail)+len(bpy.data.collections[relocated].objects),
                "hidden_legacy_meshes":len(legacy),"readable_glyphs":len(new_signs),
                "north_steps":len(levels)-1,"arc_columns":3,"arc_treads":3,
                "arc_open_intervals":2,"outside_plaza_tiles":True,"external_fonts":0,
                "arc_southeast_re_registered":True}
    curve=next(o for o in detail if o.name.startswith("餐饮楼弧面玻璃"))
    vertices=coords(curve)
    assert -54<min(v.x for v in vertices)<-47 and 176<min(v.y for v in vertices)<201
    plaza=next(o for o in scene.objects if o.name.startswith("错缝花岗岩板 · "))
    assert max(v.x for v in vertices)<min(v.x for v in coords(plaza))
    # The three circular supports have hard contact with both the upper
    # arcade edge and the top step, with open space between them.
    columns,=[o for o in detail if o.name.startswith("东南弧廊 · 三根圆柱")]
    stair,=[o for o in detail if o.name.startswith("东南弧廊 · 三道连续石阶")]
    wall,=[o for o in detail if o.name.startswith("东南弧廊 · 后退暖石围护")]
    cv=coords(columns)
    assert len(cv)==3*56
    assert {round(v.z,3) for v in cv}=={.345,3.528}
    assert {round(v.z,3) for v in coords(stair)}=={0,.115,.23,.345}
    assert {round(v.z,3) for v in coords(wall)}=={.25,3.51}
    scene.view_layers[0].update()
    dg=bpy.context.evaluated_depsgraph_get()
    def cast(origin,direction,distance):
        ok,pt,_,_,ob,_=scene.ray_cast(dg,origin,direction,distance=distance)
        assert ok
        return pt,ob
    for i in range(3):
        pts=cv[56*i:56*i+28]
        center=sum(pts,Vector())/28
        for q in pts[::4]+[center]:
            # Just outside the column's lower cap, the projected footprint lands on the top tread.
            hit,ob=cast(q-Vector((0,0,.003)),Vector((0,0,-1)),.130)
            assert ob==stair and hit.z>.22,(i,q,hit,ob.name)
        hit,ob=cast(Vector((center.x+.28,center.y,3.49)),Vector((0,0,1)),.12)
        # Test contact against the fascia directly, from below but offset from the cap.
        assert ob==curve and hit.z<3.60,(i,hit,ob.name)
    for lo in (0,1):
        a=sum(cv[56*lo:56*lo+28],Vector())/28
        c=sum(cv[56*(lo+1):56*(lo+1)+28],Vector())/28
        q=(a+c)/2
        hit,ob=cast(Vector((q.x+3,q.y,1.55)),Vector((-1,0,0)),5)
        assert ob==wall,(lo,ob.name)
    return {"retained_map_id":parent["地图ID"],"storeys":4,
            "new_meshes":sum(o.type=="MESH" for o in detail),"hidden_legacy_meshes":len(legacy),
            "readable_glyphs":len(new_signs),"north_steps":len(levels)-1,
            "arc_columns":3,"arc_treads":3,"arc_open_intervals":2,
            "outside_plaza_tiles":True,"external_fonts":0}

if __name__=="__main__":
    print("B036 fixed alignment:",check(bpy.context.scene))


def check_north_west_ribs(scene,layers):
    from refine_dining_b036 import Facade, NORTH_WEST_RIBS as ribs, NORTH_WEST_SPLIT as split, NORTH_WEST_HEAD as cap, NORTH_WEST_GROUP as mark
    from check_teach2_north import bvh
    row=next(r for r in layers["buildings"] if r["archive_code"]=="B036")
    assert row["key"]=="w627109330"
    ring=row["polygon"][0]; e=Facade(ring[0],ring[7])
    assert 49.2<e.length<49.3 and e.n.y>.999
    owner,=(o for o in scene.objects if o.get("档案编号")=="B036")
    obs=[o for o in owner.children_recursive if o.name.startswith(mark)]
    assert len(obs)==5,[(o.name,len(o.data.vertices)) for o in obs]
    assert not any(o.name.startswith("北面侧段 · 淡石竖向隔垛") for o in owner.children_recursive)
    assert all(o.type=="MESH" and not o.hide_render and not o.get("档案编号") for o in obs)
    cast=bvh(obs)
    gets=lambda u,z: cast(e.point(u,1.2,z),-e.n,1.4)
    def surf(u,z,fragment,expected=None):
        hit,o=gets(u,z)
        assert o and fragment in o.name,(u,z,hit,o.name if o else None)
        if expected is not None: assert abs((hit-e.point(u,0,z)).dot(e.n)-expected)<7e-5
    for j,u in enumerate(ribs):
        assert gets(u,9.15)==(None,None)
        for z in (.15,1.7,4.8,7.8):
            if j in split and z>.536:
                surf(u,z,"凹缝暗底",.282)
                surf(u-.14,z,"双面浅石竖肋",.351)
                surf(u+.14,z,"双面浅石竖肋",.351)
            elif j in split:surf(u,z,"浅石肋基脚",.351)
            else:surf(u,z,"浅石竖肋",.351)
        surf(u,cap+.1,"滴水挑檐",.652)
    assert gets(18.0,cap+.1)==(None,None)
    assert gets(e.length+.25,cap+.1)==(None,None)
    return {"editable_meshes":len(obs),"low_ribs":len(ribs),"recessed_panel_seams":len(split),
            "section_rays":56,"seam_recess_m_model_only":.069,
            "old_north_glazing_groups_retained":sum(o.name.startswith("北面侧段 · 青灰组合窗") for o in owner.children_recursive),
            "separate_northwest_rib_eave":True}
