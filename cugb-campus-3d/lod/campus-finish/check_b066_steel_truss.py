"""Blender mesh and clearance acceptance for the B066 overhead truss."""
from collections import Counter
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_b066_steel_truss as p
from check_b066_south_facade import _fingerprint

UP=Vector((0,0,1))


def triangulate(o):
    points=[o.matrix_world@v.co for v in o.data.vertices]
    return points,[tuple(f.vertices) for f in o.data.polygons]


def ray_id(tree,owners,a,b,d):
    q,n,index,_=tree.ray_cast(a,b,d)
    return (q,owners[index]) if index is not None else (None,None)


def collect(objects):
    vertices,faces,owners=[],[],[]
    for o in objects:
        v,f=triangulate(o)
        k=len(vertices)
        vertices.extend(v)
        faces.extend(tuple(k+i for i in face) for face in f)
        owners.extend([o]*len(f))
    return vertices,faces,owners


def bounds(v):
    return [Vector(tuple(f(p[i] for p in v) for i in range(3))) for f in (min,max)]


def check_b066_steel_truss(scene):
    root,_=p.target(scene)
    other=p.xue19(scene)
    col=bpy.data.collections[p.SCOPE]
    entries={o.get(p.MARK):o for o in col.objects}
    assert set(entries)==p.VISIBLE and len(entries)==len(col.objects)
    for tag,o in entries.items():
        assert o.type=="MESH" and o.parent==root and not o.modifiers and o.library is None
        assert not o.hide_get() and not o.hide_render
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert len(bm.faces) and all(e.is_manifold and e.is_contiguous for e in bm.edges),tag
            assert bm.calc_volume(signed=True)>.00001,tag
        finally:
            bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    l=p.layout_from(col)
    L=l.L
    vs,fs,owners=collect(entries.values())
    structure=BVHTree.FromPolygons(vs,fs)
    lo,hi=bounds(vs)
    assert 6.64<lo.z<6.73 and 11.87<hi.z<11.94,(lo,hi)
    checks=Counter()
    nodes=[.092+(L-.184)*i/p.N_PANELS for i in range(p.N_PANELS+1)]

    for a,b in zip(nodes,nodes[1:]):
        for z in (p.BOTTOM,p.TOP):
            for s in (-1,1):
                x=a+.38*(b-a)
                q,o=ray_id(structure,owners,l.at(x,s*(p.H+.46),z),-s*l.n,.69)
                assert o and o.get(p.MARK)==p.CHORDS,(x,s,z,o.name if o else None)
                checks["continuous_chords"]+=1
    for j,(a,b) in enumerate(zip(nodes,nodes[1:])):
        for s in (-1,1):
            z0,z1=(p.TOP-.049,p.BOTTOM+.046) if j%2==0 else (p.BOTTOM+.046,p.TOP-.049)
            for f in (.28,.69):
                x=a+f*(b-a)
                z=(1-f)*z0+f*z1
                q,o=ray_id(structure,owners,l.at(x,s*(p.H+.43),z),-s*l.n,.62)
                assert o and o.get(p.MARK)==p.WEBS,(j,s,f,o.name if o else None)
                checks["real_diagonal_webs"]+=1
            x=(a+b)/2
            q,o=ray_id(structure,owners,l.at(x,s*(p.H+.43),p.TOP-.147),-s*l.n,.65)
            assert o is None,(j,s,o.name if o else None)
            checks["unfilled_top_web_openings"]+=1
        for u in (-.73,-.31,.32,.76):
            for f in (.18,.39,.70):
                x=a+f*(b-a)
                q,o=ray_id(structure,owners,l.at(x,u,p.BOTTOM-.40),UP,.77)
                assert o and o.get(p.MARK) in (p.CROSS,p.SKIN),(j,x,u,o.name if o else None)
                checks["metal_belly_and_crossmembers"]+=1
    for s in (-1,1):
        for z in (7.17,8.55,9.21):
            x=L-.284
            u=p.H-.118 if s>0 else -p.H+.156
            q,o=ray_id(structure,owners,l.at(x-.49,u,z),l.t,.68)
            assert o and o.get(p.MARK)==p.SUPPORT,(s,z,o.name if o else None)
            checks["visible_raised_north_support"]+=1

    # Prove both end seats terminate at the actual existing wall rather than hovering meters away.
    end_checks=[]
    for x,s,wall in ((0.,-1,root),(L,1,other)):
        for u in (-p.H,p.H):
            for z in (p.BOTTOM,p.TOP):
                a=l.at(x+s*.008,u,z)
                hit,q,_,_,o,_=scene.ray_cast(dg,a,s*l.t,distance=.09)
                assert hit and p.is_descendant(o,wall) and not o.get(p.MARK),(x,z,u,o.name if o else None)
                assert 0.0<(q-a).length<.048,(x,u,z,q,a)
                seat=l.at(x-s*.008,u,z)
                gap=(q-seat).length
                assert .010<gap<.053,(x,u,z,gap)
                end_checks.append(gap)
    checks["wall_seat_alignment"]=len(end_checks)

    # Check actual evaluated building surfaces against the editable steel geometry.
    # Bounds filter only, then a BVH triangle collision test; no underlying shell is edited.
    old_checks=0
    for o in (root,*root.children_recursive,other,*other.children_recursive):
        if o.type!="MESH" or o.get(p.MARK) or o.hide_get() or o.hide_render:
            continue
        evaluated=o.evaluated_get(dg)
        q,p1=bounds([evaluated.matrix_world@Vector(x) for x in evaluated.bound_box])
        if any(p1[i] < lo[i]-.006 or q[i] > hi[i]+.006 for i in range(3)):
            continue
        mesh=evaluated.to_mesh()
        try:
            if len(mesh.polygons):
                v=[evaluated.matrix_world@a.co for a in mesh.vertices]
                f=[tuple(a.vertices) for a in mesh.polygons]
                bvh=BVHTree.FromPolygons(v,f)
                intersect=structure.overlap(bvh)
                assert not intersect,(o.name,len(intersect),intersect[:6])
                old_checks+=1
        finally:
            evaluated.to_mesh_clear()
    assert old_checks>=2,old_checks

    # Measure actual first-hit headroom above the roadway, separately from the short end support.
    road=[]
    ground=[]
    road_id="w437731462"
    sample_x=[(y-l.a.y)/l.t.y for y in (268.9,269.5,270.2,271.0,271.7,272.4,273.0)]
    # Take rays directly beneath the lower steel cross beams as well as the between-beam panels.
    sample_x.extend(x for x in nodes if 268.4<l.at(x,0,0).y<273.65)
    cross_samples=0
    for x in sorted(sample_x):
        y=l.at(x,0,0).y
        for u in (-.85,-.42,0.,.42,.85):
            start=l.at(x,u,5.75)
            h,q,_,_,o,_=scene.ray_cast(dg,start,-UP,distance=6.3)
            assert h and o and not o.get(p.MARK),(y,u,o.name if o else None)
            if road_id not in o.name:
                continue
            above=q+.14*UP
            hit,underside,_,_,o2,_=scene.ray_cast(dg,above,UP,distance=14.0)
            assert hit and o2.get(p.MARK) in (p.SKIN,p.CROSS,p.CHORDS),(y,u,o2.name if o2 else None)
            gap=underside.z-q.z
            assert 9.55<gap<10.20,(y,u,q.z,underside.z,gap)
            road.append(gap)
            ground.append(q.z)
            cross_samples+=o2.get(p.MARK)==p.CROSS
    assert len(road)>=18 and cross_samples>=5,(len(road),cross_samples)

    stairs=[o for o in other.children_recursive if o.type=="MESH" and
            o.name.startswith("学19南门 B 层侧梯") and not o.hide_get() and not o.hide_render]
    east=[o for o in stairs if " · 东 · " in o.name]
    west=[o for o in stairs if " · 西 · " in o.name]
    assert len(east)>10 and len(west)>10,(len(east),len(west))
    stair_gap=min((o.matrix_world@Vector(v)).y for o in stairs for v in o.bound_box)-hi.y
    assert stair_gap>12.0,stair_gap

    return {"editable_meshes":len(entries),"span_m":round(L,4),
            "web_diagonal_panels_per_side":p.N_PANELS,
            "geometry_probes":sum(checks.values()),"geometry_probe_groups":dict(checks),
            "evaluated_wall_meshes_collision_checked":old_checks,
            "max_model_seat_gap_m":round(max(end_checks),4),
            "plan_bounds_m":{"x":[round(lo.x,4),round(hi.x,4)],"y":[round(lo.y,4),round(hi.y,4)]},
            "road_clearance_probes":len(road),"road_crossmember_first_hits":cross_samples,
            "min_modeled_road_headroom_m":round(min(road),4),
            "road_ground_z_range_m":[round(min(ground),4),round(max(ground),4)],
            "original_stair_features":[len(east),len(west)],
            "min_south_stair_plan_gap_m":round(stair_gap,4)}


def controls(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    ranges=[]
    # Existing road and courtyard appear from below the overhead geometry.
    for x in (154,161,164.4,165.9,167.1,168.4,173.3,179.2,184.0,198.0):
        for y in (265.5,268.5,270.4,271.7,273.8,277.5,279.9,294.6,296.7,298.5,301.0):
            ranges.append((Vector((x,y,5.7)),-UP,8.6))
    # Exterior faces affected by the sight line stay testable without truncating their prior geometry.
    for x in (151.8,157.2,161.4,163.6,166.0,167.9,169.07):
        for z in (1.18,3.57,6.04,8.58,12.71):
            ranges.append((Vector((x,278.7,z)),Vector((0,1,0)),2.4))
    for x in (146.8,152.8,159.0,165.0,167.9,170.32):
        for z in (1.28,4.51,6.72,8.18,12.91):
            ranges.append((Vector((x,262.86,z)),Vector((0,-1,0)),2.1))
    seen=[]
    for a,v,d in ranges:
        h,q,_,_,o,_=scene.ray_cast(dg,a,v,distance=d)
        seen.append([o.name,[round(x,4) for x in q]] if h else None)
    return seen


def snapshot(scene):
    return {"objects":{o.name:_fingerprint(o,False) for o in scene.objects if not o.get(p.MARK)},
            "scenes":sorted(bpy.data.scenes.keys()),"protected_rays":controls(scene)}


def main():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    s=bpy.context.scene
    if a==["verify"]:
        print(json.dumps(check_b066_steel_truss(s),ensure_ascii=False,sort_keys=True),flush=True)
        return
    mode,out,origpath=a
    assert mode in ("apply","reopen"),mode
    if mode=="apply":
        o=snapshot(s)
        Path(origpath).write_text(json.dumps(o,sort_keys=True,ensure_ascii=False))
        print(json.dumps(p.apply_b066_steel_truss(s),ensure_ascii=False),flush=True)
    else:
        o=json.loads(Path(origpath).read_text())
    stats=check_b066_steel_truss(s)
    print(json.dumps(stats,ensure_ascii=False,sort_keys=True),flush=True)
    now=snapshot(s)
    assert o["scenes"]==now["scenes"]
    assert o["objects"]==now["objects"],[k for k in sorted(set(o["objects"])|set(now["objects"]))
        if o["objects"].get(k)!=now["objects"].get(k)][:12]
    assert o["protected_rays"]==now["protected_rays"],[(i,a,b) for i,(a,b) in enumerate(
        zip(o["protected_rays"],now["protected_rays"])) if a!=b][:8]
    from check_b066_north_facade import check_b066_north_facade
    from check_dorm19_b1_side_stairs import check_dorm19_b1_side_stairs
    from check_dorm19_southwest_lowwall import check_dorm19_southwest_lowwall
    stats.update({"mode":mode,"original_objects_unchanged":len(o["objects"]),
        "original_scenes":len(o["scenes"]),"protected_rays":len(o["protected_rays"]),
        "original_north_facade":check_b066_north_facade(s)["physical_geometry_probes"],
        "original_xue19_southwest":check_dorm19_southwest_lowwall(s),
        "original_xue19_stairs":check_dorm19_b1_side_stairs(s)})
    print(json.dumps(stats,ensure_ascii=False,sort_keys=True),flush=True)
    if mode=="apply":
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)


if __name__=="__main__":
    main()
