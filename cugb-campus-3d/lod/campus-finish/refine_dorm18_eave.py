"""Reversible B013 eave correction from the Beijing construction archive.

The OSM source mesh/attributes and the earlier south entrance are not re-authored.
Existing upper units follow identified storey anchors, not a uniform Z scale.
"""
from __future__ import annotations

from collections import Counter
from math import isclose

import bpy
from mathutils import Vector

from refine_dorm18_south import APRON_TOP, OLD as SOUTH, SCOPE as ENTRANCE, frame, root_of
from refine_dorm18_upper import LEVELS as VERIFIED, SCOPE as GRILLES, STOREY as OLD_PITCH, floor as old_floor

SCOPE = "22d · 学18楼 · 档案檐高及标称层带"
SWITCH = "B013_使用档案檐高_0或1"
SHAPE = "B013 · 启用档案檐高"
HIDE = "B013 · 恢复旧檐高时不显示"
EAVE_HEIGHT, STOREYS = 55.70, 16
GRADE_Z = APRON_TOP  # current local south grade, not the legacy prism bottom
ROOF_Z = GRADE_Z + EAVE_HEIGHT
OLD_EAVE = 44.79
FIRST_UPPER = 2
EAST = "B013 · 东墙阳台"
SOURCE = "https://zjw.beijing.gov.cn/bjjs/gcjs/sznj/zjcg/sz/10934391/2021020215490162055.pdf#page=72"
SCHOOL = "https://www.cugb.edu.cn/xyfg2/39117.jhtml"
INFILL = "B013 · 上部近玻璃隐蔽垫接"
BANDS = "B013 · 顶部两道非测绘标称层带"
PITCH = (ROOF_Z - old_floor(FIRST_UPPER)) / (STOREYS - FIRST_UPPER)

PARTS = {
    "背墙": (1.420,),
    "薄楼板": (0.,),
    "双扇阳台玻璃": (1.020,),
    "窄框": (1.020,),
    "窄横框": (.012, 2.040),
    "实体阳台栏杆": (.595,),
    "横扶杆": (.144, 1.058),
    "黄色满墙旁浅色水平分缝": (0.,),
    "黄色窄带边竖线窗": (1.380,),
    "窄白阈线": (.630,),
}


def new_floor(k):
    if k < FIRST_UPPER:
        return old_floor(k)
    return old_floor(FIRST_UPPER) + (k - FIRST_UPPER) * PITCH


def dz(k):
    return new_floor(k) - old_floor(k)


def part(obj):
    name = obj.name.split(".")[0].split(" · ")[-1]
    return name


def local(f, p):
    return (p - f.a).dot(f.v), (p - f.a).dot(f.n), p.z


def raw_world(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


def indexed_boxes(o):
    raw = raw_world(o)
    name = part(o)
    assert len(raw) % 8 == 0 and len(o.data.polygons) == 6 * (len(raw) // 8), o.name
    offsets = PARTS[name]
    for start in range(0, len(raw), 8):
        pts = raw[start:start + 8]
        z0, z1 = min(v.z for v in pts), max(v.z for v in pts)
        zmid = (z0 + z1) * .5
        best = min((abs(zmid - old_floor(k) - offset), k)
                   for k in range(14) for offset in offsets)
        assert best[0] < .00007, (o.name, start, zmid, best)
        yield start, best[1], pts, z0, z1


def _driver(curve, root, expression):
    driver = curve.driver
    driver.type = "SCRIPTED"
    v = driver.variables.new()
    v.name = "enabled"
    v.type = "SINGLE_PROP"
    v.targets[0].id = root
    v.targets[0].data_path = f'["{SWITCH}"]'
    driver.expression = expression


def set_enabled(scene, root, enabled):
    """The same 0/1 switch is exposed under B013 object Custom Properties."""
    assert SWITCH in root
    root[SWITCH] = int(bool(enabled))
    root.update_tag(refresh={"OBJECT"})
    scene.view_layers[0].update()


def _shape(o, root, peaks):
    assert o.data.shape_keys is None and o.data.users == 1, o.name
    o.shape_key_add(name="Basis")
    rev = o.shape_key_add(name=SHAPE)
    inv = o.matrix_world.inverted().to_3x3()
    for i, delta in peaks.items():
        rev.data[i].co = o.data.vertices[i].co + inv @ Vector((0., 0., delta))
    _driver(rev.driver_add("value"), root, "enabled")


def _toggle_new(o, root):
    # Driver-controlled modifier, rather than sharing visibility with old
    # independently verified objects/collections. It removes only this mesh.
    group = o.vertex_groups.new(name="B013 · 仅档案状态")
    group.add(list(range(len(o.data.vertices))), 1., "REPLACE")
    mod = o.modifiers.new(HIDE, "MASK")
    mod.vertex_group = group.name
    mod.invert_vertex_group = True
    _driver(mod.driver_add("show_viewport"), root, "1-enabled")
    _driver(mod.driver_add("show_render"), root, "1-enabled")


def _box(verts, faces, f, a, b, d0, d1, z0, z1):
    i = len(verts)
    verts.extend(f.p(x, d, z) for z in (z0, z1)
                 for x, d in ((a, d0), (a, d1), (b, d1), (b, d0)))
    faces.extend(tuple(i + x for x in idx) for idx in (
        (3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ))


def _mesh(col, root, name, verts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()
    _toggle_new(o, root)
    return o


def _outline_plan(root):
    assert len(root.data.vertices) == 16
    p = raw_world(root)
    hi = [i for i, q in enumerate(p) if isclose(q.z, OLD_EAVE, abs_tol=.00009)]
    assert len(hi) == 8 and all(abs(q.z - .04) < .00006 for i, q in enumerate(p) if i not in hi)
    return {i: ROOF_Z - p[i].z for i in hi}


def _body_plan(o):
    p = raw_world(o)
    name = part(o)
    target = ROOF_Z + (-.005 if name == "浅色连续立柱" else 0.)
    source = 44.75 + (-.005 if name == "浅色连续立柱" else 0.)
    changes = {i: target - q.z for i, q in enumerate(p) if abs(q.z - source) < .00008}
    assert len(changes) == len(p) // 2 and min(q.z for q in p) >= 4.68, o.name
    return changes


def _tier_plan(o):
    target = {}
    name = part(o)
    counts = Counter()
    for start, k, pts, z0, _ in indexed_boxes(o):
        counts[k] += 1
        if k < FIRST_UPPER:
            continue
        for j, v in enumerate(pts, start):
            # The inherited schematic upright had a 38.5 mm standoff.
            # Seat only its lower endpoint into the unchanged depth/slab;
            # do not change any checked lower storey or verified high grille.
            seat = (old_floor(k) + .081 - z0
                    if name == "实体阳台栏杆" and abs(v.z - z0) < .00004 else 0.)
            if dz(k) + seat:
                target[j] = dz(k) + seat
    assert len(counts) == 14 and len(set(counts.values())) == 1, (o.name, counts)
    return target


def _grilles_plan(o):
    k = o["原层板序"]
    assert k in VERIFIED
    p = raw_world(o)
    assert len(p) % 8 == 0 and len(o.data.polygons) == 6 * (len(p) // 8)
    change = {}
    for i in range(0, len(p), 8):
        part = p[i:i + 8]
        a = min(q.z for q in part) - old_floor(k)
        b = max(q.z for q in part) - old_floor(k)
        if abs(a - .566) < .00008 and abs(b - (OLD_PITCH - .080)) < .00008:
            # Bottom fixed relative to this tread; tip sits .0065 m inside
            # the next translated slab. Cross-section is untouched.
            for j, v in enumerate(part, i):
                change[j] = dz(k + (v.z - old_floor(k) > 2.0))
        elif abs((a + b) * .5 - (OLD_PITCH - .110)) < .00008:
            change.update((j, dz(k + 1)) for j in range(i, i + 8))
        else:
            assert b < .66, (o.name, a, b)
            change.update((j, dz(k)) for j in range(i, i + 8))
    return change


def _layouts(root, full):
    f, fs = frame(full)
    faces, meshes = (f, fs[2]), []
    for col in (SOUTH, EAST):
        store = {}
        for o in bpy.data.collections[col].objects:
            n = part(o)
            assert n not in store and o.parent == root and o.type == "MESH", o.name
            store[n] = o
        assert set(store) == {*PARTS, "浅灰基座裹面", "偏暖墙带", "浅色连续立柱"}
        meshes.append(store)
    return faces, tuple(meshes)


def _add_fixed_details(col, root, faces, meshes):
    vp, fp, vb, fb = [], [], [], []
    for f, names in zip(faces, meshes):
        window = names["双扇阳台玻璃"]
        for _, k, pts, _, _ in indexed_boxes(window):
            if k < FIRST_UPPER:
                continue
            xs, _, zz = zip(*(local(f, p) for p in pts))
            # Recedes behind original opaque glazing and meets the wall
            # and frame foot. Does not make any new facade opening.
            a, b = min(xs) + .022, max(xs) - .022
            z = min(zz) + dz(k)
            _box(vp, fp, f, a, b, .144, .181, z + .022, max(zz) + dz(k) - .022)
        for k in (14, 15):
            # Two neutral ledgers give the archival storey count. The
            # imagery does not warrant duplicating windows/rooftop objects.
            z = new_floor(k)
            _box(vb, fb, f, .026, f.w - .028, -.009, .182, z - .079, z + .070)
    w = _mesh(col, root, INFILL, vp, fp, meshes[0]["背墙"].data.materials[0])
    w["用途"] = "原上部玻璃和旧墙之间的隐蔽接片；不代表实物细构"
    b = _mesh(col, root, BANDS, vb, fb, meshes[0]["薄楼板"].data.materials[0])
    b["用途"] = "据档案补第15/16层标称层带，轴/窗/女儿墙及屋面设备未测，无新增同款窗"


def apply_dorm18_eave(scene, parent, full):
    """Run after the verified entrance and upper grille modules."""
    assert bpy.data.collections.get(SCOPE) is None
    root = root_of(scene)
    assert SWITCH not in root and bpy.data.collections.get(ENTRANCE)
    upper = tuple(bpy.data.collections[GRILLES].objects)
    assert {o["原层板序"] for o in upper} == set(VERIFIED)
    scene.view_layers[0].update()
    faces, meshes = _layouts(root, full)
    plan = {root: _outline_plan(root)}
    for names in meshes:
        for k, o in names.items():
            if k == "浅灰基座裹面":
                continue
            plan[o] = _tier_plan(o) if k in PARTS else _body_plan(o)
    plan.update((o, _grilles_plan(o)) for o in upper)
    assert len(plan) == 31
    col = bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    root[SWITCH] = 1
    root.id_properties_ui(SWITCH).update(min=0, max=1, default=1,
        description="1 档案檐高几何；0 恢复原14排底图模型，仅作用于学18楼，不改首两层")
    root["档案檐高 m"] = EAVE_HEIGHT
    root["模型地坪基准Z m"] = GRADE_Z
    root["档案檐口目标Z m"] = ROOF_Z
    root["档案地上层数"] = STOREYS
    root["档案高度来源"] = SOURCE
    root["档案复核链接"] = SCHOOL
    root["高度说明"] = ("原属性44.75m是底图估值（旧壳顶44.79m），非纠正后模型檐高。"
                    "启用后以南门现有承托灰坪Z=-0.020m作现场基准，目标檐口Z=55.680m。"
                    "55.70m是相对地面檐高，非女儿墙或屋面设备总高。")
    col["依据"] = ("《北京建设年鉴》电子档案PDF第72页：中国地质大学学生公寓、海淀区学院路地质大学院内，"
                 "18号楼19481平方米、U形、地上16层、地下2层、檐高55.70m、2004.5开工2005.6竣工；"
                 "校方2005年学18楼、16层与地点交叉匹配。")
    col["档案和校方"] = SOURCE + "\n" + SCHOOL
    col["层板标称值 m"] = [new_floor(k) for k in range(16)]
    col["边界"] = "只修原 U 形学18，首两层逐顶点保留；南东上层视觉估配。第15/16层只示层带，不施工测绘、不做屋顶新细件。"
    for o, values in plan.items():
        _shape(o, root, values)
    _add_fixed_details(col, root, faces, meshes)
    set_enabled(scene, root, True)
    return col
