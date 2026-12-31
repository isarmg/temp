"""B007 roof: three individually visible pale raised forms in two aerial dates.

Only approximate external shapes. No claims about equipment function, interior,
or exact height. Never change the original teaching block or other collections.
"""
import bpy
from mathutils import Vector

COL = "B007 · 教1楼 · 三处可见浅色屋面突出体"
MARK = "B007屋面实证"
CODE, KEY = "B007", "w171762553"
# Orthophotos differ in apparent roof offset. Fractions are measured relative
# to the same long roof outline (u east from west end, v north from south end).
# Dimensions below are conservative visual estimates in model metres.
SITES = ((.405, .73), (.662, .75), (.690, .75))
BASE_HALF = (.63, .72)
BODY_HALF = (.39, .47)
BASE_RISE, BODY_TOP = .12, 1.20
UP = Vector((0, 0, 1))
SOURCE = "https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/identify"
TILE = "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"


def frame(scene, layers):
    row, = [b for b in layers["buildings"] if b["archive_code"] == CODE and b["key"] == KEY]
    root, = [o for o in scene.objects if o.get("档案编号") == CODE and o.get("地图ID") == KEY]
    assert root.type == "MESH" and abs(root["高度 m"] - 13.25) < .001
    ne, se, sw, nw = [Vector((*p, 0.)) for p in row["polygon"][0]]
    east, north = se - sw, nw - sw
    assert 91 < east.length < 93 and 24 < north.length < 26 and east.x > 91 and north.y > 24
    assert (ne - (se + north)).length < .02
    assert abs(east.normalized().dot(north.normalized())) < .003
    corners = [root.matrix_world @ v.co for v in root.data.vertices]
    z = max(p.z for p in corners)
    assert 13.24 < z < 13.36, z
    roofxy = {(round(p.x, 3), round(p.y, 3)) for p in corners if abs(p.z-z)<.0001}
    assert roofxy == {(round(p.x, 3), round(p.y, 3)) for p in (ne,se,sw,nw)}
    return root, sw, east, north, z


def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.)
    p.inputs["Roughness"].default_value = .82
    return m


def apply_b007_roof(scene, parent, layers):
    bpy.context.view_layer.update()
    root, sw, east, north, top = frame(scene, layers)
    assert COL not in bpy.data.collections
    c = bpy.data.collections.new(COL)
    (parent if parent is not None else scene.collection).children.link(c)
    c["关联楼体"] = CODE + " / " + KEY
    c["证据"] = "Esri Wayback 49999 / 12718；同一屋缘归一化辨识三处持续浅色突出体。2026-01-11 WV02。"
    c["来源链接"] = TILE+"12718/19/198500/431583 ; "+TILE+"12718/19/198500/431584 ; "+TILE+"49999/19/198500/431583 ; "+TILE+"49999/19/198500/431584"
    c["边界"] = "只表达有跨时相依据的三处外形；不解释用途、实测高宽、墙面窗序或屋面隐蔽结构。不改原楼轮廓、墙面、屋面标高和其他院校建筑。"
    mats = (material("教1屋面 · 中性暖灰基缘", (.38,.37,.34)),
            material("教1屋面 · 低饱和灰白突出体", (.76,.755,.70)))
    e,n = east.normalized(),north.normalized()
    for i,(u,v) in enumerate(SITES,1):
        center = sw + u*east + v*north
        rings = [(BASE_HALF, top-.012), (BASE_HALF, top+BASE_RISE),
                 (BODY_HALF, top+BASE_RISE), (BODY_HALF, top+BODY_TOP)]
        vertices = []
        for (a,b),z in rings:
            for dx,dy in ((-a,-b),(a,-b),(a,b),(-a,b)):
                p = center + dx*e+dy*n
                vertices.append((p.x,p.y,z))
        faces = [(3,2,1,0)]
        slots = [0]
        for j in range(3):
            for k in range(4):
                p=4*j+k; q=4*j+(k+1)%4
                faces.append((p,q,q+4,p+4)); slots.append(1 if j==2 else 0)
        faces.append((12,13,14,15));slots.append(1)
        name=f"B007屋面 · 实见浅色突出体{i}"
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        for m in mats:mesh.materials.append(m)
        for p,idx in zip(mesh.polygons,slots):p.material_index=idx
        obj=bpy.data.objects.new(name,mesh); c.objects.link(obj)
        # Separate collection intentionally preserves the historical B007
        # root children and existing detailed façade validation exactly.
        obj[MARK]=True; obj["关联楼体"]=CODE; obj["来源"]="两期实际航空图；名义模型轮廓，非测绘"
        obj["高度说明"]="实际高度、用途均未知；1.20米是保守可视估设"
    bpy.context.view_layer.update()
    return {"editable_meshes": len(c.objects), "visible_roof_forms": len(SITES)}


def check_b007_roof(scene, layers):
    import bmesh
    from mathutils.geometry import intersect_point_quad_2d
    root, sw, east, north, top=frame(scene,layers)
    col=bpy.data.collections[COL]
    parts=sorted(col.objects,key=lambda o:o.name)
    assert len(parts)==3 and all(o.type=="MESH" and o.get(MARK) and not o.hide_render
                                  and not o.hide_viewport and o.library is None
                                  and o.data.library is None for o in parts)
    quad=[sw.xy,(sw+east).xy,(sw+east+north).xy,(sw+north).xy]
    for obj in parts:
        bm=bmesh.new(); bm.from_mesh(obj.data)
        assert len(bm.verts)==16 and len(bm.faces)==14 and all(edge.is_manifold for edge in bm.edges)
        assert bm.calc_volume(signed=True)>0
        bm.free()
        for vert in obj.data.vertices:
            p=obj.matrix_world@vert.co
            assert intersect_point_quad_2d(p.xy,*quad) and top-.014 < p.z < top+1.202
    # Actual scene rays, not coordinates alone: elevated light surface,
    # exposed shoulders, and unchanged original roof beyond each projection.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    e,n=east.normalized(),north.normalized()
    probes=0
    def ray(p,expected,obj):
        nonlocal probes
        hit,point,_,_,ob,_=scene.ray_cast(dg,p+UP*(top+4),-UP,distance=5)
        assert hit and ob==obj and abs(point.z-expected)<.002,(tuple(p),expected,ob.name if hit else None,point.z)
        probes+=1
    for (u,v),obj in zip(SITES,parts):
        center=sw+u*east+v*north
        # Body top 9 rays and shoulder 8 rays.
        for a in (-.30,0,.30):
            for b in (-.35,0,.35):
                ray(center+a*e+b*n,top+BODY_TOP,obj)
        for s in (-1,1):
            for b in (-.30,.30):
                ray(center+s*.51*e+b*n,top+BASE_RISE,obj)
                ray(center+b*e+s*.60*n,top+BASE_RISE,obj)
            ray(center+s*.94*e,top,root)
            ray(center+s*.94*n,top,root)
    for u in (.10,.25,.52,.82,.95):
        ray(sw+east*u+north*.4,top,root)
    return {"editable_meshes": len(parts), "visible_roof_forms":len(SITES),
            "roof_surface_probes":probes,"base_roof_m":round(top,5),
            "nominal_added_height_m": BODY_TOP}
