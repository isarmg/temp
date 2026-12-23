"""Gym east parking apron: native slab, existing service lane, local trees."""
import math
import random
import bpy
from mathutils import Vector
from build_east_gate import Batches

COL='体育馆东侧 · 实景停车铺面'
SLAB='体育馆东侧 · 带三个真实树穴的铺面基层'
SKIN='体育馆东侧 · 灰色错缝长石板'
LINE='体育馆东侧 · 两条黄色通行边线'
SOIL='体育馆东侧 · 树穴土面'
CURB='体育馆东侧 · 树穴浅灰石缘'
GRATE='体育馆东侧 · 树穴木条网格'
TRUNK='体育馆东侧 · 三株幼树枝干'
FOL='体育馆东侧 · 三株幼树叶团'
BED='体育馆东侧 · 北门阶外绿篱植床'
HEDGE='体育馆东侧 · 北侧局部绿篱'
OLD='service · w658100016'
Y0,Y1=60.0,97.80
PATCH_Y0,PATCH_Y1=63.6,94.4
PITS=(66.8,76.3,85.7)
PIT_U=-3.02
HALF=.75
Z=.065
SOURCE='校方112/6664806 f,l,r；独立115/6664803 f,r；Esri原生多版本；仅体育馆东侧可证区，非测绘。'

def center(y):
    # Model original service alignment extracted from actual world crosscuts,
    # not a field measurement; retain the same lane center and improve surface.
    return 28.63248-.06504646*(y-60.)
def east_wall(y):
    return 19.787-(2.022/57.956)*(y-46.861)
def left(y):return east_wall(y)+1.31-center(y)
def right(y):return 37.05-center(y)
def world(u,y,z):return (center(y)+u,y,z)
def h(y):
    # The hard surface meets the pre-existing .05m asphalt at both short
    # unknown ends; no vertical lip across the whole access.
    return .052+(Z-.052)*min(1.,(y-Y0)/.55,(Y1-y)/.55)

def mat(name,rgb):
    name='体育馆东侧 · '+name
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.86
    return m

def mesh(col,name,vs,fs,mats,indices=None):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();assert not me.validate(verbose=False),name
    ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob['来源']=SOURCE
    for m in mats:me.materials.append(m)
    if indices is not None:
        for f,i in zip(me.polygons,indices):f.material_index=i
    return ob

def box(batch,name,m,u0,u1,y0,y1,z0,z1):
    batch.surf(name,m,[world(u,y,z) for z in (z0,z1) for u,y in ((u0,y0),(u1,y0),(u1,y1),(u0,y1))],
        ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def rows(step):
    return sorted(set([Y0,Y1,Y0+.55,Y1-.55]+[Y0+step*i for i in range(1,math.ceil((Y1-Y0)/step)) if Y0+step*i<Y1]+[y+d for y in PITS for d in (-HALF,HALF)]))

def in_pit(u,y):
    return abs(u-PIT_U)<HALF-.00001 and any(abs(y-p)<HALF-.00001 for p in PITS)

def slab(col,m):
    ys=rows(.65);nb=4
    def bands(y):return (left(y),PIT_U-HALF,PIT_U+HALF,right(y))
    # One continuous closed solid with three square through-holes. No soil-
    # filled tree cylinder is drawn on the top as a disconnected fake pit.
    vs=[];fs=[];lookup={};active=set()
    for j in range(len(ys)-1):
        a,b=ys[j:j+2]
        for i in range(nb-1):
            u=(bands((a+b)/2)[i]+bands((a+b)/2)[i+1])/2
            if not in_pit(u,(a+b)/2):active.add((i,j))
    def v(i,j,k):
        key=i,j,k
        if key not in lookup:
            lookup[key]=len(vs);y=ys[j];vs.append(world(bands(y)[i],y,max(.0508,h(y)-.005) if k else -.022))
        return lookup[key]
    for i,j in sorted(active):
        a,b,c,d=(v(i,j,1),v(i+1,j,1),v(i+1,j+1,1),v(i,j+1,1))
        A,B,C,D=(v(i,j,0),v(i+1,j,0),v(i+1,j+1,0),v(i,j+1,0))
        fs.extend(((a,b,c,d),(D,C,B,A)))
        for ni,nj,face in ((i,j-1,(A,B,b,a)),(i+1,j,(B,C,c,b)),
                           (i,j+1,(C,D,d,c)),(i-1,j,(D,A,a,d))):
            if (ni,nj) not in active:fs.append(face)
    return mesh(col,SLAB,vs,fs,[m])

def old_bounds(scene,y):
    vs=[scene.objects[OLD].matrix_world@v.co for v in scene.objects[OLD].data.vertices]
    s=[]
    for p in scene.objects[OLD].data.polygons:
        q=[vs[i] for i in p.vertices]
        for a,b in zip(q,q[1:]+q[:1]):
            if min(a.y,b.y)<=y<max(a.y,b.y):s.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    assert s
    return min(s),max(s)

def skin(col):
    shades=[mat('暖灰长石板 '+str(i),tuple(k*x for x in (.53,.52,.50))) for i,k in enumerate((.90,.95,1.0,1.03,1.07))]
    dark=mat('横向深灰石带',(.40,.39,.37))
    vs=[];fs=[];ids=[];ys=rows(.34)
    for j,(a,b) in enumerate(zip(ys,ys[1:])):
        a+=.0025;b-=.0025
        if b-a<.014:continue
        u0=max(left(a),left(b));u1=min(right(a),right(b))
        ranges=[(u0,u1)]
        if any(abs((a+b)/2-p)<HALF for p in PITS):
            ranges=[(u0,PIT_U-HALF),(PIT_U+HALF,u1)]
        for lo,hi in ranges:
            for i in range(-30,30):
                l=max(lo,(i+.5*(j%2))*.64+.003);r=min(hi,(i+1+.5*(j%2))*.64-.003)
                if r-l<.025:continue
                k=len(vs);vs.extend((world(l,a,h(a)),world(r,a,h(a)),world(r,b,h(b)),world(l,b,h(b))))
                fs.append((k,k+1,k+2,k+3))
                ids.append(5 if 70.0<(a+b)/2<70.4 else (i*7+j*13)%5)
    return mesh(col,SKIN,vs,fs,shades+[dark],ids)

def lines(col):
    vs=[];fs=[]
    for u in (-2.10,2.10):
        for i in range(math.ceil((PATCH_Y1-PATCH_Y0)/.5)):
            a=PATCH_Y0+i*.5;b=min(PATCH_Y1,a+.5)
            k=len(vs);vs.extend((world(u-.06,a,h(a)+.002),world(u+.06,a,h(a)+.002),world(u+.06,b,h(b)+.002),world(u-.06,b,h(b)+.002)))
            fs.append((k,k+1,k+2,k+3))
    return mesh(col,LINE,vs,fs,[mat('实景黄色边线',(.81,.53,.048))])

def pits_and_trees(col):
    batch=Batches(col);rng=random.Random(658100016)
    soil=mat('透气树穴砂土',(.22,.165,.105));stone=mat('树穴浅灰石边',(.58,.55,.50));wood=mat('树池浅褐编列木条',(.31,.258,.177))
    bark=mat('淡灰幼树树皮',(.42,.39,.32));leaf=mat('幼树自然深绿',(.081,.225,.044));newleaf=mat('幼树浅绿叶梢',(.19,.34,.058))
    for y in PITS:
        u=PIT_U;a,b=u-HALF,u+HALF;c,d=y-HALF,y+HALF
        box(batch,SOIL,soil,a,b,c,d,-.022,.022)
        for ua,ub,ya,yb in ((a,a+.095,c,d),(b-.095,b,c,d),(a+.095,b-.095,c,c+.095),(a+.095,b-.095,d-.095,d)):
            box(batch,CURB,stone,ua,ub,ya,yb,.018,.125)
        # A central uncovered opening for the trunk and lateral ventilation,
        # not a plate covering the soil. Each slat editable as native faces.
        for i in range(10):
            xa=a+.105+i*(1.29/10);xb=xa+.105
            if xa<u+.23 and xb>u-.23:
                for ya,yb in ((c+.11,y-.23),(y+.23,d-.11)):box(batch,GRATE,wood,xa,xb,ya,yb,.054,.078)
            else:box(batch,GRATE,wood,xa,xb,c+.11,d-.11,.054,.078)
        x,_,_=world(u,y,0);ht=rng.uniform(3.35,3.95)
        batch.tube(TRUNK,bark,(x,y,.022),(x+.045,y+.03,ht*.60),.12,.078,9)
        batch.tube(TRUNK,bark,(x+.045,y+.03,ht*.60),(x+.02,y,ht*.94),.078,.045,8)
        for k in range(7):
            a0=math.tau*k/7+rng.uniform(-.18,.18);reach=rng.uniform(.62,1.15)
            end=(x+math.cos(a0)*reach,y+math.sin(a0)*reach,ht*rng.uniform(.77,.99))
            batch.tube(TRUNK,bark,(x+.03,y+.02,ht*.51),end,.038,.013,6)
            for j in range(4):
                a1=a0+(j-1.5)*.3;rad=reach*rng.uniform(.57,1.16)
                cx=x+math.cos(a1)*rad;cy=y+math.sin(a1)*rad;cz=end[2]+rng.uniform(-.13,.34)
                batch.ellipsoid(FOL,leaf,cx,cy,cz,.47,.43,.35,7,4)
                batch.ellipsoid(FOL,newleaf,cx+rng.uniform(-.15,.15),cy+rng.uniform(-.15,.15),cz+.16,.34,.31,.25,7,4)
        batch.ellipsoid(FOL,leaf,x,y,ht,.65,.61,.43,8,5)
    # Actual 112/f shows a limited low green strip against the wall on the
    # north side of the east entrance. Preserve the two staircase treads.
    a,b=88.6,94.2
    u0=max(left(a),left(b))+.12;u1=u0+1.38
    box(batch,BED,soil,u0,u1,a,b,.052,.088)
    for i in range(19):
        y=a+(i+.5)*(b-a)/19
        for j in range(3):
            x,_,_=world(u0+.25+j*.42,y,0)
            batch.ellipsoid(HEDGE,leaf,x,y,.38,.28,.26,.29,7,4)
            batch.ellipsoid(HEDGE,newleaf,x,y,.56,.24,.22,.22,7,4)
    for o in batch.flush():o['来源']=SOURCE

def apply(scene):
    bpy.context.window.scene=scene
    assert not bpy.data.collections.get(COL)
    for y in (60.1,65.,70.,80.,90.,97.5):
        a,b=old_bounds(scene,y)
        assert abs((a+b)/2-center(y))<.0001 and 3.80<b-a<3.83,(y,a,b)
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    col['依据']=SOURCE;col['原服务路中心未迁移']=True;col['黄线估配间距 m']=4.20
    slab(col,mat('灰石板基层',(.45,.44,.42)));skin(col);lines(col);pits_and_trees(col)
    return col

def check(scene):
    import bmesh
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    col=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    expected={SLAB,SKIN,LINE,SOIL,CURB,GRATE,TRUNK,FOL,BED,HEDGE}
    # Batches emits a separate object per leaf/hedge material; suffixes are
    # legitimate and each object remains editable independently.
    assert {o.name.split('.')[0] for o in col.objects}==expected
    bm=bmesh.new();bm.from_mesh(col.objects[SLAB].data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    assert col.objects[SLAB].data.vertices and col.objects[SKIN].data.polygons
    def cast(u,y,z=1.):
        a=Vector(world(u,y,z));return scene.ray_cast(d,a,Vector((0,0,-1)),distance=2.)
    probes=0
    for y in (60.15,61.0,64.0,68.2,70.55,73.0,79.0,83.15,88.0,91.5,94.0,97.65):
        for u in (-1.85,-.8,0.,.85,1.85):
            hit,p,_,_,o,_=cast(u,y)
            assert hit and o.name in (SLAB,SKIN) and h(y)-.0052<=p.z<=h(y)+.0002,(u,y,p,o)
            probes+=1
    for y in PITS:
        # Real opening for soil/trunk, plus actual wooden grate and stone rim.
        for u,yy,z,n in ((PIT_U+.18,y+.13,.04,SOIL),(PIT_U-.43,y+.14,.10,GRATE),
                        (PIT_U+.70,y,.18,CURB)):
            hit,p,_,_,o,_=cast(u,yy,z)
            assert hit and o.name.startswith(n),(u,yy,p,o)
            probes+=1
    # Old center and its source object remain available; no new mesh enters
    # the existing east grass or the protected 97.95+ Leiyuan walkway.
    for y in (63.0,67.0,73.0,82.0,90.0,95.0):
        assert abs((sum(old_bounds(scene,y))/2)-center(y))<.0001
        hit,p,_,_,o,_=scene.ray_cast(d,Vector((38.1,y,.15)),Vector((0,0,-1)),distance=.3)
        assert hit and not o.name.startswith('体育馆东侧 · '),(y,p,o)
    for y in (98.4,100.2,104.0):
        hit,p,_,_,o,_=scene.ray_cast(d,Vector((27.2,y,.25)),Vector((0,0,-1)),distance=.4)
        assert hit and not o.name.startswith('体育馆东侧 · '),(y,p,o)
    return {'editable_objects':len(col.objects),'successful_lane_pit_probes':probes,'yellow_line_spacing_m':4.2,'old_service_center_preserved':True}
