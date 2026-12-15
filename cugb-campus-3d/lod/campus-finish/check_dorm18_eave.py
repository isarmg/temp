"""Reopened Blender QA for the active and reversible B013 archive stage."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm18_south import (A, B, APRON_FRONT, HEIGHT_LIMIT, SCOPE as ENTRANCE,
                                frame, read_layers, root_of)
from refine_dorm18_upper import (COLUMNS, LEVELS, SCOPE as GRILLES, TAG,
                                bay, floor as old_floor, members, stems)
from check_dorm18_south import check_dorm18_south
from refine_dorm18_east_crown import SCOPE as CROWN_SCOPE
from refine_dorm18_south_crown import SCOPE as SOUTH_CROWN_SCOPE
from check_dorm18_upper import check_dorm18_upper, tracing
from refine_dorm18_eave import (BANDS, EAVE_HEIGHT, FIRST_UPPER, GRADE_Z, HIDE,
                               INFILL, OLD_EAVE, PARTS, PITCH, ROOF_Z, SCOPE,
                               SHAPE, STOREYS, SWITCH, _layouts, dz, indexed_boxes,
                               local, new_floor, raw_world, set_enabled)


def hit(z, face, trace, u, d0, d1):
    return trace(face.p(u, d0, z), face.p(u, d1, z))


def b013_objects(root):
    return {root, *root.children}


def _low_rays(f, fs):
    for s in fs:
        for sample in range(12):
            u = (sample + .5) * s.w / 12
            for z in (.081, .39, .87, 1.45, 1.99, 2.4, 2.94, 3.46, 4.19, 5.31, 5.92, 6.557):
                yield s.p(u, 1.477, z), s.p(u, -.43, z)
    for u in (A + .4, (A + B) * .5, B - .41):
        for d in (APRON_FRONT - .057, 3.12, 2.82, 1.97, .640, .227):
            yield f.p(u, d, 1.66), f.p(u, d, GRADE_Z - .09)


def _signature(hit):
    name, p = hit
    return (name, *(round(x, 4) for x in p)) if p is not None else (name,)


def _roof_samples(root):
    raw = raw_world(root)
    ring = [(x.x, x.y) for x in raw if x.z < .05]
    assert len(ring) == 8
    rx = min(x[0] for x in ring), max(x[0] for x in ring)
    ry = min(x[1] for x in ring), max(x[1] for x in ring)
    for i in range(21):
        x = rx[0] - 1.2 + (rx[1] - rx[0] + 2.41) * (i + .361) / 21
        for j in range(17):
            y = ry[0] - 1.41 + (ry[1] - ry[0] + 2.73) * (j + .497) / 17
            distances = []
            turns = 0
            for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
                dx, dy = x1 - x0, y1 - y0
                q = min(1., max(0., ((x-x0)*dx + (y-y0)*dy)/(dx*dx + dy*dy)))
                distances.append((x - x0 - q * dx)**2 + (y - y0 - q * dy)**2)
                if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0)*(y-y0)/(y1-y0):
                    turns += 1
            if min(distances) > .11**2:
                yield x, y, bool(turns % 2)


def _roofs(trace, root, z):
    yes = no = 0
    for x, y, inside in _roof_samples(root):
        name, p = trace(Vector((x, y, ROOF_Z + .21)),
                        Vector((x, y, .035)))
        if inside:
            assert name == root.name and abs(p.z - z) < .00007, (x, y, p, z)
            yes += 1
        else:
            assert p is None, (x, y, p, "courtyard falsely covered")
            no += 1
    assert yes > 120 and no > 41
    return {"shell_top":yes, "excluded_outside_or_courtyard":no}


def _layouts_check(scene, f, root, full):
    faces, sets = _layouts(root, full)
    stats = Counter()
    for face_index, (face, mesh) in enumerate(zip(faces, sets)):
        for name in PARTS:
            o = mesh[name]
            key = o.data.shape_keys.key_blocks[SHAPE]
            for i, k, pts, lo, hi in indexed_boxes(o):
                new = [o.matrix_world @ key.data[j].co for j in range(i, i + 8)]
                assert all((p.xy - q.xy).length < .00001 for p, q in zip(new, pts)), (o.name, k)
                bot, top = min(p.z for p in new), max(p.z for p in new)
                supported = name == "实体阳台栏杆" and k >= FIRST_UPPER
                assert abs(top - hi - dz(k)) < .00004
                assert abs(bot - (new_floor(k) + .081 if supported else lo + dz(k))) < .00004
                stats["base_boxes" if k < FIRST_UPPER else "translated_boxes"] += 1
                if supported:
                    stats["supported_rail_boxes"] += 1
        slab, glass = mesh["薄楼板"], mesh["双扇阳台玻璃"]
        deck_ray, glass_ray = tracing(scene, [slab]), tracing(scene, [glass])
        post_ray = tracing(scene, [mesh["实体阳台栏杆"]])
        footing = tracing(scene, [bpy.data.objects[INFILL]])
        # Check near both ends, no old-central mask involved (central
        # high-grille supports are separately checked below).
        face_count = 9 if face_index == 0 else 5
        for j in (0, face_count - 1):
            strip = 5.18 if face_count == 9 else 4.22
            left = .22 + (strip if face_count == 5 else 0.)
            width = (face.w - strip - .48) / face_count
            u = left + (j + .5) * width
            w = width - .21
            for k in range(2, 14):
                z = new_floor(k)
                name, p = deck_ray(face.p(u, .852, z + .139), face.p(u, .852, z - .15))
                assert name == slab.name and abs(p.z - (z + .0865)) < .00008
                # Solid support to the original pier face plane even if
                # the slab's outer nose overhangs by design.
                name, p = deck_ray(face.p(u, -.221, z), face.p(u, .07, z))
                assert name == slab.name and abs(local(face, p)[1] + .015) < .00008
                stats["slab_deck_crossings"] += 2
                u_rail = u - w * .5
                name, p = post_ray(face.p(u_rail, .903, z + .028), face.p(u_rail, .903, z + .35))
                assert name == mesh["实体阳台栏杆"].name and abs(p.z - (z + .081)) < .00008
                stats["actual_seated_posts"] += 1
                xx = u + w * .119
                a, pa = hit(z + .98, face, glass_ray, xx, .37, .12)
                b, pb = hit(z + .98, face, footing, xx, .37, .12)
                assert a == glass.name and b == INFILL
                assert abs(local(face, pa)[1] - .211) < .00007
                assert abs(local(face, pb)[1] - .181) < .00007
                stats["actual_backed_glasses"] += 1
    return dict(stats)


def _grilles_check(scene, f, root):
    by_level = {o["原层板序"]:o for o in bpy.data.collections[GRILLES].objects}
    assert set(by_level) == set(LEVELS)
    objects = b013_objects(root)
    casts = tracing(scene, objects)
    slabs = tracing(scene, [bpy.data.collections["B013 · 南墙阳台"].objects.get("西楼 · 阳台实景分格 · 薄楼板")])
    dimensions = high_hits = low_hits = seats = clear_between = 0
    for k, o in by_level.items():
        mark = o.data.shape_keys.key_blocks[SHAPE]
        xy = [local(f, o.matrix_world @ v.co) for v in mark.data]
        for i, box in enumerate(box for j in COLUMNS for box in members(f, j, k)):
            a, b, c, d, z0, z1, material = box
            zlo = z0 + dz(k+1 if z0 - old_floor(k) > 2.0 else k)
            zhi = z1 + dz(k+1 if z1 - old_floor(k) > 2.0 else k)
            xx, dd, zz = zip(*xy[i*8:i*8+8])
            assert all(abs(p - q) < .00007 for p, q in
                zip((min(xx), max(xx), min(dd), max(dd), min(zz), max(zz)), (a,b,c,d,zlo,zhi))), (k,i)
            dimensions += 1
        for j in COLUMNS:
            axis = stems(f, j)
            z, top = new_floor(k), new_floor(k + 1)
            for i in (3, len(axis)//2, len(axis)-4):
                u = axis[i]
                for markz in (z + .97, z + 1.59, top - .165):
                    name, p = hit(markz, f, casts, u, 1.2, -.061)
                    assert name == o.name and abs(local(f,p)[1] - .866) < .00007, (name, p, k, j)
                    high_hits += 1
                between = (u + axis[i+1]) * .5
                name, p = hit(z + 1.62, f, casts, between, 1.2, -.05)
                assert name and not name.startswith(TAG), (k,j,name)
                clear_between += 1
            a,b = bay(f,j)
            for hr in (.178, .337, .499):
                name, p = hit(z + hr, f, casts, (a+b)*.5, 1.2, -.06)
                assert name == o.name and abs(local(f,p)[1] - .928) < .00007
                low_hits += 1
            u=axis[len(axis)//2]
            name, p = slabs(f.p(u, .853, top-.18), f.p(u,.853,top+.02))
            assert name.endswith("薄楼板") and abs(p.z - (top - .0865)) < .00007
            assert top - .080 > p.z
            seats += 1
    return {"verified_original_grille_members":dimensions,
            "actual_high":high_hits, "actual_low":low_hits, "actual_slab_contacts":seats,
            "open_between_stems":clear_between}


def check_dorm18_eave(scene, full):
    """Regression entry point for saving/reopening and the release checker."""
    view = scene.view_layers[0]
    view.update()
    root = root_of(scene)
    f, fs = frame(full)
    ds = b013_objects(root)
    crown = bpy.data.collections.get(CROWN_SCOPE)
    # This test checks the legacy hull and its nominal bands independently.
    # The observed top-tier additions have their own visual/mesh ray checks.
    south_crown = bpy.data.collections.get(SOUTH_CROWN_SCOPE)
    ds_eave = ds - {o for c in (crown,south_crown) if c for o in c.all_objects}
    col = bpy.data.collections[SCOPE]
    assert set(o.name for o in col.objects) == {BANDS, INFILL}
    assert all(o.parent == root and not o.library and not o.data.library for o in col.objects)
    assert all(c.parent == root for c in bpy.data.collections[ENTRANCE].objects)
    assert SWITCH in root and root[SWITCH] == 1 and root["档案檐高 m"] == EAVE_HEIGHT
    assert abs(root["档案檐口目标Z m"] - root["模型地坪基准Z m"] - EAVE_HEIGHT) < 1e-6
    assert len(col["层板标称值 m"]) == root["档案地上层数"] == STOREYS == 16
    assert abs(new_floor(16) - ROOF_Z) < .0000001 and 3.49 < PITCH < 3.50
    assert all(o.data.shape_keys is None for o in bpy.data.collections[ENTRANCE].objects)
    assert all(o.data.shape_keys is not None for o in [root, *bpy.data.collections[GRILLES].objects])

    try:
        set_enabled(scene, root, False)
        assert all(len(o.evaluated_get(view.depsgraph).data.polygons) == 0 for o in col.objects)
        trace_old = tracing(scene, ds)
        lows = tuple(_signature(trace_old(eye,end)) for eye, end in _low_rays(f, fs))
        old_outline = _roofs(tracing(scene, [root]), root, OLD_EAVE)
        old_upper = check_dorm18_upper(scene, full)
    finally:
        set_enabled(scene, root, True)

    low_ground = check_dorm18_south(scene, full)
    trace_new = tracing(scene, ds)
    now = tuple(_signature(trace_new(eye, end)) for eye, end in _low_rays(f, fs))
    assert lows == now, next((a,b) for a,b in zip(lows, now) if a!=b)
    assert all(not o.modifiers[HIDE].show_viewport and not o.modifiers[HIDE].show_render for o in col.objects)
    grade = []
    ground_obj = scene.objects["南门 · 仅门阶下和前方的局部灰坪"]
    local_grade = tracing(scene, [ground_obj])
    for u in (A+.4,(A+B)*.5,B-.41):
        for d in (APRON_FRONT - .071, APRON_FRONT - .32):
            n, p = local_grade(f.p(u,d,.173), f.p(u,d,-.13))
            assert n and abs(p.z - GRADE_Z) < .00005
            grade.append(p.z)

    building_hull = tracing(scene, [root])
    new_outline = _roofs(building_hull, root, ROOF_Z)
    assert old_outline == new_outline
    closed = 0
    for side in fs:
        for j in range(1,7):
            u=side.w*j/7
            for k in range(2,16):
                n,p = hit(new_floor(k)+.979, side, building_hull, u, .096, -.11)
                assert n == root.name and abs(local(side,p)[1]) < .00007,(k,u,n,p)
                closed+=1
    bands = tracing(scene, [bpy.data.objects[BANDS]])
    trace_eave = tracing(scene, ds_eave)
    new_ledger = 0
    for side in (f,fs[2]):
        for u in (side.w*.26,side.w*.51,side.w*.77):
            for k in (14,15):
                n, p = hit(new_floor(k), side, bands, u, .40, -.07)
                assert n == BANDS and abs(local(side,p)[1]-.182)<.00008
                n,p=hit(new_floor(k)+1.2,side,trace_eave,u,1.27,-.07)
                assert n and not any(g in n for g in ("玻璃","护栏","高竖栅")),(k,n)
                new_ledger += 1

    return {"modelling_grade_z_m":round(sum(grade)/len(grade),3), "eave_world_z_m":round(ROOF_Z,3),
            "eave_above_local_grade_m":EAVE_HEIGHT, "above_ground_bands":STOREYS,
            "closed_upper_wall_rays":closed, "roof_plan_comparison":new_outline,
            "same_lower_rays":len(lows), "existing_grade_checks":len(grade),
            "unverified_upper_band_checks":new_ledger, "old_upper_off":old_upper["grille_cells"],
            "lower_entrance":low_ground, "old_units_new_anchors":_layouts_check(scene,f,root,full),
            "verified_grilles_modelled":_grilles_check(scene,f,root)}


if __name__ == "__main__":
    full = read_layers(sys.argv[sys.argv.index("--") + 1])
    print("DORM18_EAVE_REOPEN", json.dumps(check_dorm18_eave(bpy.context.scene, full), ensure_ascii=False))
