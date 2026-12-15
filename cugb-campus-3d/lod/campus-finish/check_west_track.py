"""Readback coverage for the campus running-track visualization."""
import bpy
from mathutils import Vector
from build_blender import in_ring
from refine_west_track import (BASE,TOP,LANES,LANE_WIDTH,RADIUS,STRAIGHT,
                               SCOPE,axes,oval,STAND)

def check_west_track(scene,layers):
    c,u,v,w,l=axes(layers)
    group=bpy.data.collections[SCOPE]
    parts=group.objects
    assert all(o.type=="MESH" and o.library is None and not o.animation_data
               and not o.hide_render and len(o.data.polygons)>0 for o in parts)
    assert len([o for o in parts if "环形白分道线" in o.name])==LANES+1
    assert len([o for o in parts if o.name.startswith("西场 · 不压原球场")])==1
    shell=next(o for o in parts if o.name.startswith("西场 · 不压原球场"))
    verts=[shell.matrix_world@a.co for a in shell.data.vertices]
    assert abs(min(a.z for a in verts)-BASE)<.0001
    assert abs(max(a.z for a in verts)-TOP)<.0001
    g=scene.view_layers[0].depsgraph
    hits=0
    for k in range(LANES):
        mid=RADIUS+(k+.5)*LANE_WIDTH
        for x,y in list(oval(mid,26))[::3]+[(mid,0),(-mid,0)]:
            p=c+u*x+v*y+Vector((0,0,1))
            yes,q,_,_,o,_=scene.ray_cast(g,p,Vector((0,0,-1)),distance=1)
            assert yes and o==shell and abs(q.z-TOP)<.001,(k,x,y,o)
            hits+=1
    buildings=layers["buildings"]
    # Sample OSM outlines and clearance on both sides; do not claim site survey.
    legacy=[scene.objects[name] for name in ("西操场","西操场 · 运动划线示意")]
    assert all(o.hide_render and o.hide_viewport for o in legacy)
    assert not scene.objects["东操场"].hide_render
    for x,y,label in ((0,11,"内草地"),(3.4,0,"白边线"),(9.15,0,"中圈")):
        # Move the circle check away from the coinciding centre stripe.
        if label=="中圈":x,y=0,9.15
        yes,q,_,_,o,_=scene.ray_cast(g,c+u*x+v*y+Vector((0,0,1)),Vector((0,0,-1)),distance=1)
        assert yes and o in parts[:] and label in o.name,(x,y,label,o.name if o else None)
    collision_points=0
    for rr in (RADIUS+.03,RADIUS+LANES*LANE_WIDTH):
        for x,y in oval(rr):
            p=c+u*x+v*y
            assert not any(in_ring(p.x,p.y,b["polygon"][0]) for b in buildings),(p.x,p.y)
            collision_points+=1
    q0,=[b["polygon"][0] for b in buildings if b["key"]==STAND]
    def dist_to_seg(x,y,seg_center):
        v=Vector((x,y,0))-seg_center
        s=max(-STRAIGHT/2,min(STRAIGHT/2,v.dot(u0)))
        return (v-u0*s).length
    u0=v
    minimum=min(dist_to_seg(x,y,c) for a,b in zip(q0,q0[1:]+q0[:1])
                for x,y in ((a[0]+(b[0]-a[0])*i/100,a[1]+(b[1]-a[1])*i/100) for i in range(101)))
    gap=minimum-(RADIUS+LANES*LANE_WIDTH)
    assert gap>.5,gap
    return {"native_track_meshes":len(parts),"visual_lane_count":LANES,"running_surface_ray_hits":hits,
           "pitch_coverage_checks":3,"footprint_clear_samples":collision_points,"stand_footprint_clearance_m":round(gap,2)}
