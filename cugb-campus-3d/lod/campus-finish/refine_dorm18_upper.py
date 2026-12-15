"""B013 south, verified high grilles in four existing bays across six tiers."""
from __future__ import annotations

import bpy
from refine_dorm18_south import HEIGHT_LIMIT, MASK as LOW_MASK, OLD, PANO, frame, root_of

SCOPE = "22c · 学18楼 · 南墙中央偏东高竖栅"
MODIFIER = "B013 · 六排实景高栅替换"
GROUP = "B013 · 中央偏东原矮栏停显"
TAG = "B013 · 南墙中央偏东高竖栅"
COLUMNS, LEVELS = (4, 5, 6, 7), (4, 5, 6, 7, 8, 9)
STOREY = 3.10
# Match the existing building axes for this correction. Neither nine bays
# nor fourteen tiers are claimed to be an exterior measurement.
START = .22
EVIDENCE = tuple(PANO + f"{ident}/imgs/mobile_{face}.jpg" for ident, face in (
    (69255117, "u"), (69255117, "b"), (63820819, "r"), (63820819, "u"),
    (63820821, "b"), (63820821, "r"), (63820820, "l"), (63820820, "u"),
))


def local(f, p):
    v = p - f.a
    return v.dot(f.v), v.dot(f.n), p.z


def floor(k):
    return .51 + STOREY * k


def bay(f, j):
    pitch = (f.w - 5.18 - .48) / 9
    return START + pitch * j, START + pitch * (j + 1)


def stems(f, j):
    lo, hi = bay(f, j)
    a, b = lo + .166, hi - .166
    q = round((b - a) / .149)
    return [a + (b - a) * (i + .5) / q for i in range(q)]


def legacy_bays(root, f):
    old_collection = bpy.data.collections.get(OLD)
    if old_collection is None:
        raise RuntimeError("B013 prior south face missing")
    steps = {
        "vert": [o for o in old_collection.objects if o.name.endswith("· 实体阳台栏杆")],
        "lower": [o for o in old_collection.objects if o.name.endswith("· 横扶杆")],
    }
    expected = {(i, k) for i in COLUMNS for k in LEVELS}
    result = {}
    for kind, objects in steps.items():
        obj, = objects
        if not (obj.parent == root and obj.type == "MESH" and obj.modifiers.get(LOW_MASK)):
            raise RuntimeError(f"B013 south base stage must precede grilles: {obj.name}")
        coords = [local(f, obj.matrix_world @ v.co) for v in obj.data.vertices]
        if len(coords) % 8 or len(obj.data.polygons) != 6 * (len(coords) // 8):
            raise RuntimeError(f"B013 old guard component layout changed: {obj.name}")
        pitch = (f.w - 5.18 - .48) / 9
        nums = {k: 0 for k in expected}
        groups = []
        for index in range(0, len(coords), 8):
            x, y, z = zip(*coords[index:index + 8])
            xmid, zmid = (min(x) + max(x)) / 2, (min(z) + max(z)) / 2
            i = int((xmid - START) / pitch)
            k = round((zmid - .51 - (.595 if kind == "vert" else .60)) / STOREY)
            if (i, k) not in expected:
                continue
            a, b = bay(f, i)
            if not (a + .07 < min(x) < max(x) < b - .07 and
                    .84 < min(y) < max(y) < .94 and
                    HEIGHT_LIMIT < min(z) and floor(k) < min(z) < max(z) < floor(k) + 1.085):
                raise RuntimeError(f"B013 legacy guard is outside its evidence bay: {obj.name} {(i,k)}")
            groups.extend(range(index, index + 8))
            nums[i, k] += 1
        n = round((pitch - .21) / .164) + 1 if kind == "vert" else 2
        if set(nums.values()) != {n}:
            raise RuntimeError(f"B013 old guard repeated count changed: {obj.name} {nums}")
        result[kind] = (obj, groups, n)
    return result


def _metal(name, rgba, gloss, metalness):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    m.use_nodes = True
    n = m.node_tree.nodes.get("Principled BSDF")
    n.inputs["Base Color"].default_value = rgba
    n.inputs["Roughness"].default_value = gloss
    n.inputs["Metallic"].default_value = metalness
    return m


def _mesh(col, root, f, name, parts, mats):
    vertices, faces, slots = [], [], []
    for x0, x1, d0, d1, z0, z1, index in parts:
        n = len(vertices)
        # (face-coordinate, outward depth, height) is left-handed.
        vertices.extend(f.p(x, d, z) for z in (z0, z1)
                        for x, d in ((x0, d0), (x0, d1), (x1, d1), (x1, d0)))
        faces.extend(tuple(n + a for a in face) for face in (
            (3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
            (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
        ))
        slots.extend((index,) * 6)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    for material in mats:
        mesh.materials.append(material)
    for face, index in zip(mesh.polygons, slots):
        face.material_index = index
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    obj["建筑档案编号"] = "B013"
    obj["可编辑"] = "独立连通杆件，原窗、层板和柱为其他对象"
    return obj


def members(f, j, k):
    a, b = bay(f, j)
    z = floor(k)
    for x in stems(f, j):
        # Close school view: lighter high stems begin above the lower rails.
        # Upper end slightly seats into the original upper slab.
        yield x - .014, x + .014, .839, .866, z + .566, z + STOREY - .080, 0
    # Start/end engage the original piers, not floating outside the bays.
    for s in (.593, STOREY - .110):
        yield a + .105, b - .105, .832, .877, z + s - .019, z + s + .019, 0
    for s in (.178, .337, .499):
        yield a + .105, b - .105, .880, .928, z + s - .021, z + s + .021, 1


def apply_dorm18_upper(scene, parent, full):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("B013 high grilles already present")
    scene.view_layers[0].update()
    root = root_of(scene)
    f, _ = frame(full)
    old = legacy_bays(root, f)
    if any(o.modifiers.get(MODIFIER) or o.vertex_groups.get(GROUP) for o, _, _ in old.values()):
        raise RuntimeError("B013 upper masks already present")
    col = bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    mates = (_metal("学18南 · 灰白高竖钢栅", (.66, .69, .665, 1), .49, .27),
             _metal("学18南 · 低段深银横护杆", (.284, .305, .291, 1), .42, .46))
    col["来源"] = "校方楼前专景10221973及100、101、102异机位；同一四天窗门廊上方长南墙"
    col["证据链接"] = "\n".join(EVIDENCE)
    col["精度界限"] = ("只就旧模型四跨六排修正护栏形制，不增减轴、层数或高度。"
                       "未确认顶端、近门低排和两端、东面保持。杆高/杆距和层深是视觉拟配。")
    col["旧矮栏遮罩块"] = sum(len(ids) // 8 for _, ids, _ in old.values())
    for k in LEVELS:
        boxes = [box for j in COLUMNS for box in members(f, j, k)]
        ob = _mesh(col, root, f, f"{TAG} · 原层板序{k + 1:02d}", boxes, mates)
        ob["原层板序"] = k
        ob["同排修正跨数"] = len(COLUMNS)
        ob["模型范围坐标米"] = [bay(f, COLUMNS[0])[0], bay(f, COLUMNS[-1])[1],
                               floor(k), floor(k) + STOREY]
    for obj, indices, _ in old.values():
        vg = obj.vertex_groups.new(name=GROUP)
        vg.add(indices, 1., "REPLACE")
        mod = obj.modifiers.new(MODIFIER, "MASK")
        mod.vertex_group = vg.name
        mod.invert_vertex_group = True
        mod.use_smooth = False
    return col
