"""Validation for a reopened, integrated B065 museum study. No network or save."""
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
from refine_history_museum import (DECK, LANDING, SOUTH, S_FACE, BAND, Face, TITLE,
                                   VIEW_NAMES, LOD, UP, LETTERS, FRONT, CANOPY)


def check_references(faces=None,event=None):
    """Optional: compare retained official files to the assets actually examined."""
    n=0
    if faces:
        refs=json.loads((LOD/"campus-finish/zhongbei-source-faces.json").read_text(encoding="utf8"))
        for i,k in ((6664837,"r"),(6664836,"f"),(6664835,"l"),(6664834,"l")):
            path=faces/str(i)/(k+".jpg")
            sha=next(s for s in refs if s["id"]==i)["reference_faces_sha256"][k]
            assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,str(path)
            n+=1
    if event:
        for url,sha in ((FRONT,"f931d7c550423ed2806f20c93658d0500d7d93adf903bd6a7385dd37f95dc39f"),
                        (CANOPY,"f16f7dfe28c674d6ccae86f564fad0487158bf6a11425b130d83bd850e6be52a")):
            path=event/url.rsplit("/",1)[-1]
            assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,str(path)
            n+=1
    return n


def surface_tree(objects):
    verts=[];faces=[]
    for o in objects:
        offset=len(verts)
        verts.extend(o.matrix_world@p.co for p in o.data.vertices)
        faces.extend(tuple(i+offset for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces)


def check(scene=None,data=None,expected_rooms=21):
    scene=scene or next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    if data is None:
        with gzip.open(LOD/"conference-east/scope-layers.json.gz","rt") as inp:data=json.load(inp)
    buildings=[o for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号") and
               (o.get("校区边界内") or o.get("档案编号")=="B023")]
    assert len(buildings)==len({o.get("档案编号") for o in buildings})==55
    assert len(bpy.data.scenes)==expected_rooms+1
    assert not bpy.data.actions and not bpy.data.libraries
    assert all(i.packed_file for i in bpy.data.images if i.source=="FILE")
    assert all(f.packed_file for f in bpy.data.fonts if f.filepath!="<builtin>")
    root=next(o for o in buildings if o["档案编号"]=="B065")
    assert root["地图ID"]=="w980542746" and root["西立面馆名"]=="校史館"
    assert root["高度 m"]==9 and not root.hide_render
    old=[o for o in root.children if "示意门" in o.name]
    assert len(old)==1 and old[0].hide_viewport and old[0].hide_render
    f=Face(root,next(b for b in data["buildings"] if b["archive_code"]=="B065"))
    assert 36.26<f.length<36.28
    col=bpy.data.collections[TITLE]
    items=list(col.all_objects)
    types=Counter(o.type for o in items)
    assert types=={"MESH":118,"CURVE":3,"CAMERA":3},types
    mesh=[o for o in items if o.type=="MESH"]
    assert all(not o.hide_render and not o.animation_data and not o.get("档案编号")
               and not o.get("地图ID") for o in items)
    assert all(o.parent==root and o["关联楼栋"]=="B065" for o in items if o.type!="CAMERA")
    for o in mesh:
        assert not o.data.validate(verbose=True),o.name
        assert len(o.data.polygons)>0 and all(p.area>1e-11 for p in o.data.polygons),o.name
        for v in o.data.vertices:
            x,y,z=o.matrix_world@v.co
            assert 138.0<x<162.1 and 159.2<y<196.4 and .01<z<12.1,(o.name,x,y,z)
            assert all(math.isfinite(q) for q in (x,y,z))
    assert len(scene.objects["史馆 · 雨篷 · 支臂底板"].data.vertices)==10*8
    assert len(scene.objects["史馆 · 雨篷 · 玻璃分片"].data.vertices)==12*8
    assert len(scene.objects["史馆 · 双门 · 玻璃"].data.vertices)==2*8
    assert len(scene.objects["史馆 · 两扇 · 铜拉手包边"].data.vertices)==2*8
    assert sum(len(o.data.vertices)//8 for o in mesh if o.name.startswith("史馆 · 两扇 · 回纹"))==20
    assert sum(len(o.data.vertices)//8 for o in mesh if "倒角石板" in o.name and
               ("中层" in o.name or "顶层" in o.name))==448
    glyphs=sorted((o for o in items if o.type=="CURVE"),
                  key=lambda o:o.matrix_world.translation.z,reverse=True)
    assert "".join(o["馆名原字"] for o in glyphs)=="校史館"
    assert [o["字序（由上到下）"] for o in glyphs]==[1,2,3]
    if scene!=bpy.context.scene:bpy.context.window.scene=scene
    dg=bpy.context.evaluated_depsgraph_get()
    cams={k:scene.objects["校史馆 · "+name] for k,name in VIEW_NAMES.items()}
    pitch=(SOUTH[2]-SOUTH[1]-BAND/2)/4
    counters=0
    for i,o in enumerate(glyphs,1):
        assert o["近照"]==FRONT and len(o.data.splines)==len(LETTERS[o["馆名原字"]])
        assert o.data.dimensions=="2D" and o.data.extrude>0
        assert all(s.type=="BEZIER" and s.use_cyclic_u for s in o.data.splines)
        M=o.matrix_world.to_3x3()
        assert M.determinant()>.999 and (M@Vector((1,0,0))).dot(f.t)>.999
        assert (M@UP).dot(f.n)>.999 and (M@Vector((0,1,0))).dot(UP)>.999
        v=o.matrix_world.translation-f.a
        assert abs(v.dot(f.t)-f.break_s-2*f.panel)<.008
        assert abs(v.z-(SOUTH[2]-i*pitch))<.02 and abs(v.dot(f.n)-S_FACE-.024)<.0005
        # Front polygons have real thickness; test projected baselines and
        # a broad visible point per letter, not the hollow of a character.
        ev=o.evaluated_get(dg)
        gm=ev.to_mesh()
        assert len(gm.polygons)>50
        # The counters in 史 and 館 must be real openings through both
        # extruded faces. A front-only shadow or painted mark is not enough.
        plate=BVHTree.FromPolygons([v.co for v in gm.vertices],
                                  [tuple(p.vertices) for p in gm.polygons])
        for spline,(hole,_) in zip(o.data.splines,LETTERS[o["馆名原字"]]):
            if not hole:continue
            pts=spline.bezier_points
            center=sum((pt.co for pt in pts),Vector((0,0,0)))/len(pts)
            assert plate.ray_cast(center+UP*.10,-UP,.20)[0] is None,o.name
            counters+=1
        front=max((p for p in gm.polygons if p.normal.z>.99),key=lambda p:p.area)
        point=o.matrix_world@front.center
        ev.to_mesh_clear()
        for cam in (cams["museum-sign"],cams["museum"]):
            r=world_to_camera_view(scene,cam,point)
            assert .02<r.x<.98 and .01<r.y<.995 and r.z>0,(cam.name,o.name,tuple(r))
            eye=cam.matrix_world.translation
            hit,_,_,_,found,_=scene.ray_cast(dg,eye,(point-eye).normalized(),distance=(point-eye).length+.002)
            assert hit and found==o,(cam.name,o.name,found.name if found else None)
    assert counters==9
    # Sample the apron, ramp and landing as built (not the design equations).
    ground=surface_tree([o for o in mesh if "史馆 · 入口 · " in o.name]+[
        scene.objects["东侧 · 馆前接入铺面"]])
    def height(u,d):
        p,*_=ground.ray_cast(f.point(u,d,1.0),-UP,1)
        assert p is not None,(u,d)
        return p.z
    n=0
    for d in (.47,.95,1.466):
        samples=[height(f.center+k*.025,d) for k in range(181)]
        assert max(abs(a-b) for a,b in zip(samples,samples[1:]))<.005
        assert abs(samples[0]-LANDING)<.004 and abs(samples[-1]-DECK)<.001
        assert all(DECK-.001<h<LANDING+.0002 for h in samples)
        n+=len(samples)
    for u in (f.left+.14,f.center,f.right-.14):
        assert abs(height(u,1.77)-LANDING)<.004
        assert abs(height(u,1.82)-DECK)<.001
    clear=surface_tree([o for o in mesh if "短坡" not in o.name and "入口 · " not in o.name])
    for z in (.52,1.20,2.02):
        assert clear.ray_cast(f.point(f.center,4.0,z),-f.n,3.5)[0] is None
        assert clear.ray_cast(f.point(f.center,4.0,z),-f.n,4.0)[0] is not None
    return dict(building="B065",meshes=types["MESH"],letter_curves=types["CURVE"],
                inscription="校史館",visible_glyph_tests=6,open_counters=counters,cameras=types["CAMERA"],
                canopy_arms=10,landing_samples=n,retained_archive_roots=55,
                gym_views=expected_rooms,actions=0,links=0)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rooms",type=int,default=21)
    p.add_argument("--faces",type=Path)
    p.add_argument("--event-photos",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    print("Official reference digests checked:",check_references(a.faces,a.event_photos))
    print(json.dumps(check(expected_rooms=a.rooms),ensure_ascii=False))
