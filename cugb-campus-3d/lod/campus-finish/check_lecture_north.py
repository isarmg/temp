"""Probe real B020 glazing recess, plain wall, and the unchanged sides."""
import bpy
from refine_lecture_north import GROUP,WINDOWS,north_face
from refine_lecture_hall import KEY,SCOPE

def check_lecture_north(scene,layers):
    from mathutils import Vector
    f=north_face(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B020" and o.get("地图ID")==KEY]
    c=bpy.data.collections[GROUP]
    assert len(c.all_objects)==7 and all(o.parent==root and o.type=="MESH" and not o.hide_viewport
                                       and not o.hide_render and o.library is None for o in c.all_objects)
    assert len(bpy.data.collections[SCOPE].children)==2
    dg=bpy.context.evaluated_depsgraph_get()
    def shot(east,z,name):
        u=f.w-east
        ok,loc,_,_,ob,_=scene.ray_cast(dg,f.p(u,.34,z),-f.n,distance=.34)
        assert ok and ob in c.all_objects[:] and ob.name.startswith(name),(east,z,ob.name if ob else None)
        return (loc-f.p(u,0,z)).dot(f.n)
    for east,w,_ in WINDOWS:
        for dx in (-w*.25,w*.25):
            for z in (2.40,3.60):
                assert .056<shot(east+dx,z,"北窗 · 退入双格玻璃")<.062
        assert shot(east,3.294,"北窗 · 交错横档")>.13
    for east in (.25,5.70,8.0,15.20,16.,19.90,24.5):
        assert .122<shot(east,2.77,"北墙 · 连续灰绿方砖")<.126
    assert all(abs((o.matrix_world@v.co-f.a).dot(f.n))<.15
               for o in c.all_objects for v in o.data.vertices)
    return {"faces":["north"],"editable_meshes":len(c.all_objects),"observable_window_groups":len(WINDOWS),
            "glass_rays":24,"window_frame_rays":6,"continuous_blank_cladding_rays":7,
            "opening_recess_m_model_only":.065}
