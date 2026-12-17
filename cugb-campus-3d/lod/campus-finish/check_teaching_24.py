"""Verify selected public-facing parts of the reopened teaching pair."""
import bpy
from mathutils import Vector
from refine_teach2_north import MARK as NORTH_MARK
from refine_teach2_west import MARK as WEST_MARK

def check(scene):
    additive=bpy.data.collections.get("教学区 · 教2与教4 东短面")
    extras=set(additive.all_objects) if additive else set()
    root=next(c for c in scene.collection.children_recursive if c.name.startswith("12 · 教2与教4"))
    summary={}
    for code,mapid,expected,feature,forbidden in [
        ("B009","w171762556",{"教2楼","2","地球科学与资源学院","School of Earth Sciences and Resources"},
         "教2 · 南门宽米灰悬挑雨棚","教4 · 照片实证透明悬臂雨罩"),
        ("B029","w381398540",{"教4楼","4","经济管理学院"},
         "教4 · 照片实证透明悬臂雨罩","教2 · 南门宽米灰悬挑雨棚")]:
        sub=next(c for c in root.children if c.name.startswith(code))
        owners=[o for o in scene.objects if o.get("档案编号")==code]
        assert len(owners)==1 and owners[0]["地图ID"]==mapid
        owner=owners[0]
        objs=list(sub.all_objects)
        mesh=[o for o in objs if o.type=="MESH"]
        signage=[o for o in objs if o.type=="FONT"]
        assert all(o.parent==owner and not o.get("档案编号") and not o.get("地图ID") and not o.hide_render for o in objs)
        assert all(o.data.font.packed_file and o.data.font.filepath.startswith("//") for o in signage)
        assert {o.data.body for o in signage}==expected
        assert any(o.name.startswith(feature) for o in mesh) and not any(o.name.startswith(forbidden) for o in mesh)
        entrance=next(o for o in mesh if o.name.startswith(feature))
        points=[entrance.matrix_world@Vector(v) for v in entrance.bound_box]
        x=sum(v.x for v in points)/len(points)
        y=sum(v.y for v in points)/len(points)
        assert (399<x<404 and 185<y<188) if code=="B009" else (324<x<327 and 140<y<143), (code,x,y)
        old=[o for o in owner.children if o not in objs and o not in extras and o.type=="MESH"
             and not (code=="B009" and (o.get(NORTH_MARK) or o.get(WEST_MARK))) and not (code=="B029" and o.get("B029西脸全景实证"))]
        assert all(o.hide_render and o.hide_viewport for o in old)
        assert len(old)==sub["旧罩面隐藏"]
        if code=="B029":
            # Probe the two panes, their full-height divider and projecting sill
            # using the same persistent owner and entry canopy datum.
            tag="教4 · 临路小门上方双格气窗"
            glass=next(o for o in mesh if o.name.startswith(tag+" · 青灰玻璃"))
            horizontal=next(o for o in mesh if o.name.startswith(tag+" · 暗色横框"))
            sill=next(o for o in mesh if o.name.startswith(tag+" · 浅色独立窗台"))
            low=lambda o: min((o.matrix_world@Vector(v)).z for v in o.bound_box)
            high=lambda o: max((o.matrix_world@Vector(v)).z for v in o.bound_box)
            assert high(entrance)<low(sill)<high(sill)<low(glass)
            assert high(glass)<high(horizontal)<3.57
            # The window's short depth and long, nearly east-west span are explicit.
            wm=[glass.matrix_world@v.co for v in glass.data.vertices]
            assert 3.18<max(v.x for v in wm)-min(v.x for v in wm)<3.22
            assert len(glass.data.vertices)==16
            assert abs(sum(v.x for v in wm)/len(wm)-x)<.11
            assert len([o for o in mesh if o.name.startswith(tag)])==5
            # Model-coordinate check derived from B029's retained entrance plane.
            normal=Vector((.0210,-.9998,0))
            tangent=Vector((.9998,.0210,0))
            center=sum(wm,Vector())/len(wm)
            deps=bpy.context.evaluated_depsgraph_get()
            for off,part in ((-.816,"青灰玻璃"),(0,"暗色竖框"),(.816,"青灰玻璃")):
                hit,_,_,_,o,_=scene.ray_cast(deps,center+off*tangent+normal*2.,-normal,distance=2.5)
                assert hit and o.name.startswith(tag+" · "+part), (off,part,o)
            jamb=center-2.30*tangent+normal*2.
            jamb.z=2.30
            hit,_,_,_,o,_=scene.ray_cast(deps,jamb,-normal,distance=2.5)
            assert hit and "玻璃门窗" not in o.name, o

        summary[code]={"map_id":mapid,"mesh":len(mesh),"editable_lettered_sign_faces":len(signage),"old_hidden":len(old)}
    assert bpy.data.texts.get("教2教4牌 · 替代字体及 SIL OFL")
    return summary

if __name__=="__main__":
    print("Teaching 24",check(bpy.context.scene))
