"""CUGB B010: research-building roof profile visible in two Wayback views."""
import bpy
from mathutils import Vector

COL = "B010 · 科研楼 | 屋面退台"
BASE = "B010 · 屋顶 · 无测绘平面"
VIEW = ("科研楼 · 屋面复核", (359, 245, 123), (291.3, 308.8, 40.3), 48)
TILES = "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"
# Bounds are fractions of the visible roof, west to east and south to north.
# The absolute satellite image XY shifts with view angle; sizes/heights are not surveyed.
ZONES = (
    ("西端带", (.090, .220, .245, .945), .90),
    ("中央屋面", (.220, .755, .270, .880), .58),
    ("东端带", (.755, .885, .245, .945), .90),
)
RIM_WIDTH, RIM_RISE = .36, .105

def frame(scene):
    roots = [o for o in scene.objects if o.get("档案编号") == "B010" and o.get("地图ID") == "w244249220"]
    if len(roots) != 1:
        raise ValueError("B010 research building not uniquely identified")
    root = roots[0]
    deck = scene.objects.get(BASE)
    if not deck or deck.parent != root or deck.type != "MESH":
        raise ValueError("B010 authored roof deck is missing")
    points = [deck.matrix_world @ v.co for v in deck.data.vertices]
    z = max(v.z for v in points)
    top = sorted((v for v in points if z-v.z < .003), key=lambda v: v.y)
    if len(top) != 4:
        raise ValueError("B010 expected a single rectangular roof datum")
    a, b = sorted(top[:2], key=lambda v: v.x)
    d, c = sorted(top[2:], key=lambda v: v.x)
    w, h = (b-a).length, (d-a).length
    if not (64 < w < 72 and 27 < h < 33):
        raise ValueError(f"B010 unexpected roof dimensions: {w:.2f} by {h:.2f}")
    def pt(u, v, zval=z):
        p = a.lerp(b, u).lerp(d.lerp(c, u), v)
        return Vector((p.x, p.y, zval))
    return root, deck, pt, z, w, h

def material(name, low, high, scale):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*((a+b)/2 for a, b in zip(low, high)), 1)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    geo, noise = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .20
    ramp.color_ramp.elements[0].color = (*low, 1)
    ramp.color_ramp.elements[1].position = .80
    ramp.color_ramp.elements[1].color = (*high, 1)
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = .86
    links.new(geo.outputs["Position"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m

def mesh(col, root, name, verts, faces, m):
    name = "B010 · 屋面 · " + name
    origin = sum(verts, Vector((0, 0, 0))) / len(verts)
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(v-origin) for v in verts], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    obj.location = origin
    data.materials.append(m)
    return obj

def apply_research_roof(scene):
    root, deck, pt, z, w, h = frame(scene)
    prior = bpy.data.collections.get(COL)
    if prior:
        if len(prior.objects) == 6 and all(o.parent == root for o in prior.objects):
            return prior
        raise ValueError("B010 roof profile already partly exists; not overwriting edits")
    col = bpy.data.collections.new(COL)
    deck.users_collection[0].children.link(col)
    col["影像发布版本"] = "Esri World Imagery Wayback 49999 (2025-07-31) / 34007 (2025-02-27)"
    col["核对瓦片"] = "z19, row 198500, cols 431581–431583 (each release)"
    col["参考影像"] = TILES+"49999/19/198500/431582 ; "+TILES+"34007/19/198500/431582"
    col["精度"] = "以两版影像屋面自身轮廓对齐，保留现有外檐；标高差和收边宽仅为视觉估形，非实测。"
    shade = material("科研楼屋面 · 灰褐矿物层", (.076,.075,.066), (.164,.160,.144), .76)
    edge = material("科研楼屋面 · 浅色压边", (.333,.318,.277), (.464,.447,.396), 2.8)
    def loop(bounds, height):
        u0, u1, v0, v1 = bounds
        return [pt(u,v,height) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    for name, bounds, dz in ZONES:
        deck_top = z+dz
        bottom, top = loop(bounds,z), loop(bounds,deck_top)
        sides = [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        mesh(col,root,name,bottom+top,[(3,2,1,0),(4,5,6,7),*sides],shade)
        lo,hi,back,front = bounds
        inner = (lo+RIM_WIDTH/w,hi-RIM_WIDTH/w,back+RIM_WIDTH/h,front-RIM_WIDTH/h)
        cap_top = deck_top+RIM_RISE
        faces = sides.copy()
        for i in range(4):
            j=(i+1)%4
            faces += [(i,i+8,j+8,j),(i+4,j+4,j+12,i+12),(i+8,i+12,j+12,j+8)]
        mesh(col,root,name+" · 压边",top+loop(bounds,cap_top)+loop(inner,deck_top)+loop(inner,cap_top),faces,edge)
    return col
