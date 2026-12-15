"""As-built verification of B012's south-west return and blue street number."""
from __future__ import annotations
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import eq,read,trace
from refine_dorm19_south_east_return import ARCADES,Return
from refine_dorm19_southwest_lowwall import (
    BLADE,CUT,MASK,PANEL,PLATE,ROWS,SCOPE,TAG,TRIM,TRIM_BLADE,VENT,
    W,XC,Z0,Z1,existing,frames,root_of,
)

def guard(r,f,w):
    for x in (.14,1.51,6.4,10.54,14.21,15.71,16.71,17.31,19.056,20.938,21.50):
        for z in (14.56,15.163,16.473,19.16,23.8,27.4,30.85,33.16,37.12,42.249,44.521):
            yield "南端上段",f.p(x,.71,z),f.p(x,-.134,z)
    points=[r.matrix_world@v.co for v in r.data.vertices[:12]]
    for i in range(12):
        if i==1:continue
        f2=Return(points[i],points[(i+1)%12])
        for j in range(15):
            u=(j+.5)*f2.w/15
            if i==0 and u>44.7:continue
            for z in (.235,1.265,2.50,3.82,4.533,5.009,5.956,6.22,7.65,11.28,13.7,18.27,26.27,36.61,43.24):
                yield "其他包括全部原通廊",f2.p(u,1.185,z),f2.p(u,-.141,z)
    for x in (38.23,40.38,42.17,43.66,44.53,45.18,45.88,46.03):
        for z in (.27,1.32,2.51,4.15,5.22,5.87,6.325,8.26,11.67,15.38,24.56,41.548):
            yield "西墙原窗场",w.p(x,.80,z),w.p(x,-.134,z)

def check_dorm19_southwest_lowwall(scene,layers=None):
    v=scene.view_layers[0];v.update()
    root=root_of(scene);f,w=frames(root);A=bpy.data.collections[SCOPE]
    old,masks,slices,west=existing(root,f)
    blade=A.objects[BLADE];p=A.objects[PANEL]
    trim=A.objects.get(TRIM_BLADE)
    assert bool(trim)==bool(slices)
    ignored={blade,trim}
    bits={o for o in A.objects if o not in ignored}
    assert all(o.parent==root and not(o.library or o.data.library) for o in A.objects)
    assert all(x.hide_render and x.hide_get(view_layer=v) for x in ignored if x)
    assert (len(blade.data.vertices),len(blade.data.polygons))==(40,30)
    mods=[]
    for o in (root,old,p):
        q=o.modifiers[CUT]
        assert q.type=="BOOLEAN" and q.operation=="DIFFERENCE" and q.solver=="EXACT" and q.object==blade
        mods.append(q)
    for o in slices:
        q=o.modifiers[TRIM]
        assert q.type=="BOOLEAN" and q.operation=="DIFFERENCE" and q.solver=="EXACT" and q.object==trim
        mods.append(q)
    N=0
    for o,ids in masks.items():
        q=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert q.type=="MASK" and q.invert_vertex_group and q.vertex_group==g.name
        assert set(ids)=={u.index for u in o.data.vertices if any(k.group==g.index for k in u.groups)}
        mods.append(q);N+=len(ids)//8
    assert N==A["旧模板停显数"] and len(slices)==A["旧模板过界组件"]
    assert all(x.show_viewport and x.show_render for x in mods)
    hull=trace(scene,[root,old,p])
    glass=trace(scene,[A.objects[TAG+s] for s in ("青灰下窗","略暗反光下窗")])
    sill=trace(scene,[A.objects[TAG+"照片近乎齐墙的窄窗下缘"]])
    n_samples=n_sills=0
    for b,t in ROWS:
        for x in (XC-W*.301,XC+W*.305):
            for z in (b+.241,b+.839,t-.191):
                assert not hull(f.p(x,.558,z),f.p(x,-.233,z))[0],(x,z)
                hit,r=hull(f.p(x,-.243,z),f.p(x,-.390,z))
                assert hit==root.name and abs(f.local(r)[1]+.279)<.00013,(x,z,hit,r)
                hit,r=glass(f.p(x,.093,z),f.p(x,-.220,z))
                assert hit and abs(f.local(r)[1]+.157)<.00013,(x,z,hit,r)
                n_samples+=1
        hit,r=sill(f.p(XC,.352,b-.015),f.p(XC,-.218,b-.015))
        assert hit and abs(f.local(r)[1]-.224)<.00013
        n_sills+=1
    vent=(VENT[0]+VENT[1])*.5
    vent_h=(VENT[2]+VENT[3])*.5
    hit,r=hull(f.p(vent,.467,vent_h),f.p(vent,.052,vent_h))
    # The skin and original wall can both return the shared EXACT
    # cut plane at d=.087; Blender may order coplanar faces differently
    # after saving and reopening. Keep the same depth/solid-wall check.
    assert hit in {old.name,p.name} and abs(f.local(r)[1]-.087)<.00013,(hit,r)
    dark=A.objects[TAG+"墙跟照片单处小暗孔"]
    vv=trace(scene,[dark])
    assembled=trace(scene,[root,old,p,dark])
    assert len(dark.data.materials)==1 and dark.data.materials[0].name.startswith(TAG)
    va,vb,vh,vh1=VENT
    for xx in (va+.031,vent,vb-.031):
        for hh in (vh+.023,vent_h,vh1-.023):
            n0,q0=hull(f.p(xx,.464,hh),f.p(xx,.052,hh))
            n1,q1=vv(f.p(xx,.464,hh),f.p(xx,-.027,hh))
            n2,q2=assembled(f.p(xx,.464,hh),f.p(xx,-.027,hh))
            assert n0 in {old.name,p.name} and abs(f.local(q0)[1]-.087)<.00013
            assert n1==dark.name and abs(f.local(q1)[1]-.093)<.00013
            assert n2==dark.name and (q1-q2).length<.0001 and f.local(q2)[1]-f.local(q0)[1]>.0057
    for xx in (va-.023,vb+.024):
        nn,qq=assembled(f.p(xx,.386,vent_h),f.p(xx,-.044,vent_h))
        assert nn==p.name and abs(f.local(qq)[1]-.222)<.00013
    shell=trace(scene,[p])
    solids=0
    for x in (.239,1.385,3.817,6.302,9.82,12.89,14.713,18.137,19.681,21.217):
        for z in (.074,.415,1.714,2.88,4.013,5.9,7.39,10.57,12.66,13.964,14.281):
            hit,r=shell(f.p(x,.579,z),f.p(x,-.093,z))
            assert hit==p.name and abs(f.local(r)[1]-.222)<.00013
            solids+=1
    joins=0
    ground=trace(scene,[scene.objects["OSM 校园地表"]])
    for x in (.306,1.19,3.73,6.19,8.9,11.57,14.22,15.98,19.88,21.41):
        hit,r=ground(f.p(x,.267,.19),f.p(x,.267,-.32))
        assert hit and Z0-.012<=r.z<=.052,(x,hit,r)
        joins+=1
    foot_seam=trace(scene,[p,A.objects[TAG+"西南转角暖赭接缝"],west])
    intersections=0
    # Actual link at the west face projecting 0.128m. The narrow piece spans
    # that thickness, without reaching or obstructing the original arcade.
    for z in (5.21,7.0,9.22,11.2,13.788):
        for x in (-.119,-.069,-.021,.017,.046,.087):
            n,q=foot_seam(f.p(x,.393,z),f.p(x,-.07,z))
            assert n and abs(f.local(q)[1]-.222)<.00013,(x,z,n,q)
            intersections+=1
    badge={o.data.body:o for o in A.objects if o.type=="FONT"}
    assert set(badge)=={"学19楼","19"}
    scene.view_layers[0].update()
    for what,o in badge.items():
        assert o.data.font.packed_file
        right=o.matrix_world.to_3x3()@Vector((1,0,0))
        front=o.matrix_world.to_3x3()@Vector((0,0,1))
        assert right.dot(w.t)>.9999 and front.dot(w.n)>.9999
        e=o.evaluated_get(scene.view_layers[0].depsgraph);m=e.to_mesh()
        try:
            points=[w.local(e.matrix_world@u.co) for u in m.vertices]
            assert len(points)>25
            a,b,c,d=PLATE
            assert min(p[0] for p in points)>a+.050 and max(p[0] for p in points)<b-.017
            assert c+.063<min(p[2] for p in points)<max(p[2] for p in points)<d-.007,(what,min(p[2] for p in points),max(p[2] for p in points))
            assert min(p[1] for p in points)>.159
        finally:e.to_mesh_clear()
    anchor=trace(scene,[west])
    a,b,c,d=PLATE
    for u in (a+.148,a+.591,b-.108):
        n,q=anchor(w.p(u,.317,(c+d)/2),w.p(u,-.036,(c+d)/2))
        assert n==west.name and abs(w.local(q)[1]-.128)<.00013
    current=trace(scene,{root,*root.children})
    outside=tuple(guard(root,f,w))
    samples=[current(a,b) for _,a,b in outside];zone={}
    reverted=0
    try:
        for o in bits:o.hide_render=True
        for m in mods:m.show_viewport=False
        v.update()
        prior=trace(scene,{root,*root.children})
        for (key,a,b),q in zip(outside,samples):
            was=prior(a,b)
            assert eq(q,was),(key,w.local(a),q,was)
            zone[key]=zone.get(key,0)+1
        prior_hull=trace(scene,[root,old])
        for z0,z1 in ROWS:
            n,q=prior_hull(f.p(XC,.367,(z0+z1)/2),f.p(XC,-.28,(z0+z1)/2))
            assert n==old.name and abs(f.local(q)[1]-.092)<.00013
            reverted+=1
    finally:
        for o in bits:o.hide_render=False
        for m in mods:m.show_viewport=True
        v.update()
    from refine_dorm19_arcades import check_dorm19_arcades
    arc=check_dorm19_arcades(scene)
    assert arc["bidirectional_clear_rays"]==80
    return {"editable_meshes":sum(o.type=="MESH" for o in bits),
            "editable_text":sorted(badge),"window_cavities":len(ROWS),"glass_depth_samples":n_samples,
            "real_sills":n_sills,"solid_wall_checks":solids,"ground_connections":joins,
            "corner_tie_in":intersections,"old_continuous_wall_restored":reverted,
            "retained_control":sum(zone.values()),"preserved_by_zone":zone,
            "archived_legacy_blocks":N,"partial_batches":len(slices),
            "original_arcade_both_ways":arc["bidirectional_clear_rays"]}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_SW_REOPEN",json.dumps(check_dorm19_southwest_lowwall(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
