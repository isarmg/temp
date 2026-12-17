"""Inspect visible geometry and protection of the unchanged campus after reopening."""
from array import array
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refine_b066_south_facade as patch


def _polykey(obj,verts,poly):
    return (poly.material_index,tuple(sorted(
        tuple(round(f,5) for f in obj.matrix_world@verts[index].co)
        for index in poly.vertices)))


def _legacy_check(old,dg,expected):
    before=old.data
    target_count=sum(patch.old_south(old.matrix_world@p.center) for p in before.polygons)
    assert target_count==expected and expected > 0
    cut=old.evaluated_get(dg)
    after=cut.to_mesh()
    try:
        assert len(after.polygons)==len(before.polygons)-expected,(
            len(after.polygons),len(before.polygons),expected)
        expect=Counter(_polykey(old,before.vertices,p) for p in before.polygons
                       if not patch.old_south(old.matrix_world@p.center))
        observed=Counter(_polykey(old,after.vertices,p) for p in after.polygons)
        assert observed==expect,("Remaining legacy planes changed",expect-observed,observed-expect)
    finally:
        cut.to_mesh_clear()
    return target_count


def check_b066_south_facade(scene):
    root,old=patch.target(scene)
    col=bpy.data.collections[patch.SCOPE]
    parts={o.get(patch.MARK):o for o in col.objects}
    assert set(parts)==patch.VISIBLE and len(parts)==len(col.objects)
    for o in parts.values():
        assert o.type=="MESH" and o.parent==root and o.library is None
        assert not o.hide_render and not o.hide_get() and not o.modifiers
        bm=bmesh.new();bm.from_mesh(o.data)
        assert len(bm.faces)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
        assert bm.calc_volume(signed=True) > .000005,o.name
        bm.free()
    assert old.modifiers[patch.MASK].node_group.type=="GEOMETRY"
    dg=bpy.context.evaluated_depsgraph_get()
    template=_legacy_check(old,dg,col["遮蔽的原示意窗面"])
    hits=Counter()

    def ray(u,z,g,depth=None):
        h,q,normal,i,o,_=scene.ray_cast(dg,patch.point(u,z,1.0),-patch.N,distance=1.05)
        assert h and o and o.get(patch.MARK)==g,(u,z,g,o.name if o else None)
        if depth is not None:
            measured=(q-patch.point(u,z)).dot(patch.N)
            assert abs(measured-depth)<.0015,(u,z,g,measured,depth)
        hits[g]+=1

    for idx,u in enumerate(patch.BAY_U):
        for dx in (-.44,-.18,.18,.44):
            for z in (5.25,5.61,6.02):
                ray(u+dx,z,patch.BAY_GLASS,.039)
        for dx in (-.43,-.19,.19,.43):
            for z in (9.40,10.37,11.19):
                ray(u+dx,z,patch.RECESSES,.037)
        for k in range(5):
            z=patch.VENT_BOTTOM+.043+.117*k
            for dx in (-.41,.41):
                ray(u+dx,z+.022,patch.VENT,.127)
                ray(u+dx,z+.075,patch.VENT_SHADOW,.019)
        ray(u+.018,5.67,patch.FRAMES,.067)
        ray(u+.845,10.75,patch.JAMB,.183)
        ray(u-.845,7.36,patch.JAMB,.183)
        ray(u-.37,11.58,patch.JAMB,.203)
    for j,z in enumerate(patch.WEST_ROWS):
        for dx in (-.39,-.14,.16,.39):
            for dz in ((.58,.80) if j==4 else (.19,.66)):
                ray(patch.WEST_U+dx,z+dz,patch.WEST_GLASS,.061)
    for u,w,z,h in patch.LOW_WINDOWS:
        for dx in (-.30,-.13,.13,.30):
            for height in (1.12,1.50,2.12,2.47):
                ray(u+dx,height,patch.GROUND_GLASS,.060)
        ray(u+.13,1.8286,patch.FRAMES,.089)
    for (u,w,z,h),g,depth in ((patch.WEST_DOOR,patch.DOOR_W,.064),
                               (patch.EAST_DOOR,patch.DOOR_E,.092)):
        for dx in (-.315,-.155,.155,.315):
            for v in (.32,1.26,1.53,2.12):
                ray(u+dx,v,g,depth)
    for u,depth,tag in ((patch.WEST_DOOR[0],.70,patch.CANOPY_W),(patch.EAST_DOOR[0],.58,patch.CANOPY_E)):
        for dx in (-.45,-.18,.18,.45):
            ray(u+dx,2.449,tag,depth)
    for u in (.52,3.37,11.64,19.04,27.09,28.8):
        ray(u,3.966,patch.BELT,.254)
    for u in (.58,3.54,11.55,12.62,15.36,18.77,21.98,26.79,28.7):
        for z in (4.41,7.82,10.17,12.73,14.65):
            ray(u,z,patch.SKIN,.142)
    for u in (3.48,8.86,10.58,19.12,26.35,28.56):
        for z in (.46,1.33,3.49):
            ray(u,z,patch.SKIN,.142)
    for u,z in ((4.58,2.61),(6.05,7.38),(7.54,7.77),(6.67,10.16),(7.23,12.87)):
        ray(u-.082,z+.243,patch.GRILLES,.528)
    for u,z in ((7.14,3.245),(9.98,10.45),(25.31,2.0)):
        ray(u,z,patch.PIPES,.228)
    ray(7.14,3.125,patch.PIPES,.244)
    for (u0,z0),g in (((5.87,.01),patch.CANOPY_W),((22.28,.01),patch.CANOPY_E)):
        h,q,_,_,o,_=scene.ray_cast(dg,patch.point(u0,.64,.18),Vector((0,0,-1)),distance=.75)
        assert h and o.get(patch.MARK)==g and abs(q.z-.036)<.0002,(u0,z0,o.name if o else None)
    return {"editable_meshes":len(parts),"new_rays":sum(hits.values()),"probes_per_feature":dict(hits),
            "working_thresholds":2,"retained_legacy_faces":len(old.data.polygons)-template,
            "hidden_south_template_faces":template,"legacy_source_still_editable":True}


def _fingerprint(o, ignore_mask):
    mods=[(m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers if not (
        ignore_mask and m.name==patch.MASK)]
    md=(o.name,o.type,o.parent.name if o.parent else "",o.hide_render,o.hide_viewport,o.hide_get(),
        sorted(c.name for c in o.users_collection),
        sorted((k,str(o[k])) for k in o.keys() if k != "_RNA_UI"),
        tuple(round(f,6) for row in o.matrix_world for f in row),mods)
    h=hashlib.sha256(repr(md).encode())
    g=o.data
    if o.type=="MESH":
        h.update(g.name.encode())
        h.update(repr([m.name if m else "" for m in g.materials]).encode())
        for domain,prop,n,t in ((g.vertices,'co',3,'f'),(g.loops,'vertex_index',1,'i'),
                                 (g.polygons,'loop_total',1,'i'),(g.polygons,'material_index',1,'i')):
            values=array(t,[0])*(n*len(domain))
            if values:
                domain.foreach_get(prop,values)
            h.update(values.tobytes())
    elif o.type=="FONT":
        h.update(repr((g.name,g.body, g.size)).encode())
    elif g:
        h.update(g.name.encode())
    return h.hexdigest()


def controls(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    a,b=patch.A,patch.B
    nx=Vector((-1,-.019,0)).normalized()
    wx=Vector((1,.018,0)).normalized()
    north=Vector((141.953,260.583,0))
    ee=Vector((171.105,261.112,0))
    zaxis=Vector((0,0,1))
    rays=[]
    for x in (.63,1.58,2.62):
        for z in (.156,1.43,3.47):
            rays.append((patch.point(x,z,.75),-patch.N,1.0))
    for f in (.035,.23,.52,.76,.94):
        for z in (1.40,4.61,7.03,11.28,13.78):
            p=a.lerp(north,f)+z*zaxis
            rays.append((p+nx*1.2,-nx,1.4))
            p=b.lerp(ee,f)+z*zaxis
            rays.append((p+wx*1.2,-wx,1.4))
    for f in (.10,.149,.32,.67,.92):
        for z in (.23,1.51,2.44,5.91,12.63):
            p=north.lerp(ee,f)+z*zaxis
            rays.append((p+Vector((0,1.0,0)),Vector((0,-1,0)),1.1))
    for x in (145,151,160,168):
        for y in (208,222,235,253):
            rays.append((Vector((x,y,20)),Vector((0,0,-1)),6.0))
    seen=[]
    for origin,direction,distance in rays:
        hit,co,n,idx,o,_=scene.ray_cast(dg,origin,direction,distance=distance)
        if hit:
            seen.append([o.name,[round(f,4) for f in co]])
        else:
            seen.append(None)
    return seen


def snapshot(scene):
    _,old=patch.target(scene)
    return {"objects":{o.name:_fingerprint(o,o==old) for o in scene.objects if not o.get(patch.MARK)},
            "controls":controls(scene),"scenes":sorted(bpy.data.scenes.keys())}


def inherited(scene,layersfile):
    from check_b066_west import check_b066_west
    from refine_b066_north_door import check_b066_north_door
    from refine_b066_south_return import check_b066_south_return
    with gzip.open(layersfile,"rt") as fp:
        layers=json.load(fp)
    return {"west":check_b066_west(scene,layers),"north":check_b066_north_door(scene),
            "southwest_return":check_b066_south_return(scene)}


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    scene=bpy.context.scene
    if args[:1]==["verify"]:
        print(json.dumps(check_b066_south_facade(scene),ensure_ascii=False,sort_keys=True))
        return
    assert len(args)==4,args
    mode,out,baseline,layers=args
    if mode=="apply":
        first=snapshot(scene)
        first["existing"]=inherited(scene,layers)
        Path(baseline).write_text(json.dumps(first,ensure_ascii=False,sort_keys=True))
        print(json.dumps(patch.apply_b066_south_facade(scene),ensure_ascii=False))
    else:
        assert mode=="reopen"
        first=json.loads(Path(baseline).read_text())
    metrics=check_b066_south_facade(scene)
    new=snapshot(scene)
    assert new["objects"]==first["objects"],[k for k,v in new["objects"].items() if first["objects"].get(k)!=v][:15]
    assert new["scenes"]==first["scenes"],"Indoor scene list changed"
    assert new["controls"]==first["controls"],[(i,a,b) for i,(a,b) in enumerate(zip(first["controls"],new["controls"])) if a!=b][:8]
    prior=inherited(scene,layers)
    assert json.dumps(prior,sort_keys=True)==json.dumps(first["existing"],sort_keys=True),(prior,first["existing"])
    metrics.update({"legacy_scene_objects_unchanged":len(first["objects"]),
                    "untouched_wall_and_roof_rays":len(first["controls"]),
                    "original_scenes":len(first["scenes"]),"inherited_checks":prior,"mode":mode})
    print(json.dumps(metrics,ensure_ascii=False,sort_keys=True))
    if mode=="apply":
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)


if __name__=="__main__":
    main()
