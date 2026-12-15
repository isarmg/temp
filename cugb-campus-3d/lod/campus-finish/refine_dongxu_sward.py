"""Seeded, native-blade turf for the three existing Dongxu green islands only."""
import math
import random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import noise_mat

SCOPE="冬旭广场 · 三绿岛短草精修"
MARK="冬旭绿岛短草"
MIN_EDGE=.20
Z=.163
H_MAX=.078
R=.085
PALETTE=((.095,.153,.040),(.124,.205,.056),(.163,.246,.084),(.162,.215,.072),
         (.203,.274,.083),(.079,.132,.047),(.200,.231,.072))

def islands(scene):
    return [scene.objects[f"校门内绿岛 · {i}"] for i in (1,2,3)]

def ring(ob):
    ps=[ob.matrix_world@v.co for v in ob.data.vertices]
    assert len(ps) in (8,9) and all(abs(p.z-Z)<5e-5 for p in ps)
    return [(p.x,p.y) for p in ps]

def signed_clearance(x,y,p):
    d=1000.;inside=False
    for (ax,ay),(bx,by) in zip(p,p[1:]+p[:1]):
        dx,dy=bx-ax,by-ay
        t=min(1.,max(0.,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        d=min(d,math.hypot(x-ax-t*dx,y-ay-t*dy))
        if (ay>y)!=(by>y) and x<ax+(y-ay)*dx/dy: inside=not inside
    return d if inside else -d

def ground_probe(scene):
    # Build one low-height, local world BVH; repeated scene.ray_cast calls
    # otherwise walk the geometry of the whole school for every blade patch.
    verts=[]; faces=[]; owners=[]
    # This strip encloses all three original turf boundaries.
    def intersects(ps):
        return (min(v[0] for v in ps)<510 and max(v[0] for v in ps)>468 and
                min(v[1] for v in ps)<46 and max(v[1] for v in ps)>-21 and
                min(v[2] for v in ps)<.552 and max(v[2] for v in ps)>.149)
    for o in scene.objects:
        if o.type!="MESH" or o.get(MARK) or o.hide_viewport or not o.visible_get():continue
        tr=o.matrix_world
        if not intersects([tr@Vector(b) for b in o.bound_box]):continue
        pts=[tr@v.co for v in o.data.vertices]
        for f in o.data.polygons:
            ps=[pts[k] for k in f.vertices]
            if not intersects(ps):continue
            i=len(verts);verts.extend(ps);faces.append(tuple(range(i,i+len(ps))));owners.append(o)
    tree=BVHTree.FromPolygons(verts,faces)
    def supported(island,x,y):
        u,_,i,_=tree.ray_cast((x,y,.55),(0,0,-1),.40)
        return u is not None and owners[i]==island and abs(u.z-Z)<.00006
    return supported

def mats():
    out=[]
    for i,c in enumerate(PALETTE,1):
        m=bpy.data.materials.new(f"冬旭 · 短草叶色 {i}")
        m.diffuse_color=(*c,1);m.use_nodes=True
        p=m.node_tree.nodes["Principled BSDF"].inputs
        p["Base Color"].default_value=(*c,1);p["Roughness"].default_value=.83
        out.append(m)
    return out

def apply_dongxu_sward(scene,parent):
    assert SCOPE not in bpy.data.collections
    old=islands(scene)
    bpy.context.view_layer.update()
    supported=ground_probe(scene)
    group=bpy.data.collections.new(SCOPE);parent.children.link(group)
    group["主证"]="校方学院路全景 060/6664858 f、031/6664887 b；物种不推断。"
    group["精修范围"]="原三块绿岛内部；所有石缘、台基、步道、灯、树与道路保持不变。"
    mat=mats()
    plans=[]
    for j,ob in enumerate(old,1):
        p=ring(ob)
        rng=random.Random(6664858+163*j)
        x0,x1=min(x for x,y in p),max(x for x,y in p)
        y0,y1=min(y for x,y in p),max(y for x,y in p)
        vert=[];faces=[];mi=[];patches=0;excluded=0
        for ix in range(math.ceil((x1-x0)/.38)):
            for iy in range(math.ceil((y1-y0)/.38)):
                x=x0+.38*(ix+rng.uniform(.06,.94));y=y0+.38*(iy+rng.uniform(.06,.94))
                d=signed_clearance(x,y,p)
                if d<.30+math.sin(x*1.7+y*2)*.055:continue
                if not all(supported(ob,x+dx,y+dy) for dx,dy in
                        ((0,0),(-R,0),(R,0),(0,-R),(0,R))):
                    excluded+=1;continue
                zone=(math.sin(x*1.921+y*.83)+math.cos(y*1.043+x*.31))*.25+.5
                if rng.random()<.12+.17*(1-zone):continue
                patches+=1
                for k in range(5 if zone<.66 else 7):
                    angle=rng.uniform(0,math.tau);dx,dy=math.cos(angle),math.sin(angle)
                    bx=x+rng.uniform(-.026,.026);by=y+rng.uniform(-.026,.026)
                    h=rng.uniform(.018,.056 if j==3 else H_MAX)
                    w=rng.uniform(.005,.014)*(.85+.25*zone)
                    lean=rng.uniform(.012,.038)
                    idx=len(vert)
                    vert.extend(((bx-w*dy/2,by+w*dx/2,Z-.003),
                                 (bx+w*dy/2,by-w*dx/2,Z-.003),
                                 (bx-w*.31*dy+lean*.25*dx,by+w*.31*dx+lean*.25*dy,Z+h*.59),
                                 (bx+w*.31*dy+lean*.25*dx,by-w*.31*dx+lean*.25*dy,Z+h*.59),
                                 (bx+lean*dx,by+lean*dy,Z+h)))
                    faces.extend(((idx,idx+1,idx+3,idx+2),(idx+2,idx+3,idx+4)))
                    choice=min(6,int(rng.random()*6+.8*zone))
                    mi.extend((choice,max(choice,1) if rng.random()<.30 else choice))
        plans.append((j,ob,vert,faces,mi,patches,excluded))
    counts=[]
    for j,ob,vert,faces,mi,patches,excluded in plans:
        mesh=bpy.data.meshes.new(f"冬旭短草 {j} · 实体叶片")
        mesh.from_pydata(vert,[],faces)
        for m in mat:mesh.materials.append(m)
        for f,i in zip(mesh.polygons,mi):f.material_index=i
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh);group.objects.link(obj)
        obj[MARK]=j;obj["分簇"]=patches;obj["避开石面或设施"]=excluded
        ob.data.materials[0]=noise_mat(f"冬旭绿岛 {j} · 短草地表及色差","455a2e","829551",.92,3.7,188,.005)
        counts.append((patches,len(vert)//5,excluded))
    return {"short_grass_tufts_blades_excluded":counts,"editable_meshes":len(plans)}
