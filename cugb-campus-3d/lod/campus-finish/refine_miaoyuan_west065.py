"""West entrance at panorama 065: uninscribed split boulder and observed wet rill."""
import math,random,bpy
from mathutils import Vector
from refine_miaoyuan_platform067 import ccw,mat,solid_batch
from refine_miaoyuan_platform068 import bvh,_mesh_check

COL='淼园 · 西口065景石与实见水渠'
ROCK='淼园065 · 无题字黄褐劈片景石'
BED='淼园065 · 可见弯段深色渠底'
COPING='淼园065 · 水渠两侧石压边'
WATER='淼园065 · 2024实景水面示意'
STATION=(366.05,244.7)
A=math.radians(-119.15)
SCALE=1.55/1.65
# Ground-level footprint of the upright rock, distinct from the low red-letter
# marker shown in the opposite face. No alteration of the marker itself.
ROCK_C=(-3.52,-1.38)
# Channel fragment traced only where dark coping and reflective surface are
# simultaneously visible in 065/f. Ends are coverage limits, not presumed dams.
TRACK=[(4.9,5.95,.88),(4.0,7.1,.91),(3.16,8.18,.99),(2.35,9.25,1.01),(1.43,10.25,1.04),(.44,11.0,1.08),(-.59,11.48,1.13)]

def world(x,y):
    c,s=math.cos(A),math.sin(A)
    return (STATION[0]+SCALE*(c*x-s*y),STATION[1]+SCALE*(s*x+c*y))

def path_edge(f):
    pts=[Vector(world(x,y)) for x,y,w in TRACK]
    normals=[]
    for p,q in zip(pts,pts[1:]):
        d=(q-p).normalized();normals.append(Vector((-d.y,d.x)))
    out=[]
    for i,p in enumerate(pts):
        if i==0:n=normals[0];m=1.0
        elif i==len(pts)-1:n=normals[-1];m=1.0
        else:
            n=(normals[i-1]+normals[i]).normalized();m=min(1.4,1/max(.4,n.dot(normals[i])))
        out.append(tuple(p+n*TRACK[i][2]*SCALE*f*m))
    return out

def band(lo,hi):return ccw(path_edge(lo)+path_edge(hi)[::-1])

def rock_material(name,color):
    m=mat(name,color);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.88
    n=m.node_tree.nodes;l=m.node_tree.links
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11;tex.inputs['Detail'].default_value=4
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.035
    l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m

def upright(c):
    rng=random.Random(65053)
    mats=[rock_material('淼园065 · 黄褐石面 '+str(i),v) for i,v in enumerate(((.55,.46,.32),(.62,.53,.39),(.48,.39,.26),(.66,.58,.45),(.57,.50,.37)))]
    vertices=[];faces=[];ids=[]
    # Thin upright slab with a high and lower secondary crest. The broad face
    # is corroborated at 064 and in maintenance photo 244505; dimensions visual.
    parts=[(-.12,.045,.69,.39,2.32),(.47,.04,.35,.32,1.96),(-.52,-.24,.27,.24,.90)]
    for ox,oy,rx,ry,h in parts:
        k=len(vertices);n=10
        jitter=[rng.uniform(.89,1.10) for _ in range(n)]
        for lev,scale,dx,dy in [(0,.92,0,0),(.18,1.08,.02,-.01),(.43,1.04,-.03,.03),(.72,.88,-.09,.04),(.91,.58,-.12,.02)]:
            for i in range(n):
                t=math.tau*i/n
                # Slightly squared strata; preserve irregular broad side silhouette.
                x=math.copysign(abs(math.cos(t))**.78,math.cos(t));y=math.copysign(abs(math.sin(t))**.82,math.sin(t))
                pos=world(ROCK_C[0]+ox+dx+rx*scale*jitter[i]*x,ROCK_C[1]+oy+dy+ry*scale*jitter[i]*y)
                z=.019+h*lev+(rng.uniform(-.035,.035)*h if lev else 0)
                vertices.append((*pos,z))
        vertices.append((*world(ROCK_C[0]+ox-.13,ROCK_C[1]+oy+.01),.019+h))
        faces.append(tuple(k+i for i in reversed(range(n))));ids.append(2)
        for j in range(4):
            for i in range(n):
                nxt=(i+1)%n;a=k+j*n+i;b=k+j*n+nxt;d=k+(j+1)*n+i;e=k+(j+1)*n+nxt
                faces.extend(((a,b,e),(a,e,d)));col=rng.randrange(len(mats));ids.extend((col,col if j%2 else rng.randrange(len(mats))))
        for i in range(n):faces.append((k+4*n+i,k+4*n+(i+1)%n,k+5*n));ids.append(3)
    mesh=bpy.data.meshes.new(ROCK);mesh.from_pydata(vertices,[],faces);mesh.update();o=bpy.data.objects.new(ROCK,mesh);c.objects.link(o)
    for m in mats:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,ids):p.material_index=i
    return o

def apply_miaoyuan_west065(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get('花园 · 原边界草皮')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['定位']='校方064/r、065/l及2024年清理淼园河道244505背景同一无字直立景石；065/f的反光渠段。'
    c['范围']='只补确见石体和该段水槽；模型不声明水位、施工槽深或与其余水系连接。'
    upright(c)
    solid_batch(c,BED,[band(-.5,.5)],.0205,.045,mat('淼园065 · 深灰渠底',(.055,.06,.06)))
    solid_batch(c,COPING,[band(-.5,-.39),band(.39,.5)],.045,.145,mat('淼园065 · 深灰石边',(.17,.18,.17)))
    m=mat('淼园065 · 暗绿棕浅水（2024可见）',(.145,.185,.125));bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.19;bs.inputs['Coat Weight'].default_value=.35
    solid_batch(c,WATER,[band(-.39,.39)],.045,.068,m)
    return c

def check_miaoyuan_west065(scene,layers=None):
    c=bpy.data.collections[COL];assert len(c.objects)==4
    bpy.context.view_layer.update()
    for o in c.objects:_mesh_check(o)
    rock,bed,cope,water=[bvh(c.objects[n]) for n in (ROCK,BED,COPING,WATER)]
    garden=bvh(scene.objects['花园 · 原边界草皮'])
    def ray(t,p,h=3.0):return t.ray_cast(Vector((*p,h)),Vector((0,0,-1)),h+.01)[0]
    count=0
    for f,t,z in ((0,water,.068),(-.445,cope,.145),(.445,cope,.145)):
        p=path_edge(f)
        for a,b in zip(p,p[1:]):
            q=tuple((u+v)/2 for u,v in zip(a,b));hit=ray(t,q)
            assert hit and abs(hit.z-z)<1e-5 and ray(garden,q) is not None,(f,q,hit)
            count+=1
    assert ray(rock,world(*ROCK_C)) is not None and ray(garden,world(*ROCK_C)) is not None
    near=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('树干 ') or o.hide_render:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
        if max(x)<360 or min(x)>382 or max(y)<230 or min(y)>254:continue
        near.append(o.name);t=bvh(o)
        for q in (rock,bed,cope,water):
            assert not q.overlap(t),('existing trunk overlap',o.name)
            assert ray(q,((min(x)+max(x))/2,(min(y)+max(y))/2)) is None,('existing trunk footprint',o.name)
    assert near
    p=path_edge(0);length=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(p,p[1:]))
    return {'editable_meshes':4,'observed_stone':1,'visible_rill_m_approx':round(length,2),'water_and_coping_probes':count,'existing_trunks_checked':len(near)}
