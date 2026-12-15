"""Reopen QA for the B011 west high galleries. Probe true 3D objects, not previews."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach13_west_upper import (SCOPE, MARK, LEVELS, GUARDED, label, frame,
    BACK, FRONT, LEFT, RIGHT, UNDER, SKIRT, RAIL, HIGH, post_points, read_layers)


def check_teach13_west_upper(scene,layers):
    bpy.context.view_layer.update()
    root,e,tile,metal = frame(scene,layers)
    c = bpy.data.collections[SCOPE]
    members = set(c.objects)
    assert len(members) == 18 and members == {o for o in scene.objects if o.get(MARK)}
    assert len({o.data for o in members}) == len(members)
    assert all(o.type=="MESH" and o.parent==root and not o.library and not o.data.library
               and not o.hide_render and not o.hide_viewport and o.visible_get()
               and o.matrix_world.to_3x3().determinant()>.999 for o in members)
    n = Vector((e.nx,e.ny,0))
    down = Vector((0,0,-1))
    dg = bpy.context.evaluated_depsgraph_get()
    audit = {"slab_top_rays":0,"fixed_face_rays":0,"return_rays":0,
             "supported_posts":0,"handrail_contacts":0,"guarded_rows":0}
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                    [p.vertices[:] for p in o.data.polygons])
    def see(u,d,z,normal,name,dist):
        h,q,n0,_,o,_ = scene.ray_cast(dg,Vector(e.p(u,d,z)),normal,distance=dist+.002)
        assert h and o.name==name and n0.dot(normal)<-.99,(name,o.name if h else None)
        assert abs((q-Vector(e.p(u,d,z))).length-dist)<.00015
    assert list(LEVELS.values()) == [14.75,17.95,21.15,24.35,27.55]
    for i,z in LEVELS.items():
        body = c.objects[label(i,"楼板")]
        skin = c.objects[label(i,"砖裙与回边")]
        assert body.active_material == skin.active_material == tile
        verts = [body.matrix_world@v.co for v in body.data.vertices]
        assert len(verts)==8 and abs(min(t.z for t in verts)-(z-UNDER)) < .0001
        assert abs(max(t.z for t in verts)-z)<.0001
        d = [(t.x-e.ax)*e.nx + (t.y-e.ay)*e.ny for t in verts]
        x = [(t.x-e.ax)*e.x + (t.y-e.ay)*e.y for t in verts]
        for val,ref in ((min(x),LEFT),(max(x),RIGHT),(min(d),BACK),(max(d),FRONT)):
            assert abs(val-ref)<.0001
        supporting = tree(body)
        brick = tree(skin)
        along = Vector((e.x,e.y,0))
        for u in (LEFT+.45,(LEFT+RIGHT)*.5,RIGHT-.45):
            for dist in (-.04,.3,1.25,1.88):
                q,n0,*_ = supporting.ray_cast(Vector(e.p(u,dist,z+.1)),down,.2)
                assert q is not None and abs(q.z-z)<.0001 and n0.z>.99
                audit["slab_top_rays"]+=1
            see(u,3,z-.22,-n,body.name,3-FRONT)
            see(u,3,z+.17,-n,skin.name,3-2.225)
            audit["fixed_face_rays"]+=2
        for d0 in (.32,1.16,1.80):
            see(LEFT-.22,d0,z+.13,along,skin.name,.23)
            see(RIGHT+.22,d0,z+.13,-along,skin.name,.23)
            audit["return_rays"]+=2
        if i not in GUARDED:
            assert i==4 and not any(o.name.startswith(label(i,"竖栏")) for o in members)
            continue
        audit["guarded_rows"]+=1
        posts = c.objects[label(i,"竖栏")]
        bars = c.objects[label(i,"上扶手与下横档")]
        assert posts.active_material == bars.active_material == metal
        rail = tree(bars)
        raw = posts.data.vertices
        points = list(post_points())
        assert len(raw) == 8*len(points)
        for j,(d0,u0,r) in enumerate(points):
            for pos in (0,4):
                loc = sum((posts.matrix_world @ raw[8*j+pos+k].co for k in range(4)),Vector())/4
                expected = Vector(e.p(u0,d0,z+(SKIRT-.014 if pos==0 else HIGH-.005)))
                assert (loc-expected).length<.00012
                if pos==0:
                    q,n0,*_=brick.ray_cast(loc-down*.05,down,.07)
                    assert q is not None and n0.z>.99 and abs(q.z-loc.z-.014)<.00015
                    audit["supported_posts"]+=1
                else:
                    q,n0,*_=rail.ray_cast(loc+down*.05,-down,.08)
                    assert q is not None and n0.z<-.99 and abs(loc.z-q.z-.020)<.00015
                    audit["handrail_contacts"]+=1
        see(15,3,z+HIGH,-n,bars.name,3-RAIL-.025)
    return dict(audit, editable_meshes=len(members), new_slabs=len(LEVELS), original_slabs=3)


if __name__=="__main__":
    sc = bpy.context.scene
    print("REOPEN_TEACH13_WEST_UPPER",check_teach13_west_upper(sc,read_layers(sys.argv[-1])))
