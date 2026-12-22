"""Jingyuan: aerial-registered near approach, twin stepping slabs, bamboo entrance.
Photos and orthophotos support a limited reconstruction, not a measured plan.
"""
from __future__ import annotations
import math,random
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
from leiyuan_north_walk import Pieces,obj,polygon_solid,paving
from refine_diagonal_grove import UP
from refine_jingyuan_sward import GROUP as SWARD,LIB,_roots
from refine_dongxu_sward import signed_clearance
from refine_east_tree_crowns import _instances

GROUP="晶园 · 竹径入口与坐凳"
MASK="cugb_jingyuan_walk_keep"
SOURCE="校方021/63820740 b,f,r；022/63820741 f,r,b,l；023/63820742 b；Wayback 34007、41468；2022校园景观命名"
SHIFT=Vector((-8.6,9.5,0.0))
OLD_BAMBOO=("晶园 · 分节细竹秆","晶园 · 细竹箨环","晶园 · 细竹侧枝","晶园 · 细竹折叶 0","晶园 · 细竹折叶 1")
# Visible outer line common to the two aerial images; the end at 023 is a pale square.
# The paths are fitted at original model scale, with tree-root clearance.
OUTER=((394.0,103.0),(393.9,98.3),(394.5,97.05),(397.55,92.1),(402.2,86.95),(403.65,85.0))
BRANCH=((394.5,97.05),(391.36,96.55))
WIDTH=1.12
ALCOVE=[(391.36,95.91),(391.36,97.58),(388.5,97.58),(388.5,95.91)]
PLAZA=[(402.72,84.72),(405.45,86.55),(408.0,83.10),(405.27,81.23)]
FENCES=(((391.48,97.66),(391.48,101.4)),((391.48,97.66),(388.46,97.66)),
        ((391.48,92.1),(391.48,95.84)),((391.48,95.84),(388.62,95.84)))
SOIL=[(386.05,75.0),(393.15,75.0),(393.15,92.0),(391.65,92.0),
      (391.65,101.5),(393.05,101.5),(393.05,107.5),(386.0,107.5)]
WEST_SOIL=[(375.4,91.8),(383.72,91.8),(383.65,102.4),(375.4,102.4)]
def ring_west(y):
    return 397.27801513671875+(396.7829895019531-397.27801513671875)*(y-64.93599700927734)/(102.24600219726562-64.93599700927734)
TURF=[(393.15,75.0),(ring_west(75),75),(ring_west(102.2),102.2),
      (393.05,102.2),(393.05,101.5),(391.65,101.5),(391.65,92.0),(393.15,92.0)]
NAMES={"soil":"晶园竹径 · 东侧竹林地表","west_soil":"晶园竹径 · 西侧竹林地表","turf":"晶园竹径 · 入口草地","tiles":"晶园竹径 · 双列灰石踏板",
       "plaza":"晶园竹径 · 小型灰石广场","alcove":"晶园竹径 · 座凳平台",
       "inner":"晶园竹径 · 林内灰砖近段","curb":"晶园竹径 · 木栅浅石基脚",
       "post":"晶园竹径 · 木栅立柱","rail":"晶园竹径 · 木栅双横档",
       "picket":"晶园竹径 · 尖头木栅","seat":"晶园竹径 · 木条座面","bench":"晶园竹径 · 石座支承"}

def distance_segment(p,a,b):
    p,a,b=map(Vector,(p,a,b));d=b-a
    t=max(0.,min(1.,(p-a).dot(d)/d.length_squared))
    return (p-a-t*d).length

def segments():
    return list(zip(OUTER,OUTER[1:]))+list(zip(BRANCH,BRANCH[1:]))
def outer_distance(x,y):
    return min(distance_segment((x,y),a,b) for a,b in segments())
def inner_polygon(scene):
    # Snap the southwest near-run to the existing mapped forest path's east edge.
    # The connector's unsurveyed centre and bend remain an approximation.
    o=scene.objects["林间小路"]
    coords=[o.matrix_world@v.co for v in o.data.vertices]
    # Find edge x at y using the real polygon, not a nominal centre.
    def edge(y):
        xs=[]
        for f in o.data.polygons:
            ps=[coords[j] for j in f.vertices]
            for a,b in zip(ps,ps[1:]+ps[:1]):
                if min(a.y,b.y)<=y<=max(a.y,b.y) and abs(a.y-b.y)>1e-5:
                    x=a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
                    if 380<x<390:xs.append(x)
        assert xs,y
        return max(xs)
    return [(388.5,96.94),(386.80,96.62),(edge(96.3),96.3),
            (edge(95.32),95.32),(387.0,95.71),(388.5,95.96)]
# Only grass on the existing east lawn is masked: the soil/alcove lie outside it.
def covered(x,y,margin=.10):
    return outer_distance(x,y)<WIDTH/2+margin or signed_clearance(x,y,PLAZA)>-margin

def mask_grass(scene):
    for o in bpy.data.collections[SWARD].objects:
        if "原地短草" not in o.name:continue
        assert MASK not in o.data.attributes
        flags=[not covered(*(o.matrix_world@v.co).xy) for v in o.data.vertices]
        a=o.data.attributes.new(MASK,"BOOLEAN","POINT");a.data.foreach_set("value",flags)
        g=o.modifiers[0].node_group
        instance,=[n for n in g.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"]
        assert not instance.inputs["Selection"].is_linked
        n=g.nodes.new("GeometryNodeInputNamedAttribute");n.data_type="BOOLEAN";n.inputs["Name"].default_value=MASK
        n.label="可辨踏板和广场退让";g.links.new(n.outputs["Attribute"],instance.inputs["Selection"])
        o["竹径保留短草"]=sum(flags)

def original_bases(scene):
    o=scene.objects[OLD_BAMBOO[0]]
    ps=[sum((v.co for v in o.data.vertices[i:i+7]),Vector())/7 for i in range(0,len(o.data.vertices),14)]
    return [o.matrix_world@q for q in ps if q.z<=.024]

def move_bamboo(scene):
    # Source 34007/41468 and the 022 interior view place this band west of the
    # grass border. Keep the complete prior plant geometry, material and density,
    # translate all five components together. No duplicate old plant strip.
    for n in OLD_BAMBOO:
        o=scene.objects[n];assert o.parent is None and o.location.length<1e-6,n
        o.location=SHIFT;o["晶园竹径校正位移"]=list(SHIFT)
    scene.view_layers[0].update()

def solids(c,key,part,material):
    o=obj(c,NAMES[key],part.v,part.f,material);o["依据"]=SOURCE
    return o

def add_bamboo(scene,c,inner):
    rng=random.Random(6664896);old=[q.xy for q in original_bases(scene)]
    sites=[];g=Batches(c);levels=[[],[]]
    forest_roots=[]
    stems=scene.objects["自然分枝树干"]
    q=[stems.matrix_world@v.co for v in stems.data.vertices]
    for i in range(0,len(q),16):
        pt=sum(q[i:i+8],Vector())/8
        if 374<pt.x<394 and 89<pt.y<104:
            forest_roots.append((pt.xy,max((a-pt).length for a in q[i:i+8])+.12))
    for o in scene.objects:
        if o.name.startswith("树干 ") and o.type=="MESH":
            pt=o.matrix_world@Vector((0,0,-1))
            if 374<pt.x<394 and 89<pt.y<104:forest_roots.append((pt.xy,.34))
    fol=bpy.data.materials["晶园 · 细竹 0"];joint=bpy.data.materials["晶园 · 竹节"]
    for xmin,xmax,ymin,ymax in ((386.35,391.24,92.25,95.48),(386.4,391.24,97.98,101.2),(375.75,383.35,92.12,102.0)):
        for i in range(15):
            for j in range(13):
                p=Vector((xmin+(xmax-xmin)*(i+.3+rng.uniform(-.18,.18))/15,
                          ymin+(ymax-ymin)*(j+.3+rng.uniform(-.18,.18))/13))
                x,y=p;q=Vector((x,y,.018))
                if rng.random()<.64:continue
                if max(signed_clearance(x,y,r) for r in (SOIL,WEST_SOIL))<.18 or max(signed_clearance(x,y,r) for r in (ALCOVE,inner))>-.38:continue
                if min(distance_segment(p,a,b) for line in FENCES for a,b in zip(line,line[1:]))<.19:continue
                if any((p-a).length<.19 for a in old+sites) or any((p-a).length<r for a,r in forest_roots):continue
                sites.append(p);length=rng.uniform(3.0,5.4);k=11;radius=rng.uniform(.017,.025)
                theta=rng.uniform(0,math.tau);lean=Vector((math.cos(theta),math.sin(theta),0))*rng.uniform(.05,.18)
                knots=[q+UP*(length*t/k)+lean*(t/k)**1.7 for t in range(k+1)]
                for h,(a,b) in enumerate(zip(knots,knots[1:])):
                    r0=radius*(1-.72*h/k);r1=radius*(1-.72*(h+1)/k)
                    g.tube("晶园竹径 · 细竹秆",fol,a,b,r0,r1,7)
                    g.tube("晶园竹径 · 竹节环",joint,b-UP*.013,b+UP*.004,r1*1.08,r1*1.08,7)
                    if b.z<2.3:continue
                    for sign in (-1,1):
                        yaw=theta+2.39996*h+sign*.52
                        tip=b+Vector((math.cos(yaw),math.sin(yaw),.27))*rng.uniform(.23,.38)
                        g.tube("晶园竹径 · 侧枝",fol,b,tip,.005,.002,5)
                        for z in range(3):
                            root=b.lerp(tip,.16+.31*z);scale=rng.uniform(.8,1.1)
                            levels[rng.randrange(2)].append((root,(scale,scale,scale),(0.,rng.uniform(-.30,.30),yaw+rng.uniform(-.45,.45))))
    g.flush()
    for j,pp in enumerate(levels):
        proto=bpy.data.collections[LIB].objects[f"晶园 · 披针竹叶 {j+1}"]
        _instances(f"晶园竹径 · 披针竹叶 {j}",pp,proto,c)
    c["新竹秆"]=len(sites);c["新竹叶簇"]=sum(map(len,levels));assert len(sites)>20,len(sites)

def build(scene,parent=None):
    assert GROUP not in bpy.data.collections
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c);c["依据"]=SOURCE
    c["范围"]="两期影像可辨的外侧踏板到小广场及两站全景所见竹林口、座凳与近段；视觉估配，非测量。"
    soil=noise_mat("晶园竹径 · 林下干叶土","554b36","98815b",.95,5,38,.006)
    tile=noise_mat("晶园竹径 · 灰色方踏板","787d77","adafa4",.87,3,85,.003)
    paving_mat=paving();paving_mat.name="晶园竹径 · 灰色错缝小砖"
    wood=noise_mat("晶园竹径 · 深棕木栅","3a271a","866442",.79,3,31,.003)
    seat_mat=noise_mat("晶园竹径 · 暖棕座板","794120","b67b3b",.58,3,45,.002)
    stone=noise_mat("晶园竹径 · 灰石基脚","8a8b7e","b7b6a6",.85,4,68,.003)
    polygon_solid(c,NAMES["soil"],SOIL,lambda x,y:.027,-.026,soil)
    polygon_solid(c,NAMES["west_soil"],WEST_SOIL,lambda x,y:.027,-.026,soil)
    polygon_solid(c,NAMES["turf"],TURF,lambda x,y:.024,-.026,bpy.data.materials["晶园 · 林下短草局部色差"])
    rng=random.Random(2186664897);grass=[[],[]]
    for i in range(28):
        for j in range(114):
            x=391.65+.20*(i+rng.random());y=75+.24*(j+rng.random())
            if signed_clearance(x,y,TURF)<.13 or covered(x,y,.16):continue
            scale=rng.uniform(.8,1.16);grass[rng.randrange(2)].append(((x,y,.024),(scale,scale,scale),(0.,0.,rng.uniform(0,math.tau))))
    for j,pp in enumerate(grass):
        proto=bpy.data.collections[LIB].objects[f"晶园 · 十四根弯草 {j+1}"]
        _instances(f"晶园竹径 · 衔接草簇 {j}",pp,proto,c)
    c["入口新草簇"]=sum(map(len,grass))
    polygon_solid(c,NAMES["alcove"],ALCOVE,lambda x,y:.056,.006,paving_mat)
    inner=inner_polygon(scene)
    def top(x,y):return .045+.011*min(1,max(0,(x-385.6)/2.9))
    polygon_solid(c,NAMES["inner"],inner,top,-.026,paving_mat)
    polygon_solid(c,NAMES["plaza"],PLAZA,lambda x,y:.057,.006,tile)
    # Cut each closed slab at turns rather than deleting whole blocks. Convex
    # clipping retains the visible zigzag joints and a 4 mm clearance, without
    # inventing a large triangular opening or stacking tiles on one another.
    slabs=Pieces();polys=[];sizes=[]
    def area(p):
        return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))/2
    def ccw(p):
        return p if area(p)>0 else p[::-1]
    def clean(p):
        r=[]
        for q in p:
            if not r or (Vector(q)-Vector(r[-1])).length>1e-5:r.append(q)
        if len(r)>1 and (Vector(r[0])-Vector(r[-1])).length<=1e-5:r.pop()
        # Remove near-collinear intermediate vertices.
        changed=True
        while changed and len(r)>3:
            changed=False
            for j in range(len(r)):
                x,y,z=map(Vector,(r[j-1],r[j],r[(j+1)%len(r)]))
                if abs((y-x).cross(z-y))<1e-7:
                    del r[j];changed=True;break
        return r
    def split(p,a,b):
        a,b=Vector(a),Vector(b);d=b-a;l=d.length
        def sd(q):return d.cross(Vector(q)-a)+.004*l
        ins=[];out=[]
        for q,r in zip(p,p[1:]+p[:1]):
            dq,dr=sd(q),sd(r)
            (ins if dq>=0 else out).append(q)
            if (dq>=0)!=(dr>=0):
                v=tuple(Vector(q).lerp(Vector(r),dq/(dq-dr)));ins.append(v);out.append(v)
        return clean(ins),clean(out)
    def subtract(p,clip):
        # Reject disjoint bounding boxes first, and avoid unnecessary splits.
        if any(max(a[i] for a in p)<min(b[i] for b in clip)-.004 or
                   max(b[i] for b in clip)<min(a[i] for a in p)-.004 for i in (0,1)):return [p]
        inside=ccw(p);fragments=[];clip=ccw(clip)
        for a,b in zip(clip,clip[1:]+clip[:1]):
            if len(inside)<3:break
            inside,outside=split(inside,a,b)
            if len(outside)>=3 and abs(area(outside))>1e-6:fragments.append(ccw(outside))
        return fragments
    def add_slab(p):
        p=ccw(clean(p));n=len(p)
        if n<3 or area(p)<.018:return
        verts=[(*q,z) for z in (.003,.057) for q in p]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        slabs.add(verts,faces);polys.append(p);sizes.append(n)
    for a,b in segments():
        a,b=Vector(a),Vector(b);d=(b-a).normalized();n=Vector((-d.y,d.x));length=(b-a).length
        count=max(1,round(length/.54));step=length/count
        for i in range(count):
            f=a+d*(i*step+.013);g=a+d*((i+1)*step-.013)
            for off in (-.28,.28):
                u=f+n*off;v=g+n*off;w=n*.265
                fragments=[ccw([tuple(u-w),tuple(v-w),tuple(v+w),tuple(u+w)])]
                for collider in [PLAZA,ALCOVE]+polys:
                    fragments=[q for part in fragments for q in subtract(part,collider) if abs(area(q))>.018]
                    if not fragments:break
                for part in fragments:add_slab(part)
    tile_object=solids(c,"tiles",slabs,tile);tile_object["踏板截面顶点数组"]=sizes
    curb=Pieces();post=Pieces();rail=Pieces();picket=Pieces();pointcount=0;ends=set()
    for line in FENCES:
        for a,b in zip(line,line[1:]):
            a,b=Vector(a),Vector(b);d=(b-a).normalized();dist=(b-a).length
            curb.bar(a,b,.135,.015,.091)
            for z in (.26,.55):rail.bar(a,b,.047,z,z+.045)
            for p in (a,b):
                pos=tuple(round(v,5) for v in p)
                if pos not in ends:post.bar(p-d*.047,p+d*.047,.094,.05,.86);ends.add(pos)
            n=max(1,math.floor(dist/.112))
            for j in range(1,n):picket.picket(a+d*(dist*j/n),d,.088,.71);pointcount+=1
    for k,part in (("curb",curb),("post",post),("rail",rail),("picket",picket)):
        solids(c,k,part,stone if k=="curb" else wood)
    # One backless timber seat on two continuous grey stone end supports.
    seat=Pieces();bench=Pieces()
    for y in (97.03,97.14,97.25,97.36):seat.bar((389.05,y),(390.73,y),.092,.47,.509)
    for x in (389.04,390.74):
        yz=[(96.93,.055),(97.45,.055),(97.45,.39),(97.39,.466),(96.98,.466),(96.93,.38)]
        vs=[(x+dx,y,z) for dx in (-.095,.095) for y,z in yz];n=len(yz)
        bench.add(vs,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    solids(c,"seat",seat,seat_mat);solids(c,"bench",bench,stone)
    c["踏板块"]=len(polys);c["木栅立条"]=pointcount
    mask_grass(scene);move_bamboo(scene);add_bamboo(scene,c,inner)
    scene.view_layers[0].update();return c

def verify(scene):
    c=bpy.data.collections[GROUP];assert len(c.objects)==len(NAMES)+7==20
    roots=_roots(scene);objects=[scene.objects[n] for n in NAMES.values()]
    for o in objects:
        assert o in c.objects.values() and not o.hide_render
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    deps=scene.view_layers[0].depsgraph
    # Physical tile objects are closed, every individual slab present and reachable.
    til=scene.objects[NAMES["tiles"]];t=BVHTree.FromObject(til,deps);tiles=0
    i=0
    for n in til["踏板截面顶点数组"]:
        q=sum((v.co for v in til.data.vertices[i:i+2*n]),Vector())/(2*n)
        h=t.ray_cast(q+UP,-UP,2)[0];assert h and abs(h.z-.057)<1e-5;tiles+=1;i+=2*n
    assert i==len(til.data.vertices)
    assert tiles==c["踏板块"] and tiles>60
    plaza=BVHTree.FromObject(scene.objects[NAMES["plaza"]],deps)
    platform=BVHTree.FromObject(scene.objects[NAMES["alcove"]],deps)
    slabs=[t,plaza,platform];gap=0.;checks=0
    for a,b in segments():
        for j in range(61):
            p=Vector(a).lerp(Vector(b),j/60)
            d=min(tree.find_nearest(Vector((p.x,p.y,.057)))[3] for tree in slabs)
            gap=max(gap,d);assert d<.04,(p,d);checks+=1
    plaza_hits=0
    for ix in range(13):
        for iy in range(14):
            x=402.7+ix*.45;y=81.1+iy*.4
            if signed_clearance(x,y,PLAZA)<.06:continue
            h=plaza.ray_cast(Vector((x,y,1)),-UP,2)[0];assert h and abs(h.z-.057)<1e-5
            plaza_hits+=1
    assert plaza_hits>55
    # None of the new hardscape pieces (except the proved seam) crosses the two
    # existing roads or the forest path. Soil beds may sit below the pavement.
    for name in ("林间小路","residential · w437731458","东门斜路 · 连续车步共享灰面"):
        road=BVHTree.FromObject(scene.objects[name],deps)
        for k in ("soil","west_soil","turf","tiles","plaza","alcove","curb","post","rail","picket","seat","bench"):
            assert not road.overlap(BVHTree.FromObject(scene.objects[NAMES[k]],deps)),(name,k)
    # Check the actual structural paths do not overlap old tree roots or the existing roads.
    for x,y,r in roots:
        assert outer_distance(x,y)>r+WIDTH/2+.015,(x,y,r)
        assert signed_clearance(x,y,PLAZA)<-r-.02,(x,y,r)
    inner=inner_polygon(scene)
    bv=BVHTree.FromObject(scene.objects[NAMES["inner"]],deps)
    oldpath=BVHTree.FromObject(scene.objects["林间小路"],deps)
    for i in range(1,10):
        q=Vector(inner[2]).lerp(Vector(inner[3]),i/10)
        # Edge from the old mesh at both ends: tangent, with a sub-mm probe to each side.
        for b,dx in [(oldpath,-.003),(bv,.003)]:
            h=b.ray_cast(Vector((q.x+dx,q.y,1)),-UP,2)[0];assert h is not None,(q,dx)
    # Seat and fence, walkable gap, and original stem translation.
    seat=BVHTree.FromObject(scene.objects[NAMES["seat"]],deps)
    for x in (389.18,389.8,390.43):
        for y in (97.03,97.14,97.25,97.36):
            h=seat.ray_cast(Vector((x,y,2)),-UP,2)[0];assert h and abs(h.z-.509)<1e-5
    fence=[BVHTree.FromObject(scene.objects[NAMES[k]],deps) for k in ("post","picket","rail","curb")]
    for x in (391.40,391.48,391.56):
        for y in (96.04,96.29,96.54,96.79,97.04):
            assert not any(b.ray_cast(Vector((x,y,1.3)),-UP,1.25)[0] for b in fence),(x,y)
    for name in OLD_BAMBOO:
        assert (scene.objects[name].location-SHIFT).length<1e-5
    old=original_bases(scene);soil=BVHTree.FromObject(scene.objects[NAMES["soil"]],deps)
    west_soil=BVHTree.FromObject(scene.objects[NAMES["west_soil"]],deps)
    for q in old:
        assert signed_clearance(q.x,q.y,SOIL)>.10,q
        assert max(signed_clearance(q.x,q.y,p) for p in (inner,ALCOVE))<-.03,q
        h=soil.ray_cast(q+UP*.2,-UP,.3)[0];assert h and h.z>q.z
    stalk=scene.objects["晶园竹径 · 细竹秆"]
    bases=[q for i in range(0,len(stalk.data.vertices),14)
           if (q:=sum((v.co for v in stalk.data.vertices[i:i+7]),Vector())/7).z<.027]
    assert len(bases)==c["新竹秆"] and len(bases)>20
    for q in bases:
        assert max(signed_clearance(q.x,q.y,p) for p in (SOIL,WEST_SOIL))>.15
        assert max(signed_clearance(q.x,q.y,p) for p in (ALCOVE,inner))<-.35
        assert min((q.xy-v.xy).length for v in old)>.18
        h=(soil if signed_clearance(q.x,q.y,SOIL)>0 else west_soil).ray_cast(q+UP*.2,-UP,.3)[0];assert h and h.z>q.z
    sprays=[o for o in c.objects if o.modifiers and "披针竹叶" in o.name]
    assert len(sprays)==2 and sum(len(o.data.vertices) for o in sprays)==c["新竹叶簇"]
    actually=sum(1 for i in deps.object_instances if i.is_instance and i.parent and i.parent.original.name in {o.name for o in sprays})
    assert actually==c["新竹叶簇"]
    grass=[o for o in c.objects if o.modifiers and "衔接草簇" in o.name]
    assert len(grass)==2 and sum(len(o.data.vertices) for o in grass)==c["入口新草簇"]
    grass_actual=sum(1 for i in deps.object_instances if i.is_instance and i.parent and i.parent.original.name in {o.name for o in grass})
    assert grass_actual==c["入口新草簇"]
    for o in grass:
        for v in o.data.vertices:
            assert signed_clearance(v.co.x,v.co.y,TURF)>.12 and not covered(v.co.x,v.co.y,.15)
    kept=0
    for o in bpy.data.collections[SWARD].objects:
        if "原地短草" not in o.name:continue
        a=o.data.attributes[MASK].data;assert len(a)==len(o.data.vertices)
        for v,k in zip(o.data.vertices,a):
            expected=not covered(*(o.matrix_world@v.co).xy)
            assert k.value==expected;kept+=int(k.value)
    return {"meshes":len(c.objects),"slabs":tiles,"pickets":c["木栅立条"],"old_bamboo_bases":len(old),"new_bamboo_bases":len(bases),"new_bamboo_sprays":actually,"remaining_grass_clumps":kept,"new_grass_clumps":grass_actual,"seat_rays":12,"open_entrance":15,"forest_path_seams":18,"centerline_checks":checks,"max_centerline_gap_m":round(gap,4),"plaza_rays":plaza_hits}
