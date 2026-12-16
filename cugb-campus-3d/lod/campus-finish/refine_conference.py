"""B023 | CUGB conference centre, exterior study for the integrated campus.

Photographic cues, NOT measured construction dimensions. All coordinates here
are metres in the existing B023 local frame. This module reads neither imagery
nor fonts; the accompanying reference note separates evidence from inference.
"""
import math
import bpy
from mathutils import Matrix, Vector
from facade_landmarks import Block, Batches, collection, noise_mat, rgb, SOURCE

STATIONS = ("6664808/f,l  6664809/f  6664810/b  6664811/r,b  6664816/r,u")
PHOTO = "https://bm.cugb.edu.cn/ddgjhyzx/upload/resources/image/2021/08/03/137438.jpg"

# Only the first study's meshes under w299166909 may be superseded. Keep
# geometry and archive object reversible; no effects on adjacent buildings.
OLD = {
    "北楼 · 石材主塔", "西侧通高洞口 · 北端实体", "西侧门框 · 南石柱",
    "通高石门框 · 顶部门梁", "门框背后深色顶板", "框内竖向内凹玻璃",
    "框内玻璃 · 立挺", "框内玻璃 · 横格栅", "框顶半透网状构件",
    "侧立面窗洞与退台", "侧立面蓝灰双层窗", "侧立面分格窗梃",
    "侧立面石材水平窗台", "北侧浅米色石材分缝", "门框下沿的竖缝",
    "南楼 · 低层会堂和入口基座", "南楼 · 入口深色玻璃带", "南楼 · 西侧入口竖梃",
    "南楼 · 大型线性雨棚", "南楼 · 雨棚浅石压边", "南楼雨棚承托 · 圆石柱",
    "南楼朝东玻璃与隔柱", "南楼朝东竖向框", "南楼二层窗带",
    "北向餐厅口 · 首层玻璃示意", "北向餐厅口 · 轻质入口构件",
} | {a+" · "+b for a in ("东侧", "西侧北端") for b in
     ("recessed windows", "blue-gray glass", "vertical metal mullions",
      "deep horizontal stone sill")}


def materials():
    mats={}
    for k, name, a, b, rough, metal in [
        ("stone","暖白干挂石材","c9c2b6","f7f3e9",.61,.02),
        ("gray","银灰花岗岩","96918c","dcd5c9",.57,.03),
        ("seam","石缝阴影","837c73","bfb3a5",.87,0),
        ("cap","拉丝铝压条","878881","f3f0e7",.24,.66),
        ("shaft","淡暖圆柱石材","b7aba3","e5dcd1",.39,.07),
        ("slab","深灰镜面石材","37383a","8d847b",.28,.11),
        ("tread","麻面踏石","5f5b58","978d81",.59,0),
        ("dark","深色衬板","191c22","31363e",.51,.035),
        ("alloy","深茶色型材","353335","6d6261",.33,.54),
        ("grid","灰铝遮阳肋","727471","aaa9a1",.36,.42),
        ("brass","浅金雕字","b29665","ffeeac",.27,.58),
        ("roof","灰屋面","8e9090","b6b2ac",.76,0)
    ]:
        mats[k]=noise_mat("B023 · "+name,a,b,rough,5,108,.0015,metal)
    for i,cl in enumerate(("354a5f","23303e","4c6780","47586c","203743","455357","49656d")):
        m=bpy.data.materials.new("B023 · 镀膜玻璃 %d"%i)
        m.use_nodes=True
        m.diffuse_color=rgb(cl)
        n=m.node_tree.nodes.get("Principled BSDF")
        n.inputs["Base Color"].default_value=rgb(cl)
        n.inputs["Metallic"].default_value=.38
        n.inputs["Roughness"].default_value=.125
        n.inputs["Coat Weight"].default_value=.54
        n.inputs["Coat Roughness"].default_value=.076
        mats[str(i)]=m
    # A real cut-out in the roof. Thin glass transmits daylight even at low bounces.
    m=bpy.data.materials.new("B023 · 青色采光顶")
    m.use_nodes=True
    m.diffuse_color=rgb("b4d2d2")
    tree=m.node_tree
    mix=tree.nodes.new('ShaderNodeMixShader')
    glass=tree.nodes.new('ShaderNodeBsdfTransparent')
    glass.inputs[0].default_value=rgb("d0e7e7")
    p=tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=rgb("b4d2d2")
    p.inputs["Roughness"].default_value=.18
    mix.inputs[0].default_value=.58
    tree.links.new(p.outputs[0],mix.inputs[1])
    tree.links.new(glass.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get("Material Output").inputs["Surface"])
    mats["sky"]=m
    # The lightly gilded, incised sign is under the deeply shaded canopy.
    foil=mats["brass"].node_tree.nodes.get("Principled BSDF")
    foil.inputs["Emission Color"].default_value=rgb("f7ca81")
    foil.inputs["Emission Strength"].default_value=.19
    m=bpy.data.materials.new("B023 · 檐下暖白筒灯")
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Emission Color"].default_value=rgb("fff5dc")
    p.inputs["Emission Strength"].default_value=1.45
    mats["lamp"]=m
    return mats


class Centre(Block):
    def __init__(self,scene,data):
        self.id="B023"
        self.root=next(o for o in scene.objects if o.get("档案编号")==self.id)
        rec=next(r for r in data["buildings"] if r.get("archive_code")==self.id)
        if self.root.get("地图ID")!=rec["key"] or rec["key"]!="w299166909":
            raise ValueError("B023 map root changed; check footprint before rebuilding")
        if any(o.get("立面归属")==self.id for o in self.root.children):
            raise ValueError("Apply the conference stage once to the base scene")
        self.old=[o for o in self.root.children if o.type=="MESH" and o.name in OLD]
        self.col=collection("B023 · 地大国际会议中心 | 门架、廊厅与塔楼",
                            self.root.users_collection[0])
        self.col["参考站号及立方体面"]=STATIONS
        self.col["全景图集"]=SOURCE
        self.col["校方西南视角"]=PHOTO
        self.col["精度说明"]=("校方实景判读；沿用塔楼估高 43.8 m。窗格数、跨度、高差、"
                            "侧背面与屋面为视觉拟合，不构成实测或室内复原。")
        self.col["建模范围"]="B023 原建筑轮廓内；不建西侧广场、道路、喷泉或其他楼。"
        self.root["全景校对"]=STATIONS
        self.root["立面判读"]="石门架、镂空采光跨、竖肋与成对横肋、南楼天窗和柱廊、东侧弧形窗带。"
        self.mat=materials()
        self.c=Vector((-140.02,169.54,0))
        self.rot=math.atan(.04)
        self.u=Vector((math.cos(self.rot),math.sin(self.rot),0))
        self.v=Vector((-self.u.y,self.u.x,0))
        self.b=Batches(self.col)

    def body(self,label,k,x0,x1,y0,y1,z0,z1):
        self.box(label,k,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0)

    def side(self,wall,axis):
        """Return a box helper: along-wall, outward from datum, height."""
        def b(label,k,u,d,z,w,t,h):
            if wall in ("E","W"):
                self.box(label,k,axis+(d if wall=="E" else -d),u,z,t,w,h)
            else:
                self.box(label,k,u,axis+(d if wall=="N" else -d),z,w,t,h)
        return b


def joints(b,tag,u0,u1,z0,z1,n,m,d=.008):
    """Panel lines only on stone; never draw across a curtain wall."""
    for i in range(1,n):
        b(tag,"seam",u0+(u1-u0)*i/n,d,(z0+z1)/2,.014,.014,z1-z0)
    for j in range(1,m):
        b(tag,"seam",(u0+u1)/2,d+.002,z0+(z1-z0)*j/m,u1-u0,.015,.015)


def strips(b,tag,at,start,end,rows=12):
    step=(end-start)/rows
    for i in range(rows):
        z=start+(i+.5)*step
        b(tag+" · 凹口","dark",at,.06,z,.65,.13,step*.73)
        b(tag+" · 玻璃","1",at,.135,z,.48,.037,step*.68)
        b(tag+" · 横梃","cap",at,.17,z-.23,.52,.073,.057)


def room_grid(g,wall,axis,lo,hi,bays,rows,tag):
    """Recessed room glazing, paired return blades, narrow clerestory."""
    b=g.side(wall,axis)
    w=(hi-lo)/bays
    z0,z1=8.78,40.58
    dz=(z1-z0)/rows
    b(tag+" · 内衬","dark",(lo+hi)/2,.025,(z0+z1)/2,hi-lo,.074,z1-z0)
    for j in range(rows):
        z=z0+j*dz
        for i in range(bays):
            t=lo+(i+.5)*w
            # Split reflective panels and muted returns at slightly different depths.
            b(tag+" · 侧衬","alloy",t,.094,z+dz*.47,w-.19,.076,dz*.78)
            for h in (-1,1):
                k=str((3*i+7*j+(1 if h==1 else 0))%5)
                b(tag+" · 客房窗","1" if (i+2*j)%7==0 else k,t+h*w*.147,.15,
                  z+dz*.49,w*.28,.065,dz*.65)
                b(tag+" · 进深","grid",t+h*w*.30,.334,z+dz*.48,.065,.49,dz*.71)
            b(tag+" · 中梃","alloy",t,.21,z+dz*.49,.064,.09,dz*.65)
            b(tag+" · 窗台","alloy",t,.442,z+.136,w-.042,.821,.157)
        for zoff in (.031,.54):
            b(tag+" · 双横遮阳肋","grid",(lo+hi)/2,.948,z+zoff,hi-lo+.20,.116,.093)
        b(tag+" · 顶部阴影","dark",(lo+hi)/2,.315,z+dz-.186,hi-lo,.541,.26)
    for i in range(bays+1):
        for off in (-.185,.185):
            t=lo+i*w+off
            b(tag+" · 垂直肋","grid",t,.732,(z0+z1)/2,.115,.653,z1-z0)
            b(tag+" · 肋缘","cap",t,1.058,(z0+z1)/2,.039,.04,z1-z0)
    for z in (8.47,40.85):
        b(tag+" · 石材框梁","stone",(lo+hi)/2,.609,z,hi-lo+.53,1.25,.62)
    b(tag+" · 女儿墙","stone",(lo+hi)/2,.48,42.36,hi-lo+.55,1.01,2.86)
    joints(b,tag+" · 顶层板缝",lo,hi,40.97,43.8,bays*3,3,.991)
    for i in range(bays):
        t=lo+(i+.5)*w
        b(tag+" · 顶部短窗","4",t,1.014,42.10,w*.61,.055,1.05)
        for k in (-1,0,1):
            b(tag+" · 顶部短窗细梃","alloy",t+w*.153*k,1.062,42.10,.054,.075,1.08)


def tower(g):
    # A notched west volume: the aperture is physical space, not a flat dark decal.
    g.body("北楼 · 南翼","stone",-27.06,25.42,3.51,19.56,.02,43.62)
    g.body("北楼 · 东翼","stone",-6.42,25.42,19.56,46.24,.02,43.62)
    g.body("北楼 · 退台屋面","roof",-26.80,25.04,3.94,19.19,43.62,43.65)
    g.body("北楼 · 退台屋面","roof",-6.04,25.04,19.18,45.86,43.62,43.65)
    for x0,x1,y0,y1 in ((-27.06,-6.18,19.20,19.56),(-6.42,-6.12,19.51,46.24),
                         (-6.42,25.41,45.91,46.24),(-27.06,-26.80,8.46,19.56)):
        g.body("北楼 · 屋面矮墙","stone",x0,x1,y0,y1,43.62,43.80)
    g.body("南北楼 · 低层连廊","gray",-15.39,20.03,1.57,3.51,.062,8.24)
    for y in (1.98,2.86):
        g.box("南北楼 · 廊侧裙窗","4",-15.46,y,3.39,.15,.844,4.67)
    g.body("北楼 · 西南角石材","stone",-27.15,-20.64,1.64,8.51,.02,43.8)
    g.body("北楼 · 东南角石材","stone",20.04,26.75,1.64,8.01,.02,43.8)
    g.body("北楼 · 东北角石材","stone",21.56,26.75,43.79,46.80,.02,43.8)
    room_grid(g,"S",3.51,-20.53,20.0,10,10,"北楼南向")
    room_grid(g,"E",25.42,8.14,43.65,11,10,"北楼东向")
    for side,axis,lo,hi,tag,slots in [
        ("W",-27.15,1.64,8.51,"西南角西立面",(7.35,)),
        ("S",1.64,-27.15,-20.64,"西南角南立面",(-23.2,)),
        ("S",1.64,20.04,26.75,"东南角南立面",(23.2,)),
        ("E",26.75,1.64,8.01,"东南角东立面",(5.93,7.12)),
        ("E",26.75,43.79,46.80,"东北角东立面",()),
    ]:
        b=g.side(side,axis)
        joints(b,tag+" · 石缝",lo,hi,.08,43.8,round((hi-lo)/1.09),40)
        for t in slots:strips(b,tag+" · 竖向窄窗",t,1.04,42.94,13)
    # Narrow vertical strips at the west room bank and deep projecting ribbons.
    for wall,y,a,b,tag in [
        ("W",-27.06,8.52,19.56,"西楼幕墙"),
        ("W",-6.42,19.56,42.37,"门架内侧"),
        ("N",19.56,-26.74,-6.45,"天井南墙"),
    ]:
        face=g.side(wall,y)
        z0,z1=.28,40.59
        div=round((b-a)/1.12)
        step=(b-a)/div
        for j in range(12):
            z=z0+(j+.5)*(z1-z0)/12
            for i in range(div):
                t=a+(i+.5)*step
                face(tag+" · 竖窗",str((i//4+j)%4),t,.084,z,step-.054,.155,3.26)
                face(tag+" · 竖梃","alloy",t-step*.5,.194,z,.066,.203,3.42)
            face(tag+" · 层间板","dark",(a+b)/2,.267,z-1.48,b-a,.544,.359)
            face(tag+" · 水平翼缘","grid",(a+b)/2,.366,z-1.45,b-a,.48,.101)
    # Return wall away from the two documented façades. Extrapolated rhythm only.
    face=g.side("N",46.24)
    for i in range(8):
        for j in range(11):
            x=-4.1+3.14*i
            z=5.5+j*3.28
            face("北向 · 推断双窗","1",x,.076,z,2.12,.157,2.37)
            face("北向 · 窗梃","grid",x,.191,z,.077,.149,2.39)
            face("北向 · 窗台","gray",x,.274,z-1.22,2.36,.571,.151)
    g.body("北楼 · 屋顶石框","stone",-27.08,-21.92,18.86,46.55,40.40,43.8)
    g.body("北楼 · 北端石柱","stone",-27.08,-21.92,42.81,46.55,.02,40.40)
    g.body("北楼 · 门架北横跨","alloy",-21.91,-6.36,42.90,46.44,40.42,43.54)
    for yy in (43.24,45.35):
        g.body("北楼 · 端柱玻璃翼","4",-21.94,-20.36,yy-.195,yy+.195,.12,40.47)
        for z in range(1,41,3):
            g.box("北楼 · 端柱格栅","grid",-21.21,yy-.206,z,1.53,.112,.11)
    joints(g.side("W",-27.08),"门架 · 上横缝",19.56,46.55,40.4,43.8,24,3)
    joints(g.side("W",-27.08),"门架 · 侧竖缝",42.81,46.55,.06,40.41,4,37)
    for i in range(8):
        y=19.53+i*23.45/7
        g.box("门架 · 采光跨梁","grid",-14.17,y,41.86,15.56,.22,.36)
    for i in range(6):
        g.box("门架 · 采光跨次梁","alloy",-21.97+i*3.105,31.26,42.03,.117,23.55,.144)
    g.surf("门架 · 采光玻璃","sky",[(-21.91,19.49,42.11),(-6.38,19.49,42.11),
                                   (-6.38,43.03,42.11),(-21.91,43.03,42.11)])
    g.body("门架 · 首层临窗厅","dark",-26.68,-6.34,19.56,43.13,.06,7.37)
    for i in range(16):
        y=20.29+i*1.46
        g.box("门架 · 临窗厅玻璃","4",-26.78,y,3.89,.105,1.414,6.61)
        g.box("门架 · 临窗厅框","alloy",-26.88,y-.73,3.89,.122,.087,6.92)
    g.body("门架 · 临窗厅屋面","roof",-26.97,-6.31,19.58,42.89,7.37,7.63)


def podium(g):
    b=g.side("E",25.42)
    w=35.51/11
    for i in range(11):
        t=8.14+(i+.5)*w
        b("东基座 · 浅灰壁柱","stone",t-w*.5,.328,4.19,.43,.66,8.28)
        for z,h in ((2.21,3.11),(6.23,2.32)):
            b("东基座 · 金属暗槽","alloy",t,.065,z,w-.68,.112,h)
            b("东基座 · 蓝灰玻璃","1",t,.138,z,w-.88,.061,h-.17)
            b("东基座 · 玻璃中框","alloy",t,.19,z,.056,.091,h-.1)
            b("东基座 · 压条","cap",t,.185,z+h*.27,w-.75,.061,.056)
        if i in (2,7):
            b("东基座 · 门厅玻璃","6",t,.273,2.14,2.47,.113,2.84)
            b("东基座 · 平雨篷","sky",t,1.03,3.94,3.33,1.94,.068)
            for j in (-1,1):
                y=t+j*1.26
                g.tube("东基座 · 雨篷钢拉杆","cap",(25.52,y,4.91),(27.34,y,3.94),.034)
                b("东基座 · 雨篷钢梁","grid",y,1.02,3.89,.105,1.93,.139)
                b("东基座 · 扶手","cap",y,.934,1.44,.056,1.676,.059)
                for x in (.364,1.51):
                    b("东基座 · 扶手立柱","cap",y,x,.975,.074,.073,.956)
            for j in range(4):
                h=.626-.135*j
                b("东基座 · 入口踏步","tread",t,.342+j*.408,h/2,2.64,.413,h)
        elif i in (0,4,5,9,10):
            b("东基座 · 机位底座","gray",t,.88,.654,w-.26,1.12,.183)
            for j in range(8):
                b("东基座 · 浅色百叶","stone",t,1.39,.82+j*.114,w-.28,.104,.077)
            for j in (-1,1):
                b("东基座 · 百叶边框","grid",t+j*(w/2-.142),1.39,1.22,.083,.094,.961)

def column(g,x,y,top=7.26,r=.51):
    """Lathed stone shoe, cylindrical coursing, scotia, collar, soffit cap."""
    profile=[(.63,1.46),(.71,1.46),(.745,1.42),(.80,1.40),(.845,1.30),
             (.87,1.21),(.94,1.15),(.98,1.04),(1.04,1.04),(1.07,1.0)]
    for j in range(1,6):
        z=1.07+(top-1.38)*j/6
        profile.extend([(z-.013,1),(z,.973),(z+.013,1)])
    profile.extend([(top-.31,1),(top-.27,1.04),(top-.13,1.05),
                    (top-.10,1.08),(top-.06,1.13),(top,1.13)])
    v=[];f=[]
    n=32
    for z,q in profile:
        v.extend((x+r*q*math.cos(i*math.tau/n),y+r*q*math.sin(i*math.tau/n),z) for i in range(n))
    for j in range(len(profile)-1):
        for i in range(n):
            k=(i+1)%n
            f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    f.extend([tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))])
    g.surf("柱廊 · 分段石柱与线脚","shaft",v,f)
    for j in range(1,6):
        z=1.07+(top-1.38)*j/6
        g.tube("柱廊 · 暗缝","seam",(x,y,z-.008),(x,y,z+.008),r*.996,n=32)


def porch(g):
    # At the west edge the base is the staircase itself, *not* an added plaza.
    g.body("南楼 · 台基","tread",-23.05,-15.02,-44.04,1.38,.015,.604)
    for i in range(4):
        h=.183+i*.131
        x=-24.39+i*.377
        g.box("南楼 · 四级花岗石阶","tread",x,-21.34,h/2,.379,45.35,h)
        g.box("南楼 · 踏步前缘","slab",x-.132,-21.34,h-.015,.109,45.35,.034)
    for j in range(33):
        for i in range(6):
            g.box("南楼 · 抛光石材地坪","slab",-22.38+1.337*i,-43.37+j*1.376,.622,
                  1.327,1.367,.043)
    # Real void + glazing in the upper deck at the north end (6664808/l).
    g.body("南楼 · 低檐端梁","stone",-24.57,-22.01,-44.50,1.53,7.26,8.51)
    g.body("南楼 · 檐下泛水","cap",-24.57,-24.38,-44.50,1.54,7.234,7.308)
    g.body("南楼 · 门廊南跨","gray",-22.01,-15.23,-44.50,-17.32,7.27,8.25)
    g.body("南楼 · 门廊北跨","gray",-22.01,-15.23,-.42,1.52,7.27,8.25)
    g.body("南楼 · 石檐南端","stone",-24.49,-15.17,-44.61,-44.49,7.26,8.5)
    joints(g.side("W",-24.57),"南楼 · 雨棚干挂分格",-44.5,1.53,7.26,8.5,37,2)
    for j in range(7):
        y=-17.32+j*2.814
        g.box("南楼 · 天窗宽梁","gray",-18.62,y,7.566,6.92,.231,.669)
        g.box("南楼 · 天窗铝压条","cap",-18.62,y,7.944,6.94,.206,.106)
        if j==6:continue
        for q in (0,1):
            x0=-22.017+q*3.415
            x1=x0+3.415
            g.surf("南楼 · 采光天窗","sky",[(x0,y,7.937),(x1,y,7.937),
                                            (x1,y+2.814,7.937),(x0,y+2.814,7.937)])
    for x in (-22.04,-18.604,-15.25):
        g.box("南楼 · 采光纵梃","alloy",x,-8.864,7.89,.084,16.91,.104)
    # Flush opaque soffit panels with circular luminaires.
    for j in range(34):
        y=-43.86+j*1.3515
        for i in range(7):
            if i>=2 and -17.80<y<.0:continue
            x=-23.90+i*1.327
            g.box("南楼 · 檐下铝面板","gray",x,y,7.226,1.315,1.337,.063)
            if i in (1,4) and j%2==0:
                g.tube("南楼 · 灯槽压圈","alloy",(x,y,7.153),(x,y,7.201),.139,n=16)
                g.tube("南楼 · 暖白筒灯","lamp",(x,y,7.148),(x,y,7.155),.106,n=16)
    for i in range(6):
        column(g,-22.71,-2.79-i*7.78)
    for y in (-33.39,-25.19):
        column(g,-16.83,y,r=.45)
    # Shallow curved salon window. Radius and bay count are fitted, not measured.
    bow(g,-15.54,-20.6,7.72,1.50,.87,6.97,15,"廊内弧窗",west=True)
    b=g.side("W",-15.5)
    for a,c,n in ((-44.12,-33.64,8),(-25.00,-24.53,1),(-16.72,1.25,14)):
        w=(c-a)/n
        for i in range(n):
            y=a+(i+.5)*w
            for z,h in ((2.60,3.43),(5.97,1.89)):
                b("南楼 · 门厅落地窗","1",y,.095,z,w-.042,.165,h)
            b("南楼 · 门厅落地框","alloy",y-w*.5,.25,3.92,.106,.201,6.21)
        b("南楼 · 门厅过梁","stone",(a+c)/2,.293,4.73,c-a,.774,.7)
        b("南楼 · 门厅裙边","gray",(a+c)/2,.265,.756,c-a,.573,.234)
    for y in (-42.3,-37.3,-15.25,-9.72,-4.19,.47):
        g.box("南楼 · 廊内方柱","stone",-15.98,y,3.936,.67,.621,6.668)
    entry(g)


def bow(g,x,cy,w,depth,z0,z1,n,tag,west=False):
    """Glass and curved sill, visibly segmented as narrow planar glazing."""
    s=-1 if west else 1
    def p(i,z,d=0):
        q=i*2/n-1
        return (x+s*(depth*(1-q*q)+d),cy+w*q/2,z)
    for i in range(n):
        for z,t,k in ((z0-.12,.26,"gray"),(z1+.068,.16,"gray")):
            g.beam(tag+" · 弧面石框",k,p(i,z),p(i+1,z),.32,t)
        g.beam(tag+" · 分片镀膜",str((i//3+1)%5),p(i,(z0+z1)/2),p(i+1,(z0+z1)/2),
               .082,z1-z0)
        g.beam(tag+" · 细横梃","alloy",p(i,z1-(z1-z0)*.20,.061),p(i+1,z1-(z1-z0)*.20,.061),.077,.063)
        if west:
            g.beam(tag+" · 弧面腰带","alloy",p(i,4.77,.059),p(i+1,4.77,.059),.112,.278)
    for i in range(n+1):
        g.box(tag+" · 窗框","alloy",*p(i,(z0+z1)/2,.039),.151,.072,z1-z0)


# Hand-drafted geometry for the observed west portal sign; no font dependency.
SIGN = {
"地":".4,4.2 4.1,4.2;2.3,1 2.3,9;.3,9.8 4,8;3.6,5.9 10.8,2.7 10.6,7.1 9.2,7;7.7,.4 7.7,9;5,2.1 5,10.4 5.7,11 10.8,11 11.5,9",
"大":".5,4.6 11.5,4.6;6,.6 6,4.6 5.1,7.6 3.1,9.8 .5,11.5;6.1,4.6 7.7,8.2 11.5,11.4",
"国":"1,1 11,1 11,11 1,11 1,1;2.5,3 9.5,3;3,5.7 9,5.7;2.4,9 9.7,9;5.8,3 5.8,9;7.6,6.8 8.7,8",
"际":"1,11.7 1,1.3 4,1.3 2.8,4.7 4,6.3 3.9,8 2.3,8.2;5.6,1.6 11.2,1.6;4.5,4.7 11.7,4.7;8.1,4.7 8.1,11.3 6.4,11;6.4,6.7 4.5,10;9.8,6.7 11.7,9.9",
"会":"6,.4 3.2,3.6 .3,5.4;6,.4 8.7,3.6 11.7,5.3;3.1,4.5 8.9,4.5;1.1,7 10.9,7;5.1,7 2.7,10.8 9.4,10;7.8,8.1 10.4,11.4",
"议":"1.4,.8 3.4,2.6;.3,4.6 2.7,4.6 2.7,10.2 4.5,8.7;7,.6 8,2.8;5.3,2.2 6.1,5.7 8.2,8.5 11.7,11.4;10.6,1.8 9.3,6.3 7.4,9.2 4.8,11.4",
"中":"1,3 11,3 11,8 1,8 1,3;6,.3 6,11.8",
"心":"2.3,5 1.6,8.5 .4,9.7;4.1,4.5 4,9.6 4.8,10.9 8.2,10.9 8.9,8.6;5.2,.8 7.3,3.6;9.2,4.7 11.6,8.2"
}


def entry(g):
    b=g.side("W",-15.50)
    c=-29.28
    b("西门 · 洞口","dark",c,.091,3.85,8.71,.169,6.45)
    for i in range(6):
        y=c+(i-2.5)*1.17
        k="4" if i in (1,2,3,4) else "1"
        b("西门 · 门扇",k,y,.26,1.99,1.122,.141,2.648)
        b("西门 · 门框","brass",y-.575,.352,1.99,.071,.112,2.708)
        b("西门 · 门梁","brass",y,.353,3.32,1.18,.119,.094)
        b("西门 · 下槛","cap",y,.356,.71,1.18,.108,.104)
        b("西门 · 高侧窗","1",y,.21,6.17,1.131,.154,1.79)
        b("西门 · 高侧窗竖梃","alloy",y-.581,.272,6.17,.087,.114,1.84)
        if i in (1,2,3,4):
            t=y+(.411 if i%2==0 else -.411)
            b("西门 · 拉手","brass",t,.492,1.95,.044,.054,1.386)
            for z in (1.38,2.51):b("西门 · 拉手端头","cap",t,.418,z,.051,.168,.061)
    b("西门 · 立体字底板","gray",c,.369,4.357,8.022,.373,1.94)
    joints(b,"西门 · 石板分缝",c-4.01,c+4.01,3.39,5.32,9,3,.565)
    for i,ch in enumerate("地大国际会议中心"):
        for path in SIGN[ch].split(";"):
            points=[]
            for pair in path.split():
                u,v=map(float,pair.split(","))
                points.append((-16.12,c+(3.5-i)*.741-(u-6)*.047,4.43-(v-6)*.047))
            for a,z in zip(points,points[1:]):
                g.tube("西门 · 地大国际会议中心","brass",a,z,.025,n=6)



HIGH_SIGN_SOURCE = "https://bm.cugb.edu.cn/ddgjhyzx/upload/resources/image/2024/12/17/256313.jpg"
HIGH_SIGN_EN = "Geosciences International Conference Centre"


def west_high_sign(g):
    """Independent red upper name on the southwest pier's WEST plane."""
    red="8c2929"
    g.mat["high_sign"]=noise_mat("B023 · 高位暗红题字",red,"a53f3a",.61,1,110,0,0)
    for i,ch in enumerate("地大国际会议中心"):
        for path in SIGN[ch].split(";"):
            pts=[]
            for pair in path.split():
                u,v=map(float,pair.split(","))
                pts.append((-27.19,3.86-(u-6)*.109,32.40-i*1.81-(v-6)*.119))
            for a,b in zip(pts,pts[1:]):
                g.tube("西南石墩 · 高位中文题字","high_sign",a,b,.044,n=8)
    font=bpy.data.curves.new("B023 · 高位英文题字字形","FONT")
    font.body=HIGH_SIGN_EN
    font.align_x="CENTER"
    font.align_y="CENTER"
    font.size=.67
    font.extrude=.015
    font.materials.append(g.mat["high_sign"])
    ob=bpy.data.objects.new("B023 · 西南石墩 · 高位英文题字",font)
    g.col.objects.link(ob)
    basis=Matrix((Vector((0,0,1)),g.v,-g.u)).transposed().to_4x4()
    basis.translation=g.p(-27.192,5.41,26.06)
    ob.matrix_world=basis
    old=ob.matrix_world.copy()
    ob.parent=g.root
    ob.matrix_world=old
    ob["立面归属"]=g.id
    ob["照片"]=HIGH_SIGN_SOURCE
    g.col["高位题字取证"]=HIGH_SIGN_SOURCE


def south(g):
    # The low hall is cut back at the west so columns and glazing are not
    # buried in the shell. The east-facing ribbon appears at 6664811/r,b.
    g.body("南楼 · 退入式主厅","stone",-15.50,25.96,-44.94,1.58,.02,8.4)
    g.body("南楼 · 低层会堂","stone",-8.83,25.96,-44.94,1.58,8.4,11.14)
    g.body("南楼 · 低层屋面","roof",-8.64,25.68,-44.74,1.40,11.14,11.20)
    g.body("南楼 · 檐边屋面","roof",-15.35,-8.83,-44.76,1.42,8.4,8.46)
    for y in (-44.82,1.38):
        g.box("南楼 · 屋面挡边","stone",8.56,y,11.25,34.7,.229,.39)
    for x in (-8.74,25.84):g.box("南楼 · 屋面挡边","stone",x,-21.67,11.25,.218,46.44,.39)
    b=g.side("E",25.96)
    joints(b,"南楼 · 东墙石缝",-44.94,1.58,.05,11.14,39,9)
    for z0,z1 in ((1.94,4.16),(7.21,8.65)):
        bow(g,26.022,-22,13.8,1.22,z0,z1,11,"东墙 · 弧形带窗")
    # The curved spandrel is solid infill, not open space behind a floating ribbon.
    for z0,z1 in ((.007,1.91),(4.14,7.18),(8.62,10.92)):
        def edge(i,z):
            q=2*i/11-1
            return (26.04+1.22*(1-q*q),-22+6.9*q,z)
        for i in range(11):
            a,b0,c,d=edge(i,z0),edge(i+1,z0),edge(i+1,z1),edge(i,z1)
            g.surf("东墙 · 弧形石材","stone",[a,b0,c,d])
            g.tube("东墙 · 竖缝","seam",a,d,.011,n=5)
            for j in range(1,round((z1-z0)/1.12)):
                z=z0+(z1-z0)*j/round((z1-z0)/1.12)
                g.tube("东墙 · 横缝","seam",edge(i,z),edge(i+1,z),.011,n=5)
            g.surf("东墙 · 顶部封板","stone",[d,c,(25.97,c[1],z1),(25.97,d[1],z1)])
            g.surf("东墙 · 底部封板","gray",[b0,a,(25.97,a[1],z0),(25.97,b0[1],z0)])
    for y in (-41.46,-3.58):
        b("南楼 · 竖向深窗","4",y,.073,5.43,1.35,.155,7.4)
        for z in (2.78,5.16,7.48):b("南楼 · 竖窗横梃","alloy",y,.168,z,1.39,.057,.107)
        for j in range(12):b("南楼 · 侧面百叶","grid",y,.183,4.94+.079*j,1.37,.102,.042)
    for y in (-37.87,-33.61,-12.28,-8.28):
        for z,h in ((7.89,1.409),(3.11,1.994)):
            b("南楼 · 侧窗","1",y,.083,z,2.01,.165,h)
            b("南楼 · 窗格","alloy",y,.187,z,.065,.077,h+.04)
            b("南楼 · 窗台","gray",y,.18,z-h/2,2.26,.334,.092)
    b=g.side("S",-44.94)
    joints(b,"南楼 · 南墙石缝",-8.82,25.95,.041,11.12,28,9)
    for x in (-3.1,5.28,13.66,21.81):
        b("南墙 · 横窗","1",x,.087,7.98,4.93,.183,1.38)
        for j in (-1,0,1):
            b("南墙 · 横窗细格","alloy",x+j*1.28,.226,7.98,.058,.077,1.45)
    g.box("南墙 · 深色梯厅","4",-.96,-45.13,5.51,3.95,.414,10.94)
    for j in range(4):
        g.box("南墙 · 梯厅竖框","grid",-2.872+1.276*j,-45.365,5.51,.102,.106,10.98)
    for j in range(6):
        g.box("南墙 · 梯厅横框","alloy",-.96,-45.38,.86+1.75*j,3.94,.084,.118)
    porch(g)


def apply_conference(scene,data):
    g=Centre(scene,data)
    tower(g)
    podium(g)
    south(g)
    west_high_sign(g)
    result=g.finish()
    for ob in g.old:
        ob.hide_render=ob.hide_viewport=True
    result["superseded"]=len(g.old)
    g.col["替换的概念网格数"]=len(g.old)
    scene["国际会议中心全景校对"]=STATIONS
    return result
