"""B013 localized reopened checks. The lower official entrance QA remains separate."""
from collections import Counter
from pathlib import Path
import json
import sys

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm18_south import LOW, MASK as LOW_MASK, SCOPE as SOUTH_BASE, frame, root_of
from refine_dorm18_upper import (COLUMNS, GROUP, LEVELS, MODIFIER, SCOPE, STOREY, TAG,
                                 bay, floor, legacy_bays, local, members, stems)


def tracing(scene, objects):
    vl = scene.view_layers[0]
    vl.update()
    graph = vl.depsgraph
    points, loops, names = [], [], []
    for o in objects:
        if o.type != "MESH" or o.hide_render or o.hide_viewport:
            continue
        e = o.evaluated_get(graph)
        m = e.to_mesh()
        try:
            n = len(points)
            points.extend(e.matrix_world @ v.co for v in m.vertices)
            loops.extend(tuple(n + i for i in p.vertices) for p in m.polygons)
            names.extend([o.name] * len(m.polygons))
        finally:
            e.to_mesh_clear()
    bvh = BVHTree.FromPolygons(points, loops, epsilon=0)
    def cast(eye, end):
        dx = end - eye
        p, _, face, _ = bvh.ray_cast(eye, dx.normalized(), dx.length)
        return (names[face], p) if face is not None else ("", None)
    return cast


def control_rays(f, fs):
    # Explicitly cover all untargeted south bays, both side returns, and the
    # still-verified ground level including the door, limestone and stairs.
    central_lo = bay(f, COLUMNS[0])[0]
    central_hi = bay(f, COLUMNS[-1])[1]
    z0, z1 = floor(LEVELS[0]), floor(LEVELS[-1]) + STOREY
    for i in range(58):
        x = .141 + i * .754
        for k in range(24):
            z = .087 + k * 1.913
            if x < central_lo - .045 or x > central_hi + .045 or z < z0 - .045 or z > z1 + .045:
                yield "south", f.p(x, 4.01, z), f.p(x, -3.6, z)
    for n in (0, 2, 3, 4, 5, 6, 7):
        face = fs[n]
        for i in range(8):
            u = (i + .5) * face.w / 8
            for j in range(14):
                z = 2.237 + 3.1 * j
                yield "east" if n == 2 else "other", face.p(u, 1.47, z), face.p(u, -.43, z)
    for x in (15.8, 17.6, 19.55, 21.87, 24.08, 25.46, 27.57, 29.68, 30.84):
        for z in (.25, .764, 1.065, 1.93, 3.26, 4.6, 5.42, 6.23):
            yield "door", f.p(x, 4.60, z), f.p(x, -2.51, z)


def check_dorm18_upper(scene, full):
    f, fs = frame(full)
    root = root_of(scene)
    col = bpy.data.collections.get(SCOPE)
    assert col is not None and len(col.objects) == len(LEVELS)
    assert bpy.data.collections.get(SOUTH_BASE)
    by_level = {o["原层板序"]: o for o in col.objects}
    assert set(by_level) == set(LEVELS)
    scene.view_layers[0].update()
    old = legacy_bays(root, f)
    old_mods = [o.modifiers[MODIFIER] for o, _, _ in old.values()]
    base_mods = [o.modifiers[LOW_MASK] for o, _, _ in old.values()]
    assert all(m.show_viewport and m.show_render for m in base_mods)
    for kind, (obj, ids, n) in old.items():
        mod = obj.modifiers[MODIFIER]
        assert mod.type == "MASK" and mod.vertex_group == GROUP and mod.invert_vertex_group
        assert mod.show_render and mod.show_viewport
        idx = obj.vertex_groups[GROUP].index
        actual = {v.index for v in obj.data.vertices if any(g.group == idx and g.weight > .9 for g in v.groups)}
        low_id = obj.vertex_groups[obj.modifiers[LOW_MASK].vertex_group].index
        below = {v.index for v in obj.data.vertices if any(g.group == low_id and g.weight > .9 for g in v.groups)}
        assert not below.intersection(actual)
        assert len(actual) == 8 * n * len(COLUMNS) * len(LEVELS) and actual == set(ids), kind
        obj_baked = obj.evaluated_get(scene.view_layers[0].depsgraph)
        from refine_dorm18_canopy_row import GROUP as ROW_GROUP, MODIFIER as ROW_MODIFIER, group_vertices
        row = obj.modifiers.get(ROW_MODIFIER)
        extra = set()
        if row is not None and row.show_viewport:
            assert row.type == "MASK" and row.vertex_group == ROW_GROUP and row.invert_vertex_group
            extra = group_vertices(obj, ROW_GROUP)
            assert len(extra) % 8 == 0 and not (extra & (actual | below))
        assert len(obj_baked.data.polygons) == len(obj.data.polygons) - 6 * (len(actual | below | extra) // 8)
    crosses = Counter()
    seat = 0
    # Verify each native component is where the generated definition places it
    # and stays within the 4 x 6 proof envelope.
    for k, o in by_level.items():
        rows = [box for j in COLUMNS for box in members(f, j, k)]
        assert o.type == "MESH" and o.parent == root and not o.hide_render and not o.hide_viewport
        assert len(o.data.materials) == 2 and len(o.data.vertices) == 8 * len(rows)
        assert len(o.data.polygons) == 6 * len(rows)
        assert o.name.startswith(TAG)
        xyz = [local(f, o.matrix_world @ v.co) for v in o.data.vertices]
        for i, b in enumerate(rows):
            x, d, z = zip(*xyz[i * 8:(i + 1) * 8])
            assert all(abs(g - p) < .00008 for g, p in zip((min(x), max(x), min(d), max(d), min(z), max(z)), b[:6]))
            crosses[str(b[-1])] += 1
        assert min(p[2] for p in xyz) > floor(k) and max(p[2] for p in xyz) < floor(k + 1)
    ds = set(root.children) | {root}
    hits = tracing(scene, ds)
    slab, = [o for o in ds if o.name.endswith("· 薄楼板") and any(c.name == "B013 · 南墙阳台" for c in o.users_collection)]
    pier, = [o for o in ds if "浅色连续立柱" in o.name and any(c.name == "B013 · 南墙阳台" for c in o.users_collection)]
    slabs, piers = tracing(scene, [slab]), tracing(scene, [pier])
    high, lower, see_through = 0, 0, 0
    targeted = []
    for k, obj in by_level.items():
        z = floor(k)
        for j in COLUMNS:
            lo, hi = bay(f, j)
            pitches = stems(f, j)
            for i in (3, len(pitches)//2, len(pitches)-4):
                x = pitches[i]
                for h in (.97, 1.59, 2.60):
                    start, end = f.p(x, 1.198, z + h), f.p(x, -.07, z + h)
                    name, p = hits(start, end)
                    assert name == obj.name and abs(local(f, p)[1] - .866) < .00008
                    high += 1
                    if h > 1.2:
                        targeted.append((start, end))
                xgap = (pitches[i] + pitches[i + 1]) / 2
                name, _ = hits(f.p(xgap, 1.198, z + 1.62), f.p(xgap, -.07, z + 1.62))
                assert name and not name.startswith(TAG), (j, k, i, name)
                see_through += 1
            for h in (.178, .337, .499):
                x = (lo + hi) / 2
                start, end = f.p(x, 1.198, z + h), f.p(x, -.07, z + h)
                name, p = hits(start, end)
                assert name == obj.name and abs(local(f, p)[1] - .928) < .00008
                lower += 1
            # Top of new bars penetrates the old slab soffit, and lower
            # channels overlap each old continuous pier. No floating meshes.
            x = pitches[len(pitches) // 2]
            name, p = slabs(f.p(x, .853, z + STOREY - .18), f.p(x, .853, z + STOREY + .02))
            assert name == slab.name and abs(p.z - (z + STOREY - .0865)) < .00009
            assert z + STOREY - .080 > p.z
            seat += 1
            for x in (lo + .108, hi - .108):
                name, p = piers(f.p(x, 1.19, z + .337), f.p(x, .875, z + .337))
                assert name == pier.name and local(f, p)[1] > .927
                seat += 1
    try:
        for ob in col.objects:
            ob.hide_render = True
        for mod in old_mods:
            mod.show_viewport = False
        before = tracing(scene, ds)
        for eye, end in targeted:
            former, _ = before(eye, end)
            assert not former.startswith(TAG)
        checks = Counter()
        for kind, eye, end in control_rays(f, fs):
            name0, p0 = before(eye, end)
            name1, p1 = hits(eye, end)
            assert name0 == name1 and (p0 is None or (p0 - p1).length < .00006), (kind, name0, name1, local(f, eye))
            checks[kind] += 1
        # Positive reversible check: the original waist rails are visible
        # with only the new stage turned off; the earlier ground correction
        # remains active while those legacy meshes reappear.
        for k in LEVELS:
            for i in COLUMNS:
                x = (bay(f, i)[0] + bay(f, i)[1]) / 2
                z = floor(k) + 1.058
                name, p = before(f.p(x, 1.19, z), f.p(x, -.13, z))
                assert name == old["lower"][0].name and local(f, p)[1] > .922, (i, k, name)
    finally:
        for ob in col.objects:
            ob.hide_render = False
        for mod in old_mods:
            mod.show_viewport = True
        scene.view_layers[0].update()
    assert abs(root["高度 m"] - 44.75) < .000001 and LOW < 0
    return dict(native_meshes=len(col.objects), existing_bays=len(COLUMNS), existing_tiers=len(LEVELS),
                grille_cells=len(COLUMNS) * len(LEVELS), native_members=sum(crosses.values()),
                high_hits=high, low_rail_hits=lower, gap_hits=see_through, deliberate_contacts=seat,
                untouched_rays=sum(checks.values()), preserved=dict(checks))


if __name__ == "__main__":
    from refine_dorm18_south import read_layers
    args = sys.argv[sys.argv.index("--") + 1:]
    print("DORM18_UPPER_REOPEN",json.dumps(check_dorm18_upper(bpy.context.scene, read_layers(args[0])), ensure_ascii=False))
