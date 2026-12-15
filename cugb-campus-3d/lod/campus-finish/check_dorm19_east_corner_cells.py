"""Visible depth, openness and neighbouring B012 restraints after Blender re-open."""
from __future__ import annotations
import bpy
from refine_dorm19_east_corner_cells import (
    BLADE,CUT,DETAILS,EDGE,FRONT,LEFT,LEVEL,MASK,MOUTH,REAR,RIGHT,SCOPE,TAG,TRIM,
    existing,frame,root_of,rows,
)
from refine_dorm19_south_east_return import frame as east_frame
from check_dorm19_south_entry import check_dorm19_south_entry,eq,trace

def check_dorm19_east_corner_cells(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);ef=east_frame(r)
    c=bpy.data.collections[SCOPE];blade=c.objects[BLADE];edge=c.objects[EDGE]
    assert all(o.parent==r and o.type=="MESH" and not(o.library or o.data.library) for o in c.objects)
    assert len(blade.data.vertices)==8*len(rows()) and len(blade.data.polygons)==6*len(rows())
    assert all(o.hide_render and o.hide_get(view_layer=v) for o in (blade,edge))
    wall,slab,masks,crossing=existing(scene,r,f)
    known={r,*r.children}
    parts={o for o in c.objects if o not in (blade,edge)}
    assert all(not o.hide_render for o in parts)
    assert not any("玻璃" in o.name for o in parts)
    all_mats={m.name for o in parts for m in o.data.materials}
    assert not any("门窗" in x or "玻璃" in x for x in all_mats)
    modes=[]
    for k,target,sweep in ((r,CUT,blade),(wall,CUT,blade),*((o,TRIM,edge) for o in (slab,*crossing))):
        m=k.modifiers[target]
        assert m.type=="BOOLEAN" and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.object==sweep
        modes.append(m)
    count=0
    for o,ids in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==g.name and m.invert_vertex_group
        assert set(ids)=={a.index for a in o.data.vertices if any(q.group==g.index for q in a.groups)}
        count+=len(ids)//8;modes.append(m)
    assert count==c["旧立面盒数量"] and all(a.show_render and a.show_viewport for a in modes)

    combined=trace(scene,known);solid=trace(scene,[r,wall])
    new=trace(scene,parts)
    open_=jamb=beam=behind=safe=0
    for i,(lo,hi) in enumerate(rows()):
        # Multiple heights and both sides of every opening reach the real
        # depth beyond the old front: no broad glass, crossbars, or wall fills.
        for frac in (.19,.456,.71):
            x=MOUTH[0]+frac*(MOUTH[1]-MOUTH[0])
            for h in (lo+1.162,lo+1.474,hi-.184):
                a,b=f.p(x,1.031,h),f.p(x,REAR+.003,h)
                n,p=combined(a,b)
                assert n==TAG+"未证更深处暗中遮挡" and abs(f.local(p)[1]-(REAR+.020))<.00016,(i,x,h,n,p)
                assert not solid(f.p(x,.316,h),f.p(x,REAR+.043,h))[0],(i,x,h)
                open_+=1
        for x in ((LEFT+MOUTH[0])*.5,(MOUTH[1]+RIGHT)*.5):
            n,p=combined(f.p(x,1.012,lo+.602),f.p(x,-.276,lo+.602))
            assert n==TAG+"贯通赭色外柱" and abs(f.local(p)[1]-FRONT)<.00012,(i,x,n,p)
            jamb+=1
        x=sum(MOUTH)*.5
        nn,q=combined(f.p(x,.928,lo-.171),f.p(x,-.529,lo-.171))
        assert nn==TAG+"有实进深的赭色下梁" and abs(f.local(q)[1]-FRONT)<.00012,(i,nn,q)
        beam+=1
        if i in DETAILS:
            if "矮挡" in DETAILS[i]:
                y=MOUTH[0]+.586;n,p=new(f.p(y,.742,lo+.281),f.p(y,REAR,lo+.281))
                assert n.startswith(TAG+"只在较低") and f.local(p)[1]<-1.0,(i,y,n,p)
                behind+=1
            if "后栏" in DETAILS[i]:
                y=MOUTH[0]+.478;n,p=new(f.p(y,.742,lo+.542),f.p(y,REAR,lo+.542))
                assert n.startswith(TAG+"仅实见楼层") and f.local(p)[1]<-1.0,(i,y,n,p)
                behind+=1
        else:
            for zz in (lo+.428,lo+.612):
                y=MOUTH[0]+.488;n,p=combined(f.p(y,1.031,zz),f.p(y,REAR+.003,zz))
                assert n==TAG+"未证更深处暗中遮挡",(i,n,p)
                safe+=1

    pts=[];cross_border=[]
    i6names={o.name for o in bpy.data.collections["B012 · 南庭外观板块 6"].objects}
    i7arch={o.name for o in (*masks,slab,*crossing)}
    for x in (-18.25,-17.53,-16.471,-14.27,-12.251,-9.513,-5.926,-2.322,.012,2.393,5.662,8.943,11.693,13.21,13.94,14.395,14.527):
        for z in (.21,1.121,1.75,2.52,3.232,4.28,5.193,6.30,9.57,12.77,18.46,26.38,32.02,37.65,43.73):
            pts.append((f.p(x,1.298,z),f.p(x,-.221,z)))
    for x in (.122,.489,.685,.921,1.209,1.445,1.708,1.845,2.287,2.745,4.01,6.704,8.733,11.234,13.441,16.03,18.65,19.17):
        for z in (.183,3.79,4.281,4.476,5.214,6.210,7.698,9.866,11.235,13.44,16.41,22.192,30.669,42.53):
            # Immediate rotated corner is intentionally left as geometry on
            # i6. Point x>.115 may only see the neighbouring new post if a
            # much deeper ray catches the corner. Test the same visible skin.
            pair=(ef.p(x,.867,z),ef.p(x,-.030,z))
            if x<.861 and z>=4.375:cross_border.append(pair)
            else:pts.append(pair)
    for x in (14.7,15.4,16.8,18.25):
        pts.extend((f.p(x,d,47.230),f.p(x,d,44.733)) for d in (-.167,-.853,-1.797,-3.179))
    present=[combined(a,b) for a,b in pts]
    border=[combined(a,b) for a,b in cross_border]
    count_restore=0;border_n=0
    try:
        for o in parts:o.hide_render=True
        for m in modes:m.show_viewport=False;m.show_render=False
        v.update();prior=trace(scene,known)
        for (a,b),p in zip(pts,present):
            h=prior(a,b)
            assert eq(h,p),(f.local(a),ef.local(a),h,p)
        for (a,b),p in zip(cross_border,border):
            before=prior(a,b)
            if eq(before,p):continue
            assert before[0] in i7arch and (p[0] in i6names or p[0].startswith(TAG)),(f.local(a),ef.local(a),before,p)
            border_n+=1
        for x in (15.87,16.38,17.13):
            for h in (5.34,7.41,9.89,13.47,18.63,24.09,29.61,35.42,41.17):
                n,p=prior(f.p(x,1.22,h),f.p(x,-.257,h))
                assert n and f.local(p)[1]>=-.001
                count_restore+=n.startswith("凹庭开敞竖带")
    finally:
        for o in parts:o.hide_render=False
        for m in modes:m.show_viewport=True;m.show_render=True
        v.update()
    assert count_restore>12,count_restore
    old=check_dorm19_south_entry(scene,layers)
    return dict(real_independent_recesses=len(rows()),actual_depth_probes=open_,true_piers=jamb,thick_jamb_beam=beam,
                retained_only_visible_inner_details=behind,without_invented_upper_windows=safe,
                editable_parts=len(parts),legacy_template_raw_restorable=count_restore,retained_adjacent=len(pts),
                i6_corner_grazing_old_i7_only=border_n,
                existing_main_steps=old["true_eight_step_probes"],existing_arcades=old["legacy_passages"]["bidirectional_clear_rays"])
