"""Read-only B018 checks on a saved campus. Optional SHA verification of local references."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_admin_building import (CAP, LANDING, LOD, PAVE, SIDES, TITLE, UP,
                                   VIEW_NAMES, WORDS, Wall)

FACES = {
    "6664914/r.jpg": "c5e5b7adffe8df29369e332abea9059259e7b80a0bde7e595ee909619360d637",
    "6664914/b.jpg": "d7d1e9db555c317e9153b473d124e86846729a9f93468d7fec24f63a88634ab7",
    "6664914/u.jpg": "4998fb2859ff436a0894111584c1c0d163bec26a6ea8cd5a9003a628823f010a",
    "6664915/b.jpg": "be17732e5b9f25ddc66ca98b3f51ca61295f85de8175d2f9888afae4f86e36b7",
    "6664915/l.jpg": "11004161ca8b02b455959798a14f476adde31f338f7b521cff6a5d7412a3f99c",
    "6664913/b.jpg": "c443bb5c8915613d8616263039ce11661eb5134fe3a22e20c89d20b9ee124269",
    "6664862/f.jpg": "2d8efea210cefae61bdbd1389b23061c142d092e0ba0be9049af6123804d4e89",
    "6664862/r.jpg": "8a5eeb11eb7b16a3e5c480b609c3f1a9629d33a86e131643c3509ddb51fdb90a",
    "6664861/f.jpg": "2d2c625c175909b9bddf708f545e45dd561c60d970aa358ca1736e96a5ee52a3",
    "6664861/r.jpg": "da9cab5f5258f64814b87d6c8549d83a634a2649c1d5ad829fa33dfcbb90ca45",
    "6664863/b.jpg": "12268587aa05b6dbc1e6bd22940ad4fe268b735ca30b448e182db019b23f9581",
    "6664864/b.jpg": "c2b66c869d77dfb632c0500d58324dfe2545dfe1429c696a430e59803e671812"
}
PHOTO_SHA = "1203fff4d890be9d365f8464631ece660ab9f3dc83448b03a7a27d4217972753"


def check_references(faces=None,photo=None):
    count=0
    if faces:
        for name,digest in FACES.items():
            assert hashlib.sha256((faces/name).read_bytes()).hexdigest()==digest,name
            count+=1
    if photo:
        assert hashlib.sha256(photo.read_bytes()).hexdigest()==PHOTO_SHA,str(photo)
        count+=1
    return count


def tree(items):
    points=[]
    faces=[]
    for item in items:
        vi=len(points)
        points.extend(item.matrix_world@v.co for v in item.data.vertices)
        faces.extend(tuple(i+vi for i in face.vertices) for face in item.data.polygons)
    return BVHTree.FromPolygons(points,faces)


def check_admin(scene=None,data=None,expected_rooms=21):
    scene=scene or next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    if data is None:
        with gzip.open(LOD/"conference-east/scope-layers.json.gz","rt") as fp:
            data=json.load(fp)
    bpy.context.window.scene=scene
    dg=bpy.context.evaluated_depsgraph_get()
    roots=[o for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号") and
           (o.get("校区边界内") or o["档案编号"]=="B023")]
    assert len(roots)==len({o["档案编号"] for o in roots})==55
    assert len(bpy.data.scenes)==expected_rooms+1 and scene["体育馆室内场景数"]==expected_rooms
    assert not bpy.data.libraries and not bpy.data.actions
    assert all(i.packed_file for i in bpy.data.images if i.source=="FILE")
    assert all(f.packed_file for f in bpy.data.fonts if f.filepath!="<builtin>")
    root,=[o for o in roots if o["档案编号"]=="B018"]
    lot,=[r for r in data["buildings"] if r["archive_code"]=="B018"]
    assert root["地图ID"]==lot["key"]=="w299166714"
    assert not root.evaluated_get(dg).data.vertices
    assert len(root.data.vertices)==12
    old=[o for o in root.children if o.name.startswith(root.name+" · ")]
    assert len(old)==3 and all(o.hide_viewport and o.hide_render for o in old)
    walls={side:Wall(root,lot,side,{}) for side in SIDES}
    e=walls["东"]
    assert e.n.x>.999 and 21.1<e.door<21.3
    cams={k:scene.objects["行政楼 · "+v] for k,v in VIEW_NAMES.items()}
    items=list(bpy.data.collections[TITLE].all_objects)
    parts=[o for o in items if o.type=="MESH"]
    assert Counter(o.type for o in items)=={"MESH":352,"CURVE":20,"CAMERA":6}
    for o in items:
        assert not o.hide_viewport and not o.hide_render and not o.animation_data
        assert not o.get("地图ID") and not o.get("档案编号")
        if o.type!="CAMERA":assert o.parent==root and o["关联楼栋"]=="B018"
    count=0
    for o in parts:
        assert not o.data.validate(verbose=False),o.name
        if "行道树冠" in o.name:
            assert o.modifiers[0].type=="NODES" and o.modifiers[0].node_group
            assert len(o.data.vertices)==432 and o.data.attributes["twig_scale"]
            count+=1
        else:
            assert len(o.data.polygons) and min(p.area for p in o.data.polygons)>1e-11,o.name
        for v in o.data.vertices:
            x,y,z=o.matrix_world@v.co
            assert 167.8<x<219.6 and 127.1<y<197.3 and -.03<z<23.37,(o.name,x,y,z)
            assert all(math.isfinite(k) for k in (x,y,z))
    assert count==4
    roof=scene.objects["政楼 · 原界屋面"]
    def top_points(o):
        return {(round(p.x,3),round(p.y,3)) for p in
                (o.matrix_world@v.co for v in o.data.vertices) if abs(p.z-CAP)<.001}
    assert top_points(root)==top_points(roof)=={tuple(p) for p in lot["polygon"][0]}
    openings={}
    for side,axes in (("东",17),("南",8),("内院",12)):
        wall=walls[side]
        o=scene.objects[wall.name("石灰挑边")]
        sills=[o.matrix_world@p.center-wall.a for p in o.data.polygons if p.normal.z>.999]
        assert len(sills)==axes*6
        assert len({round(p.dot(wall.t),3) for p in sills})==axes
        assert len({round(p.z,3) for p in sills})==6
        openings[side]=len(sills)
        assert len(scene.objects[wall.name("栏格横杆")].data.vertices)==axes*6*5*8
    for key,n in (("主入口镜面门扇",6),("主门长拉手",6),("三联上亮",3),("夹胶顶片",18),
                  ("挑篷腹板",7),("斜撑拉索",5),("石阶踏面",5),("向北短坡",1)):
        stride={"主门长拉手":32,"斜撑拉索":28}.get(key,8)
        assert len(scene.objects[e.name(key)].data.vertices)==n*stride,key
    # Check five physically visible glyphs in a real camera, and every
    # instance's order, outward orientation, spelling and mounting depth.
    visible=0
    for side in ("东","南","西翼","内院"):
        f=walls[side]
        chars=sorted((o for o in items if o.type=="CURVE" and o["所在面"]==side),
                     key=lambda o:o.matrix_world.translation.dot(f.t))
        assert "".join(o["楼名原字"] for o in chars)==WORDS
        assert [o["字序"] for o in chars]==[1,2,3,4,5]
        for o in chars:
            axis=o.matrix_world.to_3x3()
            assert (axis@UP).normalized().dot(f.n)>.999
            assert abs((o.matrix_world.translation-f.a).dot(f.n)-.146)<.0001
            assert all(s.type=="BEZIER" and s.use_cyclic_u for s in o.data.splines)
            if side!="南": continue
            ev=o.evaluated_get(dg)
            gm=ev.to_mesh()
            p=max((p for p in gm.polygons if p.normal.z>.99),key=lambda p:p.area)
            target=o.matrix_world@p.center
            ev.to_mesh_clear()
            cam=cams["admin-sign"]
            q=world_to_camera_view(scene,cam,target)
            assert .04<q.x<.96 and .04<q.y<.96 and q.z>0
            eye=cam.matrix_world.translation
            hit,_,_,_,obj,_=scene.ray_cast(dg,eye,(target-eye).normalized(),distance=(target-eye).length+.001)
            assert hit and obj==o,(o.name,obj)
            visible+=1
    # Check actual stone heights instead of relying on nominal parameters.
    surface=tree([o for o in parts if o["所在面"]=="东" and any(k in o.name for k in
              ("踏面","立板","向北短坡","坡道上端","入口平台","院坪灰缝","花岗岩拼地"))])
    def height(u,d):
        p=surface.ray_cast(e.point(u,d,1.5),-UP,2)[0]
        assert p is not None,(u,d)
        return p.z
    samples=0
    for shift in (-2.35,-1.1,0,1.1,2.35):
        steps=[height(e.door+shift,d) for d in (2.11,1.76,1.48,1.18,.92,.598,.18,-.73)]
        assert abs(steps[0]-PAVE)<.016 and abs(steps[-1]-LANDING)<.001
        assert all(.148<b-a<.168 for a,b in zip(steps[:5],steps[1:6])),steps
        assert max(steps[5:])-min(steps[5:])<.002
        samples+=len(steps)
    for d in (.427,.78,1.135,1.476):
        heights=[height(e.door+3.84+i*.04,d) for i in range(222)]
        assert abs(heights[0]-LANDING)<.003 and abs(heights[-1]-PAVE)<.016
        assert max(abs(b-a) for a,b in zip(heights,heights[1:]))<.017
        assert all(b<a for a,b in zip(heights[9:209],heights[10:210]))
        samples+=len(heights)
    # OSM route centre does not run through stairs/plinth. Test the
    # full length in the local frame, at three heights clear of the paving.
    obstacles=tree(o for o in parts if o.data.polygons)
    for d in (2.296,2.50,2.706):
        for z in (.156,1.151,1.736):
            assert not obstacles.ray_cast(e.point(-.15,d,z),e.t,e.length+.30)[0],(d,z)
    return dict(meshes=len(parts),editable_glyphs=20,visible_sign_glyphs=visible,
                hidden_legacy_children=len(old),roof_vertices=6,window_groups=openings,
                door_leaves=6,glazed_canopy_panels=18,ramp_and_step_samples=samples,
                clear_route_rays=9,tree_instances=count)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--faces",type=Path)
    parser.add_argument("--photo",type=Path)
    parser.add_argument("--rooms",type=int,default=21)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    result=check_admin(expected_rooms=args.rooms)
    result["local_sources_checked"]=check_references(args.faces,args.photo)
    print(json.dumps(result,ensure_ascii=False))
