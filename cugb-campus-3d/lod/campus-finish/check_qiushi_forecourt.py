"""Independent native Blender gate for the Qiu Shi Square landscape.

Run from a new process after opening the produced whole-campus .blend:
  blender -b cugb-campus-integrated.blend -t 4 --python-exit-code 1 \
      --python check_qiushi_forecourt.py
No import from the geometry generator.
"""
from statistics import mean

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = "秋时广场 · 图书馆南庭"
EXPECTED = {
    # Easting / northing sampled independently from the placed campus datum,
    # lower/upper monument ray heights; these are model checks, not survey data.
    "西外": (231.23,148.54,2.39,2.45),
    "西内": (238.33,148.88,2.43,2.49),
    "东内": (277.28,149.46,2.47,2.54),
    "东外": (284.27,149.69,2.68,2.76),
}

def check(scene):
    objects=bpy.data.collections[COL].objects
    nmesh=sum(o.type=="MESH" for o in objects)
    assert nmesh==99, nmesh
    assert sum(o.type=="EMPTY" for o in objects)==4, len(objects)
    assert not any(o.hide_render for o in objects), "render-hidden object in completed forecourt"
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    samples=0

    def down(x,y,z=5):
        nonlocal samples
        samples+=1
        hit,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=14)
        assert hit,(x,y)
        return o,p

    def piece(root,part):
        result=[o for o in root.children if part in o.name]
        assert len(result)==1,(root.name,part)
        return result[0]

    def ys(ob):
        return mean(v.co.y for v in ob.data.vertices)

    for label,(x,y,lo,hi) in EXPECTED.items():
        r=objects["秋时石像 · "+label]
        assert (r.location.xy-Vector((x,y))).length<.025,(label,r.location)
        assert 19<=len(r.children)<=22,(label,len(r.children))
        face,p=down(x,y)
        assert face.parent==r and "下颌" in face.name and lo<p.z<hi,(label,face.name,p.z)
        solids=[p for p in r.children if "石台" in p.name and "前高" not in p.name]
        assert len(solids)==1,(label,[o.name for o in solids])
        plinth=solids[0]
        stone=BVHTree.FromPolygons([v.co.copy() for v in plinth.data.vertices],
                                   [tuple(g.vertices) for g in plinth.data.polygons])
        for word in ("前置鞋型","后置鞋型"):
            sole=piece(r,word)
            vs=[v.co.copy() for v in sole.data.vertices]
            lo_x,hi_x=min(i.x for i in vs),max(i.x for i in vs)
            lo_y,hi_y=min(i.y for i in vs),max(i.y for i in vs)
            low=min(i.z for i in vs)
            # The cantilevered toe is not a footing. Check under the heels,
            # allowing carved surface relief; no whole sole should hover.
            xmid=.5*(lo_x+hi_x)
            probe=[stone.ray_cast(Vector((xmid,lo_y+t*(hi_y-lo_y),low+.11)),Vector((0,0,-1)),.25)[0]
                   for t in (.66,.76,.85,.93)]
            sample=[p.z-low for p in probe if p is not None]
            assert sample and any(-.055<=v<=.075 for v in sample),(label,word,sample)
            samples+=4
        if label=="西外":
            # 6664866/b: asymmetric advancing stance.
            assert abs(ys(piece(r,"前置鞋型"))-ys(piece(r,"后置鞋型")))>.18
        elif label=="西内":
            # 6664866/b: standing, with both sleeves descending at the flanks.
            assert abs(ys(piece(r,"前置鞋型"))-ys(piece(r,"后置鞋型")))<.09
            assert max(ys(piece(r,"左掌")),ys(piece(r,"右掌")))<0
        elif label=="东内":
            # 6664868/b and 6664869/b: both arms tucked back.
            assert ys(piece(r,"左掌"))>.14 and ys(piece(r,"右掌"))>.14
        elif label=="东外":
            # 6664869/b: both arms to the front; high irregular support underneath.
            assert ys(piece(r,"左掌"))<-.24 and ys(piece(r,"右掌"))<-.24
            crest=piece(r,"与石台相接")
            assert max(v.co.z for v in crest.data.vertices)>1.77
    for flank, xs in (("西",(229,232,236,239)),("东",(274,277,281,285))):
        # Across each lawn / grey link / lawn band, in order from the street.
        for x in xs:
            for front,y in (("前",138.85),("后",145.05)):
                o,p=down(x,y,.45)
                assert o.name.startswith(("秋时草带","秋时实叶短草")) and o.name.endswith(flank+front)
                assert .115<p.z<.175,(o.name,p.z)
            o,p=down(x,141.96,.45)
            assert o.name.endswith(flank+"侧横向步道") and .012<p.z<.033,(o.name,p.z)
    for x in (244,249,255,261,267):
        o,p=down(x,144.25,.45)
        assert o.name.endswith("大阶梯前步行区") and .012<p.z<.033,(o.name,p.z)
        o,p=down(x,149.12,4)
        assert o.name.startswith("B016") and p.z>.3,(o.name,p.z)
    # Two sampled interior strips of the previously read-back road. A strip
    # at y=127.8 would intermittently probe the original north verge instead.
    for x in range(226,286,3):
        for y in (123.65,125.25):
            o,_=down(x,y,.48)
            assert o.name.startswith("摇篮路东段"),(x,y,o.name)
    print(f"QIUSHI INDEPENDENT READBACK PASS: {nmesh} editable meshes, four fixed figure poses, "
          f"eight supported heels, four grass bands and all three pedestrian links; {samples} probes")

if __name__=="__main__":
    check(bpy.context.scene)
