"""Reopen check for the two proven bays; no external references needed at runtime."""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils.bvhtree import BVHTree

from refine_conference_north import (
    BACK, BED_OUT, COLS, GROUP, LEGACY_BODY, MODIFIER, OLD, PANEL, ROWS, SCOPE,
    TILES_X, TILES_Z, U, V, WALL, X0, X1, Z0, Z1, TILE_IN, TILE_OUT,
    components, local, plan_mask, root_of, tile_grid, world,
)


def _trace(scene, children):
    scene.view_layers[0].update()
    graph = bpy.context.evaluated_depsgraph_get()
    points, faces, names = [], [], []
    for obj in children:
        if obj.type not in {"MESH", "FONT", "CURVE"} or obj.hide_render or obj.hide_viewport:
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        if mesh is None:
            continue
        try:
            n = len(points)
            matrix = evaluated.matrix_world
            points.extend(matrix @ v.co for v in mesh.vertices)
            faces.extend(tuple(n + q for q in p.vertices) for p in mesh.polygons)
            names.extend([obj.name] * len(mesh.polygons))
        finally:
            evaluated.to_mesh_clear()
    assert faces
    bvh = BVHTree.FromPolygons(points, faces, epsilon=0.0)
    def cast(origin, direction):
        p, _, face, _ = bvh.ray_cast(origin, direction, 2.55)
        return (names[face], p) if face is not None else (None, None)
    return cast


def _old_faces(obj):
    graph = bpy.context.evaluated_depsgraph_get()
    e = obj.evaluated_get(graph)
    m = e.to_mesh()
    try:
        return len(m.vertices), len(m.polygons)
    finally:
        e.to_mesh_clear()


def _rays():
    for i in COLS:
        x = -4.1 + i * 3.14
        for j in ROWS:
            z = 5.5 + j * 3.28
            for dx in (-.52, .51):
                yield world(x + dx, 47.25, z + .085), -V
            yield world(x + .23, 47.25, z - 1.217), -V


def _control_rays():
    # East grid and east panels, including the near corner:
    for i in range(17):
        for j in range(15):
            yield world(27.86, 3.01 + 2.65 * i, 1.28 + 2.98 * j), -U
    # Centres of both panes in three well-spaced rows of each true East bay.
    pitch, h = (43.65 - 8.14) / 11, (40.58 - 8.78) / 10
    for i in range(11):
        for j in (1, 5, 9):
            for side in (-1, 1):
                yield world(27.86, 8.14 + (i + .5 + side * .147) * pitch,
                            8.78 + (j + .49) * h), -U
    # First five unverified North rows, upper mesh elsewhere, and parapet cap:
    for i in range(34):
        for j in range(7):
            yield world(-6.10 + .956 * i, 47.30, 1.14 + 2.93 * j), -V
    for i in range(23):
        for j in range(10):
            yield world(-6.16 + .826 * i, 47.30, 20.17 + 2.46 * j), -V


def check_conference_north(scene, data=None):
    root = root_of(scene)
    col = bpy.data.collections.get(SCOPE)
    assert col and set(col.objects.keys()) == {PANEL, BACK}
    ds = list(root.children)
    view = scene.view_layers[0]
    view.update()
    new = [bpy.data.objects[name] for name in (PANEL, BACK)]
    old = [bpy.data.objects[name] for name in OLD]
    mods = [obj.modifiers[MODIFIER] for obj in old]
    assert all(o.parent == root and o.type == "MESH" for o in new)
    assert any(o.name == LEGACY_BODY and not o.hide_render for o in ds)
    for obj, mod in zip(old, mods):
        assert mod.type == "MASK" and mod.vertex_group == GROUP
        assert mod.invert_vertex_group and mod.show_viewport and mod.show_render
        assert len(obj.data.vertices) == 704 and len(obj.data.polygons) == 528
        grp = obj.vertex_groups[GROUP].index
        actual = {v.index for v in obj.data.vertices if any(g.group == grp and g.weight > .9 for g in v.groups)}
        assert actual == set(plan_mask(obj)) and len(actual) == 96
    assert _old_faces(old[0]) == _old_faces(old[1]) == (608, 456)
    slab, bed = new
    tiles = list(components(slab))
    assert len(tiles) == TILES_X * TILES_Z and len(slab.data.polygons) == 6 * len(tiles)
    assert len(bed.data.vertices) == 8 and len(bed.data.polygons) == 6
    for obj in new:
        assert len(obj.data.materials) == 1 and obj.data.materials[0].use_nodes
    assert slab.data.materials[0] == bpy.data.objects[LEGACY_BODY].data.materials[0]
    bounds = [local(slab.matrix_world @ v.co) for v in slab.data.vertices]
    assert abs(min(p[0] for p in bounds) - X0) < .00005
    assert abs(max(p[0] for p in bounds) - X1) < .00005
    assert abs(min(p[1] for p in bounds) - TILE_IN) < .00005
    assert abs(max(p[1] for p in bounds) - TILE_OUT) < .00005
    assert abs(min(p[2] for p in bounds) - Z0) < .00005
    assert abs(max(p[2] for p in bounds) - Z1) < .00005
    after = _trace(scene, ds)
    backing_wall = _trace(scene, [bpy.data.objects[LEGACY_BODY]])
    pairs = list(_rays())
    controls = list(_control_rays())
    # Panel bottoms/north turn stay seated in the original wall; no plane is
    # supported merely by its grout or by an unrelated exterior structure.
    seat = []
    for x in (X0 + .035, 13.6, 16.9, 19.7, X1 - .034):
        for z in (Z0 + .035, 22.01, 34.13, 43.50):
            probe = (world(x, 47.35, z), -V)
            label, p = after(*probe)
            assert label in (PANEL, BACK), (x, z, label)
            assert local(p)[1] > WALL + .006
            seat.append(probe)
    seams = []
    for k in range(1, TILES_X):
        x = X0 + (X1 - X0) * k / TILES_X
        label, p = after(world(x, 47.35, Z0 + .22), -V)
        assert label == BACK and abs(local(p)[1] - BED_OUT) < .00006
        seams.append(label)
    for parts in tile_grid():
        lo, hi, _, _, zlo, zhi = parts
        label, p = after(world((lo + hi) / 2, 47.35, (zlo + zhi) / 2), -V)
        assert label == PANEL and abs(local(p)[1] - TILE_OUT) < .00008
    sill_active = _old_faces(old[2])
    # Disable the MASK modifiers/new meshes and verify the saved file still
    # contains the real old drawings, not merely matching object names.
    try:
        for o in new:
            o.hide_render = True
        for m in mods:
            m.show_viewport = False
        before = _trace(scene, ds)
        assert _old_faces(old[0]) == _old_faces(old[1]) == (704, 528)
        sill_back = _old_faces(old[2])
        assert sill_back[0] * 76 == sill_active[0] * 88
        assert sill_back[1] * 76 == sill_active[1] * 88
        for origin, direction in pairs:
            prior, q = before(origin, direction)
            now, p = after(origin, direction)
            assert prior in OLD and now in (PANEL, BACK) and (q - p).length > .07, (prior, now, local(origin))
        east, east_glass = 0, 0
        for origin, direction in controls:
            prior, q = before(origin, direction)
            now, p = after(origin, direction)
            assert prior == now and (p is None or (q - p).length < .00007), (prior, now, local(origin))
            east += bool(q and now.startswith("B023 · 北楼东向 ·"))
            east_glass += bool(q and now.startswith("B023 · 北楼东向 · 客房窗"))
        assert east >= 111 and east_glass >= 66, (east, east_glass)
        for probe in seat:
            origin, direction = probe
            label, p = backing_wall(origin, direction)
            assert label == LEGACY_BODY and abs(local(p)[1] - WALL) < .00006, (local(origin), label)
    finally:
        for o in new:
            o.hide_render = False
        for m in mods:
            m.show_viewport = True
        view.update()
    return dict(arch_id="B023", documented_columns=len(COLS), documented_rows=len(ROWS),
                reversible_bays=len(COLS) * len(ROWS), native_panels=len(tiles),
                changed_rays=len(pairs), unaffected_rays=len(controls),
                east_grid_hits=east, east_room_glazing_hits=east_glass, joined_tile_base_probes=len(seat),
                open_recessed_seam_probes=len(seams), new_meshes=len(new))


if __name__ == "__main__":
    print("B023_NORTH_REOPEN", json.dumps(check_conference_north(bpy.context.scene), ensure_ascii=False))
