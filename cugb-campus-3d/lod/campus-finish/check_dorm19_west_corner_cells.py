"""Reopened QA for the photo-evidenced western i7 recess stack."""
from __future__ import annotations
import bpy
from refine_dorm19_west_corner_cells import (
    BLADE,BRACES,CUT,EDGE,FRONT,LEFT,MASK,MOUTH,REAR,RIGHT,SCOPE,START,TAG,TRIM,
    braceline,existing,frame,root_of,rows,
)
from refine_dorm19_south_west_return import frame as west_frame
from check_dorm19_south_entry import check_dorm19_south_entry,eq,trace

def check_dorm19_west_corner_cells(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);sf=west_frame(r)
    c=bpy.data.collections[SCOPE];cut=c.objects[BLADE];edge=c.objects[EDGE]
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in c.objects)
    assert len(cut.data.vertices)==len(rows())*8 and all(o.hide_render and o.hide_get(view_layer=v) for o in (cut,edge))
    parts={o for o in c.objects if o not in (cut,edge)}
    assert not any("玻璃" in o.name for o in parts)
    all_o={r,*r.children};whole=trace(scene,all_o);new=trace(scene,parts)
    wall,ribbon,masks,straddlers=existing(scene,r,f)
    support=trace(scene,[r,wall])
    verified=0;connected=0;empty=0;jambs=0;beams=0;near_i8=0
    original_i8={o.name for o in bpy.data.collections["B012 · 南庭外观板块 8"].objects}
    expected=[]
    for i,(lo,hi) in enumerate(rows()):
        for frac in (.127,.502,.866):
            u=MOUTH[0]+(MOUTH[1]-MOUTH[0])*frac
            for h in (lo+1.17,lo+1.468,hi-.174):
                a,b=f.p(u,.894,h),f.p(u,REAR+.005,h)
                n,p=whole(a,b)
                assert n==TAG+"未见处中性暗后界" and abs(f.local(p)[1]-(REAR+.020))<.00015,(i,u,h,n,p)
                assert not support(a,f.p(u,REAR+.048,h))[0],(i,u,h)
                verified+=1
        for u in ((LEFT+MOUTH[0])*.5,(RIGHT+MOUTH[1])*.5):
            a,b=f.p(u,.884,lo+.627),f.p(u,-.113,lo+.627)
            n,p=new(a,b)
            assert n==TAG+"连续赭色外柱" and abs(f.local(p)[1]-FRONT)<.00013,(i,u,n,p)
            nn,qq=whole(a,b)
            if not eq((n,p),(nn,qq)):
                # The perpendicular i8 bay can physically pass the far
                # left pillar's orthographic ray. It remains protected;
                # a front aperture ray deeper into the new bay must clear it.
                assert u<MOUTH[0] and nn in original_i8 and f.local(qq)[1]>FRONT+.014,(i,u,nn,qq)
                near_i8+=1
            jambs+=1
        u=(MOUTH[0]+MOUTH[1])*.5
        n,p=whole(f.p(u,.886,lo-.179),f.p(u,-.104,lo-.179))
        assert n==TAG+"有厚度的赭色下梁" and abs(f.local(p)[1]-FRONT)<.00013,(i,u,n,p)
        beams+=1
        notes=BRACES.get(i,())
        if not notes:
            for zz in (lo+.228,lo+.475,lo+.676):
                n,p=whole(f.p(u,.861,zz),f.p(u,REAR+.004,zz))
                assert n==TAG+"未见处中性暗后界",(i,zz,n,p)
                empty+=1
        for j in range(len(notes)):
            a,b=braceline(i,j);x,d,z=((s+t)/2 for s,t in zip(a,b))
            n,p=new(f.p(x,d+.146,z),f.p(x,d-.147,z))
            assert n==TAG+"有图证的浅斜件" and d<f.local(p)[1]<d+.095 and f.local(p)[1]<-.553,(i,j,n,p)
            x,d=a[0]-.062,a[1]-.188
            n,p=new(f.p(x,d,lo+.119),f.p(x,d,lo-.031))
            assert n in (TAG+"浅斜件贴层板短脚",TAG+"阴处脚接") and lo+.053<p.z<lo+.120,(i,j,n,p)
            x,d=b[0]+.035,b[1]-.284
            n,p=new(f.p(x,d,hi-.172),f.p(x,d,hi-.013))
            assert n in (TAG+"浅斜件顶部收脚",TAG+"阴处梁接") and hi-.173<p.z<hi-.019,(i,j,n,p)
            expected.append((i,j,n));connected+=3
    mods=[]
    for o,k,blade in ((r,CUT,cut),(wall,CUT,cut),*((o,TRIM,edge) for o in (ribbon,*straddlers))):
        m=o.modifiers[k]
        assert m.type=="BOOLEAN" and m.object==blade and m.operation=="DIFFERENCE" and m.solver=="EXACT"
        mods.append(m)
    archived=0
    for o,ids in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==g.name and m.invert_vertex_group
        assert set(ids)=={a.index for a in o.data.vertices if any(q.group==g.index for q in a.groups)}
        archived+=len(ids)//8;mods.append(m)
    assert c["可恢复旧窗块"]==archived and all(m.show_render and m.show_viewport for m in mods)
    retiring={o.name for o in (ribbon,*masks,*straddlers)}
    controls=[];edge_controls=[]
    for u in (-14.388,-13.18,-11.83,-9.014,-6.106,-4.16,-2.77,0.,1.977,4.65,7.477,9.82,11.44,13.75,15.72,17.48,18.388):
        for h in (.196,1.16,1.92,2.88,3.74,4.289,5.18,6.43,7.73,9.612,14.12,25.84,31.69,40.44,44.561):
            controls.append((f.p(u,1.227,h),f.p(u,-.267,h)))
    for u in (.245,1.42,3.94,5.77,7.584,9.61,10.57,12.55,15.401,17.21,18.381,18.741,18.984,19.229):
        for h in (.273,3.74,4.151,4.326,4.483,5.64,6.575,7.34,8.54,10.35,11.73,13.435,21.57,30.06,38.18,43.79):
            pair=(sf.p(u,.913,h),sf.p(u,-.074,h))
            if sf.w-u<.868 and h>=START:edge_controls.append(pair)
            else:controls.append(pair)
    for u in (-18.433,-17.17,-15.733,-14.714):
        for d in (-.121,-.44,-1.3,-2.368):
            controls.append((f.p(u,d,48.1),f.p(u,d,44.708)))
    old=[whole(a,b) for a,b in controls]
    beside=[whole(a,b) for a,b in edge_controls]
    preserved=0;template=0;grazing=0;new_i8_grazing=0
    try:
        for k in parts:k.hide_render=True
        for m in mods:m.show_viewport=False;m.show_render=False
        v.update();previous=trace(scene,all_o)
        for (a,b),p in zip(controls,old):
            n=previous(a,b)
            assert eq(p,n),(f.local(a),sf.local(a),p,n)
            preserved+=1
        for (a,b),p in zip(edge_controls,beside):
            n=previous(a,b)
            if eq(n,p):continue
            actual_i8_skin=False
            if p[0]=="学19西内返高段 · 原主体上暖赭基皮":
                # This adjacent return is newly verified, not an original
                # i8 template. Only its near-corner wall surface (not its
                # projecting windows or any i7 mouth) may win this ray.
                u0,n0,z0=sf.local(p[1])
                assert sf.w-.868<=u0<=sf.w and .13681<n0<.13719 and 12.204<z0<44.746,(u0,n0,z0)
                actual_i8_skin=True;new_i8_grazing+=1
            assert n[0] in retiring and (p[0] in original_i8 or p[0].startswith(TAG) or actual_i8_skin),(f.local(a),sf.local(a),p,n)
            grazing+=1
        for u in (-17.01,-16.419,-15.702):
            for h in (5.16,6.44,9.02,11.15,16.45,21.34,27.41,35.34,39.38,40.86):
                n,p=previous(f.p(u,.919,h),f.p(u,-.124,h))
                assert n and p is not None and f.local(p)[1]>=-.001
                template+=n.startswith("凹庭开敞竖带")
    finally:
        for k in parts:k.hide_render=False
        for m in mods:m.show_viewport=True;m.show_render=True
        v.update()
    assert template>17
    old=check_dorm19_south_entry(scene,layers)
    return dict(independent_west_recesses=len(rows()),actual_recess_depth_probes=verified,
                freestanding_west_piers=jambs,solid_cross_beams=beams,seen_pale_braces=len(expected),
                brace_and_base_attachment_probes=connected,unobserved_mouths_without_braces=empty,
                native_editable_meshes=len(parts),old_front_returns_when_disabled=template,
                preserved_i8_i7_roof_controls=preserved,only_old_i7_grazing_cleared=grazing,
                original_i8_crossing_only_outer_pier_rays=near_i8,replacement_i8_skin_only_on_adjacent_old_grazing=new_i8_grazing,old_main_treads=old["true_eight_step_probes"],side_arcades_held=old["legacy_passages"]["bidirectional_clear_rays"])
