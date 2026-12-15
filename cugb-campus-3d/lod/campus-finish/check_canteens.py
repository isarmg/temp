"""Check the saved canteens, including geometric visibility from all three approaches."""
import gzip
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_canteens import VIEWS, SITES


def check_canteens(scene,data,cameras=True):
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    report={}
    portals={"staff-south":("B022","南出口 · 正门玻璃",(0,-1,0)),
             "staff-east":("B022","东入口 · 正门玻璃",(1,0,0)),
             "canteen-east":("B027","东门玻璃",(1,0,0))}
    def tagged(code,label):
        return scene.objects[code+" · "+label]
    for code,(osm,order,title,refs,_) in SITES.items():
        root,=[o for o in scene.objects if o.get("档案编号")==code]
        assert root["地图ID"]==osm and root["全景别名"]==title and root["餐厅校对"]==refs
        group,=[c for c in scene.collection.children_recursive if c.name.startswith(code+" · "+title)]
        assert not group.hide_render and not group.hide_viewport
        rec,=[o for o in data["buildings"] if o.get("archive_code")==code]
        assert rec["key"]==osm and len(rec["polygon"][0])==4
        raw=[root.matrix_world@v.co for v in root.data.vertices]
        for xy in rec["polygon"][0]:
            assert min((p.xy-Vector(xy)).length for p in raw)<.005
        assert any(m.type=="MASK" and m.invert_vertex_group for m in root.modifiers)
        assert not root.evaluated_get(dg).data.polygons
        old,=[o for o in root.children if o.name.endswith(" · 示意门窗")]
        assert old.hide_render and old.hide_viewport
        assert len(group.objects)>36
        for o in group.objects:
            assert o.type=="MESH" and o.parent==root and o["立面归属"]==code
            assert not o.hide_render and not o.hide_viewport and len(o.data.polygons)
            assert o.get("判断依据")==refs and o["估测"]
            assert not o.animation_data and not o.data.shape_keys and len(o.data.materials)==1
            assert not any(n.type=="TEX_IMAGE" for n in o.data.materials[0].node_tree.nodes)
        ridge=tagged(code,("南部" if code=="B022" else "东部")+" · 脊瓦")
        assert 5.8<max((ridge.matrix_world@v.co).z for v in ridge.data.vertices)<6.29
        report[code]={"editable_meshes":len(group.objects),"footprint_anchors":4,
                      "old_grid_hidden":True,"visible_door_leaves":0}
    for key,(code,label,outward) in portals.items():
        name,eye,aim,lens=VIEWS[key]
        eye=Vector(eye)
        if cameras:
            cam=scene.objects[name]
            assert cam.type=="CAMERA" and (cam.matrix_world.translation-eye).length<.001
            assert abs(cam.data.lens-lens)<.001 and cam.animation_data is None
            assert (cam.matrix_world.to_quaternion()@Vector((0,0,-1))).dot(
                    (Vector(aim)-eye).normalized())>.99999
        pane=tagged(code,label)
        assert len(pane.data.vertices)==16 and len(pane.data.polygons)==12
        faces=[p for p in pane.data.polygons if (
            pane.matrix_world.to_3x3()@p.normal).normalized().dot(Vector(outward))>.99]
        assert len(faces)==2
        for face in faces:
            down=.57 if code=="B027" else .34  # below the different door crossbars
            point=pane.matrix_world@face.center-Vector((0,0,down))
            if cameras:
                q=world_to_camera_view(scene,cam,point)
                assert q.z>0 and .08<q.x<.92 and .08<q.y<.92
            v=point-eye
            hit,_,_,_,obj,_=scene.ray_cast(dg,eye,v.normalized(),distance=v.length+.015)
            assert hit and obj==pane,(key,obj and obj.name,tuple(point))
            report[code]["visible_door_leaves"]+=1
    for name,want in (("南出口 · 出口笔画",22),("东入口 · 入口笔画",18)):
        assert len(tagged("B022",name).data.vertices)==want*8
    assert len(tagged("B022","两侧短坡").data.vertices)==16
    assert len(tagged("B022","双侧草坪").data.vertices)==16
    assert len(tagged("B027","附翼侧门").data.vertices)==8
    assert len(tagged("B027","细挑篷").data.vertices)==8
    assert len(tagged("B027","附翼侧窗 · 斜网").data.polygons)>50
    assert len(tagged("B027","东部 · 山面逐层百叶").data.vertices)>=26*8
    assert not any(o.type=="FONT" for o in scene.objects if o.get("立面归属") in SITES)
    # Geometric sanity: paths lead through the stone surface, not grass or old walls.
    for code,expected,x,y in (("B022","南接道",23.15,244.2),
                              ("B022","入口石道",34.,262.6),
                              ("B027","东门前石板",33.,288.5)):
        hit,p,_,_,obj,_=scene.ray_cast(dg,(x,y,.6),(0,0,-1),distance=.7)
        assert hit and obj==tagged(code,expected) and .05<p.z<.10,(code,obj and obj.name,p)
    return report


if __name__=="__main__":
    with gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt") as f:
        data=json.load(f)
    scene,=[s for s in bpy.data.scenes if s.name.startswith("主场景")]
    result=check_canteens(scene,data,cameras="--solo" not in sys.argv)
    print("CANTEENS",json.dumps(result,ensure_ascii=False))
