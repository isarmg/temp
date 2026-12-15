"""Check the physical western bays, real braced strip, and no scope spill."""
from __future__ import annotations

from collections import Counter
import bpy
from check_dorm19_south_entry import trace,eq
from refine_dorm19_south_entry import frame as main_frame
from refine_dorm19_south_east_return import frame as east_frame,Return
from refine_dorm19_west_inner_upper import (
    BLADE,EDGE,GLAZED_COLUMN,GLAZED_LEVELS,GROUPS,LEVELS,MASK,OUTER,OUTER_BLADE,OUTER_MOD,
    ROOF,SCOPE,START,TAG,TARGET,TOWER_ROWS,TRIM,_previous,frame,root_of,window,
)


def _guards(r,f):
    ps=[r.matrix_world@x.co for x in r.data.vertices[:12]]
    for j in range(31):
        x=(j+.418)*f.w/31
        if OUTER[0]-.011<x<OUTER[1]+.011:continue
        for z in (.12,.676,1.36,2.41,3.29,4.164,5.08,6.21,7.75,9.435,10.874,11.586,11.899,12.084):
            yield "west_low_and_arcade",f.p(x,1.126,z),f.p(x,-.336,z)
    for i in range(12):
        if i==2:continue
        other=Return(ps[i],ps[(i+1)%12])
        for j in range(16):
            x=(j+.758)*other.w/17.0
            for z in (.18,1.222,2.05,3.47,4.56,6.548,11.126,17.68,21.2,29.114,37.347,43.79):
                if i==3 and x<.94 and z>12.08:
                    # A ray within the joining corner may see the near edge
                    # of the perpendicular facade, not a change in i7.
                    continue
                yield "other_wall_faces",other.p(x,.693,z),other.p(x,-.468,z)
    a=main_frame(r);e=east_frame(r)
    for x in (-11.18,-4.58,0.,5.31,12.406):
        for d in (-.521,-1.332,-4.73,-8.57,-13.03,-16.16):
            yield "middle_low_roof",a.p(x,d,47.18),a.p(x,d,32.75)
    for x in (-23,-17.45,17.81,27.83):
        for d in (-.27,-3.22,-7.8,-13.40):
            yield "tall_wings",a.p(x,d,48.995),a.p(x,d,43.009)
    for x in (.86,1.08,1.472,2.236,4.999,8.731,12.789):
        for z in (13.724,17.49,22.37,27.83,33.02,39.71,43.30):
            yield "east_legacy_and_actual",e.p(x,1.051,z),e.p(x,-.39,z)


def check_dorm19_west_inner_upper(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);c=bpy.data.collections[SCOPE]
    cut=c.objects[BLADE];outer=c.objects[OUTER_BLADE]
    assert all(o.hide_render and o.hide_get(view_layer=v) for o in (cut,outer)) and abs(r["高度 m"]-44.75)<1.e-5
    assert all(o.parent==r and o.type=="MESH" and not o.library and not o.data.library for o in c.objects)
    parts=set(c.objects)-{cut,outer};all_o=set(r.children)|{r}
    part=trace(scene,parts);whole=trace(scene,all_o)
    nstats=Counter()
    for j in range(9):
        for i in range(6):
            a,b,l,h=window(i,j)
            for p in (.216,.724):
                for q in (.253,.771):
                    x=a+(b-a)*p;z=l+(h-l)*q
                    n,point=whole(f.p(x,.974,z),f.p(x,-.071,z))
                    assert n.startswith(TAG+"后退安装的独立窗叶") and abs(f.local(point)[1]-.497)<.0002,(i,j,p,q,n,point)
                    nstats["physical_pane_hits"]+=1
            x=a+(b-a)*.226;n,t=whole(f.p(x,.609,l-.003),f.p(x,.609,l-.161))
            assert n==TAG+"可见窗扇下灰蓝薄外沿" and abs(t.z-(l-.011))<.00018,(i,j,n,t)
            nstats["true_protruding_sill_contacts"]+=1
            step=LEVELS[j]
            for offset in (.396,.565,.726):
                n,t=whole(f.p(x,.927,step+offset),f.p(x,.343,step+offset))
                assert n==TAG+"腰带空调前短横栏" and abs(f.local(t)[1]-.614)<.0002,(i,j,offset,n,t)
                nstats["real_open_grille_front_hits"]+=1
            k=i%2;g=i//2
            if j<=3 and (g+k+j*2)%8!=4:
                xc=a+(b-a)*(.41 if k==0 else .61)
                n,t=whole(f.p(xc+.155,.886,step+.479),f.p(xc+.155,.121,step+.479))
                assert n==TAG+"窗下实见浅方外机" and abs(f.local(t)[1]-.462)<.00018,(i,j,n,t)
                nstats["observed_recessed_air_unit_fronts"]+=1
        for a,b in GROUPS:
            x=(a+b)*.5
            n,t=whole(f.p(x,.963,LEVELS[j]+2.187),f.p(x,-.061,LEVELS[j]+2.187))
            assert n==TAG+"每对窗中连续烟灰高立筋" and abs(f.local(t)[1]-.765)<.0002,(j,x,n,t)
            nstats["paired_windows_truly_separated"]+=1
    a,b=GLAZED_COLUMN
    braces=trace(scene,[o for o in parts if o.name.startswith(TAG+"照片外端每格两道可见斜撑")])
    sockets=trace(scene,[o for o in parts if o.name.startswith(TAG+"斜撑贴立边短接")])
    border=trace(scene,[o for o in parts if o.name.startswith(TAG+"外端窄玻璃带暗立边")])
    for j,(l,h) in enumerate(zip(GLAZED_LEVELS,GLAZED_LEVELS[1:])):
        for x,z in ((a+.151,l+.325),(a+.342,l+.679),(b-.180,h-.337)):
            n,t=whole(f.p(x,.982,z),f.p(x,.094,z))
            assert n.startswith(TAG+"外端逐格青蓝玻璃") and abs(f.local(t)[1]-.279)<.00018,(j,n,t)
            nstats["visible_braced_column_panels"]+=1
        u=a+((b-.063)-(a+.081))*.5+.081
        for delta in (0.,-.139):
            zz=(l+.452+h-.137)*.5+delta
            n,t=whole(f.p(u,.878,zz),f.p(u,.206,zz))
            assert n==TAG+"照片外端每格两道可见斜撑" and f.local(t)[1]>.369,(j,delta,n,t)
            nstats["actual_braces_in_front_of_glass"]+=1
            for col,spot,z in ((a+.023,a+.090,h-.137+delta),(b-.024,b-.071,l+.452+delta)):
                na,pa=sockets(f.p(spot,.422,z),f.p(spot,.235,z))
                nb,pb=border(f.p(col,.423,z),f.p(col,.211,z))
                ns,ps=braces(f.p(spot,.424,z),f.p(spot,.283,z))
                assert na.startswith(TAG+"斜撑贴立边短接") and abs(f.local(pa)[1]-.371)<.0002,(j,spot,na,pa)
                assert nb.startswith(TAG+"外端窄玻璃带暗立边") and abs(f.local(pb)[1]-.365)<.0002,(j,col,nb,pb)
                assert ns.startswith(TAG+"照片外端每格两道可见斜撑") and f.local(ps)[1]>.350,(j,spot,ns,ps)
                nstats["fitted_shaft_rod_joint_controls"]+=1
    foot=[o for o in parts if o.name.startswith(TAG+"可见竖塔赭色落地基座")]
    foot_only=trace(scene,foot)
    tower=trace(scene,[o for o in parts if o.name.startswith((TAG+"接地的钢竖塔角柱",TAG+"可见露钢塔前交叉斜件"))])
    ground=trace(scene,[scene.objects["OSM 校园地表"]])
    for x in (a+.04,(a+b)*.5,b-.04):
        for d in (.25,.42,.60):
            n,p=foot_only(f.p(x,d,.07),f.p(x,d,-.085))
            ng,pg=ground(f.p(x,d,.071),f.p(x,d,-.086))
            assert n==TAG+"可见竖塔赭色落地基座" and abs(p.z+.030)<.00014,(x,d,n,p)
            assert ng and -.03<pg.z<.04,(x,d,ng,pg)
            nstats["steel_tower_solid_grade_contacts"]+=1
    lowest_skin=trace(scene,[o for o in parts if o.name.startswith(TAG+"竖塔后可见的赭色实墙")])
    for x in (.182,.581,.979,1.407,1.864,2.19,4.288,4.61):
        for y in (.080,.121):
            n,p=lowest_skin(f.p(x,y,.07),f.p(x,y,-.070))
            g,pt=ground(f.p(x,y,.102),f.p(x,y,-.068))
            assert n.startswith(TAG+"竖塔后可见的赭色实墙") and abs(p.z+.025)<.00016,(x,y,n,p)
            assert g and 0.003<pt.z-p.z<.012,(x,y,g,pt,p)
            nstats["ochre_outer_wall_closed_to_grade"]+=1
    for x in (a,b):
        for z in (1.11,4.021,7.21,10.832,12.931):
            n,p=tower(f.p(x,.807,z),f.p(x,.449,z))
            assert n==TAG+"接地的钢竖塔角柱" and abs(f.local(p)[1]-.645)<.00018,(x,z,n,p)
            nstats["connected_steel_tower_legs"]+=1
    for y in (1.77,3.33,5.9,8.78,10.46,12.42):
        for x in (.783,1.418,2.226,4.241,4.576):
            n,p=whole(f.p(x,.928,y),f.p(x,.101,y))
            name="竖塔后可见的赭色实墙" if y<START+.024 else "原主体上暖赭基皮"
            d=.146 if y<START+.024 else .137
            assert n.startswith(TAG+name) and abs(f.local(p)[1]-d)<.00018,(x,y,n,p)
            nstats["no_old_three_false_balconies"]+=1
    for i,(z,h) in enumerate(zip(TOWER_ROWS,TOWER_ROWS[1:])):
        x=(a+b)*.5; q=(z+h)*.5-.001
        n,p=tower(f.p(x,.807,q),f.p(x,.438,q))
        assert n==TAG+"可见露钢塔前交叉斜件" and f.local(p)[1]>.590,(i,n,p)
        nstats["seven_true_tower_cross_frames"]+=1
    ribbon,base,masks,boundaries,outer_count=_previous(scene,r,f);mods=[];hidden=0
    assert c["外端低段可恢复的旧件"]==outer_count
    for o in {ribbon,*boundaries}:
        m=o.modifiers[TRIM]
        assert m.type=="BOOLEAN" and m.solver=="EXACT" and m.operation=="DIFFERENCE" and m.object==cut
        mods.append(m)
    for o in (ribbon,base):
        m=o.modifiers[OUTER_MOD]
        assert m.type=="BOOLEAN" and m.solver=="EXACT" and m.operation=="DIFFERENCE" and m.object==outer
        mods.append(m)
    for o,ids in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.invert_vertex_group and m.vertex_group==g.name
        assert set(ids)=={v.index for v in o.data.vertices if any(x.group==g.index for x in v.groups)}
        mods.append(m);hidden+=len(ids)//8
    assert hidden==c["可恢复原模板数"] and all(m.show_viewport and m.show_render for m in mods)
    guarded=[(where,a,b,whole(a,b)) for where,a,b in _guards(r,f)]
    preservation=Counter()
    previous_names={o.name for o in masks}
    try:
        for o in parts:o.hide_render=True
        for m in mods:m.show_render=m.show_viewport=False
        v.update();old=trace(scene,all_o)
        for where,a,b,hit in guarded:
            before=old(a,b)
            assert eq(before,hit),(where,f.local(a),before,hit)
            preservation[where]+=1
        for x in (5.3,7.3,10.6,11.5,14.889,16.3,17.65):
            for h in (13.259,18.631,24.05,29.87,35.43,41.92,44.102):
                n,p=old(f.p(x,.927,h),f.p(x,-.132,h))
                assert n and not n.startswith(TAG),(x,h,n,p)
                nstats["original_high_elevation_restorable"]+=1
                if n in previous_names:nstats["restored_legacy_window_hits"]+=1
    finally:
        for o in parts:o.hide_render=False
        for m in mods:m.show_render=m.show_viewport=True
        v.update()
    assert nstats["physical_pane_hits"]==216 and nstats["true_protruding_sill_contacts"]==54
    return dict(**nstats,visible_window_rows=9,independent_windows_per_row=6,
                confirmed_bays=3,western_glazed_strip_tiers=9,editable_mesh_batches=len(parts),
                retained_controls=dict(preservation),old_model_parts_masked=hidden,outer_false_low_parts_masked=outer_count)

