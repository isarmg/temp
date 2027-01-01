"""Seat the non-featured east-area base meshes on the actual campus terrain."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Separate façade packages own B020/025/033/059/064, and v24 stand owns B095.
IDS=frozenset("B030 B032 B034 B035 B038 B045 B046 B047 B049 B050 B051 B052 B053 B054 B066 B096 B097 B098 B099 B100 B101 B102 B103 B104".split())
TERRAIN="OSM 校园地表"
ORIGINAL=.04
INSERT=.007


def terrain_geometry(scene):
    floor=scene.objects[TERRAIN]
    return BVHTree.FromPolygons([floor.matrix_world@v.co for v in floor.data.vertices],
                               [tuple(p.vertices) for p in floor.data.polygons])


def geometry(scene):
    terrain=terrain_geometry(scene)
    by_id={o["档案编号"]:o for o in scene.objects if o.get("档案编号") in IDS}
    assert set(by_id)==IDS
    return terrain,by_id


def samples(terrain,o,bottom):
    world=o.matrix_world
    for poly in o.data.polygons:
        vs=[world@o.data.vertices[i].co for i in poly.vertices]
        if any(abs(v.z-bottom)>.0001 for v in vs):
            continue
        center=sum(vs,Vector())/len(vs)
        # Sample centre, and move towards the vertices to exercise the whole
        # triangulation without accepting a hit on a coincident footprint edge.
        for q in (center,*(center.lerp(p,.52) for p in vs)):
            hit,*_=terrain.ray_cast(Vector((q.x,q.y,1)),Vector((0,0,-1)))
            assert hit is not None,(o.name,tuple(q))
            yield hit.z


def apply_rough_grounding(scene):
    terrain,by_id=geometry(scene)
    for o in by_id.values():
        # The v21 passive masses all have planar horizontal bottoms.
        world=o.matrix_world
        inv=world.inverted()
        bottom=min((world@v.co).z for v in o.data.vertices)
        assert abs(bottom-ORIGINAL)<.0001,o.name
        supports=list(samples(terrain,o,bottom))
        assert supports and max(supports)-min(supports)<.0001,o.name
        contact=min(supports)-INSERT
        for v in o.data.vertices:
            p=world@v.co
            if abs(p.z-bottom)<.0001:
                p.z=contact
                v.co=inv@p
        o.data.update()
        o["底模接地"]="校区原地表接触校对；不调整屋顶、足迹、门窗、其他地物或建筑名。"
    return len(by_id)


def check_rough_grounding(scene,layers):
    terrain,by_id=geometry(scene)
    rows={b["archive_code"]:b for b in layers["buildings"] if b["archive_code"] in IDS}
    assert set(rows)==IDS
    count=0
    roof_revisions=[]
    replacement_peaks={}
    superseded=[]
    for code,o in by_id.items():
        if (code=="B103" or (code in {"B101","B104"} and o.get("实景校正"))) and o.hide_render and o.hide_viewport:
            assert o["地图ID"]==rows[code]["key"]
            superseded.append(code)
            continue
        world=[o.matrix_world@v.co for v in o.data.vertices]
        bottom=min(p.z for p in world)
        top=max(p.z for p in world)
        original=rows[code]
        expected_top=ORIGINAL+original["height"]
        if code=="B038" and o.get("B038影像估顶 m") is not None:
            expected_top=o["B038影像估顶 m"]
            roof_revisions.append(code)
        if code=="B032" and o.get("原屋面标高") is not None:
            from refine_b032_street_two_storeys import TOP,TAG,sig
            import bpy
            assert abs(float(o["原屋面标高"])-expected_top)<.002
            original_mesh=bpy.data.meshes[o[TAG]]
            assert sig(original_mesh)==o[TAG+"哈希"] and original_mesh.use_fake_user
            assert abs(max((o.matrix_world@v.co).z for v in original_mesh.vertices)-expected_top)<.002
            expected_top=TOP
            roof_revisions.append(code)
            replacement_peaks[code]=round(TOP,3)
        if code=="B030" and o.get("B030实景低屋"):
            # Raw rough archive still verifies exactly below, but its
            # old height must not be mistaken for the visible low roof.
            import refine_b030_low_hall as observed
            import bpy
            assert o["地图ID"]==observed.KEY and o[observed.MARK]==observed.SRC
            assert o.modifiers[observed.MASK].type=="MASK" and o.modifiers[observed.MASK].invert_vertex_group
            assert len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)==0
            c=scene.collection.children[observed.COL]
            actual=max((ob.matrix_world@v.co).z for ob in c.objects for v in ob.data.vertices)
            assert abs(actual-observed.PEAK)<.0001 and abs(o["B030影像估顶 m"]-actual)<.0001
            replacement_peaks[code]=round(actual,3)
            roof_revisions.append(code)
        assert o["地图ID"]==original["key"] and abs(top-expected_top)<.0001,code
        footprint={(round(x,3),round(y,3)) for ring in original["polygon"] for x,y in ring}
        assert {(round(p.x,3),round(p.y,3)) for p in world if abs(p.z-bottom)<.0001}==footprint,code
        assert {(round(p.x,3),round(p.y,3)) for p in world if abs(p.z-top)<.0001}==footprint,code
        zs=list(samples(terrain,o,bottom))
        assert zs and all(abs(z-bottom-INSERT)<.0001 for z in zs),code
        count+=len(zs)
    return {"root_count":len(by_id),"footprint_samples":count,"original_gap_mm":60,
            "ground_overlap_mm":round(INSERT*1000),"footprint_coordinates_unchanged":True,"photo_based_roof_revision":roof_revisions,"photo_based_visible_replacement_peaks_m":replacement_peaks,"superseded_base_roots":superseded}
