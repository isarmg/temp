"""B021 east lawn: 078/l & 088/b evidence, independent low ornamental row."""
import bpy,bmesh,math,random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
GROUP="学17楼 B021 · 东侧实景草坪与低观赏树"
LAWN="学17东侧 · 独立长草坪"
CURB="学17东侧 · 低灰石草缘"
MARK="B021东庭景观实证"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_l.jpg"
X0,X1,Y0,Y1=111.75,121.45,266.4,302.6
TOP=.102
CURB_TOP=.144
BASE=-.026
W=.14
SLOPE=-.006
SITES=((115.1,268.3,2.85,1.62),(115.32,274.8,2.72,1.48),
       (115.22,281.2,2.55,1.42),(115.03,288.1,2.67,1.52),
       (114.94,294.4,2.43,1.36),(114.86,300.2,2.36,1.28))
UP=Vector((0,0,1))
def outline(inset=0):
    p=[]
    for theta,r in ((-90,.60),(0,.50),(90,.40),(180,.55)):
        cx=X1-r if theta in (-90,0) else X0+r
        cy=Y0+r if theta in (-90,180) else Y1-r
        for i in range(11):
            a=math.radians(theta+90*i/10);x=cx+(r-inset)*math.cos(a);y=cy+(r-inset)*math.sin(a)
            p.append((x+(y-Y0)*SLOPE,y))
    return p
def obj(c,name,v,f,mats):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    for x in mats:m.materials.append(x)
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=True;o["照片"]=PHOTO;return o
def ground(c):
    outer=outline();inner=outline(W);n=len(outer)
    p=[Vector((x,y,0)) for x,y in inner]
    v=[(x,y,z) for z in (BASE,TOP) for x,y in inner];fs=[]
    for t in tessellate_polygon([p]):
        idx=tuple(q if isinstance(q,int) else p.index(q) for q in t)
        fs.extend((tuple(q+n for q in idx),tuple(reversed(idx))))
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    obj(c,LAWN,v,fs,[noise_mat("学17东庭 · 同位青绿草地","50642b","799147",.92,4,154,.008)])
    def ht(x,y):return TOP+.012 if x<112.1+(y-Y0)*SLOPE else CURB_TOP
    v=[(x,y,z if z==BASE else ht(x,y)) for pts in (outer,inner) for z in (BASE,CURB_TOP) for x,y in pts]
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend(((i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)))
    obj(c,CURB,v,fs,[noise_mat("学17东庭 · 浅灰低石缘","9c9d96","babeac",.86,11,150,.002)])
def ensure_site(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    blocked=[]
    for o in scene.objects:
        if o.type!="MESH" or o.hide_render or o.hide_get() or o.get(MARK):continue
        if not any(k in o.name for k in ('树干','枝干','主干','分叉','树冠')):continue
        p=[o.matrix_world@Vector(v) for v in o.bound_box]
        lo=[min(q[i] for q in p) for i in range(3)];hi=[max(q[i] for q in p) for i in range(3)]
        if hi[2]<1 or lo[2]>.7:continue
        for x,y,_,_ in SITES:
            if lo[0]-1<x<hi[0]+1 and lo[1]-1<y<hi[1]+1:
                for vert in o.data.vertices:
                    q=o.matrix_world@vert.co
                    if q.z<.85 and math.hypot(q.x-x,q.y-y)<.95:blocked.append(o.name);break
    assert not blocked,("real existing low tree; do not duplicate",blocked)
    for y in (268,275,284,294,301):
        for x in (112.3,115.0,119.0,120.8):
            h,loc,normal,_,o,_=scene.ray_cast(dg,(x,y,.70),(0,0,-1),distance=1)
            assert h and o.name=="OSM 校园地表" and abs(loc.z+.020)<.005,(x,y,o.name if h else None)
def apply_b021_east_lawn_borders(scene,parent,data=None):
    assert bpy.data.collections.get(GROUP) is None
    r=next(o for o in scene.objects if o.get("档案编号")=="B021" and o.get("地图ID")=="w299166889")
    assert r and r.type=="MESH"
    bpy.context.view_layer.update();ensure_site(scene)
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c)
    c["照片"]=PHOTO;c["范围"]="东墙x111.75–121.45（随原墙微斜），y266.4–302.6；6实见低枝树。"
    c["估配"]="图像相对形态和坐标用既有东墙与道路位置配准；非测量，不断言树种/活株现状。"
    ground(c)
    bark=noise_mat("学17东庭 · 观赏树深褐枝","40352a","7a6250",.88,9,135,.009)
    reds=[noise_mat("学17东庭 · 低观赏树叶"+str(i),a,b,.85,5,130,.001) for i,(a,b) in enumerate((("66392c","ab6150"),("854337","b96e59"),("6b4a34","a17a56"),("67683c","8c8352")))]
    for i,(x,y,h,R) in enumerate(SITES,1):
        rng=random.Random(20230607+i*79)
        a=Vector((x,y,TOP));p=a+Vector((.02,-.037,h*.26))
        name="学17东庭低树 %02d · "%i;g=Batches(c);g.tube(name+"灰褐实枝",bark,a,p,.082,.057,11)
        leafv=[];leaff=[];ix=[]
        def limit(q):
            d=q-a;rr=math.hypot(d.x,d.y)
            if rr>R-.06:d.x*= (R-.06)/rr;d.y*= (R-.06)/rr
            d.z=max(h*.48,min(h-.04,d.z));return a+d
        def leaf(q,ang):
            q=limit(q);u=Vector((math.cos(ang),math.sin(ang),rng.uniform(-.2,.2))).normalized()
            v=u.cross(UP).normalized();s=rng.uniform(.045,.080);l=s*rng.uniform(.55,.8);n=len(leafv)
            leafv.extend((q-u*s,q+v*l,q+u*s,q-v*l,q+UP*.011))
            leaff.extend((n+k,n+(k+1)%4,n+4) for k in range(4))
            idx=rng.choices(range(4),weights=(5,4,2,1) if i<6 else (2,2,3,5))[0]
            ix.extend([idx]*4)
        phase=rng.uniform(0,math.tau)
        for j in range(8):
            ang=phase+j*math.tau/8+rng.uniform(-.12,.12);d=Vector((math.cos(ang),math.sin(ang),0));lat=Vector((-d.y,d.x,0))
            mid=p+d*R*.31+UP*h*.33;tip=limit(p+d*R*rng.uniform(.65,.86)+UP*h*rng.uniform(.55,.68))
            g.tube(name+"灰褐实枝",bark,p,mid,.041,.026,9);g.tube(name+"灰褐实枝",bark,mid,tip,.026,.007,7)
            for k in range(7):
                start=mid.lerp(tip,.16+.75*k/6)
                direction=(d*.4+lat*((-1)**k)*rng.uniform(.4,.95)+UP*.24).normalized()
                end=limit(start+direction*R*rng.uniform(.17,.38));g.tube(name+"灰褐实枝",bark,start,end,.010,.003,6)
                for n in range(28):
                    t=rng.uniform(0,math.tau);rr=R*rng.uniform(.035,.20)
                    leaf(start.lerp(end,rng.uniform(.45,1))+Vector((rr*math.cos(t),rr*math.sin(t),rng.uniform(-.16,.16))),t)
        for j in range(365):
            ang=rng.uniform(0,math.tau);rr=R*math.sqrt(rng.random())*.9
            leaf(a+Vector((rr*math.cos(ang),rr*math.sin(ang),h*(.73+.23*math.sqrt(max(0,1-(rr/R)**2)))+rng.uniform(-.09,.08))),ang)
        w,=g.flush();w[MARK]=True;w["树号"]=i;w["类型"]="实枝";w["根位置"]=(x,y,TOP)
        m=bpy.data.meshes.new(name+"折叠叶片");m.from_pydata(leafv,[],leaff);m.update()
        for mat in reds:m.materials.append(mat)
        for f,ind in zip(m.polygons,ix):f.material_index=ind
        o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[MARK]=True;o["树号"]=i;o["类型"]="折叶冠"
    bpy.context.view_layer.update()
    return c
def check_b021_east_lawn_borders(scene,data=None):
    c=bpy.data.collections[GROUP];os=list(c.objects);assert len(os)==14 and all(o.get(MARK) and not o.hide_render for o in os)
    dg=bpy.context.evaluated_depsgraph_get();probes=0
    for n in (LAWN,CURB):
        o=c.objects[n];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1;bm.free()
    for y in (268,274,280,286,292,298,301):
        for x in (112.45,116.5,119.8,120.8):
            h,loc,_,_,o,_=scene.ray_cast(dg,(x,y,.50),(0,0,-1),distance=.65)
            assert h and o.name==LAWN and abs(loc.z-TOP)<.004,(x,y,o.name if h else None)
            probes+=1
        x=X1+(y-Y0)*SLOPE-W/2
        h,loc,_,_,o,_=scene.ray_cast(dg,(x,y,.50),(0,0,-1),distance=.65)
        assert h and o.name==CURB and abs(loc.z-CURB_TOP)<.004,(x,y,o.name if h else None);probes+=1
    for i,(x,y,h,R) in enumerate(SITES,1):
        w,=[o for o in os if o.get("树号")==i and o.get("类型")=="实枝"]
        leaves,=[o for o in os if o.get("树号")==i and o.get("类型")=="折叶冠"]
        assert len(leaves.data.polygons)==4*(8*7*28+365)
        bm=bmesh.new();bm.from_mesh(w.data);assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>.002;bm.free()
        for v in leaves.data.vertices:
            q=leaves.matrix_world@v.co
            assert math.hypot(q.x-x,q.y-y)<R+.034 and TOP+h*.43<q.z<TOP+h+.035
        bvh=BVHTree.FromPolygons([w.matrix_world@v.co for v in w.data.vertices],[tuple(p.vertices) for p in w.data.polygons])
        for z in (.12,.32,.48):
            q,*_=bvh.ray_cast((x-.4,y,TOP+z),(1,0,0),.8)
            assert q is not None;probes+=1
        for dx,dy in ((.24,0),(-.24,0),(0,.24),(0,-.24)):
            hit,loc,_,_,o,_=scene.ray_cast(dg,(x+dx,y+dy,.5),(0,0,-1),distance=.65)
            assert hit and o.name==LAWN and abs(loc.z-TOP)<.004;probes+=1
    for x,y in ((115,265.8),(115,303.3),(111.0,285),(121.65,285),(123.8,282),(123.8,299)):
        hit,_,_,_,o,_=scene.ray_cast(dg,(x,y,.5),(0,0,-1),distance=.65)
        assert hit and o not in os,(x,y,o.name if hit else None);probes+=1
    return {"editable_meshes":14,"lawn_nominal_m2":round((X1-X0)*(Y1-Y0),2),"trees":6,
            "leaf_faces":sum(len(o.data.polygons) for o in os if o.get("类型")=="折叶冠"),"ground_bvh_scene_checks":probes}
