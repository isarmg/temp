"""B010 · 科研楼（校方平面图：综合科研楼），可编辑的南立面与入口前庭。

The original w244249220 footprint remains the parent. The visible south wall
has a three-tier podium and eight upper bands, *not* a verified storey count.
Only the southern face is resolved from the official tour and photograph.
All dimensions in this module are estimates; see RESEARCH.md.
"""
import math
import random

import bpy
from mathutils import Vector

from facade_landmarks import Block, Batches, collection, noise_mat, rgb, SOURCE

PHOTO="https://www.cugb.edu.cn/xyfg2/39108.jhtml"
PLAN=SOURCE+"assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg"
MAP_ID="w244249220"
ROAD_ID="w437731462"
REFS="6664845/f,l,u · 6664844/r · 6664846/r,b · 6664847/l"
# World-space static review points, not a path. Southern approach toward +Y.
RESEARCH_VIEWS={
    "research-front":("科研楼 · 南立面",(291.8,250.6,2.2),(291.25,294,18.4),19),
    "research-entry":("科研楼 · 主门前庭",(294.18,274.9,1.68),(291.34,293.8,3.62),30),
    "research-corner":("科研楼 · 东南角",(330.8,270.65,2.06),(306.4,294.3,9.5),23),
}


def materials():
    m={}
    for key,name,lo,hi,r,metal in [
        ("sand","上部浅桃灰石板","d4c9b9","f5ede2",.69,.01),
        ("pod","基座暖灰花岗石","a79b8b","d5c9b9",.70,.025),
        ("pillar","细凿浅石柱","b5a58d","e6d8c1",.63,.04),
        ("joint","填缝砂浆","857b6d","b5ab99",.78,0),
        ("base","石材基脚","635b55","918880",.72,.02),
        ("drip","檐口冷灰铝板","39404b","7e8285",.38,.55),
        ("shade","框内阴影","212829","42474a",.61,.11),
        ("mull","蓝灰铝框","58717a","9cabb1",.29,.42),
        ("steel","金属拉杆","939a98","d4d6cd",.28,.65),
        ("cream","浅色烤漆","c3bda7","eeeacf",.47,.39),
        ("plate","楼名牌蓝底","093f75","1173a9",.35,.20),
        ("text","楼名白字","edf5fd","ffffff",.50,.04),
        ("tread","灰花岗岩踏面","96908b","c7c1b3",.65,.03),
        ("pave","步道浅灰","878984","b0ada1",.81,0),
        ("rose","步道红褐色分带","a57f66","cca58a",.74,.01),
        ("line","道路边缘黄漆","c59432","ffe784",.71,0),
        ("earth","绿带植床","353f26","566539",.93,0),
        ("leaf","小叶冬青 · 叶团","1c431e","608044",.83,0),
        ("tip","小叶冬青 · 亮梢","44722a","86a349",.81,0),
    ]:
        m[key]=noise_mat("科研楼 · "+name,lo,hi,r,4.5,97,.0024,metal)
    # Physical stone joint lines in the principal façade; procedural material
    # variation in a single shared palette, not a projected photograph.
    for i,code in enumerate(("36586d","466d84","60849b","486779","7c9498",
                             "324b56","3a5b61","728e8b","6d969f","86adb9","23404a")):
        glass=bpy.data.materials.new("科研楼 · 反射玻璃 %02d"%i)
        glass.diffuse_color=rgb(code)
        glass.use_nodes=True
        p=glass.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=rgb(code)
        p.inputs["Roughness"].default_value=.145
        p.inputs["Coat Weight"].default_value=.54
        p.inputs["Metallic"].default_value=.27
        m[i]=glass
    m["clear"]=glass=bpy.data.materials.new("科研楼 · 青绿夹层玻璃")
    glass.diffuse_color=rgb("9bbdb7")
    glass.use_nodes=True
    t=glass.node_tree
    mix=t.nodes.new("ShaderNodeMixShader")
    tr=t.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value=rgb("c5ddd4")
    p=t.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=rgb("8da9a4")
    p.inputs["Roughness"].default_value=.19
    mix.inputs[0].default_value=.57
    t.links.new(p.outputs[0],mix.inputs[1])
    t.links.new(tr.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes.get("Material Output").inputs["Surface"])
    return m


def frame(data):
    rec,=[b for b in data["buildings"] if b["archive_code"]=="B010"]
    assert rec["key"]==MAP_ID and rec["campus"] and len(rec["polygon"][0])==4
    sw,se=sorted(sorted(rec["polygon"][0],key=lambda p:p[1])[:2])
    nw,ne=sorted(sorted(rec["polygon"][0],key=lambda p:p[1])[2:])
    a,b,c,d=[Vector((*v,0)) for v in (sw,se,nw,ne)]
    center=(a+b)*.5
    u=(b-a).normalized()
    v=Vector((-u.y,u.x,0))
    width=(b-a).length
    depth=(c-a).dot(v)
    # Calibrated to the existing quadrilateral, no snapping of the archived map.
    assert abs(width-67.804)<.04 and abs(depth-29.902)<.04 and (d-c-b+a).length<.01
    return center,u,v,width,depth


def road_edge(data,center,u,v):
    """North road outline (in local coordinates) including the kink at the T."""
    road,=[r for r in data["road_surfaces"] if r["key"]==ROAD_ID]
    points=[Vector((*p,0))-center for p in road["polygon"][0]]
    ring=[(q.dot(u),q.dot(v)) for q in points]
    def at(x):
        ys=[b+(d-b)*(x-a)/(c-a) for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1])
            if (a<=x<c) or (c<=x<a)]
        y=max(ys)
        assert -22.0<y<-17.0
        return y
    at.kink,=[x for x,y in ring if -4.42<x<4.42 and -22<y<-17]
    return at


class Hall(Block):
    # Local x east, y from the south wall toward north, z above grade.
    def __init__(self,scene,data):
        self.root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
        if self.root["地图ID"]!=MAP_ID or self.root.get("南立面全景"):
            raise ValueError("B010 requires the original research building, once only")
        self.c,self.u,self.v,width,self.depth=frame(data)
        self.rot=math.atan2(self.u.y,self.u.x)
        self.x=width/2
        self.h=40.7
        self.edge=road_edge(data,self.c,self.u,self.v)
        self.id="B010"
        self.mat=materials()
        self.col=collection("B010 · 综合科研楼 | 南立面与入口前庭",self.root.users_collection[0])
        self.col["参考站号及立方体面"]=REFS
        self.col["全景图集"]=SOURCE
        self.col["校方照片"]=PHOTO
        self.col["平面定位"]=PLAN
        self.col["精度说明"]="南面按全景及照片估形，侧背及屋面为低精度占位。行道、绿篱、地面与细部属视觉估设。"
        self.root["南立面全景"]=REFS
        self.root["校方平面图别名"]="综合科研楼"
        self.root["可见南墙估高 m"]=self.h
        self.root["立面与楼层说明"]=("可见三排基座、八排上窗、两条玻璃竖带；校方另列科研楼12层地址。"
            "原地图14层及51.75米为旧估值。不据窗排推定总层数、背面退层或地下空间。")
        self.root["门牌说明"]="蓝牌大字据校方平面、热点与可辨字简化描绘；小字、标识留空。"
        self.b=Batches(self.col)
        self.rng=random.Random(244249220)

    def finish(self):
        # Keep all legacy geometry recoverable but ensure the former 14-tier
        # approximation does not rise above the observed front or fill its reveals.
        old=[o for o in self.root.children if o.type=="MESH" and
             o.name.startswith(self.root.name+" · ") and
             o.name.split(" · ")[-1] in {"chalk","charcoal","glass","trim","示意门窗"}]
        assert len(old)==5
        for ob in old:
            ob.hide_viewport=ob.hide_render=True
        grp=self.root.vertex_groups.new(name="原科研楼档案体量（保留）")
        grp.add(list(range(len(self.root.data.vertices))),1,"REPLACE")
        mod=self.root.modifiers.new("隐藏旧14排估算体量","MASK")
        mod.vertex_group=grp.name
        mod.invert_vertex_group=True
        result=super().finish()
        result["superseded"]=len(old)
        return result


def panel(g,label,mat,x0,x1,z0,z1,y0,y1):
    if x1-x0>.001 and z1-z0>.001:
        g.box(label,mat,(x1+x0)*.5,(y0+y1)*.5,(z0+z1)*.5,x1-x0,y1-y0,z1-z0)


def stone_field(g,label,material,lo,hi,holes,depth):
    """Tile material between, never over, actual recessed rectangular openings."""
    cuts=sorted({lo,hi}|{z for _,_,a,b in holes for z in (a,b)})
    for a,b in zip(cuts,cuts[1:]):
        mid=(a+b)/2
        span=sorted((x0,x1) for x0,x1,z0,z1 in holes if z0<mid<z1)
        x=-g.x
        for x0,x1 in span+[(g.x,g.x)]:
            if x0-x>.001:
                panel(g,label,material,x,x0,a,b,0,depth)
                # Real narrow joints stop at the window jambs.
                for n in range(math.ceil(a/.55),math.ceil(b/.55)):
                    z=.55*n
                    panel(g,label+" · 横缝","joint",x,x0,z-.005,z+.005,-.005,0)
                for n in range(math.ceil(x/1.11),math.ceil(x0/1.11)):
                    t=1.11*n
                    panel(g,label+" · 竖缝","joint",t-.005,t+.005,a,b,-.005,0)
            x=max(x,x1)


def glass_sash(g,x,z,width,height,j,i,small):
    k=(i+2*j)%4
    g.box("南面 · 玻璃",k,x,.204,z,width+.008,.058,height+.008)
    for t in (-1,1):
        g.box("南面 · 窗格边框","mull",x+t*(width/2-.022),.133,z,.045,.09,height)
        g.box("南面 · 窗格边框","mull",x,.132,z+t*(height/2-.022),width,.085,.045)
    g.box("南面 · 窗台","pod",x,.05,z-height/2-.021,width+.09,.44,.055)
    if small:
        g.box("两端 · 小窗分轴","mull",x,.13,z,.055,.066,height)
        g.box("两端 · 窗楣","mull",x,.131,z+.37,width,.062,.049)
        return
    for delta in (.60,-.59):
        g.box("南面 · 上下亮子","mull",x,.12,z+delta,width,.07,.056)
    for side in (-1,1):
        t=x+side*(width*.29)
        g.box("南面 · 分扇压条","mull",t,.117,z,.05,.076,height)
        if (3*i+5*j+side)%7 in (0,1,2):
            w=.483
            c=t+side*.25
            vent="南面 · 支起的上悬扇"
            pts=[(c-w*.5,.095,z+.56),(c+w*.5,.095,z+.56),
                 (c+w*.5,-.23,z-.49),(c-w*.5,-.23,z-.49)]
            g.surf(vent,8,pts,[(3,2,1,0)])
            for a,b in zip(pts,pts[1:]+pts[:1]):g.beam(vent,"cream",a,b,.042,.042)
    if j<2:
        for n in range(15):
            g.box("南面 · 窗下细栏","mull",x+(n-7)*.148,-.062,z-.847,.015,.024,.49)
        g.box("南面 · 窗下细栏","steel",x,-.058,z-.606,width,.047,.037)


def ribbon(g,x):
    """Pair of recessed, shallow-faceted, teal stair-window ribbons."""
    z0,z1=12.80,39.0
    g.box("竖带 · 缝内背衬","shade",x,.19,(z0+z1)*.5,3.72,.163,z1-z0)
    faces=[(-1.81,.085),(-1.298,-.455),(-.097,-.455),(.097,-.455),
           (1.298,-.455),(1.81,.085)]
    for i in (0,1,3,4):
        a,b=faces[i:i+2]
        for j in range(32):
            z=z0+(z1-z0)*j/32
            high=z+(z1-z0)/32
            color=(6,8,9,8,7,9,8,8)[(j+(i%2))%8]
            pts=[(x+t,y,h) for h in (z,high) for t,y in (a,b)]
            g.surf("竖带 · 折面蓝绿玻璃",color,pts,[(0,1,3,2)])
            g.beam("竖带 · 水平压线","mull",pts[0],pts[1],.029,.031)
    for t,y in faces:
        g.box("竖带 · 阳角金属包边","mull",x+t,y,(z0+z1)*.5,.048,.049,z1-z0)
    g.box("竖带 · 贯通中肋","pillar",x,-.411,25.93,.219,1.005,26.54)
    g.box("竖带 · 玻璃压顶","pod",x,-.175,39.05,4.06,1.19,.206)
    for j in (4,11,19,23,27):
        t=x+(.72 if (x>0)==(j%3==0) else -.72)
        z=12.8+j*(z1-z0)/32
        pts=[(t+a,b,z+c) for a,b,c in ((-.48,-.457,0),(.48,-.457,0),(.48,-.71,-.598),(-.48,-.71,-.598))]
        g.surf("竖带 · 翻窗",9,pts,[(3,2,1,0)])
        for a,b in zip(pts,pts[1:]+pts[:1]):g.beam("竖带 · 翻窗","mull",a,b,.04,.04)


def facade(g):
    # Visible rhythm from calibrated front, west and east obliques. Projected
    # widths follow the two narrow end pairs and the wider ten middle axes.
    g.box("保留平面内的实心背衬","sand",0,(1.12+g.depth)/2,(g.h+.048)/2,
          2*g.x,g.depth-1.12,g.h-.048)
    g.box("裙房 · 基层背衬","pod",0,.738,6.4,2*g.x,.76,12.8)
    g.box("上部 · 窗洞背衬","shade",0,.712,(12.8+g.h)/2,2*g.x-.28,.842,g.h-12.8)
    tall=[(t-1.816,t+1.816,12.8,39.0) for t in (-22.92,22.92)]
    for i,t in enumerate((2.05,5.64,9.89,13.46,17.70,28.74,31.53)):
        small=i>=5
        w,h=(1.51,1.596) if small else (2.388,2.207)
        for j in range(8):
            z=14.015+j*3.282
            for sign in (-1,1):
                x=t*sign
                tall.append((x-w/2,x+w/2,z-h/2,z+h/2))
                glass_sash(g,x,z,w,h,j,sign*(i+1),small)
    stone_field(g,"上部 · 浅色石板","sand",12.8,g.h,tall,.296)
    for s in (-1,1):ribbon(g,s*22.92)
    # Shadow line and triple profile around the podium.
    for z,h,p,m in [(12.354,.146,.289,"pillar"),(12.49,.164,.351,"drip"),
                    (12.648,.153,.484,"shade"),(12.797,.141,.615,"drip")]:
        g.box("裙房 · 分层腰梁",m,0,g.depth/2,z,g.x*2+2*p,g.depth+2*p,h)
    g.box("屋顶 · 无测绘平面","base",0,g.depth/2,g.h+.012,2*g.x,g.depth,.029)
    for s in (-1,1):
        g.box("屋顶 · 压顶线","sand",0,g.depth/2+s*(g.depth/2-.12),g.h+.078,2*g.x,.28,.161)
        g.box("屋顶 · 压顶线","sand",s*(g.x-.12),g.depth/2,g.h+.078,.28,g.depth-.22,.161)


def lintel(g,x,w,z):
    g.box("裙房 · 外挑窗帽","pillar",x,-.213,z,w+.29,.55,.281)
    g.box("裙房 · 窗帽滴水线","joint",x,-.426,z-.144,w+.24,.064,.024)


def curtain(g,x,w,low,high):
    g.box("裙房 · 挑高窗","shade",x,.287,(low+high)/2,w,.071,high-low)
    nz=(low,low+.52,low+1.1,low+1.63,low+2.10,high-1.66,high-1.09,high-.46,high)
    for j,(a,b) in enumerate(zip(nz,nz[1:])):
        if b<=a:continue
        g.box("裙房 · 青蓝挑高玻璃",(6,7,5,7)[j%4],x,.203,(a+b)/2,w,.073,b-a)
        g.box("裙房 · 挑高横梁","mull",x,.119,a,w,.136,.071)
    for f in (-.486,-.326,0,.326,.486):
        g.box("裙房 · 挑高通竖框","mull",x+w*f,.103,(low+high)/2,.076,.178,high-low)
    for f in (-.326,.326):
        g.box("裙房 · 挑高内压条","steel",x+w*f,.002,(low+high)/2,.026,.025,high-low)
    lintel(g,x,w,10.99)


def awning(g,x,width,z,main):
    d=2.18 if main else 1.69
    n=6 if main else 4
    for i in range(n):
        t=x-width/2+width*(i+.5)/n
        g.box("入口 · 青玻璃雨篷","clear",t,-d/2,z,width/n-.016,d,.046)
    for i in range(n+1):
        t=x-width/2+width*i/n
        g.box("入口 · 悬挑肋梁","cream",t,-d/2,z-.083,.072,d+.076,.117)
        for b in (-.28,-d*.55,-d+.08):
            g.tube("入口 · 雨篷固定铆钉","steel",(t,b,z-.08),(t,b,z+.054),.029,n=9)
    for sign in (-1,1):
        u=x+sign*(width*.5-.175)
        for b in (-.14,-d+.19):
            g.beam("入口 · 三角吊架","cream",(u,b,z),(u,.041,z+.83),.061,.055)
        g.tube("入口 · 斜拉件","steel",(u,0,z+.84),(u,-d+.02,z-.061),.027)
    g.box("入口 · 连续滴边","mull",x,-d,z-.029,width+.126,.065,.08)
    g.box("入口 · 挂墙梁","cream",x,-.052,z-.048,width+.21,.153,.159)


def gate(g,x,w,main):
    base=.545
    door_z=3.14 if main else 2.915
    high=4.03 if main else 3.78
    # Glass doors sit behind the jambs; no photograph or pasted luminous card.
    g.box("入口 · 玄色内衬","shade",x,.281,(high+base)/2,w,.075,high-base)
    g.box("入口 · 深灰玻璃",10,x,.175,(high+base)/2,w,.074,high-base)
    g.box("入口 · 门楣","steel",x,.085,door_z,w,.194,.118)
    for i in range(-3,4):
        t=x+w*i/6
        g.box("入口 · 门框","steel" if abs(i)==2 else "drip",t,.077,(high+base)/2,
              .081 if abs(i)==2 else .044,.146,high-base)
    g.box("入口 · 浅蓝防撞带",9,x,.018,1.884,w*.667,.019,.132)
    for sign in (-1,1):
        g.box("入口 · 银色拉手","steel",x+sign*.133,-.039,1.405,.028,.049,.608)
        for z in (1.14,1.668):
            g.box("入口 · 银色拉手","steel",x+sign*.133,.016,z,.025,.12,.023)
        g.box("入口 · 侧框石台","pillar",x+sign*(w/2+.294),-.085,(base+4.53)/2,.58,.291,4.53-base)
    awning(g,x,w+1.336,4.8 if main else 4.29,main)
    # Three visible nosings; metal handrails split the central opening in three.
    span=w+1.89
    for i in range(3):
        h=.145+(i+1)*(.4/3)
        depth=2.4-i*.373
        g.box("入口 · 三道石阶","tread",x,(-depth+.061)/2,(h+.008)/2,span,depth+.061,h-.008)
        g.box("入口 · 踏步前沿","base",x,-depth,h-.04,span,.026,.042)
    if not main:return
    for sign in (-1,1):
        for t in (1.27,1.623):
            u=t*sign
            for y,z in ((-2.68,.14),(-1.46,.545),(-.41,.545)):
                g.tube("主门 · 双道扶手","steel",(u,y,z),(u,y,z+.884),.032,n=10)
                g.tube("主门 · 扶手脚套","steel",(u,y,z),(u,y,z+.061),.064,n=12)
            for h in (.483,.89):
                g.tube("主门 · 双道扶手","steel",(u,-2.69,.14+h),(u,-1.46,.545+h),.034)
                g.tube("主门 · 双道扶手","steel",(u,-1.46,.545+h),(u,-.389,.545+h),.034)
    for j,z in enumerate((1.438,1.999,2.629)):
        g.box("主门 · 未辨铭牌留白","base" if j!=1 else "steel",w/2+.359,-.246,z,.478,.04,.459)
    for side in (-1,1):
        for i in range(4):
            g.box("主门 · 天花线形灯",8,side*1.976+i*.232,.072,3.681,.111,.013,.05)


# Only the five Chinese characters corroborated by the official plan, hotspot,
# and both blue plates. Drawn strokes, no illegible English subtitle or crest.
STROKES={
"综":"3.4,.5 .4,4.9 3.1,4.5;4.1,3 1,8 4.3,7;.5,11 4.5,9.7;7.3,.5 8.2,2;4.9,4.5 4.9,2.4 11.5,2.4 11.2,4.3;5.8,4.8 10.4,4.8;4.4,6.8 11.7,6.8;8,7 8,11.4 6.6,11;6.1,8.2 4.3,10.8;9.8,8.3 11.5,10.6",
"合":"6,.5 4.5,2.6 2.6,4 .4,5.3;6.1,1 8,3 11.6,5;3.3,5.2 8.8,5.2;2.4,11.6 2.4,7.3 9.7,7.3 9.7,11.6;2.4,10.9 9.7,10.9",
"科":"5.2,.8 .8,1.8;3.3,1.6 3.3,11.8;.4,4.4 5.9,4.4;3.1,4.6 .3,9.1;3.5,5.4 5.2,7.4;6.9,1.1 8.5,2.9;6.4,4.4 8.1,6;5.2,8.7 11.7,7.1;9.7,.7 9.7,11.8",
"研":".5,1.7 5.1,1.7;2.8,1.7 .3,7.1;1.5,11 1.5,5.6 4.6,5.6 4.6,10.1 1.5,10.1;5.8,1.4 11.4,1.4;5.2,5.8 11.8,5.8;7.1,1.5 7.1,6.8 6.6,9.5 5.2,11.6;10,1.4 10,11.6",
"楼":".3,3.7 4.6,3.7;2.7,.5 2.7,11.7;2.6,4 .4,8.7;2.9,4.8 4.4,7;4.6,3.1 11.7,3.1;8,.4 8,6;5.2,.8 6.6,2.4;10.8,.7 9.4,2.4;7.6,3.4 4.7,5.9;8.5,3.4 11.7,5.8;4.4,7.4 11.6,7.4;7.5,6.2 5.8,9 10.8,11.4;10.2,7.6 8.5,10.1 4.7,11.5",
}


def pier(g,x):
    g.box("裙房 · 门牌石柱","pillar",x,-.44,6.081,2.58,1.185,12.147)
    for i in range(1,22):
        g.box("裙房 · 分块阴缝","joint",x,-1.037,.55*i,2.568,.013,.012)
    for i in range(-1,2):
        g.box("裙房 · 分块阴缝","joint",x+i*.638,-1.038,6.104,.012,.014,12.05)
    g.box("裙房 · 进风百叶","joint",x,-1.052,10.752,1.52,.059,1.495)
    for j in range(22):
        g.box("裙房 · 进风百叶","cream",x,-1.092,10.088+j*.0635,1.485,.057,.027)
    g.box("蓝牌 · 衬板","steel",x,-1.122,7.07,1.619,.113,.612)
    g.box("蓝牌 · 靛蓝底","plate",x,-1.21,7.105,1.552,.088,.493)
    for j,ch in enumerate("综合科研楼"):
        for chain in STROKES[ch].split(";"):
            pts=[]
            for v in chain.split():
                u,h=map(float,v.split(","))
                pts.append((x+(j-2)*.243+(u-6)*.018,-1.27,7.151-(h-6)*.018))
            for a,b in zip(pts,pts[1:]):g.tube("蓝牌 · 综合科研楼","text",a,b,.0082,n=6)
    if x<0:
        g.box("西柱 · 铜牌留白","base",x,-1.102,6.094,1.274,.091,.815)


def podium(g):
    holes=[(-3.31,3.31,.0,4.03),(-3.31,3.31,5.678,10.87)]
    gate(g,0,6.62,True)
    curtain(g,0,6.62,5.678,10.87)
    for sign in (-1,1):
        x=sign*22.92
        gate(g,x,3.67,False)
        curtain(g,x,3.67,4.585,10.87)
        holes.extend([(x-1.835,x+1.835,0,3.78),(x-1.835,x+1.835,4.585,10.87)])
        pier(g,sign*28.213)
        for idx,t in enumerate((5.65,9.89,13.47,17.7,31.61)):
            x=t*sign
            w=2.354 if idx<4 else 1.65
            for level,(a,b) in enumerate(((.59,3.931),(5.071,7.793),(8.81,10.878))):
                z=(a+b)/2
                holes.append((x-w/2,x+w/2,a,b))
                g.box("裙房 · 深窗洞",5+level,x,.291,z,w,.071,b-a)
                g.box("裙房 · 分扇竖框","mull",x,.201,z,.095,.144,b-a)
                if level==0:
                    for j in range(22):
                        g.box("裙房 · 首层百叶","mull",x,.225,z+(j-10.5)*.139,w,.042,.066)
                else:
                    for j in range(10):
                        g.box("裙房 · 外遮阳横格栅","steel",x,.145,z+(j-4.5)*.187,w,.074,.038)
                if idx<4 and level==1 and (idx+sign)%3==0:
                    pts=[(x+a,y,z+h) for a,y,h in ((.085,.134,.415),(1.02,.134,.415),
                                                     (1.02,-.21,-.397),(.085,-.21,-.397))]
                    g.surf("裙房 · 开启扇",8,pts,[(3,2,1,0)])
                    for a,b in zip(pts,pts[1:]+pts[:1]):g.beam("裙房 · 开启扇","cream",a,b,.052,.046)
            lintel(g,x,w,10.994)
    stone_field(g,"裙房 · 砂米色干挂","pod",0,12.8,holes,.363)


def secondary(g):
    # Interpret only the broad rib rhythm on the east return from the official
    # oblique. The remainder is intentionally lower-detail and marked as such.
    for side in (-1,1):
        x=side*g.x
        g.box("低精度侧面 · 石材转角","sand",x-side*.075,.73,(g.h+12.81)/2,.153,.895,g.h-12.81)
        g.box("低精度侧面 · 裙房石墙","pod",x,15,6.165,.142,29.7,12.27)
        for j in range(8):
            z=14.015+3.282*j
            for i in range(7):
                y=3.83+i*3.7
                g.box("低精度侧面 · 竖向窗间",3+(i+j)%2,x+side*.037,y,z,.092,1.759,2.154)
                g.box("低精度侧面 · 窗轴","mull",x+side*.098,y,z,.045,.058,2.150)
        for i in range(8):
            g.box("低精度侧面 · 遮阳肋","sand",x+side*.205,1.943+i*3.7,
                  (g.h+12.89)/2,.474,.537,g.h-12.89)
        for i in range(6):
            g.box("低精度侧面 · 裙房窗",5,x+side*.11,4.49+i*4.148,6.21,.107,2.153,8.989)
            for j in range(2):
                g.box("低精度侧面 · 裙房带","pod",x+side*.167,4.49+i*4.148,4.58+3.28*j,.175,2.21,.797)
    g.box("低精度背面 · 裙房立面","pod",0,g.depth,6.236,2*g.x,.172,12.43)
    for i in range(16):
        x=(i-7.5)*4.023
        for j,z in enumerate([2.43,6.411,9.84]+[14.015+n*3.282 for n in range(8)]):
            g.box("低精度背面 · 估设窗带",3+(i+j)%2,x,g.depth+.079,z,2.25,.085,2.04)
            g.box("低精度背面 · 估设竖框","mull",x,g.depth+.143,z,.06,.053,2.037)


def strip(g,label,k,left,right,y0,y1,z0,z1):
    # Width-limited trapezoids follow the *actual* road edge, not a drawn straight line.
    def point(x,y,z):return (x,y(x) if callable(y) else y,z)
    corners=[point(left,y0,z0),point(right,y0,z0),point(right,y1,z1),point(left,y1,z1)]
    g.surf(label,k,[(x,y,-.042) for x,y,z in corners]+corners,
           [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])


def hedge(g,a,b,c,d,h):
    # Individual leaf clusters form the trimmed profile. This is not a tree survey.
    g.box("庭院 · 绿篱基体","leaf",(a+b)/2,(c+d)/2,.155+.45*h,b-a,d-c,.9*h)
    n,m=math.ceil((b-a)/.34),math.ceil((d-c)/.345)
    for i in range(n):
        for j in range(m):
            x=a+(i+.5)*(b-a)/n+g.rng.uniform(-.065,.065)
            y=c+(j+.5)*(d-c)/m+g.rng.uniform(-.057,.057)
            z=.125+h+g.rng.uniform(-.113,.015)
            g.b.ellipsoid("B010 · 庭院 · 修剪叶团",g.mat["tip" if g.rng.random()<.3 else "leaf"],
                          *g.p(x,y,z),.27,.282,.175,6,3)
            for _ in range(5):
                u=x+g.rng.uniform(-.175,.175)
                v=y+g.rng.uniform(-.175,.175)
                crown=z+g.rng.uniform(.132,.202)
                angle=g.rng.uniform(0,math.tau)
                ex,ey=.058*math.cos(angle),.058*math.sin(angle)
                g.surf("庭院 · 篱顶新芽",g.rng.choice(("tip","leaf")),
                       [(u-ex,v-ey,crown-.029),(u-.54*ey,v+.54*ex,crown),
                        (u+ex,v+ey,crown+.031),(u+.54*ey,v-.54*ex,crown)],[(3,2,1,0)])
            if i in (0,n-1) or j in (0,m-1):
                g.b.ellipsoid("B010 · 庭院 · 分枝外沿",g.mat["leaf"],*g.p(x,y,.136+h*.5),.285,.295,h*.473,6,3)


def well(g,s):
    # Three stepped runs are visible above the planting. Do not infer a garage,
    # underground route, or connection to the basement from the glass alone.
    for i,(a,b,h) in enumerate(((6.74,12.4,1.592),(12.4,19.2,2.48),(19.2,27.85,3.722))):
        x=s*(a+b)/2;w=b-a
        y=-14.298
        g.box("前庭 · 玻璃围护顶盖","clear",x,y,h,w,4.15,.073)
        for xx in (x-w/2+.452,x+w/2-.452):
            if i==2 and s*xx>26:
                for side in (-1,1):
                    g.box("前庭 · 端部石框","pod",xx,y+side*1.844,h/2,.903,.491,h)
                g.box("前庭 · 端部门楣","pillar",xx,y,h-.241,.906,4.174,.484)
                g.box("前庭 · 内凹阴影","shade",xx-s*1.248,y,h*.43,.074,3.819,h*.86)
                continue
            g.box("前庭 · 浅石端墙","pod",xx,y,h/2,.903,4.169,h)
            for z in (1.083,2.146,3.207):
                if z<h:g.box("前庭 · 石墙拼缝","joint",xx,y-2.088,z,.895,.031,.022)
        for sign in (-1,1):
            v=y+sign*2.042
            g.box("前庭 · 玻璃护墙","clear",x,v,h*.5,w-.95,.037,h)
            for j in range(i+2):
                g.box("前庭 · 青灰压条","mull",x,v+sign*.032,.29+j*(h-.291)/(i+2),w-1.74,.057,.06)
            for j in range(5):
                g.box("前庭 · 夹玻立梃","mull",x+(j-2)*(w-1.71)/4,v,h/2,.076,.116,h)
            g.box("前庭 · 浅色收边","pillar",x,v,h,w+.033,.24,.193)
        for j in range(4):
            g.box("前庭 · 顶部次梁","mull",x+(j-1.5)*w/4,y,h-.09,.078,4.12,.121)


def edge_details(g,s):
    """Louvered poster cabinets and the flank planting in 074/r and 072/b."""
    x=s*31.81
    y=g.edge(x)+3.515
    g.box("前庭 · 公告设施基体","pod",x,y,1.936,2.516,1.763,3.654)
    g.box("前庭 · 公告设施檐盖","pillar",x,y,3.831,3.056,2.378,.212)
    for t in (-1,1):
        g.box("前庭 · 公告画框","drip",x+t*.586,y-.902,1.251,1.155,.064,1.39)
        g.box("前庭 · 未辨海报留白","rose" if t<0 else 5,x+t*.586,y-.944,1.251,1.077,.029,1.307)
    for j in range(13):
        g.box("前庭 · 通风百叶","shade",x,y-.905,2.873+j*.053,1.879,.068,.035)
        g.box("前庭 · 通风百叶","shade",x-s*1.28,y,2.873+j*.053,.058,1.289,.035)
    for j in range(29):
        g.box("前庭 · 细槽金属围护","joint",x+(j-14)*.082,y-.891,2.341,.022,.017,.642)
    # Keep the entrance clear; no attempt to identify or locate individual trees.
    x=s*31.39;y=-8.309
    g.tube("庭院 · 侧边阔叶","base",(x,y,.076),(x+.21,y,6.45),.212,.102,n=9)
    for i in range(10):
        a=math.tau*i/10
        xx=x+1.92*math.cos(a)
        yy=y+1.784*math.sin(a)
        z=5.0+g.rng.random()*2.73
        g.tube("庭院 · 侧边阔叶","base",(x+.1,y,z*.67),(xx,yy,z),.102,.037,n=7)
        for j in range(18):
            r=g.rng.uniform(.26,.752)
            p=g.p(xx+g.rng.uniform(-.81,.81),yy+g.rng.uniform(-.63,.63),z+g.rng.uniform(-.52,1.448))
            g.b.ellipsoid("B010 · 庭院 · 侧边树冠",g.mat[g.rng.choice(("leaf","tip","leaf"))],
                          *p,r,r*.872,r*.7,7,4)
    hedge(g,*sorted((s*29.023,s*33.32)),-12.119,-11.08,.897)


def forecourt(g):
    # The as-built road in the supplied Blender base is at z=.052.
    # Exact common boundary, 1.52 m transition to a .145 m level approach.
    xk=g.edge.kink
    for x0,x1 in [(-4.42,xk),(xk,4.42)]:
        strip(g,"步道 · 接路降坡","rose",x0,x1,g.edge,-17.749,.052,.145)
    g.box("步道 · 中心石铺地","pave",0,-8.851,.05,8.84,17.796,.19)
    for i in range(1,13):
        g.box("步道 · 横向分格","rose" if i%3==0 else "joint",0,-17.749+i*1.27,.1456,
              8.84,.387 if i%3==0 else .012,.0025)
    for j in range(-5,6):
        g.box("步道 · 纵向分格","joint",j*.768,-8.851,.1453,.009,17.77,.0014)
    for s in (-1,1):
        a,b=sorted((s*4.42,s*33.92))
        strip(g,"庭院 · 种植基面","earth",a,b,g.edge,-4.199,.114,.114)
        g.box("庭院 · 门前横通道","pave",(a+b)/2,-2.061,.05,b-a,4.277,.19)
        # Break the kerb and the yellow stripe only where the central path meets the road.
        for i in range(32):
            left=a+(b-a)*i/32+.006
            right=a+(b-a)*(i+1)/32-.006
            strip(g,"庭院 · 沿街路缘","tread",left,right,g.edge,lambda x:g.edge(x)+.157,.155,.155)
        left,right=sorted((s*4.46,s*33.92))
        g.surf("庭院 · 道路边缘线","line",
            [(x,g.edge(x)-d,.055) for x,d in ((left,.235),(right,.235),(right,.101),(left,.101))])
        g.box("步道 · 内侧浅石路缘","tread",s*4.487,(g.edge(s*4.487)-4.256)*.5,.111,
              .14,-4.256-g.edge(s*4.487),.212)
        hedge(g,*sorted((s*4.75,s*5.89)),-17.923,-4.81,.748)
        hedge(g,*sorted((s*6.06,s*28.95)),-17.973,-16.898,.853)
        hedge(g,*sorted((s*7.26,s*18.41)),-8.14,-7.196,.69)
        well(g,s)
        edge_details(g,s)
        for x,y in ((s*9.257,-5.177),(s*27.773,-9.354)):
            g.tube("前庭 · 灯杆","drip",(x,y,.117),(x,y,3.164),.053,.04,n=10)
            g.tube("前庭 · 灯口","drip",(x,y,3.038),(x,y,3.299),.061,.133,n=10)
            g.tube("前庭 · 磨砂灯罩","cream",(x,y,3.299),(x,y,3.72),.132,.174,n=10)
            g.tube("前庭 · 灯帽","drip",(x,y,3.721),(x,y,3.764),.188,.181,n=10)


def apply_research(scene,data):
    g=Hall(scene,data)
    facade(g)
    podium(g)
    secondary(g)
    forecourt(g)
    report=g.finish()
    scene["科研楼 · 南面与前庭"]=report["objects"]
    return report
