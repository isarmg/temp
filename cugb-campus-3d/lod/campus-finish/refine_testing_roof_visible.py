"""B025: visible light-coloured rooftop service runs, not an HVAC design."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL='B025 · 测试楼 | 屋面可辨外露管形'
MARK='B025屋面图像拟合'
Z=19.59  # original base +.04 m plus nominal height 19.55 m
# Pixel coordinates in native composite, columns 431583..4, rows 198506..7.
# Manually select the clearest strips only: dark shadows and blurred machinery
# are not interpreted as pipes. Separate runs deliberately kept separate.
RUNS=(
    ('南翼',((19,444),(79,444)),.45),
    ('南翼',((102,445),(125,445)),.45),
    ('南翼',((163,443),(196,443)),.48),
    ('南翼',((202,441),(248,441)),.48),
    ('南翼',((15,460),(15,476),(23,476)),.36),
    ('南翼',((38,458),(38,474)),.36),
    ('南翼',((57,447),(57,477)),.40),
    ('南翼',((68,455),(68,477)),.34),
    ('南翼',((102,453),(102,477),(113,477)),.43),
    ('南翼',((126,458),(126,477)),.33),
    ('南翼',((153,450),(153,474)),.39),
    ('南翼',((172,451),(172,476),(179,476)),.39),
    ('南翼',((187,452),(187,474)),.36),
    ('南翼',((212,448),(212,474)),.37),
    ('南翼',((247,448),(247,475)),.37),
    ('东翼',((282,331),(291,331)),.46),
    ('东翼',((279,360),(294,360)),.46),
    ('东翼',((281,371),(299,371)),.46),
    ('东翼',((283,390),(299,390)),.43),
    ('东翼',((282,409),(299,409)),.43),
    ('东翼',((282,430),(298,430)),.43),
)


def position(px,py):
    # Fit present visible roof X west/east limits and north/south extrema to
    # the source footprint. Approx. only; ortho roof relief displacement differs.
    return Vector((330.30+.232*px,-64.807-.206*(py-286)))


def root_for(scene):
    root,=[o for o in scene.objects if o.get('档案编号')=='B025']
    assert root.get('地图ID')=='w338591561'
    return root


def outline(points,width):
    """One polygon around each observed orthogonal path; miter join no overlap."""
    pts=[position(*p) for p in points]
    norms=[Vector((-(b-a).y,(b-a).x)).normalized() for a,b in zip(pts,pts[1:])]
    offsets=[norms[0]*width/2]
    for a,b in zip(norms,norms[1:]):
        n=(a+b).normalized();offsets.append(n*(width/2)/n.dot(a))
    offsets.append(norms[-1]*width/2)
    # Left bank then reverse right bank gives clockwise; reverse for normals.
    poly=[p+o for p,o in zip(pts,offsets)]+[p-o for p,o in zip(reversed(pts),reversed(offsets))]
    area=sum(a.x*b.y-a.y*b.x for a,b in zip(poly,poly[1:]+poly[:1]))
    return poly if area>0 else poly[::-1]


def apply_testing_roof_visible(scene,data):
    if any(q.name==COL for q in scene.collection.children_recursive):return check_testing_roof_visible(scene,data)
    root=root_for(scene);col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col['参考']='Esri current/49999/34007 原生19/198506–7/431583–4，校方2016通风改造档案和2022科技报告照片。'
    col['边界']='只复原清晰浅色条状外部体量；设备连接、功能、截面、离地高度和隐藏路径均未经实测。'
    m=bpy.data.materials.get('测试楼屋面 · 浅灰管形轮廓') or bpy.data.materials.new('测试楼屋面 · 浅灰管形轮廓')
    m.diffuse_color=(.65,.67,.64,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.76
    inv=root.matrix_world.inverted()
    for i,(wing,points,width) in enumerate(RUNS,1):
        poly=outline(points,width);n=len(poly)
        v=[inv@Vector((p.x,p.y,z)) for z in (Z-.01,Z+.42) for p in poly]
        f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))]
        name=f'测试楼屋面 · {wing}可辨浅管形 {i:02d}'
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.materials.append(m);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=root;o[MARK]=True
    return check_testing_roof_visible(scene,data)


def check_testing_roof_visible(scene,data):
    root=root_for(scene);objects=list(bpy.data.collections[COL].objects)
    assert len(objects)==len(RUNS) and all(o.parent==root and o.get(MARK) and o.type=='MESH' for o in objects)
    bpy.context.view_layer.update()
    verts=[root.matrix_world@p.co for p in root.data.vertices]
    bvh=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in root.data.polygons])
    probes=0
    for o in objects:
        assert not o.hide_render and not o.hide_viewport
        for p in o.data.vertices:
            w=o.matrix_world@p.co
            loc,_,_,_=bvh.ray_cast(Vector((w.x,w.y,30)),Vector((0,0,-1)))
            assert loc is not None and abs(loc.z-Z)<.015,(o.name,w,loc)
            probes+=1
    return {'roof_visible_runs':len(objects),'south_runs':sum(wing=='南翼' for wing,_,_ in RUNS),'east_runs':sum(wing=='东翼' for wing,_,_ in RUNS),'support_probes':probes}
