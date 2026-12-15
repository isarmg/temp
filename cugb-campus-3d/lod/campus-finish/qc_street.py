"""Run against the saved blended campus, leaving its data untouched."""
import bpy, hashlib, json, math, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import argparse

def inside(name):
    return next(c for c in bpy.data.collections if c.name.startswith(name))

def check_references(root):
    data=json.loads(Path(__file__).with_name("zhongbei-source-faces.json").read_text(encoding="utf8"))
    assert len(data)==5 and {s["id"] for s in data}==set(range(6664833,6664838))
    count=0
    for s in data:
        for face,digest in s["reference_faces_sha256"].items():
            p=root/str(s["id"])/(face+".jpg")
            assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, str(p)
            count+=1
    print(f"Checked {count} reference-face digests from {len(data)} viewpoints.")

def check(expected_rooms=21):
    scene=next(s for s in bpy.data.scenes if s.name.startswith('主场景'))
    c=inside("12 · 中北路")
    ids=[o.get("档案编号") for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号") and
         (o.get("校区边界内") or o.get("档案编号")=="B023")]
    assert len(set(ids))==len(ids)==55 and len(bpy.data.scenes)==1+expected_rooms
    assert not bpy.data.actions and not bpy.data.libraries
    assert sum(o.type=='CAMERA' for o in c.all_objects)==4
    assert not any(o.animation_data or o.get("档案编号") for o in c.all_objects)
    assert len([o for o in scene.objects if o.name.startswith("中北路斑马线")])==3
    assert len([o for o in c.all_objects if o.name.startswith('过街白漆 · ')])==8
    assert len([o for o in c.all_objects if o.name.startswith('中北路 · 林冠 ')])==24
    assert all(o.type!='MESH' or all(math.isfinite(i) for v in o.data.vertices for i in v.co) for o in c.all_objects)
    objects=[o for o in c.all_objects if o.type=='MESH']
    for obj in objects:
        assert not obj.data.validate(verbose=True), obj.name
        if obj.hide_render:
            assert obj.name.startswith("枝梢叶片"),obj.name
            continue
        for v in obj.data.vertices:
            x,y,z=v.co
            assert 109.<x<150. and 112.<y<214. and -.06<z<18., (obj.name,x,y,z)
    old=next(o for o in scene.objects if o.name.startswith('路沿石 · 与地图道路轮廓一致'))
    assert old.get('中北路留口')
    assert not any(127.7<f.center.x<133.61 and 116.<f.center.y<123.7 for f in old.data.polygons)
    assert not any(168.1<v.co.y<188.0 for o in scene.objects if o.name.startswith('慢行低护栏 · 立柱') for v in o.data.vertices)
    bumps=[f.center.y for o in scene.objects if o.name.startswith('橡胶减速带 · 黄黑分块')
           for f in o.data.polygons if f.normal.z>.99]
    assert min(bumps)>190.30 and max(bumps)<212.57 and all(y<190.40 or y>212.5 for y in bumps)
    v=[];f=[]
    for o in [*inside("步道 · 缘石").objects, scene.objects["中北路"], scene.objects["摇篮路"], old]:
        offset=len(v)
        v.extend([o.matrix_world@j.co for j in o.data.vertices])
        f.extend([tuple(n+offset for n in p.vertices) for p in o.data.polygons])
    ground=BVHTree.FromPolygons(v,f)
    def z(x,y):
        p,_,_,_=ground.ray_cast(Vector((x,y,1.)),Vector((0,0,-1)),3.)
        return p[2] if p else None
    checks=0
    for x,y1,y2 in ((125.2,123,193.5),(135.2,123,198.4),(125.2,198.9,211.3),(135.2,202.6,211.3)):
        heights=[z(x,k*.1) for k in range(round(y1*10),round(y2*10))]
        for i,t in enumerate(heights):
            assert t and .055<t<.170, (x,y1+i/10,t)
        assert max(abs(a-b) for a,b in zip(heights,heights[1:]))<.015
        checks+=len(heights)
    for y in range(160,196):
        x=141.053-.0201616*(y-159.427)-.01
        assert abs(z(x,y)-.162)<.0001,(x,y,z(x,y))
    centers=[(130.72,116.91),(130.72,122.35),(130.72,195.37),(130.72,200.38)]
    for x,y in centers:assert .05<z(x,y)<.075
    return dict(meshes=len(objects),cameras=4,trees=24,ground_samples=checks,
                buildings=55,gym_views=expected_rooms,bumps=len(bumps),actions=0)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--faces",type=Path,help="Optional directory of official local campus cubefaces")
    parser.add_argument("--rooms",type=int,default=21)
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if a.faces:check_references(a.faces)
    print(json.dumps(check(a.rooms),ensure_ascii=False))
