"""Photo-backed white markings on the existing four west-side east-field pads."""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_courts import CENTRES, SIZE, HEADING, Z, LABEL, material

PREFIX = "东操场西侧 · 排球场白线"
PHOTO = "https://ser.cugb.edu.cn/c/2022-04-08/751774.shtml"
WIDTH = .05
INSET = .025
LEVEL = Z + .003


def local_rectangles():
    """Four corners joined without overlap; center line meets inner sidelines."""
    a,b = (d/2-INSET for d in SIZE)
    w = WIDTH
    return ((-a,-b,a,-b+w),(-a,b-w,a,b),(-a,-b+w,-a+w,b-w),
            (a-w,-b+w,a,b-w),(-w/2,-b+w,w/2,b-w))


def position(center,x,y,z=LEVEL):
    c,s=math.cos(HEADING),math.sin(HEADING)
    return (center[0]+c*x-s*y,center[1]+s*x+c*y,z)


def geometry(center):
    v,f=[],[]
    for x0,y0,x1,y1 in local_rectangles():
        offset=len(v)
        v.extend(position(center,x,y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
        f.append(tuple(range(offset,offset+4)))
    return v,f


def apply_east_volleyball_lines(scene):
    base=scene.objects[LABEL]
    m=material("东操场西侧 · 暖白磨砂场线",(.72,.73,.65))
    for i,center in enumerate(CENTRES,1):
        name=f"{PREFIX} {i:02d}"
        if scene.objects.get(name):continue
        mesh=bpy.data.meshes.new(name)
        v,f=geometry(center)
        mesh.from_pydata(v,[],f)
        mesh.materials.append(m);mesh.update()
        o=bpy.data.objects.new(name,mesh)
        base.users_collection[0].objects.link(o)
        o["证据"] = PHOTO
        o["范围"] = "红底绿面四边界与中线；采用已有航片定位；照片内移动网架不固定建模。"
        o["尺度说明"] = "白线5cm为可调视觉估值；位置遵循原有17.2×8.55m拟合场地，不等同实测竞赛尺寸。"
    return check_east_volleyball_lines(scene)


def check_east_volleyball_lines(scene):
    base=scene.objects[LABEL]
    assert not base.hide_viewport and not base.hide_render
    bvh=BVHTree.FromPolygons([v.co for v in base.data.vertices],[tuple(p.vertices) for p in base.data.polygons])
    count=0
    expected=sum((x1-x0)*(y1-y0) for x0,y0,x1,y1 in local_rectangles())
    for i,center in enumerate(CENTRES,1):
        o=scene.objects[f"{PREFIX} {i:02d}"]
        assert not o.hide_render and len(o.data.polygons)==5
        assert abs(sum(p.area for p in o.data.polygons)-expected)<.002
        verts,faces=geometry(center)
        assert len(o.data.vertices)==len(verts)==20
        assert all((v.co-Vector(p)).length<3e-5 for v,p in zip(o.data.vertices,verts))
        for p in o.data.polygons:
            loc,_,idx,_=bvh.ray_cast(p.center+Vector((0,0,.10)),Vector((0,0,-1)))
            assert loc is not None and abs(loc.z-Z)<1e-5
            assert base.data.polygons[idx].material_index==1
            count+=1
    return {"pads":len(CENTRES),"paint_polygons":count,"paint_area_m2":round(expected*len(CENTRES),3),"fixed_nets_added":0}
