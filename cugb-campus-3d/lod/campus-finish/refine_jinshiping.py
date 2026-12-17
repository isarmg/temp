"""图书馆对面金石坪：保留道路，实景复核的草坪、修剪绿篱及一座红基矿石。"""
import math
import random
import sys

import bpy
from mathutils import Vector

COL="47 · 金石坪 · 操场北侧已核植栽与矿石"
ROOT="金石坪 · 051现状环境"
TRUNK="高大杨树 · 微弯树干"
WASH="金石坪 · 摇篮路树干涂白"
CAM=(247.5,117.3)  # 图书馆台阶中心、东南翼转角，双方位交会的模型约束
X0=CAM[0]
SAFE_Y=119.25
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
PLANT="https://www.cugb.edu.cn/xynews/43760.jhtml"
NEWS="https://www.cugb.edu.cn/xynews/43236.jhtml"


def bounds(o):
    co=[o.matrix_world @ Vector(p) for p in o.bound_box]
    return [tuple(fn(p[i] for p in co) for i in range(3)) for fn in (min,max)]


def coord(x,y,z):
    # y is at origin of this short local strip; align the beds to mapped avenue slope.
    return (x,y+(x-X0)*.034,z)


def build_mat(name, c1, c2, scale, rough, bump):
    m=bpy.data.materials.new("金石坪 · "+name)
    m.diffuse_color=(*c2,1.0)
    m.use_nodes=True
    n=m.node_tree.nodes
    l=m.node_tree.links
    bs=n.get("Principled BSDF")
    bs.inputs["Roughness"].default_value=rough
    geo=n.new("ShaderNodeNewGeometry")
    noise=n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=3.0
    l.new(geo.outputs["Position"],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.18
    ramp.color_ramp.elements[0].color=(*c1,1.0)
    ramp.color_ramp.elements[1].position=.79
    ramp.color_ramp.elements[1].color=(*c2,1.0)
    l.new(noise.outputs["Fac"],ramp.inputs[0]);l.new(ramp.outputs["Color"],bs.inputs["Base Color"])
    fine=n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value=max(37.0,scale*3.5)
    fine.inputs["Detail"].default_value=2.0
    l.new(geo.outputs["Position"],fine.inputs["Vector"])
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.42; b.inputs["Distance"].default_value=bump
    l.new(fine.outputs["Fac"],b.inputs["Height"]);l.new(b.outputs["Normal"],bs.inputs["Normal"])
    return m


def make_wash(old, stem):
    # Material only. The original wood data and geometry stay intact. Blend limewash
    # with the old bark albedo and leave original relief and material coordinates.
    m=old.copy();m.name=WASH
    nt=m.node_tree
    n=nt.nodes
    l=nt.links
    sh=n.get("Principled BSDF")
    original=sh.inputs["Base Color"].links[0].from_socket
    g=n.new("ShaderNodeNewGeometry")
    xyz=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Position"],xyz.inputs[0])
    tex=n.new("ShaderNodeTexNoise");tex.label="手刷不齐的上缘"
    tex.inputs["Scale"].default_value=9.7
    tex.inputs["Detail"].default_value=2.2
    l.new(g.outputs["Position"],tex.inputs["Vector"])
    def op(mode, a, b):
        t=n.new("ShaderNodeMath");t.operation=mode
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):t.inputs[i].default_value=v
            else:l.new(v,t.inputs[i])
        return t.outputs["Value"]
    z=op("ADD",xyz.outputs["Z"],op("MULTIPLY",tex.outputs["Fac"],.18))
    top=op("LESS_THAN",z,1.12)
    lo=op("GREATER_THAN",xyz.outputs["X"],163)
    hi=op("LESS_THAN",xyz.outputs["X"],365)
    mask=op("MULTIPLY",top,op("MULTIPLY",lo,hi))
    tint=n.new("ShaderNodeMixRGB");tint.label="低段白灰染色，保留树皮"
    tint.inputs[1].default_value=(.71,.72,.66,1)
    tint.inputs[2].default_value=(.33,.30,.245,1)
    f=n.new("ShaderNodeMapRange");f.label="微斑驳，不抹平树皮"
    f.inputs["From Min"].default_value=.54
    f.inputs["From Max"].default_value=.84
    f.inputs["To Max"].default_value=.40
    l.new(tex.outputs["Fac"],f.inputs[0]);l.new(f.outputs[0],tint.inputs[0])
    mix=n.new("ShaderNodeMixRGB");mix.label="056至已见图书馆对面：涂白 ≈ 1 m"
    l.new(mask,mix.inputs[0]);l.new(original,mix.inputs[1]);l.new(tint.outputs[0],mix.inputs[2])
    l.new(mix.outputs[0],sh.inputs["Base Color"])
    stem.data.materials[0]=m
    stem["金石坪涂白依据"]="校方056/6664862 b/r、051/6664867 f/l/b/r 和049原面，保留原树干和全高树皮凹凸。"
    return m


class Patch:
    def __init__(self, scene, parent):
        self.scene=scene
        self.c=bpy.data.collections.new(COL);parent.children.link(self.c)
        self.empty=bpy.data.objects.new(ROOT,None);self.c.objects.link(self.empty)
        self.empty["场景"]=SOURCE
        self.empty["绿化校方记录"]=PLANT
        self.empty["矿石与基座证据"]=NEWS
        self.empty["锚点"]="051/6664867 的图书馆 B016 台阶中心与东南翼转角，依方位交会估算模型位置，绿篱与草坪尺寸由可见比例近似。"
        self.empty["范围"]="仅051矿石与相邻短绿带；不挪道路或座椅，不重建未定位的其余十三件金石坪标本。"
    def mesh(self,label,vs,fs,mats,idx=None,smooth=False):
        name="金石坪 · "+label
        d=bpy.data.meshes.new(name); d.from_pydata(vs,[],fs);d.update()
        for m in mats:d.materials.append(m)
        if idx is not None:
            for f,mi in zip(d.polygons,idx): f.material_index=mi
        if smooth:
            for f in d.polygons: f.use_smooth=True
        o=bpy.data.objects.new(name,d);self.c.objects.link(o);o.parent=self.empty
        return o
    def prism(self,label,xy,lz,hz,m,bevel=0):
        vs=[coord(x,y,z) for z in (lz,hz) for x,y in xy]; k=len(xy)
        fs=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
        o=self.mesh(label,vs,fs,[m])
        if bevel:
            q=o.modifiers.new("可调石材倒角",'BEVEL');q.width=bevel;q.segments=2
            q=o.modifiers.new("稳定面法线",'WEIGHTED_NORMAL');q.keep_sharp=True
        return o
    def stripe(self,label,start,end,w,bot,top,mat):
        ax,ay=start;bx,by=end;d=math.hypot(bx-ax,by-ay)
        dx,dy=-(by-ay)*w/d/2,(bx-ax)*w/d/2
        return self.prism(label,[(ax-dx,ay-dy),(bx-dx,by-dy),(bx+dx,by+dy),(ax+dx,ay+dy)],bot,top,mat,.008)


def lawns(p,grass,pave):
    # Narrow bands in the photograph divide the lawn, rather than a wide path
    # to the track. The northern row runs straight and parallel to the road.
    ymin,ymax=108.72,117.02
    beds=[
        ("西侧草坪",[(239.48,ymin),(244.4,ymin),(244.8,ymax),(240.07,ymax)]),
        ("中央西草坪",[(244.53,ymin),(246.48,ymin),(246.25,ymax),(244.94,ymax)]),
        ("中央东草坪",[(249.05,ymin),(252.96,ymin),(253.16,ymax),(249.05,ymax)]),
        ("东侧草坪",[(253.1,ymin),(258.20,ymin),(258.18,ymax),(253.3,ymax)]),
    ]
    for label,poly in beds:p.prism(label,poly,-.027,.022,grass)
    p.stripe("草坪北侧平条收边",(240.08,117.07),(258.18,117.07),.13,-.025,.048,pave)
    p.stripe("西侧细条收边",(244.47,ymin),(244.87,ymax),.132,-.025,.044,pave)
    p.stripe("东侧细条收边",(253.02,ymin),(253.23,ymax),.132,-.025,.044,pave)
    p.prism("矿石前灰板铺地",[(246.25,112.58),(249.15,112.58),(249.15,117.10),(246.11,117.10)],-.026,.047,pave,.008)
    # This replaces only the local visually confirmed paver tone, never street pavement.
    walk=p.prism("矿石前近景步道砖",[(240.08,117.135),(258.18,117.135),(258.18,118.86),(240.08,118.86)],-.026,.071,pave,.007)
    nt=pave.node_tree;n=nt.nodes;l=nt.links
    sh=n.get("Principled BSDF")
    ramp=sh.inputs["Base Color"].links[0].from_socket
    g=n.new("ShaderNodeNewGeometry")
    vv=n.new("ShaderNodeVectorMath");vv.operation="MULTIPLY";vv.inputs[1].default_value=(3.80,6.12,0.0)
    l.new(g.outputs['Position'],vv.inputs[0])
    brick=n.new("ShaderNodeTexBrick");brick.offset=.5;brick.offset_frequency=2
    for field,val in (("Scale",1.),("Brick Width",1.),("Row Height",1.),("Mortar Size",.020),("Mortar Smooth",.009)):
        brick.inputs[field].default_value=val
    brick.inputs["Color2"].default_value=(.27,.292,.267,1)
    brick.inputs["Mortar"].default_value=(.131,.148,.13,1)
    l.new(ramp,brick.inputs["Color1"])
    l.new(vv.outputs[0],brick.inputs["Vector"])
    l.new(brick.outputs["Color"],sh.inputs["Base Color"])
    walk["几何范围"]="铺面仅贴原人行侧，横向与摇篮路路缘线留开。"


def plants(p,greens):
    rng=random.Random(6664867)
    verts=[]; faces=[]; mats=[]
    step=.098
    # Dense, low and clipped along the field; leaf planes instead of round plant proxies.
    for i in range(5500):
        x=239.78+(i%207)*step+rng.uniform(-.066,.066)
        a=rng.uniform(-.265,.265)
        midy=108.88
        top=.461+.030*math.sin(x*1.35)+.021*math.sin(x*3.93)
        z=rng.uniform(.16,top)
        if i%11==0:z=top+rng.uniform(-.013,.016)
        y=midy+a
        t=rng.uniform(-math.pi,math.pi)
        w=rng.uniform(.030,.058);length=rng.uniform(.062,.108)
        ux,uy=math.cos(t),math.sin(t)
        vx,vy=-uy,ux
        u=rng.uniform(-.042,.043)
        k=len(verts)
        verts.extend((coord(x-ux*length/2,y-uy*length/2,z-u),
                      coord(x+vx*w/2,y+vy*w/2,z-.010),
                      coord(x+ux*length/2,y+uy*length/2,z+u),
                      coord(x-vx*w/2,y-vy*w/2,z-.010),
                      coord(x,y,z+.009)))
        faces.extend([(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)])
        j=rng.choice((0,0,0,1,1,2));mats.extend([j]*4)
    p.mesh("矮绿篱修剪面 · 折叶",verts,faces,greens,mats)
    soil=greens[0]
    p.prism("绿篱枝底",[(239.78,108.78),(260.02,108.78),(260.02,109.02),(239.78,109.02)],-.027,.298,soil,.035)


def stone(p,granite,ore,gray):
    p.prism("红花岗岩座 · 下层",[(246.53,113.41),(248.54,113.41),(248.54,115.48),(246.53,115.48)],.046,.280,granite,.028)
    plinth=p.prism("红花岗岩座 · 顶缘",[(246.49,113.38),(248.58,113.38),(248.58,115.51),(246.49,115.51)],.276,.342,granite,.024)
    plinth["材料"]="金石坪中国红花岗岩底座；厚度由全景相对比例估定。"
    # Interpolate Asymmetrical clefts through actual stone mass. No source texture required.
    rng=random.Random(66469)
    verts=[];f=[];ss=[]
    rings=[
        (.335,.86,.77,.03,-.05),
        (.483,.91,.80,.02,-.13),
        (.822,.92,.79,-.006,-.085),
        (1.185,.87,.69,-.017,-.019),
        (1.356,.64,.58,-.096,-.027),
        (1.421,.39,.35,-.219,.026),
    ]
    n=13; cx=247.49;cy=114.39; phi=.24
    for j,(z,r1,r2,dx,dy) in enumerate(rings):
        for i in range(n):
            a=math.tau*i/n
            rr=1+rng.uniform(-.103,.107)+.073*math.sin(3*a-1)
            ix=rr*r1*math.copysign(abs(math.cos(a))**.70,math.cos(a))
            iy=rr*r2*math.copysign(abs(math.sin(a))**.74,math.sin(a))
            verts.append(coord(cx+dx+math.cos(phi)*ix-math.sin(phi)*iy,
                               cy+dy+math.sin(phi)*ix+math.cos(phi)*iy,
                               z+rng.uniform(-.050,.052)*(j>0)))
    for j in range(len(rings)-1):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n
            c,d=(j+1)*n+(i+1)%n,(j+1)*n+i
            f.extend(((a,b,d),(b,c,d)) if (i+j)%2 else ((a,b,c),(a,c,d)))
            ss.extend((0,0) if rng.random()>.19 else (0,1))
    f.append(tuple(range(n-1,-1,-1)));ss.append(0)
    f.append(tuple((len(rings)-1)*n+i for i in range(n)));ss.append(1)
    o=p.mesh("矽卡岩型铜多金属矿石",verts,f,ore,ss)
    o["校方识别"]="6664867全景热点：西藏冈底斯铜矿带甲玛矿区；非摇篮题字石。"
    # Slanted stand at the east side of the specimen (panorama left face).
    plaque=p.mesh("东侧斜面解说牌",
        [coord(x,y,z) for x,y,z in [
         (248.98,115.15,.020),(249.53,115.15,.020),(249.53,115.56,.020),(248.98,115.56,.020),
         (248.98,115.06,.726),(249.53,115.06,.726),(249.53,115.45,.535),(248.98,115.45,.535)]],
        [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[gray])
    plaque["标本说明"]=o["校方识别"]


def apply_jinshiping(scene,parent=None):
    if bpy.data.collections.get(COL):raise ValueError("Jinshiping already applied")
    stem=scene.objects.get(TRUNK)
    if not stem or len(stem.data.materials)!=1:raise ValueError("Expected native Yaolan poplar trunks")
    p=Patch(scene,parent or scene.collection)
    make_wash(stem.data.materials[0],stem)
    grass=build_mat("修剪短草",(0.063,.117,.013),(.158,.266,.042),.65,.94,.011)
    pave=build_mat("浅灰窄砖与条石",(.203,.213,.181),(.37,.376,.317),11,.89,.008)
    gs=[build_mat("绿篱叶 "+k,*cols,36,.89,.003) for k,cols in (
        ("阴",((.015,.050,.012),(.052,.106,.023))),
        ("中",((.043,.091,.016),(.134,.228,.032))),
        ("亮",((.074,.143,.021),(.184,.277,.041))))]
    granite=build_mat("中国红花岗岩座",(.125,.032,.018),(.286,.081,.057),38,.71,.007)
    ore=[build_mat("灰绿铜矿石",(.079,.085,.059),(.254,.260,.184),7.6,.97,.025),
         build_mat("铜矿团块细脉",(.125,.122,.086),(.327,.301,.202),11,.93,.019)]
    plate=build_mat("浅色斜牌",(.153,.165,.147),(.47,.50,.421),11,.89,.005)
    lawns(p,grass,pave)
    stone(p,granite,ore,plate)
    plants(p,gs)
    bpy.context.view_layer.update()
    return p.c


def check_jinshiping(scene):
    c=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    basin=[o for o in c.objects if o.type=="MESH"]
    for o in basin:
        a,b=bounds(o)
        assert b[1]<SAFE_Y and a[0]>238 and b[0]<261
        assert not o.hide_render and not o.hide_get()
    rock=c.objects["金石坪 · 矽卡岩型铜多金属矿石"]
    base=c.objects["金石坪 · 红花岗岩座 · 顶缘"]
    assert bounds(rock)[0][2]<bounds(base)[1][2]
    assert len(rock.data.polygons)>110
    assert len(c.objects["金石坪 · 矮绿篱修剪面 · 折叶"].data.polygons)==22000
    assert scene.objects[TRUNK].data.materials[0].name==WASH
    samples=((241,114,"草坪"),(245.73,114,"草坪"),(252,113,"草坪"),(254.83,112,"草坪"),
             (248.5,116.6,"灰板"),(250,118.43,"步道砖"),(247.5,114.36,"矿石"),
             (252,108.85,"绿篱"),(238,114,None),(254,120.85,None),
             (254,123.5,None),(254,127.65,None))
    for x,y,name in samples:
        p=Vector(coord(x,y,2))
        hit,pt,nn,face,o,om=scene.ray_cast(d,p,Vector((0,0,-1)),distance=2.3)
        assert hit, (x,y)
        if name: assert o.name.startswith("金石坪 · ") and name in o.name,(x,y,name,o.name)
        else: assert not o.name.startswith("金石坪 · "),(x,y,o.name)
    return {"editable_meshes":len(basin),"checks":len(samples),"stone_facets":len(rock.data.polygons)}


if __name__=="__main__":
    out=sys.argv[sys.argv.index("--")+1]
    s=bpy.context.scene
    if out!="verify":
        apply_jinshiping(s)
    print("CUGB Jinshiping",check_jinshiping(s),flush=True)
    if out!="verify":
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
