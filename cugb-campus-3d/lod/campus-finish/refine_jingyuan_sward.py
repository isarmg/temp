"""Replace schematic hedge balls with short turf and a small bamboo screen in Jingyuan."""
import bpy, math, random
from mathutils import Vector
from build_east_gate import Batches,noise_mat
from refine_dongxu_sward import signed_clearance
from refine_east_tree_crowns import _instances
from refine_diagonal_grove import GROUP as TREES,FLOOR,existing,UP

GROUP="晶园 · 短草与分节竹"
LIB="晶园 · 草叶竹梢母版"
OLD="分段绿篱（非逐株定位）"
MASK="cugb_keep_nonjingyuan"
Z=.024
LOOKS=(("jingyuan-border",(424.0,81.9,1.7),(402.8,82.3,3.2),30),
       ("jingyuan-bamboo",(409.6,72.8,1.62),(398.1,79.5,2.),29))
def _ring(scene):
    o=scene.objects[FLOOR]
    p=[o.matrix_world@v.co for v in o.data.vertices]
    assert len(p)==4 and all(abs(z-Z)<.0001 for _,_,z in p)
    return [(x,y) for x,y,_ in p]

def _mask(scene,p,c):
    ob=scene.objects[OLD];positions=[ob.matrix_world@v.co for v in ob.data.vertices]
    flags=[signed_clearance(a.x,a.y,p)<0 for a in positions]
    assert len(flags)-sum(flags)==41 and MASK not in ob.data.attributes
    group=ob.modifiers[0].node_group
    sprayer,=[n for n in group.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"]
    assert not sprayer.inputs['Selection'].is_linked and group.users==1 and ob.data.users==1
    keep=ob.data.attributes.new(MASK,"BOOLEAN","POINT");keep.data.foreach_set('value',flags)
    test=group.nodes.new('GeometryNodeInputNamedAttribute');test.data_type='BOOLEAN';test.inputs['Name'].default_value=MASK
    test.label='晶园外的原始绿篱逐点保留'
    group.links.new(test.outputs['Attribute'],sprayer.inputs['Selection'])
    c['保留园外原绿篱']=sum(flags)

def _plantpart(name,lib,mats,seed,bamboo):
    rng=random.Random(seed)
    vs=[];fs=[];mi=[]
    def patch(pts,faces,color):
        j=len(vs);vs.extend(pts)
        fs.extend(tuple(i+j for i in face) for face in faces)
        mi.extend([color]*len(faces))
    if bamboo:
        # A lanceolate-leaf spray with an actual tapered supporting twig.
        tip=Vector((.445,0,.087));y=Vector((0,1,0))
        patch([y*.005,-y*.005,tip-y*.0015,tip+y*.0015,UP*.005,-UP*.005,tip-UP*.0015,tip+UP*.0015],
              [(0,1,2,3),(4,5,6,7)],0)
        for j in range(19):
            p=tip*((j+.9)/20)
            angle=(1 if j%2 else -1)*rng.uniform(.43,1.26)
            axis=Vector((math.cos(angle),math.sin(angle),rng.uniform(-.5,.40))).normalized()
            w=Vector((-axis.y,axis.x,rng.uniform(-.83,.83))).normalized()*rng.uniform(.012,.024)
            q=p+axis*rng.uniform(.164,.282)-UP*rng.uniform(.023,.072)
            m=p.lerp(q,.44)+UP*.034
            patch([p,m-w,q,m+w,m+UP*.008],[(0,1,4),(4,1,2),(2,3,4),(4,3,0)],rng.randrange(1,len(mats)))
    else:
        # Varied arch and root offset rather than identical diffuse green piles.
        for j in range(14):
            t=j*2.39996+rng.uniform(-.16,.23)
            d=Vector((math.cos(t),math.sin(t),0));w=Vector((-d.y,d.x,0))*rng.uniform(.0025,.0053)
            p=d*(.057*math.sqrt(rng.random()))-UP*.004
            z=rng.uniform(.028,.067)
            m=p+d*rng.uniform(.002,.016)+UP*z*.71
            q=p+d*rng.uniform(.012,.042)+UP*z
            patch([p-w,p+w,m+w*.55,m-w*.55,q],[(0,1,2,3),(3,2,4)],rng.randrange(len(mats)))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
    for m in mats:mesh.materials.append(m)
    for face,i in zip(mesh.polygons,mi):face.material_index=i
    ob=bpy.data.objects.new(name,mesh);lib.objects.link(ob)
    return ob

def _roots(scene):
    base,more=existing(scene)
    return [(r.x,r.y,.28) for _,r,_,_ in base]+[(r.x,r.y,rad+.10) for r,_,_,rad in more]

def apply_jingyuan_sward(scene,parent=None,data=None):
    assert GROUP not in bpy.data.collections and TREES in bpy.data.collections
    v=scene.view_layers[0];v.update()
    p=_ring(scene);roots=_roots(scene)
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c)
    lib=bpy.data.collections.new(LIB);lib.use_fake_user=True
    c["材料"]="https://www.cugb.edu.cn/pano/qjxy/b/ · 020/6664898 b 晶园牌、021/6664897 b 竹丛、023/6664895 b 竹林与草坪、024/6664894 f 路边不设球篱。"
    c["校方报道"]="https://www.cugb.edu.cn/xynews/43760.jhtml · 教五楼竹林东侧草坪。"
    c["范围"]="仅在 w648166076 原草地内，竹竿坐标、数量、高度和草密度为可复现模拟；不做园外道路和未测园路、铺地、围栏。"
    _mask(scene,p,c)
    shadow=scene.objects[FLOOR]
    assert shadow.data.users==1
    shadow.data.materials[0]=noise_mat("晶园 · 林下短草局部色差","435b26","819c42",.91,1.41,164,.004)
    blades=[bpy.data.materials[f"冬旭 · 短草叶色 {i}"] for i in range(1,8)]
    foliage=[noise_mat("晶园 · 细竹 "+str(i),a,b,.82,4,180,.001) for i,(a,b) in enumerate((
        ("586124","99a053"),("334d24","627534"),("465923","84953d"),
        ("546c26","9caf4f"),("264729","638744")))]
    joint=noise_mat("晶园 · 竹节","707341","acac79",.87,6,163,.002)
    grass=[_plantpart(f"晶园 · 十四根弯草 {i}",lib,blades,75+i,False) for i in (1,2)]
    ends=[_plantpart(f"晶园 · 披针竹叶 {i}",lib,foliage,547+i,True) for i in (1,2)]
    g=Batches(c);rng=random.Random(6664897)
    def safe(x,y,margin):
        return (abs(x-405)>1.03 or abs(y-68.7)>.57) and all(
            (x-a)**2+(y-b)**2>(rad+margin)**2 for a,b,rad in roots)
    # Leave a break near the passage shown in 021, without asserting slab alignment.
    bamboo=[[],[]];clumps=[];stalks=[]
    for row in range(27):
        y=67.73+1.11*row+rng.uniform(-.23,.23)
        if 85.8<y<89.5:continue
        x=398.66+rng.uniform(-.34,.53)
        if signed_clearance(x,y,p)<1.15 or not safe(x,y,.88):continue
        clumps.append((x,y))
        for j in range(7):
            a=rng.uniform(0.,math.tau)
            axis=Vector((math.cos(a),math.sin(a),0))
            foot=Vector((x,y,Z-.008))+axis*rng.uniform(.07,.36)
            if not safe(foot.x,foot.y,.49) or signed_clearance(foot.x,foot.y,p)<1.02:continue
            if any((foot-q).length<.075 for q in stalks):continue
            stalks.append(foot)
            length=rng.uniform(2.0,5.55)
            k=rng.randint(10,14);dia=rng.uniform(.018,.031)
            lean=axis*rng.uniform(.08,.46)
            knots=[foot+UP*(length*t/k)+lean*((t/k)**1.81) for t in range(k+1)]
            for h,(u,w) in enumerate(zip(knots,knots[1:])):
                r0=dia*(1.-.78*h/k);r1=dia*(1.-.78*(h+1)/k)
                g.tube("晶园 · 分节细竹秆",foliage[0],u,w,r0,r1,7)
                g.tube("晶园 · 细竹箨环",joint,w-UP*.014,w+UP*.004,1.09*r1,1.08*r1,7)
                if h<k*.22:continue
                t=a+h*2.39996
                for sign in (-1,1):
                    yaw=t+sign*.43;rising=rng.uniform(.13,.44)
                    end=w+Vector((math.cos(yaw),math.sin(yaw),rising))*rng.uniform(.20,.46)
                    g.tube("晶园 · 细竹侧枝",foliage[0],w,end,.006,.002,5)
                    for i in range(3):
                        slip=w.lerp(end,.12+.435*i)
                        turn=yaw+rng.uniform(-.76,.76)
                        size=rng.uniform(.84,1.19)
                        bamboo[rng.randrange(2)].append((slip,(size,size,size),(rng.uniform(-.71,.67),rng.uniform(-.35,.42),turn)))
    g.flush()
    for j,points in enumerate(bamboo):
        _instances(f"晶园 · 细竹折叶 {j}",points,ends[j],c)
    c["竹簇"]=len(clumps);c["竹秆"]=len(stalks)
    short=[[],[]]
    for i in range(120):
        x0=396.8+.23*i
        for j in range(164):
            x=x0+.23*rng.random();y=64.9+.23*(j+rng.random())
            if signed_clearance(x,y,p)<.255 or not safe(x,y,.11):continue
            factor=.5+.26*math.sin(x*1.117+.4*y)+.22*math.cos(y*2.237-.56*x)
            if rng.random()<.11+.20*factor or any((x-a)**2+(y-b)**2<.34 for a,b in clumps):continue
            s=.76+rng.random()*.48
            short[rng.randrange(2)].append(((x,y,Z),(s,s,.76+factor*.42),(0.,0.,rng.uniform(0,math.tau))))
    for j,points in enumerate(short):
        _instances(f"晶园 · 原地短草 {j}",points,grass[j],c)
    c["短草簇"]=sum(map(len,short));c["单簇叶数"]=14
    v.update()
    return c
