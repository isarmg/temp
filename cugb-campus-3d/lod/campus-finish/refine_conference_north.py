"""B023 north return: documented northeast stone only, replacing two inferred bays."""

from __future__ import annotations

from math import atan, cos, sin

import bpy
from mathutils import Vector

CODE = "B023"
OSM = "w299166909"
SCOPE = "64 · B023 地大国际会议中心 · 北塔东北段石板"
PANEL = "B023 · 北塔东北段 · 暖灰石板"
BACK = "B023 · 北塔东北段 · 凹缝底"
MODIFIER = "B023 · 北塔东北段替换可逆遮罩"
GROUP = "B023 · 实景北塔两列旧示意"
OLD = ("B023 · 北向 · 推断双窗", "B023 · 北向 · 窗梃", "B023 · 北向 · 窗台")
LEGACY_BODY = "B023 · 北楼 · 东翼"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
REFERENCES = tuple(PANO + f"{identity}/imgs/mobile_{face}.jpg" for identity, face in (
    (63820821, "r"), (63820821, "b"), (63820821, "u"),
    (63820820, "l"), (63820820, "u"), (69255117, "r"), (69255117, "u"),
))

# Reference north face of refine_conference.tower(), not the adjacent corner
# pier (whose y=46.80 face starts at local x=21.56).
C = Vector((-140.02, 169.54, 0))
TURN = atan(.04)
U = Vector((cos(TURN), sin(TURN), 0))
V = Vector((-sin(TURN), cos(TURN), 0))
Z = Vector((0, 0, 1))
WALL = 46.24
X0, X1 = 13.24, 21.54
Z0, Z1 = 19.94, 43.795
TILES_X, TILES_Z = 8, 23
GROOVE = .026
TILE_IN, TILE_OUT = WALL - .006, WALL + .026
BED_IN, BED_OUT = WALL - .008, WALL + .007
COLS, ROWS = (6, 7), (5, 6, 7, 8, 9, 10)


def world(x, y, z):
    return C + x * U + y * V + z * Z


def local(p):
    a = p - C
    return a.dot(U), a.dot(V), a.z


def root_of(scene):
    root, = [o for o in scene.objects if o.get("档案编号") == CODE and o.get("地图ID") == OSM]
    return root


def tile_grid():
    dx, dz = (X1 - X0) / TILES_X, (Z1 - Z0) / TILES_Z
    for iz in range(TILES_Z):
        for ix in range(TILES_X):
            yield (
                X0 + ix * dx + (GROOVE / 2 if ix else 0),
                X0 + (ix + 1) * dx - (GROOVE / 2 if ix + 1 < TILES_X else 0),
                TILE_IN, TILE_OUT,
                Z0 + iz * dz + (GROOVE / 2 if iz else 0),
                Z0 + (iz + 1) * dz - (GROOVE / 2 if iz + 1 < TILES_Z else 0),
            )


def _box_mesh(col, root, name, boxes, mat):
    vertices, polygons = [], []
    for xa, xb, ya, yb, za, zb in boxes:
        n = len(vertices)
        vertices.extend(world(x, y, z) for z in (za, zb)
                        for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)))
        polygons.extend(tuple(n + k for k in quad) for quad in (
            (3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
            (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
        ))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], polygons)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    mesh.materials.append(mat)
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    obj["建筑档案编号"] = CODE
    return obj


def components(obj):
    """Each original window/casement/sill is a complete connected component."""
    mesh = obj.data
    adjacency = [[] for _ in mesh.vertices]
    for edge in mesh.edges:
        a, b = edge.vertices
        adjacency[a].append(b)
        adjacency[b].append(a)
    pending = set(range(len(adjacency)))
    while pending:
        a = pending.pop()
        hit = [a]
        for i in hit:
            for j in adjacency[i]:
                if j in pending:
                    hit.append(j)
                    pending.remove(j)
        yield sorted(hit)


def plan_mask(obj):
    if obj.type != "MESH" or obj.get("立面归属") != CODE:
        raise RuntimeError(f"North return input not owned by B023: {obj.name}")
    source = list(components(obj))
    if len(source) != 88 or any(len(block) != 8 for block in source) or len(obj.data.polygons) != 528:
        raise RuntimeError(f"B023 legacy bays no longer match the surveyed input: {obj.name}")
    selected = {}
    for ids in source:
        x, y, z = zip(*(local(obj.matrix_world @ obj.data.vertices[i].co) for i in ids))
        x_mid, z_mid = (min(x) + max(x)) / 2, (min(z) + max(z)) / 2
        sill = obj.name == OLD[2]
        i = round((x_mid + 4.1) / 3.14)
        j = round((z_mid - 5.5 + (1.22 if sill else 0.0)) / 3.28)
        if not (0 <= i < 8 and 0 <= j < 11 and
                abs(x_mid - (-4.1 + i * 3.14)) < .003 and
                abs(z_mid - (5.5 + j * 3.28 - (1.22 if sill else 0))) < .003 and
                WALL - .03 <= min(y) < max(y) <= WALL + .58):
            raise RuntimeError(f"B023 old window moved outside its known plane: {obj.name} {(i, j)}")
        if i in COLS and j in ROWS:
            if not (X0 < min(x) < max(x) < X1 and Z0 < min(z) < max(z) < Z1):
                raise RuntimeError(f"B023 target bay clips the proof boundary: {obj.name} {(i, j)}")
            selected[i, j] = ids
    if selected.keys() != {(i, j) for i in COLS for j in ROWS}:
        raise RuntimeError(f"B023 12 full bays required, got {len(selected)}: {obj.name}")
    return [v for key in sorted(selected) for v in selected[key]]


def apply_conference_north(scene, parent=None, data=None):
    """Run after refine_conference, in the existing campus scene."""
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("B023 north stone region already applied")
    if data is not None:
        rec, = [b for b in data["buildings"] if b["archive_code"] == CODE]
        if rec["key"] != OSM:
            raise RuntimeError("B023 archive map ID changed")
    root = root_of(scene)
    scene.view_layers[0].update()
    originals = {o.name: o for o in root.children}
    if LEGACY_BODY not in originals or bpy.data.objects.get(PANEL) or bpy.data.objects.get(BACK):
        raise RuntimeError("B023 build-stage order or mesh name conflict")
    legacy = [originals[name] for name in OLD]
    moves = [plan_mask(ob) for ob in legacy]
    if any(o.vertex_groups.get(GROUP) or o.modifiers.get(MODIFIER) for o in legacy):
        raise RuntimeError("B023 north masks already exist")
    stone = originals[LEGACY_BODY].data.materials[0]
    if stone.name != "B023 · 暖白干挂石材":
        raise RuntimeError("B023 existing wall material changed")
    col = bpy.data.collections.new(SCOPE)
    (parent or root.users_collection[0]).children.link(col)
    col["建模范围"] = "仅北塔邻东北角两列上部六层范围；原东格、低区、余下六列与西门架保留。"
    col["依据"] = "学校全景102明确可见石材；101校核同一东北转角，学18南门专景只见露出树冠的上部石材。"
    col["精度"] = "校方机位透视拟合，石板分格、范围坐标并非测绘；下段、转角深处及北入口未复原。"
    col["参考"] = "\n".join(REFERENCES)
    col["旧窗罩去套数"] = len(COLS) * len(ROWS)
    # Tone is deliberately close to the original granite. Physical grooves,
    # not painted dark lines: the joint bed sits behind the slab surface.
    bed = bpy.data.materials.new("B023 · 北墙石板低对比凹缝")
    bed.diffuse_color = (.34, .317, .277, 1)
    bed.use_nodes = True
    shader = bed.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = bed.diffuse_color
    shader.inputs["Roughness"].default_value = .86
    slab = _box_mesh(col, root, PANEL, tile_grid(), stone)
    slab["做法"] = "184块可按连通片选编的干挂石板；板背进入原墙6 mm，板外沿26 mm"
    back = _box_mesh(col, root, BACK, [(X0, X1, BED_IN, BED_OUT, Z0, Z1)], bed)
    back["做法"] = "可编辑低对比凹缝底，保留原石材墙体"
    for obj, ids in zip(legacy, moves):
        group = obj.vertex_groups.new(name=GROUP)
        group.add(ids, 1.0, "REPLACE")
        mod = obj.modifiers.new(MODIFIER, "MASK")
        mod.vertex_group = group.name
        mod.invert_vertex_group = True
    return col
