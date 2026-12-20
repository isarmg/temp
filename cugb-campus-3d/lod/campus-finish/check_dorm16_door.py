"""Verify the B028 west entrance from the reopened scoped assembly."""
import bpy
from refine_dorm16 import CODE, GROUP, KEY, STAIR_STEPS, STAIR_X, Front


def verify(scene, layers):
    root, = [o for o in scene.objects if o.get("档案编号") == CODE]
    assert root.get("地图ID") == KEY
    plan, = [b for b in layers["buildings"] if b["key"] == KEY]
    ring = plan["polygon"][0]
    e = Front(ring[3], ring[2])
    assert e.n.x < -.998
    xy = {(round((root.matrix_world @ v.co).x, 3), round((root.matrix_world @ v.co).y, 3)) for v in root.data.vertices}
    assert xy == {tuple(p) for p in ring}
    west = bpy.data.collections[GROUP].children["西立面"]
    prefixes = {
        "leaf": ("西门扇分格玻璃", 30), "transom": ("西门门楣分格玻璃", 42),
        "stiles": ("西门扇深色边梃", 4), "rails": ("西门扇实心横档", 6),
        "side": ("西门外框", 5), "tv": ("西门门楣竖格", 15), "th": ("西门门楣横格", 4),
        "stair": ("西门逐级灰石台阶", STAIR_STEPS),
    }
    obs = {}
    for key, (name, n) in prefixes.items():
        o, = (o for o in west.objects if o.name.startswith(name))
        assert o.parent == root and o.type == "MESH" and not o.hide_render and not o.hide_viewport
        assert len(o.data.polygons) == n * 6 and len(o.data.vertices) == n * 8, (name, len(o.data.polygons))
        obs[key] = o
    assert not any(o.name.startswith(("西入口可见深玻璃双门","门扇竖把")) for o in west.objects)
    assert any(o.name.startswith("入口牌手绘笔画") for o in west.objects)
    grips, = (o for o in west.objects if o.name.startswith("西门扇水平执手"))
    assert grips.parent == root and len(grips.data.vertices) > 0
    dg = scene.view_layers[0].depsgraph
    top = STAIR_STEPS * .152
    def cast(u,z,role):
        p = e.p(u,.83,top+z)
        h = scene.ray_cast(dg,p,-e.n,distance=.73)
        assert h[0] and h[4] == obs[role], (u,z,role,h[4].name if h[0] else None)
    center = STAIR_X + 1.91
    for dx in (-.528,.528):
        for z in (.318,.663,1.229,1.565,1.906):
            cast(center+dx,z,"leaf")
        cast(center+dx,.954,"rails")
    for i in range(14):
        u = center+2.14*((i+.5)/14-.5)
        for z in (2.308,2.437,2.577):
            cast(u,z,"transom")
    for dx in (-1.12,1.12):
        cast(center+dx,1.28,"side")
    return {"door_panes":30,"transom_panes":42,"visible_rays":56,"outline_points":len(xy),"stair_treads":STAIR_STEPS}
