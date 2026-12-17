"""B016 south forecourt: reference-based landscape and four carved silhouettes.

Import apply_qiushi_forecourt(scene, parent) at the end of the campus build.
Standalone readback: blender -b campus.blend --python-exit-code 1 \
    --python refine_qiushi_forecourt.py -- verify
"""
from math import cos, pi, radians, sin, sqrt
import random

import bpy
from mathutils import Vector

NAME = "秋时广场 · 图书馆南庭"
PHOTO = "https://www.cugb.edu.cn/pano/qjxy/b/ · 6664866/b, 6664867/b, 6664868/b, 6664869/b"
NOTICE = "https://www.cugb.edu.cn/xynews/43236.jhtml"
FOUNDERS = "https://www.cugb.edu.cn/xyfg2/41228.jhtml"

# Datum: midpoint of B016's lower grand steps; east follows the modelled
# front wall. Local longitudinal offsets are estimated from photo parallax.
ORIGIN = (255.8, 146.51)
ANGLE = radians(.48)
LAWN = (
    ("西前", ((-30.6,-9.18),(-15.55,-9.18),(-15.55,-5.54),(-30.8,-5.54),(-31.0,-8.18))),
    ("西后", ((-30.8,-3.58),(-15.55,-3.58),(-15.55,5.12),(-28.1,5.12),(-31.0,3.95))),
    ("东前", ((16.35,-9.18),(30.2,-9.18),(31.25,-8.35),(31.46,-5.54),(16.35,-5.54))),
    ("东后", ((16.35,-3.58),(31.46,-3.58),(31.45,3.18),(30.4,5.12),(16.35,5.12))),
)
FIGURES = (
    # label, local east/north, modest yaw, body scale, modelled pose.
    ("西外",( -24.55,2.24),-7,1.01,"跨步、胸前扶物、龛背短石"),
    ("西内",( -17.45,2.52), 4,1.05,"垂手立姿、长衣、后侧石脊"),
    ("东内",(  21.50,2.77),-4,1.04,"收肘背手、并立、腰下粗面石脊"),
    ("东外",(  28.50,2.94), 8, .99,"双前臂扶石、较高斜切天然石基"),
)
FLOOR_Z = .025
SOD_Z = .119
PAVERS = (
    ("西侧横向步道", -30.85,-15.55,-5.54,-3.58),
    ("东侧横向步道", 16.35,31.46,-5.54,-3.58),
    ("大阶梯前步行区", -15.55,16.35,-9.18,-.02),
)

def offset(u, v):
    return (ORIGIN[0]+cos(ANGLE)*u-sin(ANGLE)*v,
            ORIGIN[1]+sin(ANGLE)*u+cos(ANGLE)*v)

def world(x, y, z):
    return (*offset(x,y),z)

def mesh(col, title, verts, faces, mats, indices=None, smooth=False, parent=None):
    md=bpy.data.meshes.new(title)
    md.from_pydata(verts, [], faces)
    md.update()
    ob=bpy.data.objects.new(title,md)
    col.objects.link(ob)
    if parent is not None:
        ob.parent=parent
    for mat in mats:
        md.materials.append(mat)
    if indices is not None:
        md.polygons.foreach_set("material_index",indices)
    if smooth:
        md.polygons.foreach_set("use_smooth",[True]*len(md.polygons))
    ob["照片依据"]=PHOTO
    return ob

def material(short, rgb, rough=.8, grain=.0, relief=.0, scale=10.0):
    mat=bpy.data.materials.new("秋时广场 | "+short)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    nt=mat.node_tree
    shader=nt.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(*rgb,1)
    shader.inputs["Roughness"].default_value=rough
    if grain:
        noise=nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=scale
        noise.inputs["Detail"].default_value=3.0
        coord=nt.nodes.new("ShaderNodeTexCoord")
        shift=nt.nodes.new("ShaderNodeValToRGB")
        shift.color_ramp.elements[0].position=.2
        shift.color_ramp.elements[1].position=.8
        shift.color_ramp.elements[0].color=(*(v*(1-grain) for v in rgb),1)
        shift.color_ramp.elements[1].color=(*(v*(1+grain) for v in rgb),1)
        nt.links.new(coord.outputs["Object"],noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"],shift.inputs["Fac"])
        nt.links.new(shift.outputs["Color"],shader.inputs["Base Color"])
        if relief:
            bump=nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.23
            bump.inputs["Distance"].default_value=relief
            nt.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"],shader.inputs["Normal"])
    return mat

def slab(col, title, p, lo, hi, mat):
    n=len(p)
    vs=[world(x,y,z) for z in (lo,hi) for x,y in p]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(col,title,vs,fs,[mat])

def inside(p, x, y):
    hit=False
    for (a,b),(c,d) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:
            hit=not hit
    return hit

def edging(col, label, poly, mat):
    # Narrow segmented green-edge stone, lower than the shoe of a statue.
    vs,fs=[],[]
    for (x,y),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        dx,dy=x2-x,y2-y
        length=sqrt(dx*dx+dy*dy)
        count=max(1,round(length/.55))
        ox,oy=dy/length*.064,-dx/length*.064
        for i in range(count):
            a=i/count+.003/length; b=(i+1)/count-.003/length
            x0,y0=x+dx*a,y+dy*a; x1,y1=x+dx*b,y+dy*b
            vs0=len(vs)
            loop=((x0,y0),(x0+ox,y0+oy),(x1+ox,y1+oy),(x1,y1))
            vs.extend(world(j,k,z) for z in (.010,.121) for j,k in loop)
            fs.extend(tuple(vs0+j for j in face) for face in
                      ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    return mesh(col,"秋时草缘 · "+label,vs,fs,[mat])

def tiles(col,label,x0,x1,y0,y1,bedding,pal):
    # Physical stone joints, not a decal; edges cut flush to the lawn.
    p=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    slab(col,"秋时铺装底 · "+label,p,-.035,FLOOR_Z-.008,bedding)
    vs,fs,mi=[],[],[]
    cols=max(1,round((x1-x0)/.76)); rows=max(1,round((y1-y0)/.51))
    dx=(x1-x0)/cols; dy=(y1-y0)/rows
    rng=random.Random(label)
    for row in range(rows):
        edges=sorted([x0,x1]+[x0+dx*(i+(.5 if row%2 else 0)) for i in range(cols+1)
                                                                  if x0+.06<x0+dx*(i+(.5 if row%2 else 0))<x1-.06])
        c=y0+dy*row+.004; d=y0+dy*(row+1)-.004
        for a,b in zip(edges,edges[1:]):
            z=FLOOR_Z+rng.uniform(-.001,.002)
            i=len(vs); vs.extend(world(x,y,z) for x,y in ((a+.004,c),(b-.004,c),(b-.004,d),(a+.004,d)))
            fs.append((i,i+1,i+2,i+3)); mi.append(rng.choices((0,1,2),(.63,.22,.15))[0])
    return mesh(col,"秋时灰石板 · "+label,vs,fs,pal,mi)

def tuft_field(col,label,poly,point_exclusions,pal,seed):
    rng=random.Random(seed)
    x0=min(a for a,_ in poly); x1=max(a for a,_ in poly)
    y0=min(b for _,b in poly); y1=max(b for _,b in poly)
    vs,fs,mi=[],[],[]
    for _ in range(int((x1-x0)*(y1-y0)*31)):
        x=rng.uniform(x0+.055,x1-.055); y=rng.uniform(y0+.055,y1-.055)
        if not inside(poly,x,y) or any((x-a)**2+(y-b)**2<.72**2 for a,b in point_exclusions):
            continue
        for _ in range(rng.choice((2,3,3,4))):
            u=x+rng.uniform(-.032,.032); v=y+rng.uniform(-.032,.032)
            if not inside(poly,u,v): continue
            a=rng.random()*2*pi; h=rng.uniform(.014,.046); r=rng.uniform(.0025,.006)
            ax,ay=cos(a)*r,sin(a)*r
            j=len(vs)
            for i in [(u-ax,v-ay,SOD_Z-.001),(u+ax,v+ay,SOD_Z-.001),
                      (u-.48*ax-.007*sin(a),v-.48*ay+.007*cos(a),SOD_Z+h*.67),
                      (u+.48*ax-.007*sin(a),v+.48*ay+.007*cos(a),SOD_Z+h*.67),
                      (u-.021*sin(a),v+.021*cos(a),SOD_Z+h)]:
                vs.append(world(*i))
            fs.extend(((j,j+1,j+3,j+2),(j+2,j+3,j+4)))
            mi.extend([rng.randrange(len(pal))]*2)
    return mesh(col,"秋时实叶短草 · "+label,vs,fs,pal,mi)

def lathe(col, root, label, profiles, mat, n=28, fold=0., phase=0., corner=2.):
    """Editable carved volume. A profile is (z, x, y, half-width, half-depth)."""
    vs=[]
    for i,(z,x,y,rx,ry) in enumerate(profiles):
        for j in range(n):
            t=j/n*2*pi
            c=cos(t); s=sin(t)
            texture=1+fold*(.64*sin(6*t+phase+i*.85)+.36*cos(11*t-phase+i*.4))
            vs.append((x+rx*texture*(1 if c>=0 else -1)*abs(c)**(2/corner),
                       y+ry*texture*(1 if s>=0 else -1)*abs(s)**(2/corner),z))
    fs=[tuple(reversed(range(n)))]
    for i in range(len(profiles)-1):
        a=i*n
        fs.extend((a+j,a+(j+1)%n,a+n+(j+1)%n,a+n+j) for j in range(n))
    fs.append(tuple(range((len(profiles)-1)*n,len(profiles)*n)))
    return mesh(col, root.name+" · "+label, vs,fs,[mat],smooth=corner<3,parent=root)

def carved_rock(col, root, label, mat, x,y,z, width, depth,height, seed, lean, form):
    rng=random.Random(seed)
    vs=[]; n=13
    for k,(s,w,c) in enumerate(form):
        for j in range(n):
            a=2*pi*j/n
            v=1+rng.uniform(-.105,.11)
            vs.append((x+width*.5*w*cos(a)*v+s*lean,
                       y+depth*.5*w*sin(a)*v+s*.09+c,
                       z+height*(s+(0 if not k else rng.uniform(-.032,.027)))))
    fs=[tuple(reversed(range(n)))]
    for i in range(len(form)-1):
        a=i*n
        for j in range(n):
            b=(j+1)%n
            if (i+j)%3==0:
                fs.extend(((a+j,a+b,a+n+j),(a+b,a+n+b,a+n+j)))
            else:
                fs.append((a+j,a+b,a+n+b,a+n+j))
    fs.append(tuple(range((len(form)-1)*n,len(form)*n)))
    return mesh(col,root.name+" · "+label,vs,fs,[mat],parent=root)

def arm_sweep(col, root, label, xyzr, mat, width_ratio=1.0):
    points=[Vector((x,y,z)) for x,y,z,_,_ in xyzr]
    n=18
    verts=[]
    for i,(p,(_,_,_,rx,ry)) in enumerate(zip(points,xyzr)):
        tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        v=tangent.cross(Vector((0,1,0))).normalized()
        if v.length<.2: v=tangent.cross(Vector((1,0,0))).normalized()
        w=tangent.cross(v).normalized()
        for j in range(n):
            a=2*pi*j/n; factor=1+.025*sin(5*a+i*.7)
            verts.append(tuple(p+v*(cos(a)*rx*factor*width_ratio)+w*(sin(a)*ry*factor)))
    fs=[tuple(reversed(range(n)))]
    for i in range(len(points)-1):
        base=i*n
        fs.extend((base+j,base+(j+1)%n,base+n+(j+1)%n,base+n+j) for j in range(n))
    fs.append(tuple(range((len(points)-1)*n,len(points)*n)))
    return mesh(col,root.name+" · "+label,verts,fs,[mat],smooth=True,parent=root)

def fixed_pedestal(col, root, typ, stone, rough, base):
    square=[
        (-.006,0,0,.46,.37),(.031,0,0,.49,.40),(.092,0,0,.49,.40),(.13,0,0,.468,.378),
        (.157,.005,.012,.421,.345),(.207,.007,.017,.414,.337),(.22,.009,.015,.394,.32)
    ]
    if typ == 3:
        form=[(0,1.0,0),(.17,.98,.01),(.38,.91,0),(.61,.84,.02),(.82,.9,.01),(1,.76,-.006)]
        carved_rock(col,root,"高起天然石台",rough,0,0,.005,1.21,.80,base,61,.08,form)
    else:
        lathe(col,root,"倒棱底座与细石收口",square,stone, n=24,corner=7)
        form=[(0,1.0,0),(.19,.95,0),(.56,.82,.025),(1,.76,.011)]
        carved_rock(col,root,"粗刻石台",rough,0,.014,.194,.72,.61,base-.18,220+typ,-.025,form)
    if typ==0:
        carved_rock(col,root,"跨步后的小石脊",rough,.255,.222,base-.035,.31,.37,.56,612,-.07,
                    [(0,1.,0),(.3,.85,0),(.63,.75,0),(1,.43,.02)])
    if typ==1:
        carved_rock(col,root,"衣后纵向石脊",rough,.271,.186,base-.023,.27,.39,.72,682,-.07,
                    [(0,1.,0),(.25,.88,0),(.56,.90,0),(1,.46,.035)])
    if typ==2:
        carved_rock(col,root,"栏侧石块拱形轮廓",rough,.28,.20,base-.034,.38,.35,.91,750,-.047,
                    [(0,1.,0),(.39,.98,0),(.71,.86,-.015),(1,.73,.005)])
    if typ==3:
        carved_rock(col,root,"与石台相接的前高石脊",rough,-.028,-.195,base-.09,.70,.48,1.18,825,.045,
                    [(0,1.,0),(.27,.82,0),(.58,.76,0),(.82,.93,-.045),(1,.65,-.045)])

def sculpture(col, at, typ, palette):
    label,(u,v),yaw,scale,pose=at
    carved,rough,crease=palette
    r=bpy.data.objects.new("秋时石像 · "+label,None)
    col.objects.link(r)
    r.empty_display_type="PLAIN_AXES"; r.empty_display_size=.35
    r.location=world(u,v,SOD_Z-.001)
    r.rotation_euler.z=ANGLE+radians(yaw)
    r["造型与方位"]=pose
    r["照片依据"]=PHOTO
    r["核实说明"]="校园尺度石雕外形；非人像扫描。未从照片读清铭刻的单尊不标姓名。"
    base=(.42,.38,.44,.75)[typ]
    fixed_pedestal(col,r,typ,carved,rough,base)
    bias=(-.027,.008,-.012,.005)[typ]
    o_z=lambda h:base+h*scale

    # Lower fabric and closed shoe profiles; west outer weight on one foot.
    fy=((-0.18,.079),(-.028,.027),(-.038,.04),(-.023,.021))[typ]
    fxx=((-0.153,.119),(-.119,.121),(-.122,.107),(-.116,.095))[typ]
    for j in (0,1):
        fx=fxx[j]; sy=fy[j]; hip=(-.117,.111)[j]+bias
        z=o_z
        lathe(col,r,"前置鞋型" if j==0 else "后置鞋型",[
            (z(-.014),fx,sy-.072,.084,.15),(z(.024),fx,sy-.079,.090,.169),
            (z(.061),fx,sy-.087,.091,.160),(z(.087),fx,sy-.055,.081,.12),
            (z(.104),fx,sy-.006,.066,.067)
        ],carved,n=24,corner=3.1)
        bend=(.052 if typ==0 and j==0 else .012)
        lathe(col,r,"左裤管褶" if j==0 else "右裤管褶",[
            (z(.075),fx,sy,.074,.074),(z(.159),fx,sy+.006,.074,.081),
            (z(.26),fx*.97,sy+.035,.076,.086),
            (z(.36),fx*.93,sy*.7+bend,.088,.090),
            (z(.46),fx*.94,sy*.42+bend,.087,.091),
            (z(.51),fx*.94,sy*.28+bend+.005,.093,.103),
            (z(.65),hip,sy*.15+.015,.110,.11),(z(.79),hip,.027,.114,.127),
            (z(.90),hip,.014,.119,.135),(z(1.01),hip,.018,.105,.112)
        ],carved,fold=.043,phase=typ*.7+j*2.0)
    # The top of the garment projects over the upper legs, not into the floor.
    long=(.76,.69,.81,.84)[typ]; b=(.010,-.006,.015,.012)[typ]
    torso=[
        (long,bias,.025,.206,.133),(long+.033,bias,.018,.223,.155),
        (.91,bias,.019,.209,.149),(1.03,bias,.023,.199,.142),
        (1.12,bias,.019,.212,.142),(1.25,bias,b,.221,.150),
        (1.36,bias,b-.008,.237,.151),(1.44,bias,b-.004,.250,.143),
        (1.50,bias,.010,.230,.127),(1.535,bias,.019,.161,.103),(1.56,bias,.024,.101,.075)
    ]
    lathe(col,r,"衣摆、肩线与躯干",[(o_z(h),x,y,a,b) for h,x,y,a,b in torso],carved,
          n=36,fold=.017,phase=.8*typ)
    # These layouts preserve the visible poses, including no gap between sleeve and wrist.
    profiles=[
        (
            [(-.204,.010,1.47,.087,.103),(-.251,-.018,1.355,.079,.086),(-.245,-.064,1.186,.064,.069),(-.210,-.089,1.147,.062,.061),(-.149,-.159,1.124,.058,.052),(-.075,-.202,1.152,.043,.042),(-.030,-.199,1.148,.034,.043)],
            [(.202,.008,1.466,.091,.099),(.262,-.013,1.35,.081,.086),(.269,-.019,1.204,.065,.070),(.238,-.064,1.147,.062,.061),(.179,-.131,1.125,.057,.048),(.090,-.182,1.117,.040,.039),(.044,-.197,1.105,.035,.035)]
        ),(
            [(-.211,.005,1.462,.085,.101),(-.265,.007,1.355,.078,.087),(-.277,-.006,1.205,.071,.074),(-.284,-.012,1.103,.066,.067),(-.278,-.025,.993,.057,.056),(-.267,-.035,.916,.044,.048),(-.258,-.042,.839,.037,.043)],
            [(.207,.008,1.471,.086,.10),(.247,.021,1.337,.080,.079),(.25,-.013,1.184,.063,.065),(.236,-.059,1.061,.057,.055),(.228,-.087,.971,.047,.047),(.219,-.095,.915,.039,.040)]
        ),(
            [(-.210,.013,1.466,.089,.101),(-.267,.038,1.351,.084,.080),(-.286,.049,1.185,.069,.069),(-.254,.104,1.135,.062,.061),(-.209,.149,1.078,.048,.051),(-.149,.173,1.057,.039,.041)],
            [(.208,.015,1.469,.086,.100),(.257,.029,1.362,.074,.080),(.280,.085,1.194,.070,.067),(.253,.128,1.145,.063,.064),(.193,.174,1.099,.052,.050),(.123,.184,1.072,.040,.041)]
        ),(
            [(-.202,-.006,1.467,.086,.101),(-.254,-.058,1.361,.084,.080),(-.248,-.117,1.197,.068,.069),(-.209,-.159,1.13,.061,.064),(-.153,-.208,1.110,.058,.053),(-.101,-.270,1.107,.043,.046)],
            [(.194,.003,1.467,.090,.104),(.251,-.043,1.348,.083,.079),(.255,-.101,1.184,.071,.068),(.222,-.143,1.115,.062,.065),(.169,-.207,1.101,.056,.051),(.112,-.262,1.108,.041,.045)]
        ),
    ][typ]
    for i,p in enumerate(profiles):
        px,py,pz,_,_=p[-1]
        g=[(x+bias,y,o_z(z),a,b) for x,y,z,a,b in p]
        arm_sweep(col,r,("左袖与左臂","右袖与右臂")[i],g,carved)
        lathe(col,r,("左掌","右掌")[i],[
            (o_z(pz-.069),px+bias,py-.005,.015,.030),
            (o_z(pz-.045),px+bias,py-.012,.034,.037),
            (o_z(pz+.006),px+bias,py-.003,.039,.035),
            (o_z(pz+.032),px+bias,py,.025,.028)
        ],carved,n=16,fold=.008)
    # Broad lapel edge or tunic closure rendered in stone, not painted.
    z=o_z
    collar=[(-.081, -.058,z(1.537)),(-.048,-.091,z(1.49)),
            (-.014,-.133,z(1.432)),(.009,-.148,z(1.397))]
    other=[(.077,-.057,z(1.537)),(.051,-.095,z(1.486)),(.015,-.138,z(1.424))]
    arm_sweep(col,r,"左领襟浅刻",[(x+bias,y,z,.013,.010) for x,y,z in collar],crease)
    arm_sweep(col,r,"右领襟浅刻",[(x+bias,y,z,.013,.010) for x,y,z in other],crease)
    arm_sweep(col,r,"前衣襟线",[(bias+.01,-.146,z(h),.008,.012) for h in (1.435,1.325,1.20,1.095,.975)],crease)
    if typ in (0,3):
        span=((-0.087,.095),(-0.104,.086))[typ==3]
        y=-.177 if typ==0 else -.247
        arm_sweep(col,r,"双手之间的短石刻横面",[(span[0],y,z(1.116),.022,.031),
                  (sum(span)*.5,y-.006,z(1.122),.021,.03),(span[1],y,z(1.114),.022,.03)],rough)
    hx=bias+(-.013,.009,.014,-.011)[typ]; hy=(.001,.016,.017,-.036)[typ]
    lathe(col,r,"领口内颈项",[(z(1.511),hx,hy,.075,.068),(z(1.565),hx,hy+.005,.067,.066),
                              (z(1.633),hx,hy-.009,.066,.067),(z(1.663),hx,hy-.011,.058,.059)],carved)
    head=[(1.626,.042,.049,-.03),(1.644,.059,.060,-.022),(1.670,.085,.073,-.005),
          (1.710,.096,.079,.0),(1.746,.100,.087,.005),(1.791,.095,.084,.009),
          (1.830,.080,.078,.011),(1.859,.054,.060,.010),(1.872,.020,.025,.011)]
    lathe(col,r,"颧部、下颌与头顶",[(z(h),hx,hy+y,a,b) for h,a,b,y in head],carved,n=36)
    lathe(col,r,"石刻鼻脊",[(z(1.696),hx,hy-.083,.020,.015),(z(1.709),hx,hy-.096,.025,.024),
                           (z(1.732),hx,hy-.090,.018,.018),(z(1.760),hx,hy-.079,.015,.014),
                           (z(1.773),hx,hy-.070,.008,.008)],carved,n=16)
    for sig in (-1,1):
        lathe(col,r,"耳廓"+str(sig),[(z(1.690),hx+sig*.082,hy+.009,.012,.016),
              (z(1.712),hx+sig*.094,hy+.017,.018,.019),(z(1.746),hx+sig*.091,hy+.012,.017,.017),
              (z(1.756),hx+sig*.081,hy+.010,.010,.013)],carved,n=16)
    return r

def apply_qiushi_forecourt(scene, parent):
    """Add one contained ground- and statue-layer without changing campus objects."""
    old=bpy.data.collections.get(NAME)
    if old is not None:
        raise ValueError(NAME+" already exists; refusing a duplicate layer")
    col=bpy.data.collections.new(NAME)
    parent.children.link(col)
    col["方位"]="图书馆 B016 南门外，摇篮路北侧；东西各两尊"
    col["来源"]=PHOTO+" | "+NOTICE+" | "+FOUNDERS
    col["几何范围"]="草坪分带和姿势来自全景；尺寸为相对 B016 主阶的估测，非测绘坐标。"
    turf=material("苏绿草地基底",(.109,.181,.041),grain=.32,relief=.024,scale=2.8)
    edge=material("浅灰窄路沿",(.257,.247,.219),grain=.12,relief=.009,scale=18)
    joint=material("地砖接缝",(.170,.163,.149))
    pavers=[material("细灰石板 "+str(i),co,grain=.09,relief=.006,scale=23)
        for i,co in enumerate(((.36,.344,.308),(.338,.324,.293),(.379,.361,.327)))]
    grass=[material("短草叶 "+str(i),co) for i,co in enumerate(
        ((.069,.130,.025),(.105,.170,.041),(.142,.207,.046),(.181,.242,.057)))]
    carved=material("石雕暖白面",(.612,.585,.511),rough=.83,grain=.105,relief=.009,scale=30)
    rough=material("原凿石座灰奶色",(.514,.488,.415),rough=.88,grain=.20,relief=.035,scale=15)
    crease=material("同质衣襟",(.575,.547,.482),rough=.84,grain=.07,relief=.008,scale=28)
    for i,(label,poly) in enumerate(LAWN):
        bed=slab(col,"秋时草带 · "+label,poly,-.031,SOD_Z,turf)
        bed["草坡形态"]="低矮齐整地表，前后两段由灰石横向步道分开"
        edging(col,label,poly,edge)
        tuft_field(col,label,poly,[j[1] for j in FIGURES],grass,52+i)
    for row in PAVERS:
        tiles(col,*row,joint,pavers)
    for i,at in enumerate(FIGURES):
        sculpture(col,at,i,(carved,rough,crease))
    return col

def verify_qiushi_forecourt(scene):
    col=bpy.data.collections[NAME]
    dg=bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    count=0
    def cast(u,v,top=8):
        nonlocal count
        count+=1
        hit,pt,_,_,obj,_=scene.ray_cast(dg,Vector(world(u,v,top)),Vector((0,0,-1)),distance=12)
        assert hit,(u,v)
        return obj,pt
    for label,poly in LAWN:
        uc=sum(i[0] for i in poly)/len(poly); vc=sum(i[1] for i in poly)/len(poly)
        for q in (-2.1,-1.22,0,.97,2.02):
            o,p=cast(uc+q,vc)
            assert o.name in ("秋时草带 · "+label,"秋时实叶短草 · "+label) and .112<=p.z<=.167,(o.name,p.z)
        assert len(bpy.data.objects["秋时草缘 · "+label].data.polygons)>60
        assert len(bpy.data.objects["秋时实叶短草 · "+label].data.polygons)>350
    for label,x0,x1,y0,y1 in PAVERS:
        for j in range(1,8):
            o,p=cast(x0+(x1-x0)*j/8, y0+(.28 if j%2 else .69)*(y1-y0))
            assert o.name in ("秋时灰石板 · "+label,"秋时铺装底 · "+label) and .015<p.z<.030,(o.name,p.z)
    for label,(u,v),_,_,_ in FIGURES:
        r=bpy.data.objects["秋时石像 · "+label]
        assert len(r.children)>=18 and all(o.type=="MESH" for o in r.children)
        crown=[o for o in r.children if o.name.endswith("颧部、下颌与头顶")][0]
        loc=r.matrix_world.translation.copy()
        loc.z=8
        hit,pt,_,_,o,_=scene.ray_cast(dg,loc,Vector((0,0,-1)),distance=12)
        count+=1
        assert hit and o==crown and 2.28<pt.z<2.81,(r.name,o.name if hit else None,pt.z)
        for du,dv in ((-.69,.04),(.67,.06),(-.05,.69),(.06,-.68)):
            o,p=cast(u+du,v+dv)
            assert "草带" in o.name or "短草" in o.name,(o.name,p.z)
        sole=[r.matrix_world @ Vector(bb) for o in r.children if o.name.endswith("趾") or o.name.endswith("鞋型") for bb in o.bound_box]
        assert sole and min(p.z for p in sole)>SOD_Z+.30
        assert any("石台" in o.name for o in r.children)
    for u in (-31,-24,-16,-8,0,8,17,25,31):
        o,p=cast(u,-19)
        assert not o.name.startswith("秋时"),(o.name,p.z)
    for u in (-8,0,8):
        o,p=cast(u,.72)
        assert o.name.startswith("B016") and p.z>.10,(o.name,p.z)
    print("QIUSHI FORECOURT: 4 figured stone sites; 4 grass ribbons; 3 grade walks;",
          len([o for o in col.objects if o.type=="MESH"]),"editable meshes;",count,"scene contact/negative-control rays")

if __name__ == "__main__":
    import sys
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]=="verify":
        verify_qiushi_forecourt(bpy.context.scene)
