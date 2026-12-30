"""Reopen QA for B010's localized east mask and newly confirmed upper rhythm."""
from collections import Counter
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_research_east_upper import (COL,MARK,MASK,A,B,Z0,Z1,AXIS,SW,SH,SLOT_Z,RIBS,
    RIB_D,basis,check_coordinates,components,masks_plan,read_layers)


def faces(m,masked=frozenset()):
    """Original or evaluated faces in local coordinates, independent of index order."""
    result=Counter()
    for p in m.polygons:
        if all(j in masked for j in p.vertices):
            continue
        assert not any(j in masked for j in p.vertices),"No partial original quad may be masked"
        result[tuple(sorted(tuple(round(x,5) for x in m.vertices[j].co) for j in p.vertices))]+=1
    return result


def check_research_east_upper(scene,layers):
    bpy.context.view_layer.update()
    root,e=basis(scene,layers)
    g=bpy.data.collections[COL]
    added=set(g.objects)
    assert added=={o for o in scene.objects if o.get(MARK)} and len(added)==len({o.data for o in added})
    assert all(o.type=="MESH" and o.parent==root and o.visible_get() and not o.hide_render
               and not o.library and not o.data.library and not o.animation_data for o in added)
    assert all("底座" not in o.name and "西面" not in o.name and "屋顶" not in o.name for o in added)
    for o in added:
        for v in o.data.vertices:
            u,d,z=check_coordinates(e,o.matrix_world@v.co)
            assert A-.00011<=u<=B+.00011 and -.028<d<RIB_D+.00011 and Z0-.0001<=z<=Z1+.0001
    dp=bpy.context.evaluated_depsgraph_get()
    # The later independently evidenced west return uses a separate exact
    # island mask on these shared original source meshes. Recheck that west
    # selection independently, then compare the composed evaluated surface.
    from refine_research_west_street import COL as WEST_COL, MASK as WEST_MASK, west_basis, west_plan
    west={}
    if WEST_COL in bpy.data.collections:
        _,west_e=west_basis(scene,layers)
        west=west_plan(root,west_e)
    report={"affected_old_meshes":0,"matched_mask_faces":0,"west_boxes_preserved":0,
            "east_north_old_boxes_preserved":0,"rounds_of_narrow_visual_windows":0,
            "frame_and_shadow_rays":0,"rib_faces":0,"shadow_slots":0,"retained_podium_points":0}
    for o,groups in masks_plan(root,e).items():
        mask=o.modifiers[MASK]
        vg=o.vertex_groups[MASK]
        assert mask.type=="MASK" and mask.invert_vertex_group and not mask.use_smooth and mask.vertex_group==vg.name
        assert mask.show_viewport and mask.show_render and not o.hide_viewport and not o.hide_render
        affected={i for group in groups for i in group}
        west_affected=west.get(o,set())
        if west_affected:
            vgw=o.vertex_groups[WEST_MASK]
            mw=o.modifiers[WEST_MASK]
            assert mw.type=="MASK" and mw.invert_vertex_group and not mw.use_smooth and mw.vertex_group==vgw.name
            assert mw.show_viewport and mw.show_render and not affected & west_affected
            assert {v.index for v in o.data.vertices for gp in v.groups if gp.group==vgw.index and gp.weight>.8}==west_affected
        expected_faces=faces(o.data,affected|west_affected)
        evaluated=o.evaluated_get(dp)
        assert faces(evaluated.data)==expected_faces,(o.name,len(expected_faces))
        in_group={v.index for v in o.data.vertices for gp in v.groups if gp.group==vg.index and gp.weight>.8}
        assert in_group==affected
        report["affected_old_meshes"]+=1
        report["matched_mask_faces"]+=len(o.data.polygons)-sum(faces(o.data,affected).values())
        for raw in components(o):
            if raw & affected:
                assert raw<=affected
                continue
            us,ds,zs=zip(*(check_coordinates(e,o.matrix_world@o.data.vertices[i].co) for i in raw))
            if max(ds)<-63:
                report["west_boxes_preserved"]+=1
            else:
                assert min(us)>B and min(ds)>-.075
                report["east_north_old_boxes_preserved"]+=1
    assert (report["west_boxes_preserved"],report["east_north_old_boxes_preserved"])==(120,52)
    # This original counter concerns raw recoverable west source boxes. The
    # separate west module deliberately replaces their visible surfaces.
    report["west_boxes_separately_masked"]=sum(len(v)//8 for v in west.values())
    assert report["west_boxes_separately_masked"] in (0,120)
    assert report["matched_mask_faces"]==408
    n=Vector((e.nx,e.ny,0))
    tag="科研楼东返 · "
    def see(u,z,label,depth,local=True,tolerance=.00019):
        v=Vector(e.p(u,.71,z))
        h,p,normal,_,o,_=scene.ray_cast(dp,v,-n,distance=.741)
        assert h and o.name.startswith(tag+label if local else label),(u,z,label,o.name if h else None)
        assert normal.dot(n)>.6,(label,normal.dot(n))
        assert abs((p-Vector(e.p(u,0,z))).dot(n)-depth)<tolerance,(label,depth,tuple(p),u,z)
    for i,z in enumerate(SLOT_Z,1):
        key=f"窄窗 {i}"
        for u in (AXIS+.11,AXIS-.103):
            see(u,z,key+" · 后退暗衬",.031)
            report["frame_and_shadow_rays"]+=1
        see(AXIS-SW*.5+.023,z,key+" · 两侧石返",.108)
        see(AXIS,z-SH/2+.021,key+" · 浅石窗台",.129)
        report["frame_and_shadow_rays"]+=2
        report["rounds_of_narrow_visual_windows"]+=1
    for i,u in enumerate(RIBS,1):
        for z in (14.55,19.13,27.58,36.11,39.73):
            see(u,z,f"石肋 {i}",RIB_D)
            report["rib_faces"]+=1
    for x,y in zip(RIBS,RIBS[1:]):
        for z in (15.50,26.32,35.17):
            see((x+y)/2,z,"竖肋之间退后暗槽",.111)
            report["shadow_slots"]+=1
    # Preserve all below-podium objects and prove each old southeastern window
    # remains visible; use hits directly from the exact older B010 garden module.
    for u in (2.42,6.67,10.87):
        probe=Vector(e.p(u+.21,.870,2.13))
        h,p,n0,idx,o,_=scene.ray_cast(dp,probe,-n,distance=.84)
        assert h and o.name.startswith("东南基座 · 青灰窗玻璃"),(u,o.name if h else None)
        assert not o.hide_viewport and not o.hide_render and not o.modifiers.get(MASK)
        report["retained_podium_points"]+=1
    return dict(report,editable_meshes=len(added))


if __name__=="__main__":
    print("REOPEN_RESEARCH_EAST_UPPER",check_research_east_upper(bpy.context.scene,read_layers(sys.argv[-1])))
