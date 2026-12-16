"""Reopened QA for the portal, canopy, old courtyard and existing arcades."""
from __future__ import annotations

from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm19_south_entry import (
    ARCADES,CAVITY,CENTRAL,COUNT,CUT,CUTTER,DOOR_TOP,FRONT,GRADE,HALF_WIDTH,JAMBS,
    LANDING,LEAF,MASK,OUT,REAR,RISE,SCOPE,TAG,TREAD,WING,existing,frame,root_of,
)


def trace(scene,objects):
    v,f,n=[],[],[]
    deps=scene.view_layers[0].depsgraph
    for o in objects:
        if o.type!="MESH" or o.hide_render or o.hide_viewport:continue
        q=o.evaluated_get(deps)
        m=q.to_mesh()
        try:
            i=len(v)
            v.extend(q.matrix_world@p.co for p in m.vertices)
            f.extend(tuple(i+k for k in a.vertices) for a in m.polygons)
            n.extend([o.name]*len(m.polygons))
        finally:q.to_mesh_clear()
    assert f
    bvh=BVHTree.FromPolygons(v,f,all_triangles=False,epsilon=0)
    def ray(a,b):
        direction=b-a
        p,_,i,_=bvh.ray_cast(a,direction.normalized(),direction.length)
        return (n[i],p) if p is not None else ("",None)
    return ray


def controls(f):
    for i in range(72):
        x=-18.114+i*.509
        for j in range(31):
            z=.14+j*1.433
            if abs(x)>15.75 or z>6.63:
                yield "south_outside",f.p(x,4.70,z),f.p(x,-.087,z)
    for x in (-12.72,-8.199,0.,8.269,12.99):
        yield "original_roof",f.p(x,-.991,45.697),f.p(x,-.991,43.99)
    for x in (-4.97,4.991):
        for z in (1.61,2.45,3.61):
            yield "untouched_hull_flanks",f.p(x,.041,z),f.p(x,-.185,z)


def eq(a,b):
    n,p=a
    m,q=b
    return n==m and ((p is None and q is None) or (p is not None and q is not None and (p-q).length<.00018))


def check_dorm19_south_entry(scene,layers=None):
    view=scene.view_layers[0]
    view.update()
    root=root_of(scene)
    f=frame(root)
    coll=bpy.data.collections[SCOPE]
    walls,masks=existing(scene,root,f)
    pieces=[o for o in coll.objects if o.type=="MESH" and not o.hide_render]
    cutter=coll.objects[CUTTER]
    assert cutter.hide_render and cutter.hide_get(view_layer=view)
    assert len(cutter.data.vertices)==8
    assert all(o.parent==root and not o.library and not o.data.library for o in coll.objects)
    assert sum(m.type=="BOOLEAN" and m.object in bpy.data.collections[ARCADES].objects[:]
               for m in root.modifiers)==2
    mods=[]
    for o in (root,*walls):
        m=o.modifiers[CUT]
        assert m.type=="BOOLEAN" and m.solver=="EXACT" and m.operation=="DIFFERENCE" and m.object==cutter
        mods.append(m)
    masked=0
    for o,ids in masks.items():
        mod=o.modifiers[MASK]
        assert mod.type=="MASK" and mod.invert_vertex_group and mod.vertex_group==MASK
        i=o.vertex_groups[MASK].index
        inds={v.index for v in o.data.vertices if any(g.group==i for g in v.groups)}
        assert inds==set(ids)
        # A later photo-verified cut removes only the false elements behind
        # the west stair's orange return. Independently retain the original
        # polygon-count test of this CENTRAL entrance mask on its own.
        from refine_dorm19_b1_side_stairs import WEST_ORANGE_MASK,WEST_ORANGE_TRIM
        west=o.modifiers.get(WEST_ORANGE_MASK)
        if west:
            assert west.show_render and west.show_viewport and west.type=="BOOLEAN"
            assert west.object.name==WEST_ORANGE_TRIM and west.operation=="DIFFERENCE"
            xyz=[f.local(west.object.matrix_world@v.co) for v in west.object.data.vertices]
            assert -15.16<max(v[0] for v in xyz)<-15.14<-(HALF_WIDTH+3.0)<CAVITY[0]
            west.show_viewport=False
            view.update()
        try:
            assert len(o.evaluated_get(view.depsgraph).data.polygons)==len(o.data.polygons)-6*(len(ids)//8)
        finally:
            if west:
                west.show_viewport=True
                view.update()
        mods.append(mod)
        masked+=len(ids)//8
    assert all(m.show_viewport and m.show_render for m in mods)
    decals=sorted((o for o in coll.objects if o.type=="FONT"),key=lambda o:f.local(o.matrix_world.translation)[0])
    assert [o.data.body for o in decals]==["出口","出口","入口"]
    for o in decals:
        assert o.data.font.packed_file
        assert (o.rotation_euler.to_matrix()@Vector((0,0,1))).dot(f.n)>.99999
        e=o.evaluated_get(view.depsgraph)
        m=e.to_mesh()
        try:assert len(m.polygons)>16
        finally:e.to_mesh_clear()

    hull=trace(scene,[root,*walls])
    pocket=trace(scene,pieces)
    kids=set(root.children)|{root}
    surround=trace(scene,kids)
    recess=open_count=closed=0
    for x in (-3.469,-1.891,0.,1.73,3.422):
        for h in (1.391,2.398,3.690):
            assert not hull(f.p(x,.604,h),f.p(x,-2.755,h))[0],(x,h)
            name,p=hull(f.p(x,-2.76,h),f.p(x,-2.827,h))
            assert name==root.name and abs(f.local(p)[1]-CAVITY[2])<.00010,(x,h,name,p)
            recess+=1
    for x in (1.49,1.84,2.22,2.476):
        for z in (1.473,1.982,2.572,3.010):
            assert not surround(f.p(x,.485,z),f.p(x,-1.915,z))[0],(x,z,surround(f.p(x,.485,z),f.p(x,-1.915,z)))
            n,p=pocket(f.p(x,-1.921,z),f.p(x,-2.855,z))
            assert n==TAG+"浅景深哑暗后界" and abs(f.local(p)[1]-REAR)<.00008
            open_count+=1
    for x in (-2.342,-1.391,-.457,.462):
        for z in (1.438,2.613):
            n,p=surround(f.p(x,.474,z),f.p(x,-1.915,z))
            assert n.startswith(TAG+"左中闭合") and abs(f.local(p)[1]-LEAF)<.035,(x,z,n,p)
            closed+=1

    stairs=trace(scene,[coll.objects[TAG+"八级承重花岗石"],coll.objects[TAG+"浅灰踏面与窄鼻口"],coll.objects[TAG+"西东门阶后整平台"]])
    feet=trace(scene,[coll.objects[TAG+"两侧栏杆落脚片"]])
    ground_test=trace(scene,[scene.objects["OSM 校园地表"]])
    steps=contacts=landings=0
    for x in (-7.108,0.,7.101):
        for i in range(COUNT):
            y=FRONT-(i+.5)*TREAD
            name,p=stairs(f.p(x,y,1.594),f.p(x,y,GRADE-.12))
            assert name==TAG+"浅灰踏面与窄鼻口" and abs(p.z-(GRADE+(i+1)*RISE))<.00006,(i,name,p)
            steps+=1
        for y in (.398,1.219):
            n,p=stairs(f.p(x,y,1.619),f.p(x,y,GRADE-.12))
            assert n==TAG+"西东门阶后整平台" and abs(p.z-LANDING)<.00006
            landings+=1
        for y in (FRONT-.08, FRONT+.093):
            name,p=ground_test(f.p(x,y,.443),f.p(x,y,GRADE-.11))
            assert name and abs(p.z+.02)<.00004
            contacts+=1
        _,bottom=stairs(f.p(x,FRONT-.079,-.081),f.p(x,FRONT-.079,.051))
        assert bottom and bottom.z<-0.020
    foot_cnt=0
    for x in (-(HALF_WIDTH-.185),HALF_WIDTH-.185):
        for i in (0,2,4,6,7):
            y=FRONT-(i+.51)*TREAD
            _,t=stairs(f.p(x,y,1.63),f.p(x,y,GRADE-.13))
            n,p=feet(f.p(x,y,GRADE-.14),f.p(x,y,1.67))
            assert n and abs(t.z-p.z-.008)<.00005
            foot_cnt+=1

    canopy=trace(scene,[coll.objects[TAG+"浅绿透光雨棚玻璃"]])
    slab_checks=0
    for x,extent in ((-14.977,WING),(-9.63,WING),(-5.6,OUT),(-.734,OUT),(4.153,OUT),(9.298,WING),(14.16,WING)):
        for d in (.61,extent-.087):
            n,p=canopy(f.p(x,d,4.715),f.p(x,d,4.103))
            assert n and abs(p.z-(4.36-.08*d/OUT+.025))<.00007,(x,d,n,p)
            slab_checks+=1
        n,p=canopy(f.p(x,extent+.091,4.73),f.p(x,extent+.091,4.11))
        assert not n,(x,extent,n,p)

    # Retain real view controls across original neighboring archways and
    # outside the thin local front modification.
    outside=Counter()
    changed=0
    old_checks=[(kind,a,b,hull(a,b) if kind=="untouched_hull_flanks" else surround(a,b))
                for kind,a,b in controls(f)]
    try:
        for o in pieces:o.hide_render=True
        for m in mods:m.show_viewport=False
        view.update()
        old=trace(scene,kids)
        old_hull=trace(scene,[root,*walls])
        for kind,a,b,val in old_checks:
            assert eq(val,old_hull(a,b) if kind=="untouched_hull_flanks" else old(a,b)),(kind,f.local(a),val)
            outside[kind]+=1
        for x in (-3.040,-1.535,0.,1.651,2.438,3.205):
            for z in (1.279,2.423):
                n,p=old_hull(f.p(x,.590,z),f.p(x,-.447,z))
                assert n and f.local(p)[1]>.07
                changed+=1
    finally:
        for o in pieces:o.hide_render=False
        for m in mods:m.show_viewport=True
        view.update()

    # Reuse the project's independently authored 80-path arcade QA.
    from refine_dorm19_arcades import check_dorm19_arcades
    arc=check_dorm19_arcades(scene)
    assert arc["bidirectional_clear_rays"]==80
    return {"editable_meshes":len(pieces),"editable_blue_placards":len(decals),
            "true_eight_step_probes":steps,"landing_probes":landings,"stair_to_ground_joins":contacts,
            "rail_footings":foot_cnt,"active_cavity":recess,"closed_leaf_rays":closed,
            "clear_right_inside_rays":open_count,"canopy_slope_rays":slab_checks,
            "archived_local_blocks_masked":masked,"reversible_shallow_opening_rays":changed,
            "unchanged_facade_controls":sum(outside.values()),"unchanged_by_group":dict(outside),"legacy_passages":arc}


def read(path):
    with gzip.open(path,"rt") as f:return json.load(f)


if __name__=="__main__":
    fs=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    print("DORM19_SOUTH_ENTRY_REOPEN",json.dumps(check_dorm19_south_entry(bpy.context.scene,read(fs[0]) if fs else None),ensure_ascii=False))
