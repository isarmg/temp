"""Insert the school crest as two editable, planar Blender meshes."""
import json
from functools import lru_cache
from pathlib import Path

import bpy
from mathutils import Vector

OFFICIAL="https://bm.cugb.edu.cn/vis/c/2017/05/22/493361.shtml"
RELEASE="https://bm.cugb.edu.cn/70xq/c/2021-11-07/759953.shtml"
ASSET=Path(__file__).with_name("cugb-crest-geometry.json")


def curve_from_path(contours):
    data=bpy.data.curves.new("School crest · temporary spline",type="CURVE")
    data.dimensions="2D"
    data.fill_mode="BOTH"
    data.resolution_u=8
    for contour in contours:
        points=[]
        for cmd,*coords in contour:
            prev=points[-1] if points else None
            loc=tuple(coords[-1]);entry=exit=loc
            if cmd=="C":
                prev[2]=tuple(coords[0])
                entry=tuple(coords[1])
            if cmd!="M" and loc==points[0][0] and [cmd,*coords]==contour[-1]:
                points[0][1]=entry
            else:
                points.append([loc,entry,exit])
        if len(points)<2:continue
        spline=data.splines.new("BEZIER")
        spline.bezier_points.add(len(points)-1)
        spline.use_cyclic_u=True
        for bp,(p,a,b) in zip(spline.bezier_points,points):
            bp.handle_left_type=bp.handle_right_type="FREE"
            bp.co=(*p,0)
            bp.handle_left=(*a,0);bp.handle_right=(*b,0)
    return data


@lru_cache(maxsize=1)
def normalized_paths():
    """Evaluate vector fills once, even if the destination is a non-active scene."""
    contours=json.loads(ASSET.read_text())["paths"]
    scene=bpy.context.scene
    staging=bpy.data.collections.new("School crest · temporary import")
    scene.collection.children.link(staging)
    created=[]
    try:
        for color,paths in contours:
            data=curve_from_path(paths)
            obj=bpy.data.objects.new(data.name,data)
            staging.objects.link(obj)
            created.append((color,obj,data))
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        result=[]
        for color,obj,data in created:
            edit=obj.evaluated_get(dg);mesh=edit.to_mesh()
            try:
                result.append((color,tuple(tuple(v.co) for v in mesh.vertices),
                               tuple(tuple(p.vertices) for p in mesh.polygons)))
            finally:
                edit.to_mesh_clear()
        assert len(result)==44 and all(len(faces)>0 for _,_,faces in result)
        return tuple(result)
    finally:
        for _,ob,data in created:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(data)
        bpy.data.collections.remove(staging)


def add_crest(g,name,pose,width,ink,paper,layer_gap=.000012):
    """Map the visible standard emblem into XY on pose; paper is the white source fill.

    For reverse print on blue badges, use ivory ink and blue paper.
    Leave a thin gap between separately printed colors to avoid z-fighting.
    """
    assert width>0 and layer_gap>0 and pose.to_3x3().determinant()>0
    groups=[([],[]),([],[])]
    for depth,(color,points,faces) in enumerate(normalized_paths(),start=1):
        verts,polys=groups[color]
        k=len(verts)
        verts.extend((x*width,y*width,z+depth*layer_gap) for x,y,z in points)
        polys.extend(tuple(k+j for j in p) for p in faces)
    objs=[]
    for (vertices,faces),m,suffix in zip(groups,(ink,paper),("主体印色","细节反色")):
        if m is None:
            objs.append(None)
            continue
        mesh=bpy.data.meshes.new(name+" · "+suffix)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        ob=bpy.data.objects.new(mesh.name,mesh)
        g.objects.link(ob)
        ob.matrix_world=pose
        mesh.materials.append(m)
        ob["标识来源"]=OFFICIAL
        ob["标识版本"]=RELEASE
        objs.append(ob)
    return tuple(objs)
