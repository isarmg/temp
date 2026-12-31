"""Summer plaza, permanent low stone planters immediately west of north stone platform.

2026-12-01 school event and the existing 103/r independent panorama view
locate two separate low stone-edged beds. Dimensions are nominal visual fits.
No action is taken on the east side, where camera projection is ambiguous.
"""
import math,json,random
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_plaza_surface import FLOOR
from refine_summer_stone_platform import COL as STAGE_COL, NAME as STAGE_NAME, signature, stone, dg, down
COL="夏日广场北石台 · 西侧两处低石花池"
SOURCE="校方2026-12-01材料文化节52964、官方103/r实景。北石台西侧内外两处石池，尺寸视觉估配，非测绘。"
# Each tuple x0,x1,y0,y1. Conservatively inside the planar slab.
BEDS=((-37.2,-35.1,221.0,224.55),(-41.4,-39.4,220.55,224.65))
Z0=.46;TOP=.82;CAPBASE=.775;SOIL=.735;W=.18;OVER=.025

def rings(a,b,c,d,z):
    return [(a,c,z),(b,c,z),(b,d,z),(a,d,z)]
def ringmesh(c,name,outer,inner,z0,z1,material):
    vs=rings(*outer,z0)+rings(*outer,z1)+rings(*inner,z0)+rings(*inner,z1)
    fs=[]
    for i in range(4):
        j=(i+1)%4
        fs.extend(((i,j,j+4,i+4),(j+8,i+8,i+12,j+12),
                   (i+4,j+4,j+12,i+12),(j,i,i+8,j+8)))
    return emit(c,name,vs,fs,material)
def boxmesh(c,name,box,z0,z1,material):
    return emit(c,name,rings(*box,z0)+rings(*box,z1),
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
def emit(c,name,vs,fs,material):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(material)
    o["依据"]=SOURCE
    return o
def inset(box,w):
    a,b,c,d=box;return a+w,b-w,c+w,d-w
def pts(box,nx=9,ny=15,margin=.035):
    a,b,c,d=box
    return [(a+margin+(b-a-2*margin)*i/(nx-1),c+margin+(d-c-2*margin)*j/(ny-1))
           for i in range(nx) for j in range(ny)]
def outside_points():
    # Preserve access corridor between the two planters, stage and rear.
    return [(x,y)for x in (-42.0,-38.3,-34.8) for y in (220.8,221.6,222.4,223.2,224.0,224.5)]

def foliage(c,name,box):
    # Typical summer shrub silhouettes from the 103/r image, not claimed species
    # or exact stem count. Many thin elliptical leaf solids, no proxy spheres.
    a,b,s,n=inset(box,.36);rng=random.Random(39202+int(abs(a)*100))
    verts=[];faces=[];slots=[]
    colors=(("低石池 · 枝茎",(.20,.145,.076)),("低石池 · 深绿叶",(.073,.20,.047)),("低石池 · 中绿叶",(.145,.31,.075)),("低石池 · 浅绿叶",(.22,.38,.10)))
    mats=[]
    for nm,rgb in colors:
        m=bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.diffuse_color=(*rgb,1);m.use_nodes=True
        q=m.node_tree.nodes.get("Principled BSDF")
        q.inputs["Base Color"].default_value=(*rgb,1);q.inputs["Roughness"].default_value=.85
        mats.append(m)
    def add(v,f,slot):
        off=len(verts);verts.extend(v);faces.extend(tuple(off+i for i in j)for j in f);slots.extend([slot]*len(f))
    def twig(root,tip,r0,r1):
        axis=(tip-root).normalized();u=axis.cross(Vector((0,0,1)))
        if u.length<.01:u=axis.cross(Vector((1,0,0)))
        u.normalize();v=axis.cross(u)
        p=[tuple(q+(u*math.cos(i*math.tau/6)+v*math.sin(i*math.tau/6))*r)for q,r in ((root,r0),(tip,r1))for i in range(6)]
        f=[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(i,(i+1)%6,(i+1)%6+6,i+6)for i in range(6)]
        add(p,f,0)
    def leaf(p):
        # Six rim points and two offset ridge tips, each closed.
        th=rng.uniform(0,math.tau);u=Vector((math.cos(th),math.sin(th),rng.uniform(-.6,.6))).normalized()
        v=u.cross(Vector((0,0,1))).normalized();w=u.cross(v)
        ll=rng.uniform(.047,.077);ww=rng.uniform(.019,.033)
        rim=[p+u*(ll*math.cos(i*math.tau/6))+v*(ww*math.sin(i*math.tau/6)) for i in range(6)]
        vs=rim+[p+w*.010,p-w*.006]
        fs=[(i,(i+1)%6,6)for i in range(6)]+[((i+1)%6,i,7)for i in range(6)]
        add([tuple(q) for q in vs],fs,rng.randint(1,3))
    for j in range(3):
        root=Vector(((a+b)/2,s+(n-s)*(j+.5)/3,SOIL-.005))
        rr=min((b-a)*.40,(n-s)/6*.94)
        h=.48+rng.uniform(-.07,.09)
        for k in range(18):
            theta=k*2.39996;rad=rr*rng.uniform(.32,.90)
            top=root+Vector((rad*math.cos(theta),rad*math.sin(theta),h*rng.uniform(.42,1)))
            twig(root,top,.013,.003)
            for m in range(16):
                t=rng.uniform(.45,1);p=root.lerp(top,t)
                p+=Vector((rng.uniform(-.085,.085),rng.uniform(-.085,.085),rng.uniform(-.045,.065)))
                if a+.08<=p.x<=b-.08 and s+.08<=p.y<=n-.08:leaf(p)
    o=emit(c,name,verts,faces,mats[0])
    for m in mats[1:]:o.data.materials.append(m)
    for p,sl in zip(o.data.polygons,slots):p.material_index=sl
    o["备注"]="夏季观感估配；不声称实株数或品种。"
    return o

def apply(scene):
    assert COL not in bpy.data.collections
    d=dg(scene)
    floor=scene.objects[FLOOR];stage=scene.objects[STAGE_NAME]
    # Real original floor must underlie every confirmed footprint. Existing
    # square beds, stage, trees and stairs are not moved, deleted or obscured.
    before=[down(scene,d,x,y)for box in BEDS for x,y in pts(inset(box,-OVER))]
    assert all(n==FLOOR and abs(z-Z0)<.00015 for n,z in before),[p for p,q in zip([p for box in BEDS for p in pts(inset(box,-OVER))],before)if q[0]!=FLOOR or abs(q[1]-Z0)>=.00015]
    outside=[(n,round(z,5))for n,z in [down(scene,d,x,y)for x,y in outside_points()]]
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE;c["原铺面SHA256"]=signature(floor.data);c["原石台SHA256"]=signature(stage.data)
    c["周边原探针"]=json.dumps(outside,ensure_ascii=False)
    m=stone("低石池 · 暖灰石立面",(.47,.437,.381),(.31,.285,.248),.80,.65,True)
    cap=stone("低石池 · 暖灰石压顶",(.61,.57,.49),(.43,.40,.35),.80,.65)
    soil=bpy.data.materials.new("低石池 · 内凹土面");soil.diffuse_color=(.15,.109,.065,1)
    for i,box in enumerate(BEDS,1):
        p=f"夏日广场西石池 · {i:02d} · "
        inner=inset(box,W)
        ringmesh(c,p+"闭合石壁",box,inner,Z0,CAPBASE,m)
        ringmesh(c,p+"石压顶",inset(box,-OVER),inset(inner,.025),CAPBASE,TOP,cap)
        boxmesh(c,p+"内凹土层",inner,Z0,SOIL,soil)
        foliage(c,p+"低灌木枝叶",box)
    dg(scene);return c

def check(scene):
    c=bpy.data.collections[COL];assert len(c.objects)==8
    floor=scene.objects[FLOOR];stage=scene.objects[STAGE_NAME]
    assert signature(floor.data)==c["原铺面SHA256"] and signature(stage.data)==c["原石台SHA256"]
    d=dg(scene);surface=side=0
    for i,box in enumerate(BEDS,1):
        p=f"夏日广场西石池 · {i:02d} · ";a,b,l,r=box
        wall,cap,soil,leaf=[scene.objects[p+n]for n in ("闭合石壁","石压顶","内凹土层","低灌木枝叶")]
        for o in (wall,cap,soil,leaf):
            assert not o.hide_viewport and not o.hide_render
            bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
        wb,cb,sb=[BVHTree.FromObject(o,d)for o in (wall,cap,soil)]
        # Vertical probe to stone cap, ring aperture and lower soil interior.
        for j in range(1,12):
            x=a+(b-a)*j/12
            for y in (l+.08,r-.08):
                q,*_=cb.ray_cast(Vector((x,y,TOP+.10)),Vector((0,0,-1)),.20)
                assert q is not None and abs(q.z-TOP)<.00015;surface+=1
            if a+.25<x<b-.25:
                for y in (l+.32,r-.32):
                    q,*_=cb.ray_cast(Vector((x,y,TOP+.10)),Vector((0,0,-1)),.30)
                    assert q is None
                    q,*_=sb.ray_cast(Vector((x,y,TOP+.10)),Vector((0,0,-1)),.30);assert q is not None and abs(q.z-SOIL)<.00015;surface+=1
        for j in range(1,17):
            y=l+(r-l)*j/17
            for x,dir,target in ((a-.08,(1,0,0),a),(b+.08,(-1,0,0),b)):
                q,*_=wb.ray_cast(Vector((x,y,Z0+.15)),Vector(dir),.16)
                assert q is not None and abs(q.x-target)<.00015;side+=1
        # Foliage cannot extend across cap, walkway or stage.
        for v in leaf.data.vertices:
            assert a+W<v.co.x<b-W and l+W<v.co.y<r-W and SOIL-.02<v.co.z<1.40
    outside=[(n,round(z,5))for n,z in [down(scene,d,x,y)for x,y in outside_points()]]
    assert outside==[tuple(q)for q in json.loads(c["周边原探针"])]
    # Preserve and re-read the entire old floor under real new planters.
    states=[(o,o.hide_render,o.hide_viewport)for o in c.objects]
    try:
        for o,_,_ in states:o.hide_render=True;o.hide_viewport=True
        d=dg(scene)
        for box in BEDS:
            for x,y in pts(inset(box,-OVER)):
                n,z=down(scene,d,x,y);assert n==FLOOR and abs(z-Z0)<.00015
    finally:
        for o,hr,hv in states:o.hide_render=hr;o.hide_viewport=hv
        dg(scene)
    return {"editable_closed_meshes":8,"stone_and_soil_surface":surface,"outer_side":side,
            "original_underlay":sum(len(pts(box))for box in BEDS),"unchanged_corridor":len(outside_points()),
            "nominal_planter_height":TOP-Z0}
