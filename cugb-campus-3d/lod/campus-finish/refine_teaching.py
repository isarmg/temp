"""B105 and B019, photographic facade studies for the CUGB east campus.

No network, source images, external fonts, scripts or animation data are
needed to build. Wall coordinates follow the four actual footprint edges.
The accompanying TEACHING.md separates observations from design estimates.
"""
import math
import bpy
from mathutils import Vector
from facade_landmarks import Block, Batches, collection, noise_mat, rgb, SOURCE

BUILDINGS={
    "B019":("w299166720","探工楼（教12楼）",34.80,33.0,
            "6664844/b,l  6664845/b,l  6664916/r",
            "北面教12楼门牌、两处门洞、方砖浅蓝分带、角部折窗及出挑、外机、明装落水管。"),
    "B105":("w1213749876","地调楼（教14楼）",21.5,60.0,
            "6664917/r,b  6664916/f  6664915/l  6664859/f,r  6664860/f,l  6664843/f  6664842/r",
            "双侧玻璃雨篷；东面入口竖窗及横带；南端底层穿行；灰石基座、明色分板、机位花罩。"),
}

def palette():
    mats={}
    for k,name,a,b,rough,metal in [
        ("white","浅灰外墙板","d3d4d1","f8f8ef",.65,.02),
        ("cold","浅灰拼缝","a4a7a7","c2c6c4",.78,.03),
        ("stone","玄灰花岗岩","464749","837e77",.46,.06),
        ("pave","踏步花岗岩","8d8983","cbc3b4",.65,.04),
        ("edge","浅色铝合金","bec2bc","fcfcf4",.38,.39),
        ("silver","不锈钢","838686","d8ddd8",.29,.67),
        ("tint","幕墙铝压条","454e51","87918e",.26,.53),
        ("box","象牙色机壳","a6a7a0","f5efd9",.56,.18),
        ("dark","缝隙和风口","27292b","646667",.53,.08),
        ("ink","靛蓝楼牌","133969","1f5dad",.42,.17),
        ("cyan","湖绿入口标","008897","13b1c1",.45,.09),
        ("roof","暖灰屋面","8c8e89","b9b5a8",.78,.01),
    ]:
        mats[k]=noise_mat("教学楼 · "+name,a,b,rough,5,105,.0016,metal)
    for idx,cl in enumerate(("647e81","8f9d98","72867d","5c737a","a4b1aa","4a6065",
                            "314954","39586a","466976","233f50","517786","192932")):
        mat=bpy.data.materials.new("教学楼 · 分片玻璃 %d"%idx)
        mat.use_nodes=True
        mat.diffuse_color=rgb(cl)
        p=mat.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=rgb(cl)
        p.inputs["Roughness"].default_value=.12+.012*(idx%4)
        p.inputs["Metallic"].default_value=.34
        p.inputs["Coat Weight"].default_value=.48
        p.inputs["Coat Roughness"].default_value=.07
        mats[idx]=mat
    m=bpy.data.materials.new("教学楼 · 浅绿夹胶玻璃")
    m.use_nodes=True
    m.diffuse_color=rgb("b2d4d5")
    t=m.node_tree
    mix=t.nodes.new("ShaderNodeMixShader")
    tr=t.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value=rgb("c7e1de")
    p=t.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=rgb("a4c9ce")
    p.inputs["Roughness"].default_value=.14
    mix.inputs[0].default_value=.68
    t.links.new(p.outputs[0],mix.inputs[1])
    t.links.new(tr.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes.get("Material Output").inputs["Surface"])
    mats["sky"]=m
    return mats


FACES=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

class Building(Block):
    def __init__(self,scene,data,mats,code):
        osm,name,w,d,stations,features=BUILDINGS[code]
        rec=next(v for v in data["buildings"] if v.get("archive_code")==code)
        self.id=code
        self.root=next(o for o in scene.objects if o.get("档案编号")==code)
        if rec["key"]!=osm or self.root.get("地图ID")!=osm or self.root.type!="MESH":
            raise ValueError("Unexpected building "+code)
        if any(o.get("立面归属")==code for o in self.root.children):
            raise ValueError("Apply teaching studies only once to the base scene")
        self.col=collection(code+" · "+name+" | 教学立面", self.root.users_collection[0])
        self.col["全景图集"]=SOURCE
        self.col["参考站号及立方体面"]=stations
        self.col["可见特征"]=features
        self.col["精度说明"]=("依照校方楼号与全景辨认外貌，沿用原图层估高。"
                              "开间尺度、窗格、机位、背面和屋面按照片节奏估设；非实测。")
        self.b=Batches(self.col)
        self.mat=mats
        self.x=w*.5
        self.y=d*.5
        self.z=rec["base"]+.04
        self.h=rec["height"]-rec["base"]
        ring=rec["polygon"][0]
        assert len(ring)==4
        by_y=sorted(ring,key=lambda p:p[1])
        sw,se=sorted(by_y[:2])
        nw,ne=sorted(by_y[2:])
        self.ring=[Vector((*p,self.z)) for p in (sw,se,nw,ne)]
        self.u=(self.ring[1]-self.ring[0]).normalized()
        self.root["全景校对"]=stations
        self.root["立面判读"]=features

    def p(self,x,y,z):
        # Bilinear frame: maintain the slight taper of B105, preserve all four
        # original footprint corners rather than forcing a regular rectangle.
        s=.5+.5*x/self.x
        t=.5+.5*y/self.y
        sw,se,nw,ne=self.ring
        return sw.lerp(se,s).lerp(nw.lerp(ne,s),t)+Vector((0,0,z))

    def box(self,label,k,x,y,z,dx,dy,dz,angle=0):
        c,s=math.cos(angle),math.sin(angle)
        self.surf(label,k,[(x+(i*c*dx-j*s*dy)/2,y+(i*s*dx+j*c*dy)/2,z+h*dz/2)
                           for h in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],FACES)

    def body(self,label,k,x0,x1,y0,y1,z0,z1):
        self.box(label,k,(x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5,x1-x0,y1-y0,z1-z0)

    def finish(self):
        out=super().finish()
        # A reversible mask retains the unmodified archive mesh, its bounds in
        # source data and identifiers. It is important for the actual passage.
        grp=self.root.vertex_groups.new(name="原始整块体量（取消遮罩即可恢复）")
        grp.add(list(range(len(self.root.data.vertices))),1.0,"REPLACE")
        mod=self.root.modifiers.new(name="隐藏原始实心体量",type="MASK")
        mod.vertex_group=grp.name
        mod.invert_vertex_group=True
        old=[o for o in self.root.children if o.type=="MESH" and
             " · 示意门窗" in o.name and self.root["地图ID"] in o.name]
        for ob in old:
            ob.hide_render=True
            ob.hide_viewport=True
        out["superseded"]=len(old)
        return out

class Wall:
    """Local tangent coordinate t increases north on E/W, east on N/S."""
    def __init__(self,g,side,offset=0):
        self.g=g
        self.side=side
        self.sign=1 if side in ("E","N") else -1
        self.ew=side in ("E","W")
        self.axis=(g.x if self.ew else g.y)+offset
        self.right=1 if side in ("E","S") else -1

    def p(self,t,d,z):
        a=self.sign*(self.axis+d)
        return (a,t,z) if self.ew else (t,a,z)

    def __call__(self,label,k,t,d,z,w,b,h):
        dx,dy=(b,w) if self.ew else (w,b)
        self.g.box(label,k,*self.p(t,d,z),dx,dy,h)

    def pipe(self,label,k,a,b,r,n=7):
        self.g.tube(label,k,self.p(*a),self.p(*b),r,n=n)

    def beam(self,label,k,a,b,w,h):
        self.g.beam(label,k,self.p(*a),self.p(*b),w,h)


# Closed-world hand-drawn lettering; the logo and unreadable small print
# of the institution signs are not copied or invented.
GLYPHS={
    "1":"3.4,3.2 6.2,1 6.2,11;3,11 9.5,11",
    "2":"1.8,3 3.2,1.4 6,1 8.6,1.4 10,3.5 8.9,5.4 1.6,11 10.7,11",
    "4":"8.1,11.2 8.1,.9 1.6,8 10.7,8",
    "教":".9,2.4 5.2,2.4;3,1 3,4.4;.3,4.4 6,4.4;5.6,1.4 3.2,4.8 .4,6.8;1.8,6 5.3,6 3.6,7.7 3.6,11.2 2,11;.4,9 6,8;8.4,.7 6.6,5.4;7.6,3 11.7,3;10.5,3 9.8,6.5 8.4,9.2 6.1,11.4;7.4,4.6 8.5,7.7 11.7,11.1",
    "楼":".3,3.8 4.5,3.8;2.7,.7 2.7,11.7;2.7,4.1 .3,8.5;2.9,4.7 4.4,6.8;4.5,3.2 11.7,3.2;8,.4 8,6;5.2,.8 6.6,2.4;10.8,.7 9.4,2.4;7.6,3.4 4.7,5.9;8.5,3.4 11.7,5.8;4.4,7.4 11.6,7.4;7.5,6.2 5.8,9 10.8,11.4;10.2,7.6 8.5,10.1 4.7,11.5",
    "入":"4.3,1 6,2.5 7.5,6.8 11.7,11.1;6,3 4.5,7.3 .6,11.1",
    "口":"1.5,11.5 1.5,1.5 10.5,1.5 10.5,11.5;1.6,10.3 10.5,10.3",
}
def letters(b,label,k,text,t,d,z,h,spacing):
    for i,ch in enumerate(text):
        for chain in GLYPHS[ch].split(";"):
            pts=[]
            for pt in chain.split():
                u,v=map(float,pt.split(","))
                pts.append((t+b.right*((i-(len(text)-1)/2)*spacing+(u-6)*h/12),d,z-(v-6)*h/12))
            for a,c in zip(pts,pts[1:]):
                b.pipe(label,k,a,c,h*.037,5)

def number(b,t,z,which):
    label="立体门牌 · 教"+which+"楼"
    b(label+"衬板","edge",t,.172,z,1.49,.073,.518)
    b(label+"底色","ink",t-b.right*.271,.221,z+.043,1.012,.063,.445)
    letters(b,label,"white","教"+which+"楼",t-b.right*.292,.265,z+.091,.207,.212)
    b(label+"装饰线","white",t-b.right*.287,.261,z-.091,.749,.016,.019)
    letters(b,label,"ink",which,t+b.right*.492,.228,z,.262,.215)

# 6664843/f resolves the layered shape; 6664842/r confirms the same plaque
# near the northeast corner of the north wall. Keep the existing anchor.
B105_NORTH_PLAQUE=(8.15,6.24)


def north_number_14(b):
    t,z=B105_NORTH_PLAQUE
    r=b.right  # viewer's right along the facade, not +X
    label="立体门牌 · 教14楼"
    # The cream plate projects farther right and below the navy plate.
    # Nominal dimensions are scaled from the two photographs, not surveyed.
    b(label+"衬板","edge",t+r*.11,.039,z-.060,1.235,.082,.475)
    b(label+"底色","ink",t-r*.23,.083,z+.070,1.04,.072,.418)
    letters(b,label,"white","教14楼",t-r*.294,.124,z+.107,.184,.183)
    b(label+"装饰线","white",t-r*.296,.122,z-.053,.670,.013,.014)
    letters(b,label,"ink","14",t+r*.482,.085,z-.006,.267,.179)


def window(b,t,z,w=2.10,h=1.72,idx=0,tag="标准窗",bars=False):
    # Two separate sashes and transom, sill, returns and ground-floor guard.
    b(tag+" · 阴缝","dark",t,.015,z,w+.101,.059,h+.089)
    b(tag+" · 玻璃",idx%6,t,.056,z,w,.057,h)
    for q in (-1,1):
        b(tag+" · 窗框","edge",t+q*w*.5,.096,z,.071,.145,h+.111)
        b(tag+" · 窗框","edge",t,.102,z+q*h*.5,w,.159,.071)
    b(tag+" · 横梃","edge",t,.107,z+h*.263,w,.071,.057)
    b(tag+" · 竖梃","edge",t,.107,z,.067,.071,h)
    if w>2.4:
        for q in (-1,1):b(tag+" · 副梃","edge",t+q*w*.262,.107,z,.065,.085,h)
    b(tag+" · 窗台","cold",t,.129,z-h*.5-.066,w+.175,.29,.087)
    if bars:
        for j in range(1,8):
            b(tag+" · 细栏","silver",t+w*(j/8-.5),.206,z,.023,.033,h)
        b(tag+" · 细栏","silver",t,.21,z-h*.16,w,.053,.032)

def curtain(b,tag,lo,hi,z0,z1,cols,rows):
    w=(hi-lo)/cols
    h=(z1-z0)/rows
    for i in range(cols):
        t=lo+(i+.5)*w
        for j in range(rows):
            z=z0+(j+.5)*h
            b(tag+" · 玻璃",6+((i//2+3*j)%5),t,.133,z,w-.024,.208,h-.019)
            if (i+2*j)%11==4:
                b(tag+" · 开启扇","tint",t,.29,z+h*.424,w-.07,.17,.096)
        b(tag+" · 分隔","tint",t-w*.5,.26,(z0+z1)/2,.06,.129,z1-z0+.08)
    b(tag+" · 分隔","tint",hi,.26,(z0+z1)/2,.066,.136,z1-z0+.08)
    for j in range(rows+1):
        b(tag+" · 压条","silver",(lo+hi)/2,.253,z0+j*h,hi-lo,.068,.046)


def unit(b,t,z,enclosed):
    # Independent ventilated equipment unit or folded perforated screen.
    b("机位 · 外机","box",t,.312,z,.89,.527,.643)
    b("机位 · 进风面","dark",t-.13,.592,z,.524,.046,.512)
    for j in range(8):
        b("机位 · 风口肋","silver",t-.13,.623,z-.205+.059*j,.52,.036,.022)
    for q in (-1,1):
        b("机位 · 角钢","tint",t+q*.315,.306,z-.346,.058,.579,.052)
        if not enclosed:
            b.beam("机位 · 斜撑","tint",(t+q*.315,.492,z-.382),(t+q*.315,.018,z-.717),.032,.046)
    if not enclosed:return
    b("机位 · 孔板底托","cold",t,.414,z-.429,1.414,.87,.091)
    for q in (-1,1):
        b("机位 · 口沿","edge",t,.831,z+q*.389,1.402,.084,.079)
        b("机位 · 侧板","cold",t+q*.672,.432,z,.052,.815,.793)
    for i in range(11):
        b("机位 · 百孔格","edge",t-.64+.128*i,.821,z,.047,.051,.762)
    for j in range(6):
        b("机位 · 百孔格","edge",t,.823,z-.322+.128*j,1.326,.056,.042)


def canopy(b,tag,c,w,z,d,divs):
    for i in range(divs+1):
        t=c-w/2+w*i/divs
        b(tag+" · 挑梁","tint",t,d/2,z-.102,.103,d,.177)
        if i<divs:
            a=t+.013; e=t+w/divs-.013
            b.g.surf(tag+" · 玻璃","sky",[b.p(u,v,z) for u,v in ((a,.057),(e,.057),(e,d),(a,d))])
        if i in (1,divs-1):
            b.pipe(tag+" · 斜拉杆","silver",(t,.215,z+1.75),(t,d-.327,z+.041),.039)
            b(tag+" · 锚板","tint",t,.16,z+1.72,.192,.16,.241)
    for j in range(4):
        b(tag+" · 横梁","silver",c,d*(j+.03)/3.05,z-.112,w+.067,.075,.112)
    b(tag+" · 端肋","tint",c,d,z+.042,w+.089,.098,.121)

def portal(b,c,width,level,tag,steps=5,landing=1.01):
    b(tag+" · 洞口","dark",c,.103,level+1.85,width+.21,.162,3.77)
    for j in range(6):
        u=c+(j-2.5)*width/6
        b(tag+" · 镜面门扇",11,u,.214,level+1.242,width/6-.04,.099,2.46)
        b(tag+" · 门框","silver",u-width/12,.293,level+1.245,.079,.112,2.50)
        if j in (1,2,3,4):
            s=u+(.354 if j%2==0 else -.354)
            b(tag+" · 竖向拉手","silver",s,.417,level+1.24,.035,.044,.79)
            for z in (.892,1.59):b(tag+" · 拉手撑","silver",s,.35,level+z,.039,.149,.041)
    b(tag+" · 门框","silver",c+width*.5,.293,level+1.245,.079,.112,2.50)
    b(tag+" · 高侧窗",7,c,.198,level+3.105,width,.094,1.147)
    for i in (-1,1):b(tag+" · 顶窗梃","silver",c+i*width/6,.27,level+3.14,.047,.108,1.206)
    for z in (.055,2.49,3.692):b(tag+" · 横梁","silver",c,.27,level+z,width+.065,.134,.112)
    b(tag+" · 入口标","cyan",c,.32,level+2.715,.603,.073,.342)
    letters(b,tag+" · 入口字","white","入口",c,.372,level+2.715,.198,.242)
    b(tag+" · 顶台","pave",c,landing*.5,level/2,width+.95,landing,level)
    for i in range(steps):
        h=level*(steps-i)/(steps+1)
        t=landing+.153+.305*i
        b(tag+" · 石阶","pave",c,t,h*.5,width+1.12+i*.40,.309,h)
        b(tag+" · 防滑边","stone",c,t+.131,h-.019,width+1.13+i*.40,.045,.038)


def detail_14(g):
    a=g.x; h=g.h
    # East-west ground-level opening observed from opposite ends. The structural
    # datum uses the OSM ring. The corridor width, height and lighting are visual.
    ta,tb=-29.10,-24.66
    g.body("南端 · 贯通门洞外壁","stone",-a,a,-30,ta,.0,4.71)
    g.body("底层 · 玄灰石墙","stone",-a,a,tb,30,.0,4.71)
    g.body("教14楼 · 上层","white",-a,a,-30,30,4.71,h)
    g.body("南端 · 贯通吊顶","white",-a,a,ta,tb,4.43,4.71)
    for t in (ta+.035,tb-.035):
        g.box("南端 · 连廊侧墙","white",0,t,2.22,2*a,.102,4.44)
        g.box("南端 · 连廊踢脚","stone",0,t,.124,2*a,.147,.248)
    for j in range(6):
        x=-9.49+j*3.81
        g.box("南端 · 连廊顶梁","cold",x,(ta+tb)/2,4.34,.236,tb-ta,.21)
        for t in (ta+1.22,tb-1.22):
            g.tube("南端 · 顶灯","edge",(x+.61,t,4.28),(x+.61,t,4.46),.152,n=12)
    g.box("南端 · 通道铺地","pave",0,(ta+tb)/2,.031,2*a,tb-ta,.062)
    g.body("教14楼 · 灰屋面","roof",-a+.28,a-.28,-29.7,29.7,h,h+.047)
    e,w,n,s=(Wall(g,k) for k in "EWNS")
    for b,span in ((e,30),(w,30),(n,a),(s,a)):
        for j in range(6):
            b("外墙 · 层间阴缝","cold",0,.012,4.751+j*3.445,span*2,.032,.038)
        for i in range(1,round(span*1.38)):
            t=2*span*i/round(span*1.38)-span
            b("外墙 · 分板","cold",t,.013,(h+4.74)*.5,.021,.022,h-4.78)
        b("屋顶 · 护栏","tint",0,-.126,h+.72,span*2,.048,.048)
        for j in range(1,4):
            b("屋顶 · 护栏","silver",0,-.126,h+.153*j,span*2,.038,.033)
        for j in range(round(span)):
            b("屋顶 · 栏杆立柱","tint",j*2-span+.71,-.12,h+.37,.045,.049,.75)
    for b in (e,w):
        for j in range(1,5):
            b("基座 · 横缝","dark",2.67,.01,.928*j,54.63,.017,.02)
        for j in range(36):
            b("基座 · 竖缝","dark",-24.3+j*1.51,.01,2.35,.021,.021,4.66)
        for i in range(6):
            t=-21.62+i*5.13
            b("纵向落水管","box",t,.213,14.83,.113,.114,21.72)
            for j in range(6):
                z=6.25+j*3.44
                for sign in (-1,1):
                    window(b,t+sign*1.238,z,1.882,1.596,idx=i*3+j+sign)
                unit(b,t,z-.49,True)
            for sign in (-1,1):
                if b is e and t+sign*.978>3.5:continue  # reserved plaque bay
                window(b,t+sign*.978,2.43,.964,1.744,idx=1,tag="基座小窗",bars=True)
                b("基座小窗 · 高窗",2,t+sign*.978,.062,4.016,1.023,.112,.837)
    curtain(e,"东侧 · 南端通高玻璃",ta+.57,tb-.53,4.75,25.44,3,8)
    curtain(e,"东侧 · 入口幕墙",7.62,13.25,4.06,14.72,6,5)
    curtain(e,"东侧 · 四层横向玻璃带",14.42,29.49,11.85,14.72,11,2)
    for j in range(6):
        z=6.25+j*3.44
        if j>=3:
            for t in (8.64,12.03):window(e,t,z,2.01,1.66,idx=2*j)
        if j==2:continue
        for i,t in enumerate((15.75,19.70,23.62,27.55)):
            window(e,t,z,2.391,1.67,idx=j+i)
            if (i*2+3*j)%5==0:unit(e,t+.76,z-1.28,False)
    for i,t in enumerate((15.75,19.70,23.62,27.55)):
        window(e,t,2.51,1.64,1.752,1,"北段基座",bars=True)
        e("北段基座 · 高窗",2,t,.063,4.026,1.65,.112,.796)
    for t in (-16.54,-1.12,6.45,14.09,22.25):
        for j in range(6):
            if t>6.46 and j in (0,1,2):continue
            if t>5.0:unit(e,t,5.76+3.44*j,True)
    for j in range(6):
        z=6.25+j*3.44
        window(w,12.04,z,4.12,1.55,j,"西侧 · 宽窗")
        for t in (17.76,20.21,23.91,27.93):
            window(w,t,z,1.52,1.58,j+2,"西侧 · 北段窗")
        unit(w,22.17,z-.661,True)
        for t in (-1.41,1.53):
            window(n,t,z,1.209,2.02,j+4,"北端 · 梯窗")
    # Ground entrance assemblies. Left and right plaques are plain material
    # studies: no invented room names, logos, banners or pasted photographs.
    portal(e,10.435,5.68,.824,"东入口",landing=1.336)
    canopy(e,"东入口 · 拉索雨篷",10.435,7.382,4.884,2.96,6)
    for sign in (-1,1):
        for i in range(3 if sign<0 else 1):
            for j in range(2):
                e("东入口 · 单位铭牌","silver",10.435+sign*(3.88+1.103*i),.12,
                  2.86+j*.678,.981,.104,.507)
        e("东入口 · 壁灯","silver",10.435+sign*3.266,.146,3.266,.10,.105,.888)
    # Ramp on the right in 6664917/b; slope and length fitted to the frontage.
    t0,t1=13.73,21.08
    for q in (.416,1.47):
        e.beam("东入口 · 坡道扶手","silver",(t0,q,1.78),(t1,q,.997),.06,.052)
        e.beam("东入口 · 坡道中栏","silver",(t0,q,1.33),(t1,q,.51),.044,.048)
        for i in range(6):
            t=t0+(t1-t0)*i/5
            e("东入口 · 坡道立挺","silver",t,q,1.29-.785*i/5,.063,.068,.989)
    g.surf("东入口 · 石材坡道","pave",
           [e.p(t,d,z) for top in (False,True)
            for t,d,z in ((t0,.287,.824 if top else .017),(t0,1.679,.824 if top else .017),
                          (t1,1.679,.090 if top else .017),(t1,.287,.090 if top else .017))],FACES)
    portal(w,12.04,4.44,.341,"西入口",steps=2)
    canopy(w,"西入口 · 拉索雨篷",12.04,8.27,4.41,2.82,7)
    portal(w,23.94,3.24,.643,"西侧次入口",steps=4)
    canopy(w,"西侧次入口 · 挑篷",23.94,4.36,4.39,1.79,4)
    for t in (-18.98,25.68):number(e,t,6.25,"14")
    north_number_14(n)
    for z in (h+.22,h+1.851):
        e("东侧 · 顶部框梁","white",13.32,-.345,z,15.68,.695,.353)
    for t in (5.68,13.32,20.96):
        e("东侧 · 顶部框柱","white",t,-.343,h+1.064,.48,.708,1.972)

def tile_material(name,a,b):
    # Rotate the world-aligned sample grid into the slightly turned building.
    # Combining X+Y gives an upright square grid on both perpendicular walls.
    mat=bpy.data.materials.new("教12楼 · "+name)
    mat.use_nodes=True
    mat.diffuse_color=rgb(b)
    nt=mat.node_tree
    def node(kind):
        return nt.nodes.new("ShaderNode"+kind)
    pos=node("NewGeometry")
    rotate=node("VectorRotate");rotate.rotation_type="Z_AXIS"
    rotate.inputs["Angle"].default_value=math.atan2(.434,34.797)
    nt.links.new(pos.outputs["Position"],rotate.inputs["Vector"])
    xyz=node("SeparateXYZ")
    nt.links.new(rotate.outputs[0],xyz.inputs[0])
    add=node("Math");add.operation="ADD"
    nt.links.new(xyz.outputs[0],add.inputs[0]);nt.links.new(xyz.outputs[1],add.inputs[1])
    xy=node("CombineXYZ")
    nt.links.new(add.outputs[0],xy.inputs[0]);nt.links.new(xyz.outputs[2],xy.inputs[1])
    tile=node("TexBrick");tile.offset=0
    tile.inputs["Scale"].default_value=1
    tile.inputs["Brick Width"].default_value=.106
    tile.inputs["Row Height"].default_value=.106
    tile.inputs["Mortar Size"].default_value=.0032
    tile.inputs["Mortar Smooth"].default_value=.42
    tile.inputs["Mortar"].default_value=rgb("868887")
    tile.inputs["Color1"].default_value=rgb(a)
    tile.inputs["Color2"].default_value=rgb(b)
    nt.links.new(xy.outputs[0],tile.inputs["Vector"])
    p=nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value=.39
    nt.links.new(tile.outputs["Color"],p.inputs["Base Color"])
    bump=node("Bump")
    bump.invert=True
    bump.inputs["Distance"].default_value=.003
    bump.inputs["Strength"].default_value=.46
    nt.links.new(tile.outputs["Fac"],bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return mat


def door12(b,t,paired=True):
    """Panelled side door or a recessed glazed pair at the north frontage."""
    label="北入口" if paired else "西北侧门"
    w=1.935 if paired else 1.165
    ht=.592 if paired else .491
    n=2 if paired else 1
    b(label+" · 洞口","dark",t,.045,ht+1.292,w+.11,.131,2.64)
    for i in range(n):
        c=t+(i-.5*(n-1))*w/n
        b(label+" · 门扇","box",c,.126,ht+1.088,w/n-.061,.084,2.171)
        for k in (-1,1):
            u=c+k*(w/n)*.217
            b(label+" · 凹板","cold",u,.189,ht+.768,w/n*.343,.047,1.095)
            b(label+" · 内板","box",u,.224,ht+.768,w/n*.308,.033,1.019)
            b(label+" · 高门芯",3 if paired else "cold",u,.197,ht+1.732,w/n*.344,.046,.522)
            if not paired:
                b(label+" · 小浮雕","box",u,.228,ht+1.732,w/n*.297,.021,.468)
        if paired:
            b(label+" · 玻璃",3,c,.243,ht+1.415,w/n*.805,.052,1.204)
        b(label+" · 握把","silver",c+(.341 if i==0 else -.341),.279,ht+1.069,.047,.08,.316)
    b(label+" · 高窗",1 if paired else "box",t,.161,ht+2.391,w-.102,.044,.367)
    for q in (-1,1):
        b(label+" · 边框","edge",t+q*w/2,.169,ht+1.291,.074,.123,2.664)
    b(label+" · 实体挑檐","tile",t,.751,ht+2.971,w+.813,1.622,.199)
    b(label+" · 檐下灯","edge",t,.764,ht+2.857,.53,.086,.053)
    b(label+" · 廊台","pave",t,.575,ht*.5,w+.841,1.166,ht)
    for j in range(3):
        z=ht*(3-j)/4
        b(label+" · 石阶","pave",t,1.316+j*.326,z/2,w+1.027+.197*j,.329,z)
        b(label+" · 石阶压线","cold",t,1.468+j*.326,z-.041,w+1.035+.197*j,.015,.055)


def detail_12(g):
    g.mat["tile"]=tile_material("象牙白方砖","dadcd8","f4f2eb")
    g.mat["belt"]=tile_material("浅蓝釉面砖","abbcd0","c6cfe3")
    g.mat["sock"]=noise_mat("教12楼 · 灰褐色勒脚","8d8075","b6aa9b",.66,7,113,.002,.01)
    a,h=g.x,g.h
    # Three short returns constitute each corner rather than one simple box.
    # Visible NW/NE returns are observational; less visible SW/SE are inferred.
    g.body("教12楼 · 中体","tile",-16.04,16.04,-15.06,15.06,.005,h)
    g.body("教12楼 · 南北正面","tile",-12.94,12.94,-16.50,16.50,.005,h)
    g.body("教12楼 · 东西正面","tile",-a,a,-12.51,12.51,.005,h)
    g.body("教12楼 · 暖灰屋面","roof",-15.95,15.95,-14.96,14.96,h,h+.046)
    n,e,w,s=(Wall(g,side) for side in "NEWS")
    for b,length in ((n,12.94),(e,12.51),(w,12.51),(s,12.94)):
        b("外墙 · 暖灰勒脚","sock",0,.052,.51,length*2,.122,1.021)
        for i in range(7):
            b("外墙 · 浅蓝水平分带","belt",0,.023,3.221+3.082*i,length*2,.047,.226)
        b("屋顶 · 栏板横杆","silver",0,-.13,h+.782,length*2,.05,.073)
        for j in range(22):
            b("屋顶 · 细栏","tint",(j-10.5)*length/11,-.12,h+.41,.043,.045,.811)
        b("屋顶 · 挑檐","tile",0,.036,h-.106,length*2+.066,.384,.217)
        for q in (-1,1):
            t=q*(length-.419)
            b.pipe("转角 · 外落水管","box",(t,.16,.177),(t,.16,h-.11),.072,9)
            for j in range(7):
                b("转角 · 管箍","silver",t,.16,.972+3.068*j,.219,.194,.056)
    for sign in (-1,1):
        for end in (-1,1):
            cx,cy=sign*15.58,end*14.468
            g.box("角部 · 高出屋面的方形墙肢","tile",cx,cy,(h+1.51)/2,1.083,2.75,h+1.51)
            g.box("角部 · 竖墙压顶","edge",cx,cy,h+1.546,1.18,2.818,.08)
            g.box("角部 · 竖墙基脚","sock",cx,cy,.51,1.124,2.799,1.026)
            # Each wing has a projecting end bay at the upper levels, cut
            # back below it to form a shadowed reveal at the side door.
            g.box("转角 · 北南端挑出一跨","tile",sign*13.48,end*15.746,(h+6.58)/2,
                  1.125,1.518,h-6.58)
            g.box("转角 · 东西端挑出一跨","tile",sign*16.683,end*13.182,(h+6.58)/2,
                  1.448,1.348,h-6.58)
            for j in range(2,7):
                z=2.08+3.082*j
                window(n if end==1 else s,sign*13.438,z,.891,1.872,j+2,"转角 · 窄窗")
                window(e if sign==1 else w,end*13.066,z,.823,1.832,j,"转角 · 窄窗")
            rb=Wall(g,"N" if end==1 else "S",-1.424)
            rb("角部 · 凹入墙脚","sock",sign*14.015,.018,.515,2.103,.115,1.04)
            window(rb,sign*13.865,5.164,1.202,1.692,3,"角部 · 内转窗")
            for j in range(2,7):
                window(rb,sign*14.564,2.08+3.082*j,.768,1.842,j,"角部 · 侧转窗")
            # The short glazed returns are easiest to see on 6664845/b.
            corner_wall=Wall(g,"E" if sign==1 else "W",-1.355)
            for j in range(2):
                window(corner_wall,end*12.852,2.102+3.082*j,.518,1.776,j,
                       "角部 · 进深窗",bars=(j==0))
            if sign==-1 and end==1:
                door12(rb,-13.938,False)
                # Seen from the NW: the plate is on the west-facing return.
                number(Wall(g,"W",-4.46),15.77,5.42,"12")
    for b in (e,w):
        for i in range(6):
            t=(i-2.5)*3.86
            for j in range(7):
                z=2.076+3.082*j
                window(b,t,z,2.544 if j else 2.468,1.81,(i+j+3)%6,"东西立面",j==0)
                if j and (i*3+2*j)%5 in (0,2):
                    unit(b,t+1.406,z-.951,False)
    for b in (n,s):
        for j in range(7):
            z=2.076+3.082*j
            for i in range(7):
                t=(i-3)*3.586
                if b is n and i==3 and j==0:continue
                window(b,t,z,2.108 if j else 2.172,1.845,i+j,"南北立面",bars=(j==0))
                if j and (i*2+j)%4 in (1,2):
                    unit(b,t+1.05,z-.854,False)
    door12(n,0)
    # Large floor-mounted condensers and the exposed risers by the north door.
    for idx,t in enumerate((-11.664,-10.235)):
        n("北面 · 室外机壳","box",t,.417,.928,1.131,.724,1.759)
        for z in (.546,1.337):
            n.pipe("北面 · 风机面罩","dark",(t,.765,z),(t,.803,z),.361,22)
            n.pipe("北面 · 风机轴","silver",(t,.797,z),(t,.821,z),.078,14)
            for k in range(12):
                r=k*math.pi/6
                n.pipe("北面 · 风口辐条","silver",(t,.818,z),(t+.36*math.sin(r),.815,z+.36*math.cos(r)),.01,5)
        n.pipe("北面 · 立管","box",(t+.627,.188,.049),(t+.627,.188,6.784),.045)
        n.pipe("北面 · 回弯管","box",(t+.627,.188,1.091),(t+.422,.534,1.04),.045)
    number(n,9.049,5.16,"12")


def apply_teaching(scene,data):
    mats=palette()
    report={}
    for code,fn in (("B105",detail_14),("B019",detail_12)):
        g=Building(scene,data,mats,code)
        fn(g)
        report[code]=g.finish()
    scene["教学楼外立面校对"]=" / ".join(report)
    return report
