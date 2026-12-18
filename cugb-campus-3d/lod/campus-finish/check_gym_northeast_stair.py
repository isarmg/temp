"""Apply/check B005 stairs in Blender and compare the exact saved scene on reopen."""
import argparse
from array import array
from collections import Counter
import hashlib
import math
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refine_gym_northeast_stair as patch

DOWN = Vector((0,0,-1))

def snapshot(scene):
    """Evaluate even the deliberately disabled legacy objects before hashing."""
    disabled=[scene.objects[n] for n in patch.LEGACY if scene.objects[n].hide_viewport]
    try:
        # Blender does not initialise matrix_world for a globally disabled
        # object on a cold .blend load. Evaluate under the same enabled state
        # as the baseline; never save the temporary overrides.
        for o in disabled:
            o.hide_viewport=False
        bpy.context.view_layer.update()
        return _evaluated_snapshot(scene)
    finally:
        for o in disabled:
            o.hide_viewport=True
        if disabled:
            bpy.context.view_layer.update()

def _evaluated_snapshot(scene):
    """Only the two intended display flags are normalised for those names."""
    result={}
    for o in scene.objects:
        if o.name.startswith(patch.PREFIX):
            continue
        masked = o.name in patch.LEGACY
        meta=(o.name,o.type,o.parent.name if o.parent else "",
              False if masked else o.hide_render, False if masked else o.hide_viewport, o.hide_get(),
              sorted(c.name for c in o.users_collection),
              sorted((key,str(o[key])) for key in o.keys() if key!="_RNA_UI"),
              tuple(round(f,7) for row in o.matrix_world for f in row),
              [(m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers])
        h=hashlib.sha256(repr(meta).encode())
        g=o.data
        if g:
            h.update(g.name.encode())
        if o.type=="MESH":
            h.update(repr([m.name if m else "" for m in g.materials]).encode())
            for domain, prop,n,t in ((g.vertices,"co",3,"f"),(g.loops,"vertex_index",1,"i"),
                 (g.polygons,"loop_total",1,"i"),(g.polygons,"material_index",1,"i")):
                a=array(t,[0])*(n*len(domain))
                if a: domain.foreach_get(prop,a)
                h.update(a.tobytes())
        if o.type=="FONT":
            h.update(repr((g.body,g.size)).encode())
        result[o.name]=h.hexdigest()
    return result

def controls(scene):
    root,p,u,v=patch.frame(scene)
    dep=bpy.context.evaluated_depsgraph_get()
    ray=[(p(q,n,19),DOWN,22) for q in (4.2,8.4,13.2,26,37,60,89,110)
         for n in (-3,-12,-27,-49)]
    ray.extend((p(q,n,18.2),DOWN,20) for q in (.5,4,9,14,21,36,52)
               for n in (8.6,9.5,10.7,12.3,13.9,15.3,16.6))
    ray.extend((p(q,1.75,z),-v,2.65) for q in (18,24,31,37,43,55,62)
               for z in (.55,2.2,4.24,5.12,7.4,9.4,11.07))
    result=[]
    for start,direction,distance in ray:
        h,q,_,_,o,_=scene.ray_cast(dep,start,direction,distance=distance)
        result.append([o.name,*map(lambda x:round(x,5),q)] if h else None)
    assert len([r for r in result if r and r[0].startswith("B005 ·")])>=35
    assert len([r for r in result if r and "摇篮路" in r[0]])>=15
    return result

def check_gym_northeast_stair(scene):
    root,p,u,v=patch.frame(scene)
    col=bpy.data.collections[patch.COLLECTION]
    parts={o.name.removeprefix(patch.PREFIX):o for o in col.objects}
    assert len(parts)==27, sorted(parts)
    for name,o in parts.items():
        assert o.type=="MESH" and o.parent==root and o.library is None
        assert not (o.hide_viewport or o.hide_get() or o.hide_render),name
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert bm.faces and all(e.is_manifold and e.is_contiguous for e in bm.edges),name
            assert bm.calc_volume(signed=True)>.000002,name
        finally:
            bm.free()
    assert all(scene.objects[name].hide_render and scene.objects[name].hide_viewport for name in patch.LEGACY)
    dg=bpy.context.evaluated_depsgraph_get()
    checks=Counter()

    def hit(start, direction, distance):
        h, q, n, _, o, _ = scene.ray_cast(dg,start,direction,distance=distance)
        return (q,n,o.name) if h else (None,None,None)

    # Measure actual first-hit stone treads, riser elevations and their full
    # clear breadth without casting through the centre rail.
    step_widths=(.06,.36,1.00,1.56,2.54,2.99,3.90,4.02)
    for i in range(patch.NSTEP):
        q=patch.TOE+patch.TREAD*(i+.52)
        z=(i+1)*patch.RISE/patch.NSTEP
        for n in step_widths:
            pos,normal,name=hit(p(q,n,z+.13),DOWN,.26)
            assert name==patch.PREFIX+"21级防滑石阶" and abs(pos.z-p(q,n,z).z)<.0001, (i,n,name)
            assert normal.z>.99
            checks["treads"]+=1
        # Wall on the inner edge from the lowest to the highest visible tread.
        loc,nrm,name=hit(p(q,.082,z+.15),-v,.16)
        assert name and name.startswith("B005 ·") and not name.startswith(patch.PREFIX),(i,name)
        assert (loc-p(q,0,0)).dot(v)<.03,(i,loc)
        checks["wall_alignment"]+=1
        for n in (1.05,3.04):
            assert hit(p(q,n,z+.83),u,.36)[2] is None,(i,n)
            checks["unobstructed_lanes"]+=1
        w=.47+(patch.RISE+.01)*(q-patch.TOE)/(patch.LANDING-patch.TOE)-.10
        _,_,name=hit(p(q,patch.CHEEK_OUT+.16,w),-v,.75)
        assert name==patch.PREFIX+"外侧连续斜石栏", (i,w,name)
        checks["single_sloped_outer_cheek"]+=1
    for q in (patch.LANDING+.09,patch.LANDING+.55,patch.LANDING+1.25):
        for n in (.25,.92,1.70,2.51,3.17,3.93):
            z=patch.RISE
            pos,_,name=hit(p(q,n,z+.11),DOWN,.26)
            assert name==patch.PREFIX+"二层转接平台" and abs(pos.z-p(q,n,z).z)<.0001,(q,n,name)
            checks["level_landing"]+=1

    setbacks=[]
    for j,n in enumerate((1.02,2.28,3.12),1):
        for z in (3.75,4.16,5.31):
            pos,_,name=hit(p(patch.PORTAL-.16,n,z),u,3.1)
            assert name==patch.PREFIX+f"后退玻璃门扇{j}",(j,z,name)
            depth=(pos-p(patch.PORTAL,n,z)).dot(u)
            assert 1.83<depth<1.94,depth
            setbacks.append(depth)
            checks["recessed_leaf"]+=1
        for z in (6.17,7.12):
            _,_,name=hit(p(patch.PORTAL-.19,n,z),u,3.2)
            assert name==patch.PREFIX+"门斗暗横窗背衬",(n,z,name)
            checks["shadowed_upper_recess"]+=1
        _,_,name=hit(p(patch.PORTAL-.32,n,7.97),u,.6)
        assert name==patch.PREFIX+"银灰入口横梁",(n,name)
        checks["outer_silver_portal"]+=1

    # Verify the new solids stay off the north-side road and its actual curbs.
    # The adjacent forecourt paving can legitimately meet the footing.
    def polygons(o):
        return [o.matrix_world@x.co for x in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons]
    def merge(objs):
        v,f=[],[]
        for o in objs:
            a,b=polygons(o)
            k=len(v)
            v+=a
            f.extend(tuple(i+k for i in s) for s in b)
        return v,f
    new_v,new_f=merge(parts.values())
    clipped=BVHTree.FromPolygons(new_v,new_f)
    roads=[o for o in scene.objects if o.type=="MESH" and
           o.name.startswith("摇篮路体育馆段 · ") and
           any(x in o.name for x in ("连续沥青","侧曲接路缘","白色低护栏","低护栏底座","分段单黄线"))]
    assert len(roads)>=6,len(roads)
    for o in roads:
        a,b=polygons(o)
        assert not clipped.overlap(BVHTree.FromPolygons(a,b)),o.name
        checks["road_mesh_clearance"]+=1
    return {"editable_meshes":len(parts), "old_parts_reversibly_masked":len(patch.LEGACY),
            "local_checks":sum(checks.values()),"checks":dict(checks),
            "ascent_azimuth_world_deg":round(math.degrees(math.atan2(u.x,u.y))%360,3),
            "step_count":patch.NSTEP,"model_width_m":round(patch.STAIR_NORTH-patch.WALL_GAP,3),
            "land_rise_m":patch.RISE,"door_recess_m":round(min(setbacks),3),
            "new_bounds":[[round(f(p[i] for p in new_v),4) for i in range(3)] for f in (min,max)]}

def main():
    args=argparse.ArgumentParser()
    args.add_argument("mode",choices=["apply","reopen","verify"])
    args.add_argument("--state")
    args.add_argument("--out")
    args=args.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    path=Path(args.state) if args.state else None
    if args.mode=="apply":
        state={"baseline":snapshot(scene),"controls":controls(scene),
               "scene_names":sorted(x.name for x in bpy.data.scenes)}
        stats=patch.apply_gym_northeast_stair(scene)
        assert not stats.get("reused")
        bpy.context.view_layer.update()
        assert snapshot(scene)==state["baseline"]
        assert controls(scene)==state["controls"]
        state["implementation"]=check_gym_northeast_stair(scene)
        path.write_text(json.dumps(state,ensure_ascii=False),encoding="utf8")
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.out).absolute()),compress=True)
    elif args.mode=="reopen":
        state=json.loads(path.read_text(encoding="utf8"))
        assert snapshot(scene)==state["baseline"]
        assert controls(scene)==state["controls"]
        assert sorted(x.name for x in bpy.data.scenes)==state["scene_names"]
        assert patch.apply_gym_northeast_stair(scene).get("reused") is True
        result=check_gym_northeast_stair(scene)
        assert result==state["implementation"]
        result.update(orig_objects_untouched=len(state["baseline"])-len(patch.LEGACY),
                      control_rays=len(state["controls"]),scene_count=len(bpy.data.scenes))
        print("B005_REOPEN_OK",json.dumps(result,ensure_ascii=False))
    else:
        result=check_gym_northeast_stair(scene)
        print("B005_VERIFY_OK",json.dumps(result,ensure_ascii=False))

if __name__=="__main__":
    main()
