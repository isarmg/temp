"""Blender regression checks for the assembled B010 façade and curb cut."""
from pathlib import Path
import gzip
import json
import sys
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_research import MAP_ID,ROAD_ID,frame,road_edge


def check_research(scene,data):
    bpy.context.window.scene=scene
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    assert root["地图ID"]==MAP_ID
    assert root.get("校方平面图别名")=="综合科研楼"
    assert not root.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    parts=[o for o in scene.objects if o.get("立面归属")=="B010"]
    assert len(parts)==scene["科研楼 · 南面与前庭"]
    old=[o for o in root.children if o.name.startswith(root.name+" · ")]
    assert len(old)==5 and all(o.hide_render and o.hide_viewport for o in old)
    assert all(o.parent==root and not o.hide_render and not o.hide_viewport
               and len(o.data.polygons) and not o.animation_data
               and not o.get("档案编号") and not o.get("地图ID") for o in parts)
    assert not bpy.data.actions and not bpy.data.libraries
    center,u,v,w,d=frame(data)
    edge=road_edge(data,center,u,v)
    visible=[]
    for o in parts:
        assert not o.data.validate(verbose=False),o.name
        for p in o.bound_box:
            q=o.matrix_world@Vector(p)-center
            assert all(math.isfinite(t) for t in q)
            assert abs(q.dot(u))<35.5 and -22<q.dot(v)<31.5 and -.08<q.z<41.12,(o.name,q)
        if o.name.startswith("B010 · 南面 · 玻璃"):
            # One independently editable cuboid behind every upper opening.
            for poly in o.data.polygons:
                if poly.normal.z>.999:
                    p=o.matrix_world@poly.center-center
                    visible.append((round(p.dot(u),2),round(p.z,2)))
    assert len(visible)==112
    assert len(set(x for x,z in visible))==14
    assert all(sum(xi==x for xi,zi in visible)==8 for x in set(i[0] for i in visible))
    middle=[(x,z) for x,z in visible if abs(x)<20]
    assert len(middle)==80 and len(set(z for x,z in middle))==8
    # Sample actual faces in world space, not the elevation formula. Check
    # road -> slope -> centre paving -> three risers on five crossing lines.
    road,=[o for o in scene.objects if o.name.endswith(" · "+ROAD_ID)]
    floor=[o for o in parts if o.name.startswith(("B010 · 步道","B010 · 入口 · 三道石阶",
                     "B010 · 庭院 · 沿街路缘","B010 · 庭院 · 种植基面"))]
    pts=[];faces=[]
    for ob in [road,*floor]:
        n=len(pts);pts.extend(ob.matrix_world@vtx.co for vtx in ob.data.vertices)
        faces.extend(tuple(i+n for i in p.vertices) for p in ob.data.polygons)
    ground=BVHTree.FromPolygons(pts,faces)
    def height(x,y):
        a=center+u*x+v*y+Vector((0,0,1))
        b=ground.ray_cast(a,Vector((0,0,-1)),2)[0]
        assert b is not None,(x,y)
        return b.z
    count=0
    for x in (-3.65,-1.95,0,1.95,3.65):
        start=edge(x)
        z=[height(x,start-.49+.05*i) for i in range(1+math.floor((-2.45-start+.49)/.05))]
        assert abs(z[0]-.052)<.002 and abs(z[-1]-.145)<.004
        assert max(abs(a-b) for a,b in zip(z,z[1:]))<.008
        count+=len(z)
        assert abs(height(x,start-.003)-height(x,start+.003))<.002
        stairs=[height(x,y) for y in (-2.49,-2.25,-1.91,-1.28)]
        assert all(.127<b-a<.139 for a,b in zip(stairs,stairs[1:])),stairs
        count+=6
    for x in (-6,6):
        assert height(x,edge(x)+.07)>.15
    return dict(meshes=len(parts),vertices=sum(len(o.data.vertices) for o in parts),
                front_upper_windows=len(visible),middle_axes=10,upper_rows=8,
                superseded=len(old),road_and_path_samples=count+2)


if __name__=="__main__":
    path=Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else HERE.parent/"conference-east"/"scope-layers.json.gz"
    with gzip.open(path,"rt") as f:layers=json.load(f)
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print(json.dumps(check_research(scene,layers),ensure_ascii=False))
