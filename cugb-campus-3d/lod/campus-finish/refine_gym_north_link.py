"""B005 northeast footway and hedge pickets, based on permanent photo features."""
import bpy,bmesh,math,hashlib
from mathutils import Vector
COL='B005东北接续 · 实景补全'
LINK='B005东北接续 · 连续灰石通道'
PICKET='B005东北接续 · 绿篱木栅尖板'
RAIL='B005东北接续 · 绿篱木栅横档'
GROUND='OSM 校园地表'
ROAD='service · w658100016'
SLAB='体育馆东侧 · 带三个真实树穴的铺面基层'
SKIN='体育馆东侧 · 灰色错缝长石板'
BED='体育馆东侧 · 北门阶外绿篱植床'
FLOOR='B005东北梯前 · 连续暖灰石坪'
HEDGE='体育馆东侧 · 北侧局部绿篱'
OLD=(GROUND,ROAD,SLAB,SKIN,BED,FLOOR,HEDGE,HEDGE+'.001','自然分枝树干','B005东北梯前 · 三颗暖灰石球及基座')
SOURCE='2023校方全景112/f、116/r及2025-06-18后勤绿化实照271430、271433；可辨路段与绿篱外木栅，非测绘。'
W=21.4;Y0=97.8;Y1=105.8
A=88.75;B=94.05;N=37
def sig(o):
    h=hashlib.sha256()
    for row in o.matrix_world:h.update(repr(tuple(row)).encode())
    for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
    for p in o.data.polygons:h.update(repr(tuple(p.vertices)).encode())
    return h.hexdigest()
def west(scene,y):
    o=scene.objects[ROAD];vs=[o.matrix_world@v.co for v in o.data.vertices];xs=[]
    for p in o.data.polygons:
        q=[vs[i] for i in p.vertices]
        for a,b in zip(q,q[1:]+q[:1]):
            if min(a.y,b.y)<=y<max(a.y,b.y):xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    assert xs
    return min(xs)
def fence_x(scene,y):
    o=scene.objects[BED];vs=[o.matrix_world@v.co for v in o.data.vertices];xs=[]
    for p in o.data.polygons:
        q=[vs[i] for i in p.vertices]
        for a,b in zip(q,q[1:]+q[:1]):
            if min(a.y,b.y)<=y<max(a.y,b.y):xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    assert xs
    return max(xs)+.13
def height(y):return .052-.002*(y-Y0)/(Y1-Y0)
def ys(scene):
    o=scene.objects[ROAD]
    return sorted(set([Y0,Y1]+[Y0+i*.2 for i in range(1,40)]+[float((o.matrix_world@v.co).y) for v in o.data.vertices if Y0<(o.matrix_world@v.co).y<Y1]))
def mat(name,rgb):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.88
    return m
def mesh(col,name,vs,fs,m):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();assert not me.validate()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(m);ob['来源']=SOURCE
    return ob
def link(scene,col):
    rows=ys(scene);vs=[];fs=[]
    for y in rows:
        e=west(scene,y);assert 2.2<e-W<3.1,(y,e)
        vs += [(W,y,-.025),(e,y,-.025),(e,y,height(y)),(W,y,height(y))]
    for i in range(len(rows)-1):
        a=4*i;b=a+4
        for j in range(4):k=(j+1)%4;fs.append((a+j,b+j,b+k,a+k))
    fs += [(0,1,2,3),tuple(range(len(vs)-1,len(vs)-5,-1))]
    return mesh(col,LINK,vs,fs,mat('B005东北接续 · 暖灰石',(.49,.48,.45)))
def prism(vs,fs,xfunc,poly,half):
    a=len(vs);n=len(poly)
    for dx in (-half,half):
        vs.extend((xfunc(y)+dx,y,z)for y,z in poly)
    fs.extend((tuple(a+i for i in reversed(range(n))),tuple(a+n+i for i in range(n))))
    fs.extend(tuple(a+k for k in (i,(i+1)%n,(i+1)%n+n,i+n))for i in range(n))
def pickets(scene,col):
    vs=[];fs=[];step=(B-A)/N;fn=lambda y:fence_x(scene,y)
    for i in range(N):
        y=A+(i+.5)*step;u=y-.027;v=y+.027
        prism(vs,fs,fn,[(u,.059),(v,.059),(v,.322),(y,.366),(u,.322)],.018)
    p=mesh(col,PICKET,vs,fs,mat('B005东北接续 · 褐色木板',(.24,.15,.085)))
    vs=[];fs=[]
    for lo,hi in ((.14,.177),(.23,.267)):
        prism(vs,fs,lambda y:fn(y)+.030,[(A,lo),(B,lo),(B,hi),(A,hi)],.018)
    r=mesh(col,RAIL,vs,fs,mat('B005东北接续 · 褐色木横档',(.20,.13,.075)))
    return p,r
def ray(scene,x,y,z=1.7,d=1.75):
    q=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1)),distance=d)
    assert q[0],(x,y,z)
    return q[4].name,q[1].z
def probes(scene,post):
    count=0
    for i in range(1,80):
        y=Y0+i*.1;e=west(scene,y)
        for k in range(1,10):
            x=W+(e-W)*k/10;n,z=ray(scene,x,y)
            assert n==(LINK if post else GROUND) and abs(z-(height(y) if post else -.02))<.004,(x,y,n,z,post);count+=1
        for x,n0 in ((W-.05,GROUND),(e+.035,ROAD)):
            n,z=ray(scene,x,y);assert n==n0,(x,y,n,post);count+=1
    for k in range(1,10):
        for y,edge,old in ((Y0-.025,Y0,(SKIN,SLAB)),(Y1+.025,Y1,(FLOOR,))):
            e=west(scene,edge);x=W+(e-W)*k/10;n,z=ray(scene,x,y)
            assert n in old and abs(z-height(edge))<.008,(x,y,n,z,post);count+=1
    step=(B-A)/N
    for i in range(N):
        y=A+(i+.5)*step;x=fence_x(scene,y)
        for dx in (-.013,.013):
            n,z=ray(scene,x+dx,y,.45,.405);assert n==(PICKET if post else n) and (abs(z-.366)<.031 if post else n in (SLAB,SKIN) and .059<z<.066),(i,x,y,n,z,post);count+=1
        n,z=ray(scene,x+.092,y,.45,.405);assert n in (SLAB,SKIN) and .059<z<.066,(i,n,z);count+=1
        if post:
            n,z=ray(scene,x,y+.055,.45,.405);assert n in (SLAB,SKIN) and .059<z<.066,(i,n,z,'gap');count+=1
    return count
def apply(scene):
    bpy.context.window.scene=scene;assert COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    for n in OLD:col['old_'+n]=sig(scene.objects[n])
    col['基线探针']=probes(scene,False)
    link(scene,col);pickets(scene,col);bpy.context.view_layer.update()
    col['长度 m']=Y1-Y0;col['栅条估配']=N;col['依据']=SOURCE
    return check(scene)
def check(scene):
    col=bpy.data.collections[COL];assert {o.name for o in col.objects}=={LINK,PICKET,RAIL}
    for n in OLD:assert sig(scene.objects[n])==col['old_'+n],n
    for o in col.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name
        v=bm.calc_volume(signed=True);assert v>0,(o.name,v);bm.free()
    n=probes(scene,True)
    rows=ys(scene);area=sum((west(scene,a)+west(scene,b)-2*W)*(b-a)/2 for a,b in zip(rows,rows[1:]))
    return {'editable_meshes':3,'connector_m2':round(area,2),'connector_min_width_m':round(min(west(scene,y)-W for y in rows),3),'pickets':N,'old_probes':col['基线探针'],'physical_probes':n,'preserved_old_signatures':len(OLD)}
