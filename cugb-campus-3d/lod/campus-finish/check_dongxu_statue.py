"""QA for the editable statue update on a reopened master scene."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dongxu_statue import COL,LEGACY,object_bounds

def check_dongxu_statue(scene):
    live=bpy.data.collections[COL]
    prior=bpy.data.collections[LEGACY]
    assert len(prior.objects)==10 and live.name in prior.children
    visible=[o for o in prior.objects if not o.hide_render]
    base,=visible
    assert base.name.startswith("中轴雕像")
    assert all(o.name in scene.objects and o.type=="MESH" and len(o.data.polygons)>0 and
               o.library is None and not o.hide_render and not o.animation_data for o in live.objects)
    x,y=[sum(a)/2 for a in object_bounds(base)[:2]]
    stairs=next(o for o in live.objects if "四级接地石阶" in o.name)
    tree=BVHTree.FromPolygons([stairs.matrix_world@v.co for v in stairs.data.vertices],
                               [tuple(p.vertices) for p in stairs.data.polygons])
    heights=[]
    for i in range(4):
        q=x+6.04-.455*i-.1
        hit,*_=tree.ray_cast(Vector((q,y,1.8)),Vector((0,0,-1)))
        assert hit is not None
        heights.append(round(hit.z,4))
    assert all(abs(z-(.183+(.700-.183)*(i+1)/4))<.0001 for i,z in enumerate(heights)),heights
    verts=object_bounds(stairs)
    assert verts[2][0]<.183 and verts[0][1]>480.9
    assert not any("铭牌" in o.name or "立字" in o.name for o in live.objects)
    coat,=[o for o in live.objects if "大衣主轮廓" in o.name]
    arm,=[o for o in live.objects if "双臂收在身后" in o.name]
    flap,=[o for o in live.objects if "翻起衣摆" in o.name]
    assert object_bounds(arm)[0][1]<object_bounds(coat)[0][1]
    assert object_bounds(flap)[1][0]<object_bounds(coat)[1][0]-.25
    assert flap.modifiers[0].type=="SOLIDIFY"
    return {"editable_meshes":len(live.objects),"steps":4,"tread_top_m":heights,"legacy_reference_parts":len(prior.objects)}
