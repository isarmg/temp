"""Visible window, central roof, shape and scoped rollback checks for B012."""
from __future__ import annotations

from collections import Counter
import bpy
from refine_dorm19_south_middle import (
    AXES,CUT_Z,EDGE_MOD,EDGE_TOOL,HIGH_ROWS,LEFT,LOW,MASK,NORTH,NORTH_D,
    PARAPET,RIGHT,RIB_TOP,ROOF_MOD,ROOF_RING,ROOF_TOOL,ROOF_Z,SCOPE,SOUTH,SOUTH_OLD,TAG,
    _legacy,frame,high_unit,low_unit,root_of,
)
from refine_dorm19_south_east_return import Return
from check_dorm19_south_entry import eq,trace
from refine_dorm19_south_entry import SCOPE as PORTAL_SCOPE


def _controls(r,f):
    ps=[r.matrix_world@v.co for v in r.data.vertices[:12]]
    # Exterior walls outside the central northern and southern faces.
    # Keep probe margins at exact roof transitions rather than sampling a
    # deliberately changed 24.5 cm return at the low roof's north joint.
    for i in range(12):
        if i in (3,9):continue
        q=Return(ps[i],ps[(i+1)%12])
        for j in range(17):
            x=(j+.67)/17.4*q.w
            for z in (.153,.77,1.76,2.461,3.53,4.084,4.77,6.25,9.58,15.53,22.22,30.77,36.43,43.11):
                yield "noncentral_elevations",q.p(x,.865,z),q.p(x,-.136,z)
    for x in (-18.416,-17.18,-15.92,-14.923,14.88,15.32,16.24,17.86,18.43):
        for z in (4.33,5.562,6.613,7.845,10.691,15.07,19.543,29.175,33.131,36.729,40.025,44.28):
            yield "verified_corner_cells",f.p(x,.833,z),f.p(x,-1.658,z)
    for x in (-14.46,-11.56,-8.38,-5.47,-3.1,-1.23,0.,1.9,3.56,6.21,7.38,9.41,12.6,14.472):
        for z in (.187,.44,1.162,1.937,2.876,3.625,4.095,4.228):
            yield "canopy_and_south_entry",f.p(x,4.18,z),f.p(x,-.17,z)
    for x in (-17.68,-13.01,-7.47,-3.38,1.69,5.024,9.108,13.12,15.638):
        for z in (.23,3.41,4.66,8.59,13.44,18.63,23.44,29.67,31.74):
            yield "unchanged_lower_north",f.p(x,-18.859,z),f.p(x,-17.776,z)
    for x in (-37,-23.21,-19.41,16.54,22.08,38):
        for d in (-2.011,-7.88,-11.994,-17.54):
            yield "unaltered_side_roofs",f.p(x,d,46.88),f.p(x,d,44.714)


def check_dorm19_south_middle(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);c=bpy.data.collections[SCOPE]
    roof,edge=(c.objects[key] for key in (ROOF_TOOL,EDGE_TOOL))
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in c.objects)
    assert all(o.hide_render and o.hide_get(view_layer=v) for o in (roof,edge))
    assert len(r.data.vertices)==24 and abs(r["高度 m"]-44.75)<1.e-5
    parts={o for o in c.objects if o not in (roof,edge)}
    objects={r,*r.children}
    raw=trace(scene,[r]);whole=trace(scene,objects);reference=trace(scene,parts)
    checks=Counter();materials=set()
    feet=trace(scene,[o for o in parts if o.name.startswith(TAG+"外机灰脚连接砖墙")])
    masonry=trace(scene,[o for o in parts if o.name.startswith(TAG+"实砌暖砖横带")])
    for j in range(6):
        for i in range(5):
            for top in (False,True) if j<3 else (True,):
                units=tuple((high_unit if top else low_unit)(i,j,k) for k in range(2))
                for idx,(a,b,l,h) in enumerate(units):
                    for t in (.211,.764):
                        for g in (.281,.806):
                            x=a+t*(b-a);z=l+g*(h-l)
                            target="上段独立内缩玻璃" if top else "低段独立内缩玻璃"
                            n,p=whole(f.p(x,.901,z),f.p(x,-.029,z))
                            assert n.startswith(TAG+target) and abs(f.local(p)[1]-(.444 if top else .054))<.00019,(i,j,idx,t,g,n,p)
                            assert p is not None
                            mobj=c.objects[n]
                            assert mobj.data.materials[0].name.startswith(TAG)
                            materials.add(mobj.data.materials[0].name)
                            checks["upper_visible_pane_hits" if top else "lower_visible_pane_hits"]+=1
                    x=a+(b-a)*.278
                    d,z=(.543,l-.001) if top else (.176,l+.018)
                    n,p=whole(f.p(x,d,z),f.p(x,d,z-.118))
                    assert n.startswith(TAG+("上段实收口灰窗台" if top else "低窗浅灰实体窗底")),(i,j,idx,n,p)
                    assert abs(p.z-(l-.008 if top else l+.004))<.00014
                    checks["verified_sill_contacts"]+=1
                    checks["upper_glazed_units" if top else "lower_glazed_units"]+=1
                (a,b,l,h),(aa,bb,ll,hh)=units
                x=(b+aa)*.5;z=(l+h)*.5
                n,p=whole(f.p(x,.92,z),f.p(x,-.018,z))
                assert n.startswith(TAG+("连续蓝铅灰分窗竖肋" if top else "实砌暖砖垂面")), (i,j,top,n,p)
                d=f.local(p)[1]
                assert d>(.705 if top else .149),(i,j,top,d,n)
                checks["separate_paired_window_jambs"]+=1
    assert len(materials)==3
    for x in ((a+b)*.5 for a,b in zip(AXES,AXES[1:])):
        for z in (14.977,17.421,22.249,25.131,29.473,32.337,RIB_TOP-.014):
            n,p=whole(f.p(x,.824,z),f.p(x,.508,z))
            assert n.startswith(TAG+"连续蓝铅灰分窗竖肋") and abs(f.local(p)[1]-.741)<.00022,(x,z,n,p)
            checks["continuous_center_ribs"]+=1
    for i in range(5):
        for k in range(2):
            a,b,low,_=low_unit(i,2,k)
            x=(a+b)*.5+(-.092 if k else .066)
            n,p=whole(f.p(x+.178,.716,low-.372),f.p(x+.178,.119,low-.372))
            assert n.startswith(TAG+"十块实见独立空调外机") and abs(f.local(p)[1]-.483)<.00018,(i,k,n,p)
            n,p=feet(f.p(x-.244,.096,low-.631),f.p(x-.244,.493,low-.631))
            w,t=masonry(f.p(x-.244,.498,low-.631),f.p(x-.244,.137,low-.631))
            assert n.startswith(TAG+"外机灰脚连接砖墙") and w.startswith(TAG+"实砌暖砖横带") and f.local(t)[1]-f.local(p)[1]>.03,(i,k,n,p,w,t)
            checks["visible_anchored_air_units"]+=1

    # The low roof is a true roof on the root solid, not a cosmetic layer below
    # an original full-height box.  Include the photographed stepped sides.
    for d in (-.321,-1.332,-3.89,-6.71,-8.13,-11.45,-12.767,-14.96,-16.494,-17.64):
        for x in (-14.274,-12.801,-9.831,-6.562,-3.654,-1.,1.682,3.964,6.949,9.962,12.634,14.218):
            a,b=f.p(x,d,46.8),f.p(x,d,32.90)
            n,p=whole(a,b);nr,pr=raw(a,b)
            assert n==TAG+"中央连续灰色平屋面" and abs(p.z-ROOF_Z)<.00018,(x,d,n,p)
            assert nr==r.name and abs(pr.z-CUT_Z)<.00018,(x,d,nr,pr)
            checks["actual_continuous_roof_coverage"]+=1
    for x,d,low in ((-15.93,-6.9,False),(-15.93,-7.78,True),(-18.72,-11.85,False),(-18.72,-12.439,True),
                    (15.91,-11.79,False),(15.91,-12.08,True),(-21.92,-16.37,False),(22.63,-16.42,False)):
        n,p=whole(f.p(x,d,46.8),f.p(x,d,32.9))
        assert abs(p.z-(ROOF_Z if low else 44.79))<.00018,(x,d,n,p)
        checks["stepped_boundary"]+=1
    for x in (-13.7,-10.28,-7.03,-2.61,0.,2.91,7.17,10.09,13.71):
        for z in (34.369,34.722,37.23,40.84,43.95,44.743,44.782):
            for p0,p1 in ((f.p(x,.98,z),f.p(x,-.621,z)),(f.p(x,-18.892,z),f.p(x,-17.761,z))):
                assert not whole(p0,p1)[0],(x,z,whole(p0,p1))
                checks["clear_sky_over_middle_front_and_rear"]+=1
        n,p=whole(f.p(x,-.114,34.14),f.p(x,-.114,33.92))
        assert n==TAG+"南中檐浅灰压顶" and abs(p.z-PARAPET)<.00018,(x,n,p)
        checks["real_front_parapet"]+=1
    for x in (-18.863,-16.522,-12.55,-8.66,-4.61,0.,4.71,8.51,12.939,15.962):
        n,p=whole(f.p(x,NORTH_D-.034,34.12),f.p(x,NORTH_D-.034,33.62))
        assert n==TAG+"北中低屋面窄压顶" and abs(p.z-(PARAPET-.008))<.00018,(x,n,p)
        checks["real_rear_parapet"]+=1

    sw,line,nw,masks=_legacy(scene,r,f);mods=[]
    for o,key,blade in ((r,ROOF_MOD,roof),(nw,ROOF_MOD,roof),(sw,EDGE_MOD,edge),(line,EDGE_MOD,edge)):
        m=o.modifiers[key]
        assert m.type=="BOOLEAN" and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.object==blade
        mods.append(m)
    archived=Counter()
    northset=set(bpy.data.collections[NORTH].objects)
    for o,ids in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==g.name and m.invert_vertex_group
        assert set(ids)=={v.index for v in o.data.vertices if any(a.group==g.index for a in v.groups)}
        mods.append(m);archived["rear_above_new_top" if o in northset else "south_prior_template"]+=len(ids)//8
    assert all(m.show_viewport and m.show_render for m in mods)
    assert c["旧件可恢复数"]==sum(archived.values())
    saved={k:k.hide_render for k in parts}
    controls=[(bucket,a,b,whole(a,b)) for bucket,a,b in _controls(r,f)]
    portal=set(bpy.data.collections[PORTAL_SCOPE].all_objects)
    # A fake original window can start a few cm behind the real canopy; hide
    # that legacy fragment completely, not another visible half-window.
    portal_active=trace(scene,portal)
    critical=[(a,b,portal_active(a,b)) for area,a,b,_ in controls if area=="canopy_and_south_entry"]
    preservation=Counter()
    try:
        for o in parts:o.hide_render=True
        for m in mods:m.show_viewport=m.show_render=False
        v.update();base=trace(scene,objects);root_baseline=trace(scene,[r])
        for n,a,b,actual in controls:
            restored=base(a,b)
            if not eq(actual,restored):
                assert (n=="canopy_and_south_entry" and a.z>4.109 and
                        any(restored[0].startswith(k) for k in SOUTH_OLD) and
                        (actual[0] in {o.name for o in portal} or actual[0]==r.name or actual[0]==sw.name)), (n,f.local(a),actual,restored)
                checks["cleared_legacy_ghost_behind_canopy"]+=1
            else:preservation[n]+=1
        portal_base=trace(scene,portal)
        for a,b,hit0 in critical:
            assert eq(portal_base(a,b),hit0),(a,b,hit0)
            checks["unchanged_portal_object_surface_controls"]+=1
        for d in (-.921,-3.43,-6.91,-9.18,-14.21,-16.661):
            for x in (-11.64,-6.71,0.,6.08,11.894):
                n,p=root_baseline(f.p(x,d,46.69),f.p(x,d,44.62))
                assert n==r.name and abs(p.z-44.79)<.00018,(x,d,n,p)
                checks["original_high_flat_roof_restorable"]+=1
        for x in (-11.48,-6.02,-.02,6.32,11.61):
            n,p=base(f.p(x,.899,42.28),f.p(x,-.015,42.28))
            assert n and not n.startswith(TAG),(x,n,p)
            checks["original_south_wall_restorable"]+=1
            n,p=base(f.p(x,-18.92,42.92),f.p(x,-17.895,42.92))
            assert n and not n.startswith(TAG),(x,n,p)
            checks["original_north_wall_restorable"]+=1
    finally:
        for o,state in saved.items():o.hide_render=state
        for m in mods:m.show_viewport=m.show_render=True
        v.update()
    assert checks["upper_glazed_units"]==60 and checks["lower_glazed_units"]==30
    return dict(**checks,preserved_controls=dict(preservation),only_old_overlap_masked=dict(archived),
                native_editable_batches=len(parts),elevations_m={"continuous_central_plane":ROOF_Z,"central_front_eave":PARAPET,
                "unchanged_sides":44.79,"photographic_fit_not_surveyed":True})
