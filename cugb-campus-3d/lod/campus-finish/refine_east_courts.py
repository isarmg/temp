"""Rebuild the four green playing pads west of the main east football pitch."""
import math

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree

BASE = "pitch · w992619540"
OLD_LINES = BASE + " · 运动划线示意"
LABEL = "东操场西侧 · 4块绿场"
RED = "东操场西侧 · 砖红场面"
GREEN = "东操场西侧 · 深绿场面"
CENTRES = ((287.82,-13.79),(288.63,-28.40),(289.43,-43.68),(290.01,-58.97))
SIZE = (17.2, 8.55)
HEADING = 0.028
Z = 0.15

def ring(centre):
    c,s=math.cos(HEADING),math.sin(HEADING)
    x,y=centre; a,b=(d/2 for d in SIZE)
    return [(x+c*i-s*j,y+s*i+c*j) for i,j in ((-a,-b),(a,-b),(a,b),(-a,b))]

def area(polygon):
    return sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(polygon,polygon[1:]+polygon[:1]))/2

def material(name,rgb):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=m.diffuse_color
    bs.inputs["Roughness"].default_value=.91
    return m

def source_perimeter(obj):
    edges={}
    for polygon in obj.data.polygons:
        for e in polygon.edge_keys:
            k=tuple(sorted(e));edges[k]=edges.get(k,0)+1
    links={}
    for (a,b),v in edges.items():
        if v==1:
            links.setdefault(a,[]).append(b); links.setdefault(b,[]).append(a)
    if not links or any(len(v)!=2 for v in links.values()):
        raise ValueError("Original court has no single simple boundary")
    start=min(links); chain=[start]; last=start; new=links[start][0]
    while new!=start:
        if new in chain: raise ValueError("Original outline loops early")
        chain.append(new)
        last,new=new,next(q for q in links[new] if q!=last)
    if len(chain)!=len(links): raise ValueError("Unexpected separate outline")
    outline=[tuple((obj.matrix_world@obj.data.vertices[i].co)[:2]) for i in chain]
    return outline if area(outline)>0 else outline[::-1]

def triangulated(outline):
    xy=[]; edges=[]; faces=[]
    for shape in [outline,*map(ring,CENTRES)]:
        start=len(xy); ids=list(range(start,start+len(shape))); xy.extend(map(Vector,shape))
        edges.extend(zip(ids,ids[1:]+ids[:1])); faces.append(ids)
    vertices,_,triangles,_,_,members=delaunay_2d_cdt(xy,edges,faces,1,1e-6)
    selected=[(face,max(regions)) for face,regions in zip(triangles,members) if 0 in regions]
    if not selected or {i for _,i in selected}!=set(range(5)):
        raise ValueError("The measured pads do not partition the original outline")
    if abs(sum(abs(area([vertices[i] for i in f])) for f,_ in selected)-area(outline))>.015:
        raise ValueError("Partition area does not cover the original outline")
    return vertices,selected

def apply_east_courts(scene):
    existing=scene.objects.get(LABEL)
    if existing:return existing
    source,lines=scene.objects[BASE],scene.objects[OLD_LINES]
    outline=source_perimeter(source)
    vertices,selected=triangulated(outline)
    mesh=bpy.data.meshes.new(LABEL)
    mesh.from_pydata([(p.x,p.y,Z) for p in vertices],[],[f for f,_ in selected])
    mesh.materials.append(material(RED,(.37,.161,.125)))
    mesh.materials.append(material(GREEN,(.112,.214,.139)))
    for polygon,(_,region) in zip(mesh.polygons,selected):
        polygon.material_index=int(region>0)
    mesh.update()
    obj=bpy.data.objects.new(LABEL,mesh)
    source.users_collection[0].objects.link(obj)
    obj["实景核对"]="校方2025东操场活动照片；Esri Wayback 34007/49999及World Imagery原生19级。"
    obj["复原范围"]="原西邻运动区边缘内的一片砖红地、四块独立深绿场地；不推断球网和划线。"
    for old in (source,lines):
        old.hide_render=old.hide_viewport=True
    check_east_courts(scene)
    return obj

def check_east_courts(scene):
    source,lines,obj=(scene.objects[n] for n in (BASE,OLD_LINES,LABEL))
    assert source.hide_render and source.hide_viewport and lines.hide_render and lines.hide_viewport
    assert not obj.hide_render and len(obj.data.vertices)>=21
    assert not scene.objects["东操场"].hide_render
    check={}
    for i,key in enumerate((RED,GREEN)):
        assert obj.data.materials[i].name==key
        check[key]=sum(f.area for f in obj.data.polygons if f.material_index==i)
    assert abs(sum(check.values())-area(source_perimeter(source)))<.02
    assert abs(check[GREEN]-4*SIZE[0]*SIZE[1])<.015
    vertices=[v.co for v in obj.data.vertices]
    bvh=BVHTree.FromPolygons(vertices,[tuple(f.vertices) for f in obj.data.polygons])
    def probe(x,y,expected):
        loc,_,idx,_=bvh.ray_cast(Vector((x,y,1)),Vector((0,0,-1)))
        assert loc is not None and abs(loc.z-Z)<1e-5
        assert obj.data.polygons[idx].material_index==expected
    count=0
    for x,y in CENTRES:
        for i in range(-7,8,2):
            for j in range(-3,4):
                probe(x+i,y+j,1); count+=1
        for i in range(-7,8,2):
            for j in (-5.25,5.25):
                probe(x+i,y+j,0); count+=1
    return {"green_pads":len(CENTRES),"ray_probes":count,"area_m2":{k:round(v,3) for k,v in check.items()}}
