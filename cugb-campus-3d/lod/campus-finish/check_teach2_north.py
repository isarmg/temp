"""Exact model probe for the new north fittings and preserved blank returns."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach2_north import wall,window_center,MARK,SCOPE,N,Z,W

def bvh(obs):
    verts=[];faces=[];owner=[]
    for o in obs:
        b=len(verts);verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        for f in o.data.polygons:
            faces.append(tuple(b+v for v in f.vertices));owner.append(o)
    v=BVHTree.FromPolygons(verts,faces)
    def cast(x,n,d=2):
        pt,_,i,_=v.ray_cast(x,n,d)
        return pt,owner[i] if pt is not None else None
    return cast

def check_teach2_north(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B009"]
    grp=bpy.data.collections[SCOPE]
    assert len(grp.objects)>=430
    assert all(o.parent==root and o.get(MARK) and o.type=="MESH" and not o.hide_render for o in grp.objects)
    e=wall(layers);n=Vector((e.nx,e.ny,0))
    all_new=bvh(grp.objects)
    old=bvh([root])
    gl=frames=waist=skirts=0
    for i in range(N):
        x=window_center(e,i)
        for j,z in enumerate(Z):
            for dx in (-.94,.12):
                _,o=all_new(e.p(x+dx,1,z-.257),-n)
                assert o and "蓝灰玻璃" in o.name,(i,j,dx,o)
                gl+=1
            _,o=all_new(e.p(x+.49,1,z-.257),-n)
            assert o and "深灰竖梃" in o.name,(i,j,o)
            frames+=1
            if 0<j<3:
                _,o=all_new(e.p(x,1,z-1.53+.374),-n)
                assert o and "圆角浅灰窗裙线" in o.name,(i,j,o)
                skirts+=1
        _,o=all_new(e.p(x,1,3.67),-n)
        assert o and "首层顶腰带" in o.name
        p,o=old(e.p(x,1,3.67),-n)
        assert o==root and abs((p-Vector(e.p(x,0,3.67))).dot(n))<.015
        waist+=1
    for x,z in ((-1,3),(-2,6),(-2,12),(e.l+1,3),(e.l+2,6),(e.l+2,12),(e.l/2,15.23)):
        _,o=all_new(e.p(x,1,z),-n)
        assert not o,(x,z,o)
    return {"editable_meshes":len(grp.objects),"glass_rays":gl,"frame_rays":frames,
            "sill_skirt_rays":skirts,"baseline_wall_mount_rays":waist,"outside_and_roof_unchanged":7}
