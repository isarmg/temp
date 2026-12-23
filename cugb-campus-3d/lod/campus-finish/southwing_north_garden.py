"""Retain archived B104 source footprint but replace its unsupported building mass with the documented North Garden."""
import math, random, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_blender import in_ring
from build_east_gate import Batches, noise_mat

GROUP="南翼楼北侧 · 实证开放绿地"
OLD="B104 · 未标名建筑 · w1213749875"
SOURCE="https://www.cugb.edu.cn/xynews/45983.jhtml"
# Local-world coordinates derived from four traced OSM vertices and native
# z19 comparison; not survey coordinates. The northern 3–4 m are left alone
# because of existing gate-side vegetation and edging.
RING=((479.35,-20.10),(490.0,-20.34),(503.25,-19.98),(518.22,-20.18),(518.62,-31.90),(518.82,-40.4),(518.55,-49.50),(506.6,-49.12),(495.0,-49.15),(479.50,-48.92),(479.13,-36.1))
PATH=((493.42,-20.75),(494.10,-25.40),(493.02,-29.20),(491.04,-32.55),(489.90,-35.34),(489.75,-37.3))
# Central open/drier patch visible in the aerial images; no surveyed borders.
SOIL=((490.8,-30.45),(496.25,-28.65),(499.1,-33.5),(501.05,-39.8),(499.2,-45.4),(491.8,-44.25),(487.7,-40.4),(487.9,-35.4))
WIDTH=2.22
# Eight young ornamental tree sites are a representative layout derived from
# crowns/spacing in the open area. The report identifies the species and the
# historical quantity only; no individual is claimed to survive or be located exactly.
YOUNG=((508.15,-25.33),(513.19,-25.82),(506.96,-32.16),(513.35,-34.95),
       (504.85,-38.54),(513.54,-40.88),(505.26,-44.70),(513.26,-46.58))
MATURE=((482.80,-24.90,6.7),(483.05,-33.10,7.3),(486.20,-42.22,6.1),(496.05,-46.10,5.6))
TOP=.032
def root(scene):
    ob,=[o for o in scene.objects if o.get("档案编号")=="B104" and o.get("地图ID")=="w1213749875"]
    return ob
def strip():
    left=[];right=[]
    for i,p in enumerate(PATH):
        a=Vector(PATH[max(i-1,0)]); b=Vector(PATH[min(i+1,len(PATH)-1)])
        d=(b-a).normalized(); n=Vector((-d.y,d.x))
        # Rounded/soft visual ending in the garden, not a claim of additional paths.
        u=WIDTH/2 * (.43 if i==len(PATH)-1 else 1.)
        left.append(tuple(Vector(p)+u*n));right.append(tuple(Vector(p)-u*n))
    return left+right[::-1]
def slab(g,name,mat,ring,z0,z1):
    ring=list(ring)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ring,ring[1:]+ring[:1]))<0:ring.reverse()
    n=len(ring)
    g.surf(name,mat,[(x,y,z) for z in (z0,z1) for x,y in ring],
        [tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def _distance(p,ring):
    q=Vector(p)
    return min((q-(Vector(a)+max(0,min(1,(q-Vector(a)).dot(Vector(b)-Vector(a))/(Vector(b)-Vector(a)).length_squared))*(Vector(b)-Vector(a)))).length for a,b in zip(ring,ring[1:]+ring[:1]))
def tree(g,x,y,h,index,kind,bark,leaves):
    rng=random.Random(10431+index*319)
    p=Vector((x,y,TOP-.015)); q=p+Vector((rng.uniform(-.13,.13),rng.uniform(-.10,.10),h*.43))
    stemr=.075 if kind=="玉兰" else .20
    g.tube(f"北绿地 · {kind}{index:02d} 主干",bark,p,q,stemr,stemr*.62,10)
    for j in range(7 if kind=="玉兰" else 10):
        a=rng.uniform(-.22,.22)+j*math.tau/(7 if kind=="玉兰" else 10)
        r=h*rng.uniform(.16,.25); z=h*rng.uniform(.65,.88)
        e=p+Vector((math.cos(a)*r,math.sin(a)*r,z))
        k=q.lerp(e,.47)+Vector((0,0,.17))
        g.tube(f"北绿地 · {kind}{index:02d} 主干",bark,q,k,stemr*.42,stemr*.24,7)
        g.tube(f"北绿地 · {kind}{index:02d} 主干",bark,k,e,stemr*.25,stemr*.08,6)
        for m in range(3):
            aa=a+(m-1)*.7; e2=e+Vector((math.cos(aa)*h*.09,math.sin(aa)*h*.09,h*rng.uniform(-.055,.10)))
            g.tube(f"北绿地 · {kind}{index:02d} 主干",bark,e,e2,stemr*.13,stemr*.035,5)
            for l in range(85 if kind=="玉兰" else 140):
                d=Vector((rng.gauss(0,h*.071),rng.gauss(0,h*.071),rng.gauss(0,h*.067)))
                a0=e2+d; theta=rng.random()*math.tau
                v=Vector((math.cos(theta),math.sin(theta),rng.uniform(-.38,.38))).normalized()*rng.uniform(.11,.22)*(1.10 if kind!="玉兰" else 1.)
                w=Vector((-v.y,v.x,rng.uniform(-.03,.03))).normalized()*v.length*.37
                mid=a0+v*.45+Vector((0,0,.014))
                # Real folded leaves (no opaque spheres); summer scene.
                g.surf(f"北绿地 · {kind}{index:02d} 夏叶",leaves[rng.randrange(2)],[a0,mid-w,a0+v,mid+w,mid+Vector((0,0,.018))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
def apply(scene,parent=None,layers=None):
    assert GROUP not in bpy.data.collections
    r=root(scene);assert r.type=="MESH" and len(r.children)==1
    v=scene.view_layers[0];v.update()
    for ob in (r,*r.children):
        assert not ob.hide_render
        ob.hide_render=True;ob.hide_viewport=True;ob.hide_set(True,view_layer=v)
    r["实景校正"]="原始OSM档案占位保留，2024校方北侧绿地植树与多期原生正射均不支持现有15.2m楼体；隐藏概念楼与窗。"
    r["当前形态"]="南翼楼北侧开放绿地（不计为可见实物楼栋）"
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c)
    c["证据"]=SOURCE+"；https://hqjt.cugb.edu.cn/c/2024-05-02/804781.shtml；z19 198506/7 431585/6 四期及当前图"
    c["范围"]="只修 B104原始错误占位范围内，留北侧旧绿岛、B033、原道路、树带与周边设施；位置及植被为示意估配。"
    g=Batches(c)
    turf=noise_mat("南翼楼北 · 草土混生","405032","8a9252",.93,.38,160,.004)
    soil=noise_mat("南翼楼北 · 可见疏草土面","6e674a","a89b74",.95,.75,160,.003)
    stone=noise_mat("南翼楼北 · 浅灰园路","7f7e72","b2ae98",.92,6.,140,.003)
    bark=noise_mat("南翼楼北 · 灰褐树干","4e4134","867566",.89,8,190,.003)
    leaf=[noise_mat("南翼楼北 · 夏叶 "+str(i),a,b,.75,9,140,.001) for i,(a,b) in enumerate((("3c6327","6b8c41"),("526b36","829d52")))]
    slab(g,"北绿地 · 开放草土",turf,RING,-.04,TOP)
    slab(g,"北绿地 · 中段疏草土面",soil,SOIL,TOP-.005,TOP+.003)
    slab(g,"北绿地 · 可辨浅色弯路",stone,strip(),TOP-.008,TOP+.026)
    # Low native blades on the open turf. Keep clear of the visibly drier
    # central patch, paved path, and stem bases; no invented flower beds.
    grass=[noise_mat("南翼楼北 · 短草叶 "+str(i),a,b,.87,8,140,.001) for i,(a,b) in enumerate((("4a6430","799449"),("607341","98a55d")))]
    rng=random.Random(1042024);count=0
    stems=list(YOUNG)+[(x,y) for x,y,h in MATURE];path_ring=strip()
    for j in range(4200):
        x=rng.uniform(479.65,518.2);y=rng.uniform(-49.10,-20.55)
        if not in_ring(x,y,RING) or in_ring(x,y,SOIL) or in_ring(x,y,path_ring):continue
        if _distance((x,y),RING)<.11 or _distance((x,y),path_ring)<.10 or min(math.hypot(x-a,y-b) for a,b in stems)<.28:continue
        count+=1
        for k in range(7):
            a=rng.random()*math.tau;dx,dy=math.cos(a),math.sin(a)
            p=Vector((x+dx*rng.uniform(0,.047),y+dy*rng.uniform(0,.047),TOP-.003))
            h=rng.uniform(.024,.076);w=rng.uniform(.003,.006)
            span=Vector((-dy*w,dx*w,0));q=p+Vector((dx*h*.36,dy*h*.36,h));mid=p.lerp(q,.55)+Vector((0,0,.009))
            g.surf("北绿地 · 接地短草",grass[k%2],[p-span,p+span,mid+span*.7,mid-span*.7,q],[(0,1,2,3),(3,2,4)])
    c["可编辑短草簇"]=count
    for i,(x,y) in enumerate(YOUNG,1):tree(g,x,y,3.3+(i%3)*.34,i,"玉兰",bark,leaf)
    for i,(x,y,h) in enumerate(MATURE,1):tree(g,x,y,h,i+8,"乔木",bark,leaf)
    obs=g.flush()
    for ob in obs:
        if '主干' in ob.name or '夏叶' in ob.name:
            for f in ob.data.polygons:f.use_smooth=True
    scene["B104实景校正"]="46个原范围档案保留；B104的概念建筑撤下，当前45个其余原建筑档案不受影响。"
    v.update()
    return c

def _bvh(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
def check(scene,layers=None):
    r=root(scene);v=scene.view_layers[0];v.update()
    assert r["当前形态"] and len(r.children)==1
    assert all(o.hide_viewport and o.hide_render and o.hide_get(view_layer=v) for o in (r,*r.children))
    c=bpy.data.collections[GROUP]
    assert c["可编辑短草簇"]>2500
    assert sum(len(o.data.polygons) for o in c.objects if "接地短草" in o.name)==14*c["可编辑短草簇"]
    assert len(c.objects)==41 and all(o.type=="MESH" and not o.hide_render and len(o.data.polygons)>0 for o in c.objects)
    for name in ("北绿地 · 开放草土","北绿地 · 中段疏草土面","北绿地 · 可辨浅色弯路"):
        bm=bmesh.new();bm.from_mesh(c.objects[name].data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,name
        bm.free()
    gr=_bvh(c.objects["北绿地 · 开放草土"]); path=_bvh(c.objects["北绿地 · 可辨浅色弯路"])
    def hit(b,p,z):
        q=b.ray_cast(Vector((*p,2)),(0,0,-1),3)[0]
        assert q is not None and abs(q.z-z)<.0001, (p,q,z)
    n=0
    for x in range(480,519,2):
        for y in range(-48,-20,2):
            if in_ring(x,y,RING):
                hit(gr,(x,y),TOP);n+=1
    for q in SOIL:
        assert in_ring(*q,RING)
    soil=_bvh(c.objects["北绿地 · 中段疏草土面"]);hit(soil,(495,-38),TOP+.003)
    m=0
    for a,b in zip(PATH,PATH[1:]):
        for i in range(10):
            p=Vector(a).lerp(Vector(b),(i+.5)/10);hit(path,tuple(p),TOP+.026);m+=1
    for x,y in list(YOUNG)+[(x,y) for x,y,h in MATURE]:
        assert in_ring(x,y,RING) and _distance((x,y),RING)>1.1
        assert not in_ring(x,y,strip()) and _distance((x,y),strip())>1.5
        hit(gr,(x,y),TOP)
    if layers is not None:
        for p in RING:
            assert in_ring(*p,layers["campus"][0])
        for ob in c.objects:
            if '草土' in ob.name or '弯路' in ob.name or '疏草' in ob.name:
                for vertex in ob.data.vertices:
                    p=ob.matrix_world@vertex.co
                    for row in layers["buildings"]+layers["road_surfaces"]:
                        if row["key"]=="w1213749875":continue
                        assert not in_ring(p.x,p.y,row["polygon"][0]),(ob.name,tuple(p),row["key"])
    return dict(archive_root_retained=1,unsupported_building_meshes_hidden=2,editable_garden_meshes=41,ground_probes=n,path_probes=m,young_stems=8,other_stems=4,grass_clumps=c["可编辑短草簇"])
