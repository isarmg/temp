"""Two individually visible low branching trees by B064 east face, Sep 2026.
No species claim, no inferred third tree or relocation of old vegetation.
The photo-confirmed western grass interior receives a closed ground correction;
retain eastern crossing geometry and do not extrapolate beyond the old path end.
"""
import math,random,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
COL="学1楼 B064 · 东侧两株实见低分枝树"
MARK="B064东侧2026低树实证"
SITES=((122.48,206.60,3.50,1.90),(123.28,210.41,3.04,1.59))
PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314449.jpg"
UP=Vector((0,0,1))
LAWN="B064东侧 · 2026草地实证局部"
# Limited interior west of existing crosswalk apron. Do not claim full photo-derived east edge.
BOUNDS=(117.42,124.12,203.84,211.48)
Z=.178
def lawn(scene,c):
    X0,X1,Y0,Y1=BOUNDS
    assert X1<124.527
    mat=bpy.data.materials.get("疏林下的草坪")
    if mat is None:mat=noise_mat("B064东草地 · 绿草实证","506034","899050",.93,3.5,120,.009)
    g=Batches(c)
    g.box(LAWN,mat,(X0+X1)/2,(Y0+Y1)/2,(Z-.045)/2,X1-X0,Y1-Y0,Z+.045)
    o,=g.flush();o[MARK]=True;o["类型"]="草地实证校正";o["证据"]=PHOTO
    return o
def terrain(scene,layers,check_old=True):
    dg=bpy.context.evaluated_depsgraph_get();sites=[]
    boxes=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or o.hide_get() or o.get(MARK):continue
        if not any(x in o.name for x in ('树干','枝干','主干','分叉','树冠')):continue
        b=[o.matrix_world@Vector(p) for p in o.bound_box]
        lo=[min(p[i] for p in b) for i in range(3)];hi=[max(p[i] for p in b) for i in range(3)]
        # Check also combined trunk objects, not just their component bbox.
        if any(k in o.name for k in ('树干','枝干','主干','分叉')) and hi[2]>1.5 and lo[2]<.6 and any(lo[0]-1.2<x<hi[0]+1.2 and lo[1]-1.2<y<hi[1]+1.2 for x,y,_,_ in SITES):
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                if p.z < .8 and any(math.hypot(p.x-x,p.y-y)<1.0 for x,y,_,_ in SITES):
                    raise AssertionError((o.name,'existing nearby trunk',tuple(p)))
        if lo[2]<.6 and hi[2]>1.5 and hi[0]-lo[0]<4.0 and hi[1]-lo[1]<4.0:
            boxes.append((o.name,lo,hi))
    for x,y,h,R in SITES:
        near=[name for name,lo,hi in boxes if math.hypot((lo[0]+hi[0])/2-x,(lo[1]+hi[1])/2-y)<1.2]
        assert not near,(x,y,"existing tree, do not duplicate",near)
        for dx,dy in ((0,0),(.30,0),(-.30,0),(0,.30),(0,-.30)):
            ok,p,n,_,ob,_=scene.ray_cast(dg,(x+dx,y+dy,.9),(0,0,-1),distance=1.5)
            assert ok and abs(p.z)<.35 and n.z>.65 and ob and ob.name==LAWN,(x,y,ob.name if ob else None)
            assert not any(k in ob.name for k in ('车道','沥青','斑马','白线','建筑','B064 · 学1楼')),(x,y,ob.name)
            if dx==dy==0:sites.append((x,y,p.z,h,R,ob.name))
    return sites
def apply_b064_east_low_trees(scene,parent,layers):
    assert not bpy.data.collections.get(COL);bpy.context.view_layer.update()
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    lawn(scene,c);bpy.context.view_layer.update()
    sites=terrain(scene,layers)
    c["证据"]=PHOTO;c["范围"]="学1楼东侧两处明确可见低矮分枝乔木，位置姿态为2026照片估配；不推第三株、不确定树种。"
    bark=noise_mat("B064东低树 · 灰褐枝干","403a32","746553",.88,9,120,.01)
    greens=[noise_mat("B064东低树 · 浅深叶片"+str(i),a,b,.85,4.8,100,.0008) for i,(a,b) in enumerate((("293a24","59753a"),("355226","7a8751"),("3e5527","8b9a50"),("465e2a","80934d")))]
    for index,(x,y,z,h,R,support) in enumerate(sites,1):
        g=Batches(c);rng=random.Random(20260908+index*71);a=Vector((x,y,z));name=f"B064东低树 {index:02} · "
        p=a+Vector((.06,-.04,h*.25));g.tube(name+"分叉木枝",bark,a,p,.095,.071,12)
        leaves=[];faces=[];indices=[]
        def limit(q):
            d=q-a;rr=math.hypot(d.x,d.y)
            if rr>R-.05:d.x*= (R-.05)/rr;d.y*= (R-.05)/rr
            d.z=max(h*.47,min(h-.05,d.z))
            return a+d
        def leaf(q,angle):
            q=limit(q);side=Vector((math.cos(angle),math.sin(angle),rng.uniform(-.3,.3))).normalized()
            trans=side.cross(UP).normalized();l=rng.uniform(.052,.095);w=l*rng.uniform(.42,.75)
            vv=[q-side*l,q+trans*w,q+side*l,q-trans*w,q+UP*.016]
            j=len(leaves);leaves.extend(vv);faces.extend((j+k,j+(k+1)%4,j+4) for k in range(4))
            indices.extend([rng.randrange(4)]*4)
        phase=rng.uniform(0,math.tau)
        for j in range(7):
            ang=phase+j*math.tau/7+rng.uniform(-.17,.17)
            d=Vector((math.cos(ang),math.sin(ang),0))
            k=p+d*(R*.32)+UP*(h*.30)
            tip=limit(p+d*(R*rng.uniform(.70,.91))+UP*(h*rng.uniform(.52,.70)))
            g.tube(name+"分叉木枝",bark,p,k,.048,.031,9);g.tube(name+"分叉木枝",bark,k,tip,.031,.009,8)
            lat=Vector((-d.y,d.x,0))
            for j1 in range(8):
                f=.15+.75*j1/7;start=k.lerp(tip,f);v=(d*.5+lat*((-1)**j1)*rng.uniform(.4,.9)+UP*.25).normalized()
                end=limit(start+v*R*rng.uniform(.19,.42))
                g.tube(name+"分叉木枝",bark,start,end,.012,.003,6)
                for j2 in range(35):
                    a1=rng.uniform(0,math.tau);rr=R*rng.uniform(.04,.24)
                    q=start.lerp(end,rng.uniform(.4,1))+Vector((rr*math.cos(a1),rr*math.sin(a1),rng.uniform(-.18,.23)))
                    leaf(q,a1)
        # Fine leaf clusters across the open umbrella crown, no solid proxy spheres.
        for j in range(500):
            ang=rng.uniform(0,math.tau);rr=R*math.sqrt(rng.random())*.90
            zz=h*(.67+.26*math.sqrt(max(0,1-(rr/R)**2)))+rng.uniform(-.20,.12)
            leaf(a+Vector((rr*math.cos(ang),rr*math.sin(ang),zz)),rng.uniform(0,math.tau))
        parts=g.flush();assert len(parts)==1
        stem=parts[0];stem[MARK]=True;stem["树号"]=index;stem["原地表"]=support;stem["根位置"]=(x,y,z);stem["类型"]="实景分枝"
        mesh=bpy.data.meshes.new(name+"可编辑折叶");mesh.from_pydata(leaves,[],faces);mesh.update()
        for m in greens:mesh.materials.append(m)
        for poly,mi in zip(mesh.polygons,indices):poly.material_index=mi
        obj=bpy.data.objects.new(mesh.name,mesh);c.objects.link(obj);obj[MARK]=True;obj["树号"]=index;obj["类型"]="叶冠"
    bpy.context.view_layer.update()
    return check_b064_east_low_trees(scene,layers)
def check_b064_east_low_trees(scene,layers):
    c=bpy.data.collections[COL];parts=list(c.objects)
    assert len(parts)==5 and all(o.type=="MESH" and o.get(MARK) and not o.hide_render for o in parts)
    probes=0
    for index,(x,y,h,R) in enumerate(SITES,1):
        wood,=[o for o in parts if o.get("树号")==index and o.get("类型")=="实景分枝"]
        leaf,=[o for o in parts if o.get("树号")==index and o.get("类型")=="叶冠"]
        z=wood["根位置"][2];bm=bmesh.new();bm.from_mesh(wood.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>.002
        bm.free()
        for v in leaf.data.vertices:
            p=leaf.matrix_world@v.co
            assert math.hypot(p.x-x,p.y-y)<R+.045 and z+h*.43<p.z<z+h+.055
        assert len(leaf.data.polygons)>4*2000
        tree=BVHTree.FromPolygons([wood.matrix_world@v.co for v in wood.data.vertices],[tuple(p.vertices) for p in wood.data.polygons])
        for zz in (.15,.35,.55):
            q,*_=tree.ray_cast((x-.4,y,z+zz),(1,0,0),.8)
            assert q is not None
            probes+=1
        # The original contact surface remains just under each trunk.
        dg=bpy.context.evaluated_depsgraph_get()
        for dx,dy in ((.25,0),(-.25,0),(0,.25),(0,-.25)):
            ok,p,n,_,o,_=scene.ray_cast(dg,(x+dx,y+dy,z+.35),(0,0,-1),distance=.7)
            assert ok and o and o.name==LAWN and abs(p.z-z)<.10,(x,y,o.name if o else None)
            probes+=1
    ground=bpy.data.objects[LAWN];bm=bmesh.new();bm.from_mesh(ground.data)
    assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>5
    bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (118,119.5,121,122.5,123.9):
        for y in (204.2,205.5,207.1,208.9,210.9):
            hit,p,n,_,o,_=scene.ray_cast(dg,(x,y,.36),(0,0,-1),distance=.60)
            assert hit and o==ground and abs(p.z-Z)<.012,(x,y,p,o.name if o else None)
            probes+=1
    for x,y in ((124.65,206.8),(125.3,207.1),(123,203.4),(124.4,210.9),(123.5,211.7)):
        hit,p,n,_,o,_=scene.ray_cast(dg,(x,y,.36),(0,0,-1),distance=.60)
        assert not hit or o!=ground,(x,y,p)
        probes+=1
    return {"editable_meshes":5,"observed_low_trees":2,"leaf_polygons":sum(len(o.data.polygons) for o in parts if o.get("类型")=="叶冠"),"trunk_and_ground_probes":probes}
