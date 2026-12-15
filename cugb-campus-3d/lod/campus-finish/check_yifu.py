"""Offline checks on a reopened Blender scene; not a second modeller."""
import gzip
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
if __name__=="__main__" and "--" in sys.argv:
    layers=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    sys.path.insert(1,str(layers.parent.parent/"campus-finish"))
from refine_yifu import frame, MAP_ID, WALK_ID, TITLE, YIFU_VIEWS, WEST, EAST, LONG_D, END_D



def held_out_plan(data):
    """Refit the 2D guide map without B017 so the test isn't self-fulfilling."""
    from facade_landmarks import __file__ as helper_path
    f=Path(helper_path).with_name("verified-building-names.json")
    marks=json.loads(f.read_text(encoding="utf-8"))["anchor_review_centres_px"]
    places={o["archive_code"]:o["location"] for o in data["buildings"] if o["archive_code"] in marks}
    pairs=[(*places[k],*marks[k]) for k in marks if k!="B017"]
    assert len(pairs)==6
    x,y,a,b=[sum(row)/len(row) for row in zip(*pairs)]
    centered=[(X-x,Y-y,A-a,B-b) for X,Y,A,B in pairs]
    cov=lambda j,k:sum(p[j]*p[k] for p in centered)
    xx,yy,xy=cov(0,0),cov(1,1),cov(0,1)
    det=xx*yy-xy*xy
    assert det>0
    sx,sy=places["B017"]
    out=[]
    for i,center in ((2,a),(3,b)):
        p=(cov(0,i)*yy-cov(1,i)*xy)/det
        q=(cov(1,i)*xx-cov(0,i)*xy)/det
        out.append(center+p*(sx-x)+q*(sy-y))
    residual=math.dist(out,marks["B017"])
    # Tolerance is a visual mismatch check on this schematic, not metres.
    assert residual<10
    return round(residual,2)


def check_yifu(scene,data):
    bpy.context.window.scene=scene
    deps=bpy.context.evaluated_depsgraph_get()
    root,=[ob for ob in scene.objects if ob.get("档案编号")=="B017"]
    assert root["地图ID"]==MAP_ID and root["校方平面图别名"]==TITLE
    assert not root.evaluated_get(deps).data.vertices
    old=[o for o in root.children if o.name.startswith(root.name+" · ")]
    assert len(old)==5 and all(o.hide_render and o.hide_viewport for o in old)
    parts=[o for o in scene.objects if o.get("立面归属")=="B017"]
    meshes=[o for o in parts if o.type=="MESH"]
    text=sorted([o for o in parts if o.type=="CURVE"],key=lambda o:o["字序"])
    assert len(parts)==scene["逸夫楼 · 两处南门"]==len(meshes)+len(text)
    assert all(o.parent==root and not o.hide_viewport and not o.hide_render and
               not o.animation_data and not o.get("档案编号") and not o.get("地图ID") for o in parts)
    assert not bpy.data.actions and not bpy.data.libraries
    assert "".join(o["题字"] for o in text)=="逸夫实验楼"
    c,u,v=frame(data)
    def uv(p):
        q=p-c
        return q.dot(u),q.dot(v),q.z
    prototypes=set()
    for o in meshes:
        assert o.data.vertices and not o.data.validate(verbose=False),o.name
        if not o.data.polygons:
            assert o.modifiers[0].type=="NODES" and "cugb_leaf_scale" in o.data.attributes
        if o.get("折叶原型"):
            gn=o.modifiers[0].node_group
            target,=[node for node in gn.nodes if node.bl_idname=="GeometryNodeObjectInfo"]
            proto=target.inputs["Object"].default_value
            assert proto and not proto.users_scene and len(proto.data.polygons)==4*o["折叶原型"]
            assert target.outputs["Geometry"].is_linked
            prototypes.add(proto)
        for corner in o.bound_box:
            x,d,z=uv(o.matrix_world@Vector(corner))
            assert -17<x<84 and -10<d<68 and -.136<z<48,(o.name,x,d,z)
    assert len(prototypes)==4
    # Check the actual 3D title from the proposed review viewpoint. Test the
    # front surfaces rather than a text bounding-box centre that might be hollow.
    def clear(eye,point,o):
        ray=point-eye
        yes,_,_,_,hit,_=scene.ray_cast(deps,eye,ray.normalized(),distance=ray.length+.087)
        return yes and hit==o
    xlast=-1
    for o in text:
        assert o.data.bevel_depth>0 and len(o.data.splines)>=4
        assert o.matrix_world.to_3x3().determinant()>0
        x,d,z=uv(o.matrix_world.translation)
        assert xlast<x<8.5 and 19.85<d<20.04 and 4.8<z<5.4
        xlast=x
        assert any(clear(Vector(YIFU_VIEWS["yifu-west"][1]),o.matrix_world@p.co,o)
                   for s in o.data.splines for p in s.bezier_points),o.name
    def selected(prefix):
        return [o for o in meshes if o.name.startswith("B017 · "+prefix)]
    def centers(prefix):
        return [(o,uv(o.matrix_world@p.center)) for o in selected(prefix)
                for p in o.data.polygons if p.normal.z>.999]
    long=centers("长翼南面 · 长窗玻璃")
    short=centers("端翼南面 · 五轴玻璃")
    assert len(long)==7 and all(abs(x-WEST)<.01 and d<LONG_D-.4 for o,(x,d,z) in long)
    assert len(short)==30 and len({round(x,1) for _,(x,d,z) in short})==5
    assert len({round(z,1) for _,(x,d,z) in short})==6
    assert len(centers("端翼南面 · 檐窗玻璃"))==27
    assert len(centers("长翼南面 · 檐窗玻璃"))==90
    assert len(centers("玻璃雨篷 · 夹胶分片"))==30
    assert len(centers("端翼门厅 · 双石柱"))==2
    ribs,=selected("玻璃雨篷 · 悬臂")
    assert len(ribs.data.vertices)==9*12
    pins,=selected("玻璃雨篷 · 点驳头")
    assert len(pins.data.vertices)==72*20
    # Verify both forecourts feed the existing footpath and that all six
    # risers rise in the right direction. Geometry is read from disk, not plans.
    path,=[o for o in scene.objects if o.name.endswith(" · "+WALK_ID)]
    floor=[path]
    for token in ("衔接步道","长翼门厅 · 六阶","端翼门厅 · 六阶",
                  "长翼门厅 · 平台","端翼门厅 · 平台","侧面接坡"):
        floor.extend(selected(token))
    pts,faces=[],[]
    for o in floor:
        n=len(pts)
        pts.extend(o.matrix_world@p.co for p in o.data.vertices)
        faces.extend(tuple(i+n for i in poly.vertices) for poly in o.data.polygons)
    ground=BVHTree.FromPolygons(pts,faces)
    samples=0
    def height(x,d):
        nonlocal samples
        samples+=1
        point=ground.ray_cast(c+x*u+d*v+Vector((0,0,1.1)),Vector((0,0,-1)),1.35)[0]
        assert point is not None,(x,d)
        return point.z
    def track(waypoints):
        z=[]
        for (a,b),(p,q) in zip(waypoints,waypoints[1:]):
            n=1+math.ceil(math.hypot(p-a,q-b)/.063)
            z.extend(height(a+(p-a)*i/n,b+(q-b)*i/n) for i in range(n))
        assert min(z)>.043 and max(z)<.055 and max(abs(a-b) for a,b in zip(z,z[1:]))<.009
    for dx in (-2.35,0,2.35):
        track([(WEST+dx,33.81),(WEST+dx,LONG_D+3.37)])
        track([(WEST+dx,33.81),(33.7,34.24),(38.96,35.4),(40.91,39.87),
               (41.39,43.83),(46.04,46.1),(EAST+dx,46.23),(EAST+dx,END_D+3.37)])
        for x,d in ((WEST+dx,LONG_D),(EAST+dx,END_D)):
            z=[height(x,d+3.52-i*.36) for i in range(7)]
            assert all(.139<b-a<.146 for a,b in zip(z,z[1:])),z
            assert abs(height(x,d+.81)-z[-1])<.003
    # The side approach is the only graded connection here. Check both ends
    # and the actual solid cheek opening, not only the visible ramp surface.
    for cheek in selected("端翼门厅 · 梯侧石栏"):
        for vtx in cheek.data.vertices:
            x,d,z=uv(cheek.matrix_world@vtx.co)
            assert x>EAST or d>END_D+1.36
    side=[]
    for dz in (.24,.67,1.10):
        side=[height(EAST-12.2+i*.044,END_D+dz) for i in range(126)]
        assert abs(side[0]-.049)<.002 and abs(side[-1]-.906)<.003
        assert all(-.004<b-a<.014 for a,b in zip(side,side[1:])),side
    return dict(meshes=len(meshes),silver_letters=len(text),west_long_windows=len(long),
                east_windows=len(short),canopy_glass=30,canopy_ribs=9,canopy_pins=72,
                held_out_map_error_px=held_out_plan(data),folded_leaf_templates=len(prototypes),stair_risers=[6,6],path_samples=samples,superseded=len(old))


if __name__=="__main__":
    layers=Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else HERE.parent/"conference-east"/"scope-layers.json.gz"
    with gzip.open(layers,"rt") as f:data=json.load(f)
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print(json.dumps(check_yifu(scene,data),ensure_ascii=False))
