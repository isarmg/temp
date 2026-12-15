"""B011, west: five visible high deck edges, independent of the three lower walks.
Uses the existing west wall frame and its material slots, never the east gallery.
Dimensions are visual fits in the current campus frame, not a building survey.
"""
import gzip
import json
import sys
from math import atan2
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from refine_teaching13_west import west_edge, SCOPE as LOWER

SCOPE = "B011 · 综合教学楼 | 西上廊可见段"
MARK = "B011西高廊"
LEFT, RIGHT = 3.40, 27.35               # metres southward from the NW corner
BACK, FRONT, UNDER = -.075, 2.235, .46  # metres out west; slab thickness
SKIRT, RAIL, HIGH = .365, 2.11, .93
LEVELS = {i: round(5.15+3.20*(i-1), 2) for i in range(4, 9)}
GUARDED = (5, 6, 7, 8)
TOP = "012/b 从西南见四道有栏板端；002/b 自西向东核对高廊外沿。"
MID = "073/r 可见原三廊以上另一层板底和饰面；栏顶被树遮挡，未补栏杆。"
LIMIT = "廊深、跨度与间距接旧西廊，非测绘；不增背窗、灯、屋面或相邻转面。"


def label(tier, part):
    return f"西上廊 {tier:02d} · {part}"


def frame(scene, layers):
    row, = (b for b in layers["buildings"] if b["archive_code"] == "B011")
    root, = (o for o in scene.objects if o.get("档案编号") == "B011")
    assert row["key"] == root["地图ID"] == "w244249221"
    e = west_edge(row)
    assert e.nx < -.99 and e.y < -.99 and e.l-RIGHT > 3
    low = bpy.data.collections[LOWER]
    third = low.objects["西走廊可见层 3 · 悬挑楼板"]
    assert third.parent == root
    points = [third.matrix_world @ v.co for v in third.data.vertices]
    dist = [(v.x-e.ax)*e.nx + (v.y-e.ay)*e.ny for v in points]
    run = [(v.x-e.ax)*e.x + (v.y-e.ay)*e.y for v in points]
    assert all(abs(a-b) < .001 for a,b in (
        (max(v.z for v in points), 11.55), (min(dist), BACK),
        (max(dist), FRONT), (min(run), LEFT), (max(run), RIGHT)))
    assert row["height"]-max(LEVELS.values())-HIGH > 3
    return root, e, third.active_material, low.objects["西走廊可见层 3 · 竖杆"].active_material


class Shape:
    """One editable, unlinked native object per layer and part. Right-handed W,S,Z."""
    def __init__(self):
        self.verts, self.faces = [], []

    def prism(self, ring, lo, hi):
        assert hi > lo and len(ring) >= 3
        n, i = len(ring), len(self.verts)
        self.verts.extend((d,u,z) for z in (lo,hi) for d,u in ring)
        self.faces.extend([tuple(range(i+n-1,i-1,-1)),tuple(range(i+n,i+2*n))])
        for k in range(n):
            j = (k+1) % n
            self.faces.append((i+k, i+j, i+j+n, i+k+n))

    def box(self, d, D, a, b, lo, hi):
        assert D > d and b > a
        self.prism(((d,a),(D,a),(D,b),(d,b)),lo,hi)

    def place(self, col, root, e, tier, part, mat, bevel):
        stem = label(tier, part)
        assert stem not in bpy.data.objects
        # Origin at the part, not the campus origin: convenient for individual edits.
        w,u,h = (sum((min(t),max(t)))*.5 for t in zip(*self.verts))
        m = bpy.data.meshes.new(stem)
        m.from_pydata([(d-w,s-u,z-h) for d,s,z in self.verts],[],self.faces)
        m.materials.append(mat)
        assert not m.validate() and m.users == 0
        m.update()
        o = bpy.data.objects.new(stem, m)
        col.objects.link(o)
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o.location = e.p(u,w,LEVELS[tier]+h)
        o.rotation_euler.z = atan2(e.ny,e.nx)
        o[MARK], o["立面归属"] = tier, "B011"
        o["图证"] = TOP if tier in GUARDED else MID
        o["估设"] = LIMIT
        mod = o.modifiers.new("小倒角", "BEVEL")
        mod.limit_method, mod.width, mod.segments = "ANGLE", bevel, 2


def post_points():
    """One post per corner; each return terminates before the back wall."""
    a,b = LEFT+.14, RIGHT-.14
    count = round((b-a)/.205)
    for i in range(count+1):
        yield RAIL,a+(b-a)*i/count,.019 if i%10 == 0 or i == count else .013
    for u in (a,b):
        for j in range(8):
            yield .29+(RAIL-.29)*j/8,u,.017 if not j else .013


def deck(col, root, e, tier, tile, metal):
    slab = Shape()
    slab.box(BACK,FRONT,LEFT,RIGHT,-UNDER,0)
    slab.place(col,root,e,tier,"楼板",tile,.004)
    # Open U facing the west wall, with both returns ending at it. No wrap to N/S.
    skin = Shape()
    skin.prism(((-.012,LEFT+.01),(2.225,LEFT+.01),(2.225,RIGHT-.01),
                (-.012,RIGHT-.01),(-.012,RIGHT-.265),(1.995,RIGHT-.265),
                (1.995,LEFT+.265),(-.012,LEFT+.265)),-.018,SKIRT)
    skin.place(col,root,e,tier,"砖裙与回边",tile,.004)
    if tier not in GUARDED:
        return
    posts = Shape()
    for d,u,r in post_points():
        posts.box(d-r,d+r,u-r,u+r,SKIRT-.014,HIGH-.005)
    posts.place(col,root,e,tier,"竖栏",metal,.0025)
    bars = Shape()
    a,b = LEFT+.14,RIGHT-.14
    for z,r in ((.43,.017),(HIGH,.025)):
        # One U-shaped solid per bar height: no duplicate or intersecting end rails.
        bars.prism(((.282,a-r),(RAIL+r,a-r),(RAIL+r,b+r),(.282,b+r),
                    (.282,b-r),(RAIL-r,b-r),(RAIL-r,a+r),(.282,a+r)),z-r,z+r)
    bars.place(col,root,e,tier,"上扶手与下横档",metal,.004)


def apply_teach13_west_upper(scene, parent, layers):
    bpy.context.view_layer.update()
    root,e,tile,metal = frame(scene,layers)
    assert SCOPE not in bpy.data.collections and not any(o.get(MARK) for o in root.children)
    col = bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["上四层"] = TOP
    col["承接层"] = MID
    col["范围"] = LIMIT
    for tier in LEVELS:
        deck(col,root,e,tier,tile,metal)
    bpy.context.view_layer.update()
    return {"upper_decks":len(LEVELS),"upper_rail_rows":len(GUARDED),
            "editable_meshes":len(col.objects),"all_west_decks":3+len(LEVELS)}


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    src,dest = sys.argv[sys.argv.index("--")+1:]
    path = Path(dest).resolve()
    if path.exists() or path.suffix != ".blend":
        raise ValueError("Use a new .blend path; the input is never overwritten.")
    sc = bpy.context.scene
    layers = read_layers(src)
    print("WEST_UPPER", apply_teach13_west_upper(sc, sc.collection, layers))
    from check_teach13_west_upper import check_teach13_west_upper
    print("WEST_UPPER_QA", check_teach13_west_upper(sc, layers))
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
