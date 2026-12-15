"""Physical visible-window, attached-screen and scope checks for B012 i6 upper."""
from __future__ import annotations
from pathlib import Path
import json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import eq,read,trace
from refine_dorm19_south_east_return import Return
from refine_dorm19_east_inner_upper import (
    AXES,WIDTH,BLADE,END,FIRST_X,H,LAST_X,MASK,PAIRS,SCOPE,START,TAG,TRIM,SLIT,TARGET,
    frame,previous,root_of,
)

def guards(r,f):
    for j in range(34):
        x=.26+j*.563
        for z in (.158,1.024,2.38,3.823,4.562,5.28,6.184,7.731,8.226,9.919,10.753,11.73):
            yield "此前东返低部",f.p(x,.824,z),f.p(x,-.185,z)
    for x in (.488,.977,1.344,1.606,19.223,19.259):
        for z in (12.584,13.7,17.2,21.73,28.9,33.1,39.733,44.581):
            yield "同面留界",f.p(x,.812,z),f.p(x,-.148,z)
    p=[r.matrix_world@v.co for v in r.data.vertices[:12]]
    for i in range(12):
        if i==4:continue
        f2=Return(p[i],p[(i+1)%12])
        for j in range(17):
            a=(j+.5)/17*f2.w
            for z in (.271,1.17,2.55,3.671,4.64,6.10,7.88,10.97,13.45,18.23,29.57,43.83):
                yield "相邻建筑各面",f2.p(a,.897,z),f2.p(a,-.162,z)
    for j in range(11):
        x=(j+.5)/11*f.w
        yield "仍为原屋面",f.p(x,-1.01,48.1),f.p(x,-1.01,44.60)

def check_dorm19_east_inner_upper(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);c=bpy.data.collections[SCOPE];blade=c.objects[BLADE]
    assert blade.hide_render and blade.hide_get(view_layer=v)
    items={o for o in c.objects if o!=blade}
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in c.objects)
    masks,cuts,old_band=previous(r,f)
    archive=0;mods=[]
    for o,idxs in masks.items():
        mod=o.modifiers[MASK];grp=o.vertex_groups[MASK]
        assert mod.type=="MASK" and mod.vertex_group==grp.name and mod.invert_vertex_group
        assert set(idxs)=={a.index for a in o.data.vertices if any(q.group==grp.index for q in a.groups)}
        archive+=len(idxs)//8;mods.append(mod)
    for o in {*cuts,old_band}:
        mod=o.modifiers[TRIM]
        assert mod.type=="BOOLEAN" and mod.object==blade and mod.operation=="DIFFERENCE" and mod.solver=="EXACT"
        mods.append(mod)
    assert archive==c["旧盒影子"] and all(a.show_viewport and a.show_render for a in mods)
    all_obs={r,*r.children}
    full=trace(scene,all_obs)
    local=trace(scene,items)
    oldwall,=[o for o in bpy.data.collections[TARGET].objects if o.name.startswith("红砖整面")]
    support=trace(scene,[r,oldwall])
    actual_glass_names={TAG+"内缩青灰窗叶",TAG+"略亮内缩窗叶"}
    band_count=0
    backing_count=0
    panes=0
    per_floor=[]
    for k in range(9):
        floor=START+k*H
        n_this=0
        for u,w in zip(AXES,WIDTH):
            for z in (floor+1.477,floor+1.884,floor+2.148):
                for x in (u-w*.27,u+w*.226):
                    n,p=full(f.p(x,.987,z),f.p(x,-.04,z))
                    assert n in actual_glass_names and abs(f.local(p)[1]-.337)<.00012,(k,u,x,z,n,p)
                    n_this+=1
                    n,p=local(f.p(x,.253,z),f.p(x,.089,z))
                    assert n==TAG+"暗窗龛的浅内底" and abs(f.local(p)[1]-.226)<.00012,(k,x,z,n,p)
                    backing_count+=1
            n,p=local(f.p(u,.049,floor+.444),f.p(u,.141,floor+.444))
            assert n==TAG+"暗灰楼层基底" and abs(f.local(p)[1]-.075)<.00012
            n,p=support(f.p(u,.167,floor+.444),f.p(u,-.089,floor+.444))
            assert n==oldwall.name and abs(f.local(p)[1]-.092)<.00014,(k,u,n,p)
            assert f.local(p)[1]>.075+.010
            panes+=1
        assert n_this==36
        per_floor.append(n_this)
        for j in (0,2,4):
            u=(AXES[j]+WIDTH[j]*.473+AXES[j+1]-WIDTH[j+1]*.475)*.5
            for z in (floor+1.38,floor+1.94,floor+2.29):
                n,p=full(f.p(u,.830,z),f.p(u,-.103,z))
                assert n==TAG+"两扇之间独立暗柱" and abs(f.local(p)[1]-.555)<.00012,(k,j,z,n,p)
                band_count+=1
        for a,b in PAIRS:
            for x in (a+.054,b-.055):
                for z in (floor+.119,floor+2.544,floor+H-.096):
                    n,p=full(f.p(x,.871,z),f.p(x,-.104,z))
                    assert n==TAG+"连续竖带旧色厚边" and abs(f.local(p)[1]-.603)<.00012,(k,x,z,n,p)
    for z in (12.164,14.128,17.627,23.114,30.489,36.828,43.989):
        n,p=full(f.p(sum(SLIT)*.5,.412,z),f.p(sum(SLIT)*.5,.031,z))
        assert n==TAG+"外端暗竖带上段 · 非玻璃" and abs(f.local(p)[1]-.109)<.00013,(n,p,z)
    probes=list(guards(r,f))
    newer=[full(x,y) for _,x,y in probes];stable={}
    restored=0
    try:
        for o in items:o.hide_render=True
        for m in mods:m.show_viewport=False
        v.update()
        prior=trace(scene,all_obs)
        for (key,a,b),q in zip(probes,newer):
            p=prior(a,b)
            assert eq(q,p),(key,f.local(a),q,p)
            stable[key]=stable.get(key,0)+1
        # Raw original projected pieces must still be available on rollback.
        for x in (7.05,11.92,16.43):
            for z in (13.18,16.84,24.153,33.03,40.81):
                n,p=prior(f.p(x,.850,z),f.p(x,-.135,z))
                assert n
                if n.startswith(("凹庭白框","白框封窗","外挑封窗")):restored+=1
    finally:
        for o in items:o.hide_render=False
        for m in mods:m.show_viewport=True
        v.update()
    assert restored>=7
    return {"editable_mesh_batches":len(items),"glass_rows_exact_count":len(per_floor),"each_row_independent_units":6,
            "attached_window_mounts":panes,"true_visible_pane_points":sum(per_floor),
            "dark_wall_between_paired_frames":band_count,"deep_independent_backing_checks":backing_count,
            "raw_old_blocks_restorable":restored,"old_units_masked_not_deleted":archive,
            "retained_other_checks":sum(stable.values()),"retained_by_zone":stable}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_EAST_INNER_UPPER",json.dumps(check_dorm19_east_inner_upper(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
