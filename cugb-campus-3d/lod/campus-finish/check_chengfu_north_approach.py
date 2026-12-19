"""Verify Chengfu Road against the actual integrated Blender geometry."""
import math
from collections import Counter

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from refine_chengfu_north_approach import (
    ROAD, SOUTH, REV, RAW, BEGIN, END, FIRST, LAST, limits, original_faces,
    profile,
)


def topology(road):
    old = bpy.data.meshes[road[RAW]]
    assert road.data.name==REV[road.name] and old != road.data and old.use_fake_user
    assert not road.hide_render
    oldf=original_faces(road,old)
    fitf=original_faces(road,road.data)
    assert {m.name for m in old.materials}=={m.name for m in road.data.materials}
    assert all(p.normal.z > .9999 and p.area > 1e-7 for p in road.data.polygons)
    z=oldf[0][0].z
    assert all(abs(v.z-z)<1e-6 for f in fitf for v in f)
    incidence=Counter(e for f in road.data.polygons for e in f.edge_keys)
    assert max(incidence.values())==2 and len(incidence)==len(road.data.edges)
    adjacency={i:set() for i in range(len(road.data.vertices))}
    for edge in road.data.edges:
        i,j=edge.vertices
        adjacency[i].add(j);adjacency[j].add(i)
    seen={0}
    pending=[0]
    while pending:
        for j in adjacency[pending.pop()]-seen:
            seen.add(j);pending.append(j)
    assert len(seen)==len(adjacency)
    return oldf,fitf,z


def check_chengfu_north_approach(scene):
    geometry={key:topology(scene.objects[key]) for key in (ROAD,SOUTH)}
    # Whole-scene local raycast excluding objects outside the corridor;
    # verifies no markings or other low mesh override the new driving surface.
    flat=[];indices=[];names=[]
    for ob in scene.objects:
        if ob.type!="MESH" or ob.hide_render:continue
        bb=[ob.matrix_world@Vector(b) for b in ob.bound_box]
        if (max(v.x for v in bb)<BEGIN-1 or min(v.x for v in bb)>END+1 or
            max(v.y for v in bb)<349 or min(v.y for v in bb)>382 or
            max(v.z for v in bb)<-.15 or min(v.z for v in bb)>.13):
            continue
        for f in original_faces(ob,ob.data):
            if (max(p.x for p in f)<BEGIN-1 or min(p.x for p in f)>END+1 or
                max(p.y for p in f)<349 or min(p.y for p in f)>382):continue
            idx=len(flat)
            flat.extend(f); indices.append(tuple(range(idx,idx+len(f)))); names.append(ob.name)
    cast=BVHTree.FromPolygons(flat,indices)
    def probe(x,y):
        p,n,i,_=cast.ray_cast(Vector((x,y,.13)),Vector((0,0,-1)),.29)
        return (names[i],p.z) if p is not None else (None,None)
    samples=0; max_err=0.
    inside={ROAD:[],SOUTH:[],"gap":[]}
    all_gaps=[]
    for x in (BEGIN-.50,BEGIN+.005,*[BEGIN+.23+k*.50 for k in range(170)],END-.005,END+.50):
        spans={}
        for key,(old,fit,z0) in geometry.items():
            lo,hi=limits(fit,x)
            a,b=profile(old,x,key)
            err=max(abs(lo-a),abs(hi-b))
            max_err=max(max_err,err)
            assert err<.012,(key,x,err,lo,hi,a,b)
            assert hi>lo
            spans[key]=(lo,hi)
            if FIRST<x<LAST:
                inside[key].append(hi-lo)
            for y in (lo+.02,lo+(hi-lo)*.32,(lo+hi)/2,lo+(hi-lo)*.69,hi-.02):
                n,z=probe(x,y)
                assert n==key and abs(z-z0)<1e-5,(key,x,y,n,z)
                samples+=1
            for y in (lo-.04,hi+.04):
                assert probe(x,y)[0]!=key,(key,x,y)
                samples+=1
        sep=spans[ROAD][0]-spans[SOUTH][1]
        assert sep>0
        assert probe(x,(spans[ROAD][0]+spans[SOUTH][1])/2)[0] not in geometry
        all_gaps.append(sep)
        samples+=1
        if FIRST<x<LAST:
            inside["gap"].append(sep)
    for x in (150.,395.,421.5,509.4,511.5):
        for old,fit,z in geometry.values():
            assert math.dist(limits(fit,x),limits(old,x))<.00008,(x,limits(fit,x),limits(old,x))
    for k,(lo,hi) in ((ROAD,(10.65,11.25)),(SOUTH,(13.4,14.7)),("gap",(1.2,2.1))):
        assert lo<min(inside[k])<=max(inside[k])<hi,(k,min(inside[k]),max(inside[k]))
    def span(vals):
        return [round(min(vals),3),round(max(vals),3)]
    return {"x_observed":[FIRST,LAST],"north_width_fitted_m":span(inside[ROAD]),
            "south_width_fitted_m":span(inside[SOUTH]),
            "observed_median_gap_modeled_m":span(inside["gap"]),
            "continuous_meshes":2,"profile_mesh_max_delta_m":round(max_err,6),
            "min_gap_including_template_and_transitions_m":round(min(all_gaps),6),
            "preserved_surface_zs_m":[round(geometry[k][2],6) for k in (ROAD,SOUTH)],
            "scene_probes":samples,"invented_lane_markings":0}
