"""Miaoyuan 069: the observed curved flowerbed and upright jagged garden rock."""
import math,random,bpy,bmesh
from mathutils import Vector
from refine_miaoyuan_platform067 import ccw,mat,solid_batch
from refine_miaoyuan_platform068 import bvh,_mesh_check

COL='淼园 · 069曲缘花坛景石'
SOIL='淼园069 · 抬高种植土'
WALL='淼园069 · 圆弧灰石花坛壁'
COPING='淼园069 · 浅灰石压顶'
PATH='淼园069 · 实见近侧弧形铺路'
ROCK='淼园069 · 多尖峰不规则黄褐景石'
PLANTS='淼园069 · 近侧低花灌木与花朵'
STATION=(383.13468072,259.34026735)
A=math.radians(-126.61);SCALE=.88
# Ground-circle fit to the visible low stone wall in 069 f/l; 070 b/l
# far view corroborates the far continuation. Position is approximate.
CLOCAL=(-4.3358*SCALE,8.2943*SCALE)
R=5.24
# 1.7 m placement trim keeps non-surveyed existing trees rather than moving them.
TRIM=(1.35,-1.0)

def world(p):
    x,y=p;c,s=math.cos(A),math.sin(A)
    return STATION[0]+TRIM[0]+c*x-s*y,STATION[1]+TRIM[1]+s*x+c*y

def circ(t,r):return world((CLOCAL[0]+r*math.cos(t),CLOCAL[1]+r*math.sin(t)))

def annulus(c,name,inner,outer,z0,z1,m,n=100):
    # Closed hollow solid with actual annular top and bottom, no fill mesh.
    vs=[(*circ(math.tau*i/n,r),z) for z in (z0,z1) for r in (outer,inner) for i in range(n)]
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend([(i,j,j+2*n,i+2*n),(i+n,i+3*n,j+3*n,j+n),(i+2*n,j+2*n,j+3*n,i+3*n),(i,i+n,j+n,j)])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
    o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.data.materials.append(m)
    return o

def near_arc():
    # Visible only on the camera side; avoids extrapolating unseen connectors.
    ts=[math.radians(-139+i*143/72) for i in range(73)]
    return ccw([circ(t,R+.01) for t in ts]+[circ(t,R+1.30) for t in reversed(ts)])

def rock_cluster(c):
    # Irregular upright pale yellow/ochre rock silhouette: 3.0 m approximate
    # relief from the bed, broad base, tall peak offset left, shorter flanks.
    rng=random.Random(69)
    # local rock offset towards panorama-facing side from fitted planter center.
    CX,CY=CLOCAL[0]+.38,CLOCAL[1]-1.04
    rockparts=[(-.53,.03,.64,.50,2.65),(.08,.04,.58,.56,2.95),(.73,.17,.50,.45,2.22),
               (-.95,-.29,.44,.43,1.42),(.43,-.48,.57,.45,1.58),(.98,-.33,.32,.37,1.18),
               (-.16,.57,.52,.48,2.16),(-.73,.40,.43,.42,1.84)]
    colors=[(.48,.38,.22),(.55,.45,.29),(.64,.55,.39),(.42,.35,.25),(.57,.51,.37)]
    mats=[mat('淼园069 · 景石色层 '+str(i),v) for i,v in enumerate(colors)]
    vs=[];fs=[];mis=[]
    for dx,dy,rx,ry,h in rockparts:
        k=len(vs);n=8
        # Fixed angular topology with narrowing and off-axis drift per band.
        jitter=[rng.uniform(.81,1.16) for _ in range(n)]
        yaw=rng.uniform(-.36,.36)
        for lev,sx,sy,ux,uy in [(0,.85,.88,0,0),(.26,1.08,1.06,-.04,.03),(.58,.84,.86,.08,-.07),(.84,.57,.61,-.09,.04)]:
            for i in range(n):
                t=math.tau*i/n+yaw
                z=.29+h*lev+(rng.uniform(-.06,.06)*h if lev else 0.)
                X,Y=world((CX+dx+ux+rx*sx*jitter[i]*math.cos(t),CY+dy+uy+ry*sy*jitter[i]*math.sin(t)))
                vs.append((X,Y,z))
        X,Y=world((CX+dx+rng.uniform(-.14,.14),CY+dy+rng.uniform(-.1,.1)))
        vs.append((X,Y,.29+h))
        fs.append(tuple(k+i for i in reversed(range(n))));mis.append(3)
        for row in range(3):
            for i in range(n):
                j=(i+1)%n;a=k+row*n+i;b=k+row*n+j;d=k+(row+1)*n+i;e=k+(row+1)*n+j
                fs.extend([(a,b,e),(a,e,d)]);mis.extend([rng.randrange(len(mats)),rng.randrange(len(mats))])
        for i in range(n):fs.append((k+3*n+i,k+3*n+(i+1)%n,k+4*n));mis.append(rng.randrange(len(mats)))
    mesh=bpy.data.meshes.new(ROCK);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(ROCK,mesh);c.objects.link(o)
    for m in mats:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,mis):p.material_index=i
    return o

def planted_near(c):
    # Only indicate visible near-side rose-like low shrub layer; no claim of
    # exact plant counts or species. Compact editable foliage/flowers mesh.
    rng=random.Random(69);vs=[];fs=[];mis=[]
    mats=[mat('淼园069 · 花叶绿',(.12,.28,.065)),mat('淼园069 · 粉花',(.74,.18,.30)),mat('淼园069 · 红花',(.55,.055,.095))]
    def leaf(x,y,z,r,angle,kind):
        k=len(vs);co,si=math.cos(angle),math.sin(angle)
        for a,b,d in [(0,-.25,0),(1,0,.12),(0,.25,0),(-.55,0,.05)]:
            vs.append((x+r*(a*co-b*si),y+r*(a*si+b*co),z+r*d))
        fs.append((k,k+1,k+2,k+3));mis.append(kind)
    for n,i in enumerate(range(74)):
        t=math.radians(-147+155*rng.random());r=1.85+(R-.43-1.85)*rng.random();x,y=circ(t,r)
        h=rng.uniform(.23,.48)
        for j in range(8):
            angle=rng.uniform(0,math.tau);leaf(x+rng.uniform(-.16,.16),y+rng.uniform(-.16,.16),.29+h*rng.uniform(.4,1),rng.uniform(.065,.14),angle,0)
        if n%3==0:
            for j in range(5):leaf(x,y,.29+h,.065,j*math.tau/5,1+n%2)
    mesh=bpy.data.meshes.new(PLANTS);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(PLANTS,mesh);c.objects.link(o)
    for m in mats:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,mis):p.material_index=i
    return o

def apply_miaoyuan_rock069(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get('花园 · 原边界草皮')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['定位']='校方069近景f/l+070独立远景b/l，七锚仿射；拟合低石坛圆弧，非测绘。'
    c['边界']='可见低石花坛、黄褐尖峰景石、近侧弧道和低花层；不延展未知路径、不指认矿种。'
    solid_batch(c,SOIL,[ccw([circ(i*math.tau/100,R-.24) for i in range(100)])],.01,.29,mat('淼园069 · 种植土',(.24,.19,.09)))
    annulus(c,WALL,R-.24,R-.035,.02,.38,mat('淼园069 · 竖立石板墙',(.40,.39,.36)))
    annulus(c,COPING,R-.29,R+.015,.38,.435,mat('淼园069 · 浅灰压顶',(.66,.64,.59)))
    solid_batch(c,PATH,[near_arc()],.015,.072,mat('淼园069 · 灰石砖路',(.51,.50,.47),True))
    rock_cluster(c);planted_near(c)
    return c

def check_miaoyuan_rock069(scene,layers=None):
    c=bpy.data.collections[COL];assert len(c.objects)==6
    bpy.context.view_layer.update()
    for n in (SOIL,WALL,COPING,PATH,ROCK):_mesh_check(c.objects[n])
    garden=bvh(scene.objects['花园 · 原边界草皮']);cop=bvh(c.objects[COPING]);soil=bvh(c.objects[SOIL]);path=bvh(c.objects[PATH]);rock=bvh(c.objects[ROCK])
    def ray(t,p,h=4.5):return t.ray_cast(Vector((*p,h)),Vector((0,0,-1)),h+.1)[0]
    n=0
    for i in range(24):
        t=i*math.tau/24
        q=circ(t,R-.1);p=ray(cop,q);assert p is not None and abs(p.z-.435)<1e-5
        assert ray(garden,q) is not None
        q=circ(t,R-.45);p=ray(soil,q);assert p is not None and abs(p.z-.29)<1e-5
        n+=1
    for i in range(16):
        q=circ(math.radians(-135+i*135/16),R+.6);p=ray(path,q);assert p is not None and abs(p.z-.072)<1e-5
    # Existing synthetic trunks must remain clear of the visible structures.
    near=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('树干 ') or o.hide_render:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
        if max(x)<380 or min(x)>405 or max(y)<246 or min(y)>269:continue
        near.append(o.name);t=bvh(o)
        for h in (cop,soil,path,rock):
            assert not h.overlap(t),('tree collision',o.name)
            assert ray(h,((min(x)+max(x))/2,(min(y)+max(y))/2)) is None,('tree footprint',o.name)
    return {'editable_meshes':6,'radius_m_estimate':R,'circumference_probes':n,'path_probes':16,'existing_trunks_checked':len(near)}
