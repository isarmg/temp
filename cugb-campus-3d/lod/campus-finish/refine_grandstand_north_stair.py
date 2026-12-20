"""B095: observed north exterior stair only. Coordinates are visual fits, not survey."""
import bpy

from refine_grandstand import CODE, KEY, ROW0, stand_axis
from refine_teaching_1 import Front

GROUP = "B095 · 北端外梯"
GROUND = -0.029
WEST = -13.65
GOING = .47
LOWER, UPPER = 8, 9
LANDING = 3.10
EAST = -.25
WIDTH = 1.47
GAP = .006
PLATFORM_Z = ROW0 + .01
RISE = PLATFORM_Z / (LOWER + UPPER)
PROFILE = "B095 北端外梯 · 整体踏步及承托墙"
RAIL = "B095 北端外梯 · 双横杆及立柱"
JOIN = "B095 北端外梯 · 东端连接平台"


def profile_sections():
    """Intervals (start distance, end distance, finished elevation), west to east."""
    d = WEST
    rows = []
    for i in range(1, LOWER + UPPER + 1):
        end = d + GOING
        rows.append((d, end, i * RISE))
        d = end
        if i == LOWER:
            rows.append((d, d + LANDING, i * RISE))
            d += LANDING
    rows.append((d, EAST, PLATFORM_Z))
    return rows


def footprint(data):
    rec = next(q for q in data["buildings"] if q["archive_code"] == CODE)
    if rec["key"] != KEY:
        raise ValueError("B095 footprint identity changed")
    return stand_axis(rec["polygon"][0], Front)


def _object(group, root, name, vertices, faces, materials, indices=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    if indices:
        for face, idx in zip(mesh.polygons, indices, strict=True):
            face.material_index = idx
    o = bpy.data.objects.new(name, mesh)
    group.objects.link(o)
    basis = root.matrix_world.inverted()
    # Preserve original world geometry with an identity local transform at addition.
    o.parent = root
    o.matrix_parent_inverse = basis
    return o


def section_mesh(e, group, root, materials):
    sections = profile_sections()
    u0 = e.w + GAP
    u1 = u0 + WIDTH
    outline = [(WEST, GROUND), (EAST, GROUND), (EAST, sections[-1][2])]
    for a, b, z in reversed(sections):
        # At a tread's downhill edge the thin finish at the nosing is distinct.
        if outline[-1] != (b, z):
            outline.append((b, z))
        outline.extend(((a + min(.06, (b-a)/3), z), (a, z)))
    n = len(outline)
    points = [tuple(e.p(u, d, z)) for u in (u0, u1) for d, z in outline]
    # Ring lies in the d/z plane: d×z points along -u for the Front frame.
    faces = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]
    indices = [0, 0]
    for j in range(n):
        k = (j+1) % n
        faces.append((j, n+j, n+k, k))
        d0, z0 = outline[j]
        d1, z1 = outline[k]
        indices.append(2 if z0 > 0 and z0 == z1 and abs(d0-d1) < .061
                       else 1 if z0 > 0 and z0 == z1 else 0)
    return _object(group, root, PROFILE, points, faces, materials, indices)


def beam_mesh(e, group, root, materials):
    # Extends the upper tread to the existing upper strip at u=L-.10 exactly.
    # A sealed overlap inside the new stair avoids floating-point BVH cracks.
    # The sub-mm vertical offset keeps the two top faces from z-fighting.
    u0, u1 = e.w-.100, e.w+GAP+.004
    d0, d1 = -2.15, EAST
    z0, z1 = PLATFORM_Z-.23, PLATFORM_Z-.00045
    points = [tuple(e.p(u,d,z)) for z in (z0,z1) for u,d in
              ((u0,d0),(u1,d0),(u1,d1),(u0,d1))]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    return _object(group, root, JOIN, points, faces, materials, [0,1,0,0,0,0])


def stair_rail(e, group, root, material):
    from build_east_gate import Batches

    runs = profile_sections()
    uouter = e.w + GAP + WIDTH - .095
    # At the concourse end the rail turns alongside the short platform, not across its doorway.
    low = runs[LOWER]
    high = runs[-1]
    path = [(uouter, WEST+.06, RISE),
            (uouter, low[0]-.12, low[2]), (uouter, low[1]+.06, low[2]),
            (uouter, high[0]-.10, PLATFORM_Z), (uouter,EAST-.06,PLATFORM_Z),
            (e.w+.20,EAST-.06,PLATFORM_Z)]
    g = Batches(group)
    for a,b in zip(path,path[1:]):
        length = ((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
        count = max(1, round(length/1.05))
        for level in (.50, .92):
            e.tube(g,RAIL,material,(*a[:2],a[2]+level),(*b[:2],b[2]+level),.022)
        for j in range(count):
            t=j/count
            u,d=(a[i]+(b[i]-a[i])*t for i in range(2))
            z=next(z for p,q,z in runs if p <= d <= q)
            bar_height=a[2]+(b[2]-a[2])*t+.92
            e.tube(g,RAIL,material,(u,d,z-.015),(u,d,bar_height),.020)
    u,d,z=path[-1]
    e.tube(g,RAIL,material,(u,d,z-.015),(u,d,z+.92),.020)
    for o in g.flush():
        mx=o.matrix_world.copy()
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        o.matrix_world=mx


def apply_grandstand_north_stair(scene, parent, data):
    """Integrate after B095 main geometry and instance hiding are complete."""
    e = footprint(data)
    root = next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    if bpy.data.collections.get(GROUP):
        raise RuntimeError("B095 north stair already exists")
    bpy.context.view_layer.update()
    group = bpy.data.collections.new(GROUP)
    parent.children.link(group)
    group["实景"] = "学院路校方全景 10100537/69066375 b,l；10100538/69066646 b"
    group["范围"] = "北端外梯及平台，仅为实景估设；不改原足迹、跑道和棚架"
    names = ("看台台基浅米灰墙", "看台灰预制阶梯", "看台台阶踏口浅面", "看台银白护栏")
    mats = [bpy.data.materials[n] for n in names]
    section_mesh(e,group,root,mats[:3])
    beam_mesh(e,group,root,mats[:3])
    stair_rail(e,group,root,mats[3])
    bpy.context.view_layer.update()
    return group
