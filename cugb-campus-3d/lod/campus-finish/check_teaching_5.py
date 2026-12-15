"""Reopened B006 QA. A doorway, an axis and a roofline are checked separately."""
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
if __name__=="__main__" and "--" in sys.argv:
    path=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    sys.path.insert(1,str(path.parent.parent/"campus-finish"))
from refine_teaching_5 import (MAP_ID,ROAD_ID,GARDEN_ID,TITLE,VIEWS,frame,road_edge,OUTER,FLANK,
                              DECK,LEVEL,END,STAIRS,RUN,DROP)


def check_teaching_5(scene,data):
    bpy.context.window.scene=scene
    dg=bpy.context.evaluated_depsgraph_get()
    root,=[o for o in scene.objects if o.get("档案编号")=="B006"]
    assert root["地图ID"]==MAP_ID and len(root.data.vertices)==8
    assert not root.evaluated_get(dg).data.vertices
    old,=[c for c in scene.collection.children_recursive if c.name=="教五楼朝东实拍线索"]
    assert len(old.objects)==13 and all(o.hide_render and o.hide_viewport for o in old.objects)
    assert len([o for o in root.children if o.name.startswith(root.name+" · ") and o.hide_render])==4
    ids={b["archive_code"] for b in data["buildings"] if b["campus"] or b["archive_code"]=="B023"}
    assert len(ids)==55 and ids=={o.get("档案编号") for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")}
    parts=[o for o in scene.objects if o.get("立面归属")=="B006"]
    meshes=[o for o in parts if o.type=="MESH"]
    text=sorted([o for o in parts if o.type=="CURVE"],key=lambda o:o["字序"])
    assert len(parts)==scene["教5楼 · 东北两向"]==len(meshes)+len(text)
    assert all(o.parent==root and not o.hide_render and not o.hide_viewport and
               not o.animation_data and not o.get("档案编号") and not o.get("地图ID") for o in parts)
    assert not bpy.data.actions and not bpy.data.libraries
    required={"EastCampusPlacardsSans.otf","EastCampusPlacardsSerif.otf",
              "B036DiningPlaqueSerif.otf","Teaching24SignSans.otf","Teaching24SignSerif.otf"}
    assert required.issubset(Path(f.filepath).name for f in bpy.data.fonts if f.packed_file)
    c,u,v=frame(data)
    def uv(p):
        q=p-c
        return q.dot(u),q.dot(v),q.z
    for o in meshes:
        assert o.data.vertices and not o.data.validate(verbose=False),o.name
        if not o.data.polygons:
            assert "cugb_leaf_scale" in o.data.attributes and o.modifiers[0].type=="NODES"
            group=o.modifiers[0].node_group
            node,=[n for n in group.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
            ob=node.inputs["Object"].default_value
            assert ob and not ob.users_scene and len(ob.data.polygons)==4*o["共用折叶原型"]
            assert node.outputs["Geometry"].is_linked
    def pieces(prefix):
        return [o for o in meshes if o.name.startswith("B006 · "+prefix)]
    def tops(prefix):
        return [uv(o.matrix_world@p.center) for o in pieces(prefix)
                for p in o.data.polygons if p.normal.z>.999]
    mid=tops("东中段 · 中轴三联 · 窗玻璃")
    regular=tops("东中段 · 常窗 · 窗玻璃")
    assert len(mid)==24 and len(regular)==88
    assert len({round(x,2) for x,d,z in mid})==6 and len({round(z,1) for x,d,z in mid})==4
    assert all(abs(d+.168)<.003 for x,d,z in mid+regular)
    for wing in ("南","北"):
        tip=tops(wing+"翼端 · 常窗 · 窗玻璃")
        flank=tops(wing+"内折面 · 常窗 · 窗玻璃")
        assert len(tip)==32 and len(flank)==24
        assert all(abs(d-10.042)<.004 for x,d,z in tip)
    columns=tops("东门廊 · 前排方柱")
    assert len(columns)==4 and len(tops("东门廊 · 双开门扇"))==6
    assert len(tops("北立面 · 双开门扇"))==4 and len(tops("北立面 · 白石柱"))-len(tops("北立面 · 白石柱暗脚"))==4
    assert len(tops("东门廊 · 深色分隔石"))==2*STAIRS
    mast=tops("屋面旗杆")
    assert len(mast)==1 and abs(mast[0][0])<.01 and mast[0][2]>27
    assert "".join(o["题字"] for o in text)==TITLE
    def sight(eye,point):
        ray=point-eye
        return scene.ray_cast(dg,eye,ray.normalized(),distance=ray.length+.055)[4]
    xlast=-10
    for o in text:
        assert o.matrix_world.to_3x3().determinant()>0 and o.data.bevel_depth>0
        x,d,z=uv(o.matrix_world.translation)
        assert xlast<x<1.5 and .665<d<.695 and 4.4<z<4.8
        xlast=x
        assert any(sight(Vector(VIEWS["teaching5-name"][1]),o.matrix_world@p.co.xyz)==o
                   for line in o.data.splines for p in line.points),o.name
    sign,=[g for g in scene.collection.children_recursive if g.name=="10 · 东区校名与楼牌参考重构"]
    for side in ("南翼","北翼"):
        glyphs=sorted((o for o in sign.all_objects if o.type=="CURVE" and o.name.startswith(side+" · ")),
                      key=lambda o:abs(o.matrix_world.translation.y-11.87),reverse=True)
        assert "".join(o.name.split(" · ")[1] for o in glyphs)=="中国地质大学"
        assert all(not o.hide_render and o.matrix_world.to_3x3().determinant()>0 for o in glyphs)
    # Do not force visibility through the centre sculpture. The two sets of
    # upper windows should be visible on opposite sides, not behind a gate sign.
    seen=[]
    for sign_x in (-1,1):
        eye=Vector(VIEWS["teaching5-axis"][1])
        hits=[]
        for x,d,z in regular:
            if x*sign_x<7 or z<14:continue
            ob=sight(eye,c+u*x+v*d+Vector((0,0,z-.48)))
            if ob and ob.name.startswith("B006 · 东中段"):hits.append(x)
        assert hits,sign_x
        seen.append(len(hits))
    # Use the actual saved staircase and street meshes, not a replotted profile.
    street,=[o for o in scene.objects if o.name.endswith(" · "+ROAD_ID)]
    lane_record,=[r for r in data["road_surfaces"] if r["key"]==GARDEN_ID]
    lane,=[o for o in scene.objects if o.name==lane_record["name"]]
    floor=[street,lane]
    for prefix in ("入口接路","东门廊 · 入户平台","东门廊 · 浅石踏步","东门廊 · 深色分隔石",
                   "北立面 · 北门石阶","北立面 · 北面园路衔接","北立面 · 次门门台"):
        floor.extend(pieces(prefix))
    pts,faces=[],[]
    for ob in floor:
        n=len(pts)
        pts.extend(ob.matrix_world@p.co for p in ob.data.vertices)
        faces.extend(tuple(i+n for i in f.vertices) for f in ob.data.polygons)
    tree=BVHTree.FromPolygons(pts,faces)
    edge=road_edge(data,(c,u,v))
    samples=0
    def height(x,d):
        nonlocal samples
        samples+=1
        pt=tree.ray_cast(c+x*u+d*v+Vector((0,0,2)),Vector((0,0,-1)),2.1)[0]
        assert pt is not None,(x,d)
        return pt.z
    for x in (-3.58,-1.86,0.,1.86,3.58):
        start=edge(x)+1.
        approach=[height(x,start+(END+.01-start)*k/180) for k in range(181)]
        assert min(approach)>.045 and max(approach)<.065
        steps=[height(x,END+.012)]+[height(x,END-(k+.5)*RUN) for k in range(STAIRS)]
        assert all(abs(a-b-DROP)<.002 for a,b in zip(steps[1:],steps))
        assert abs(steps[-1]-LEVEL)<.002 and abs(height(x,DECK-.01)-LEVEL)<.002
    for x in (-1.0,0.,1.0):
        z=[height(OUTER+8.7-k*.019,FLANK+x) for k in range(411)]
        assert min(z)>.038 and abs(z[-1]-1.366)<.002
        assert sum(b-a>.10 for a,b in zip(z,z[1:]))==10
    # The northern tread must connect on the garden side to BOTH GIS streets,
    # not just end in the old low-detail hedge line.
    for x in (OUTER+6.46,OUTER+7.37,OUTER+8.30):
        h=[height(x,-26.60+43.0*k/450) for k in range(451)]
        assert min(h)>.035 and max(h)<.065,(x,min(h),max(h))
    return dict(meshes=len(meshes),visible_title_letters=len(text),roof_titles=0,
                hidden_old_front=len(old.objects),east_door_leaves=6,north_door_leaves=4,
                east_stairs=STAIRS,north_stairs=10,old_gate_letters=12,
                axis_window_hits=seen,path_samples=samples,window_rows_above_plinth=4)


if __name__=="__main__":
    path=Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else HERE.parent/"conference-east/scope-layers.json.gz"
    with gzip.open(path,"rt") as f:layers=json.load(f)
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print("Reopened B006",json.dumps(check_teaching_5(scene,layers),ensure_ascii=False))
