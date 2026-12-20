"""Geometry and joins for the B095 north stair in the integrated file."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_grandstand_north_stair import (
    CODE, EAST, GAP, GROUND, GROUP, JOIN, KEY, LOWER, PROFILE,
    RAIL, RISE, PLATFORM_Z, UPPER, WEST, WIDTH, footprint, profile_sections,
)


def check_grandstand_north_stair(scene,data):
    group = bpy.data.collections[GROUP]
    cs = list(group.objects)
    assert len(cs)==3
    root = next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    assert all(o.type=="MESH" and o.parent==root and not o.hide_render for o in cs)
    assert all(not o.get("档案编号") and not o.get("地图ID") for o in cs)
    solid, join, rails = (next(o for o in cs if o.name.startswith(p)) for p in (PROFILE,JOIN,RAIL))
    axis = footprint(data)
    u0 = axis.w+GAP
    base = axis.a
    west_clear = u0 + .22
    east_clear = u0 + WIDTH - .22
    def local(o):
        return [(lambda p: (p.dot(axis.v),p.dot(axis.n),p.z))(o.matrix_world@v.co-base)
                for v in o.data.vertices]
    for o in (solid,join):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges)
        assert bm.calc_volume(signed=True)>0
        bm.free()
    sv = local(solid)
    assert min(x[0] for x in sv) >= axis.w+.003
    assert max(x[1] for x in sv) <= -.249
    assert abs(min(x[2] for x in sv)-GROUND)<.001
    material_indices = {p.material_index for p in solid.data.polygons}
    assert material_indices=={0,1,2}

    graph = bpy.context.evaluated_depsgraph_get()
    count = 0
    def ray(u,d,z, vector=Vector((0,0,-1)), distance=2.9):
        nonlocal count
        count += 1
        h,p,_,_,hit,_ = scene.ray_cast(graph,axis.p(u,d,z),vector,distance=distance)
        if not h:
            return None,None
        return hit,p.z
    sections = profile_sections()
    assert len(sections)==LOWER+UPPER+2
    for i,(p,q,z) in enumerate(sections):
        for u in (west_clear,east_clear):
            o,zz = ray(u,(p+q)/2,z+.20,distance=.25)
            assert o==solid and abs(zz-z)<.002,(i,u,o,zz)
    lower=sections[LOWER]
    assert lower[1]-lower[0]>2.5
    assert abs(lower[2]-LOWER*RISE)<.001
    # Existing grade immediately outside the bottom and along the exposed face.
    for u,d in [(west_clear,WEST-.04),(east_clear,WEST-.04),(u0+WIDTH+.04,-11),
                (u0+WIDTH+.04,-8),(u0+WIDTH+.04,-5)]:
        o,z=ray(u,d,.30,distance=.40)
        assert o not in cs and z is not None and 0<=z-GROUND<.02,(u,d,o,z)
    for u,expected in ((axis.w-.13,"上层前廊"),(axis.w-.042,JOIN),(axis.w+.08,PROFILE)):
        o,z=ray(u,-1.10,3.15,distance=.28)
        assert o and o.name.startswith(expected) and abs(z-PLATFORM_Z)<.002,(u,o,z)
    # Check both joining seams, including exact model boundaries and offsets.
    for d in (-1.9,-1.6,-1.2,-.8,-.4):
        for u in (axis.w-.1001,axis.w-.1000,axis.w-.0999,u0-.0001,u0,u0+.0001):
            o,z=ray(u,d,3.15,distance=.28)
            assert o and abs(z-PLATFORM_Z)<.002,(u,d,o,z)
    # Guardrail has two independent steel levels across the intermediate landing.
    d=(lower[0]+lower[1])/2
    for level in (.50,.92):
        o,z=ray(u0+WIDTH+.22,d,lower[2]+level,-axis.v,distance=.46)
        assert o==rails and abs(z-lower[2]-level)<.004
    assert len(bpy.data.scenes)==22 and scene.get("体育馆室内场景数")==21
    return {"editable_meshes":len(cs),"lower_risers":LOWER,"upper_risers":UPPER,
            "geometry_probes":count,"two_guardrail_levels":2,"connected_platform_elevation":PLATFORM_Z}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    print(json.dumps(check_grandstand_north_stair(bpy.context.scene,json.load(gzip.open(args.layers,"rt"))),ensure_ascii=False))
