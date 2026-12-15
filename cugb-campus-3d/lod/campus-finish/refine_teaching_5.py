"""B006. The teaching building opposite the East Gate, not another gate.

Public photographs guide the visible wall. No photographs are textures.
Local x is north along the long wall; d is east, looking out to the gate.
Source data and the old gate study are recoverable, not moved or deleted.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector
from facade_landmarks import Batches, Block, collection, noise_mat, rgb

MAP_ID = "w171762249"
ROAD_ID = "w627109331"
GARDEN_ID = "w744553562"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
PAGE = "https://www.cugb.edu.cn/xyfg2/39102.jhtml"
AERIAL = "https://www.cugb.edu.cn/r/cms/www/blue/images/xxgk/campus.jpg"
AXIAL = "https://commons.wikimedia.org/wiki/File:5th_Teaching_Building_of_CUGB_(20250317113354).jpg"
REFS = ("063/6664855 f,l,u 教5楼东大门；060/6664858 和 061/6664857 f,l 正面及屋面；"
        "031/6664887 b 中段、两翼；023/6664895 r、021/6664897 f 北向次门")
TITLE = "地球物理与信息技术学院"
WING = 10.21
CENTRE, INNER, OUTER = 24.94, 32.10, 47.846
REAR, LINK = -21.78, -1.30
FLANK = (REAR + WING)/2
BASE, FIRST, TOP = 4.94, 5.58, 18.87
PITCH, H = 3.49, 1.79
GRADE, DROP, RUN, DECK = .059, .134, .373, 6.57
STAIRS = 11
LEVEL = GRADE + DROP*STAIRS
END = DECK + RUN*STAIRS


def frame(data):
    rec, = [r for r in data["buildings"] if r["archive_code"]=="B006"]
    assert rec["key"]==MAP_ID and rec["campus"]
    a,b,c,e = [Vector((*p,0)) for p in rec["polygon"][0]]
    u = (a-b).normalized()
    v = Vector((u.y,-u.x,0))
    origin = (a+b)*.5 - v*WING
    # The mapped rectangle controls four outer corners, not the court depth.
    xy = ((OUTER,WING),(-OUTER,WING),(-OUTER,REAR),(OUTER,REAR))
    assert max((p-origin-u*x-v*d).length for p,(x,d) in zip((a,b,c,e),xy))<.025
    return origin,u,v


def road_edge(data,frame_axes):
    c,u,v=frame_axes
    row,=[r for r in data["road_surfaces"] if r["key"]==ROAD_ID]
    p=[Vector((*xy,0))-c for xy in row["polygon"][0]]
    ring=[(q.dot(u),q.dot(v)) for q in p]
    def west(x):
        values=[b+(x-a)*(e-b)/(t-a) for (a,b),(t,e) in zip(ring,ring[1:]+ring[:1])
                if (a<=x<t) or (t<=x<a)]
        assert 15<min(values)<17
        return min(values)
    west.kink,=[x for x,d in ring if -10<x<10 and 15<d<17]
    return west


def palette():
    m={}
    for key,title,dark,light,rough,metal in (
        ("stone","米黄石面","c3ae8f","e7d7b9",.74,0),
        ("ash","浅墙侧面","b5a388","dfd0b4",.72,0),
        ("red","红棕窗裙","89513a","ae7751",.77,0),
        ("garnet","暗红石基座","663a38","8b4e49",.64,.08),
        ("stripe","石材收口","c7ba9e","e4d9bd",.69,0),
        ("flint","基座细缝","502f2c","76403b",.84,0),
        ("joint","分板深线","837762","a69a7f",.73,0),
        ("cornice","檐部赭色腰线","6f4d3b","8c654d",.74,0),
        ("roof","屋顶表层","918b7e","aaa6a0",.90,0),
        ("frame","灰铝窗框","7f8485","a1a39c",.31,.45),
        ("dark","室内与下口","1f2627","303432",.71,.07),
        ("mesh","百叶深灰","565954","72766e",.53,.18),
        ("wire","背管线","504e49","7d776b",.73,.18),
        ("ac","外机机壳","b5b8a9","d1d2c9",.59,.16),
        ("reveal","洞口压边","b7a58d","c6bda5",.77,0),
        ("cap","银灰薄檐","b3b9bb","dce4e7",.29,.49),
        ("cream","门廊浅石","d3ccb9","e9e4d6",.52,.07),
        ("floor","细磨石铺地","b6aa90","dbd3ba",.68,.05),
        ("plinth","柱脚赭石","824532","ae604d",.53,.08),
        ("track","双深石带","50504e","6d6861",.64,0),
        ("metal","青铜浅色铭板","95774c","e9daae",.39,.31),
        ("black","墨色字面","242520","363128",.41,.18),
        ("blue","门厅小蓝底","153668","325c86",.41,.2),
        ("white","乳白灯罩","e4dcc1","fcf4da",.34,0),
        ("walk","入口前灰地","8b8982","a39f97",.87,0),
        ("turf","绿篱间草地","405e31","71953c",.87,0),
        ("bark","枝干","42352b","715946",.84,0),
        ("sprig","嫩梢","546627","8d9f44",.70,0),
        ("deep","针叶","183c25","365f29",.78,0),
        ("leaf","小叶灌丛","28451d","57772c",.80,0),
        ("pine","桧柏叶","163223","24472e",.79,0)):
        m[key]=noise_mat("教5楼 · "+title,dark,light,rough,4.1,131,.0023,metal)
    for i,col in enumerate(("33566a","436a7e","3c5b6d","566e7d","30536a","4b6c7e",
                            "243538","3c5157","2e4249","283940")):
        q=bpy.data.materials.new("教5楼 · 青灰窗 %02d"%i)
        q.use_nodes=True
        p=q.node_tree.nodes.get("Principled BSDF")
        q.diffuse_color=p.inputs["Base Color"].default_value=rgb(col)
        p.inputs["Metallic"].default_value=.23
        p.inputs["Roughness"].default_value=.21
        p.inputs["Coat Weight"].default_value=.51
        m["glass"+str(i)]=q
    # The pale recessed luminaires are present in the entrance close-up;
    # their brightness is a presentation assumption, not a photometric survey.
    m["lamp"]=noise_mat("教5楼 · 门廊方灯","efecdc","fff9ec",.53,3,32,.001)
    lamp=m["lamp"].node_tree.nodes.get("Principled BSDF")
    lamp.inputs["Emission Color"].default_value=rgb("fff6e1")
    lamp.inputs["Emission Strength"].default_value=12
    return m


class School(Block):
    def __init__(self,scene,data):
        self.root,=[o for o in scene.objects if o.get("档案编号")=="B006"]
        assert self.root["地图ID"]==MAP_ID and not self.root.get("教5楼全景")
        self.old,=[g for g in scene.collection.children_recursive if g.name=="教五楼朝东实拍线索"]
        assert len(self.old.objects)==13 and all(o.name.startswith("教五楼") for o in self.old.objects)
        self.id="B006"
        self.c,self.u,self.v=frame(data)
        self.edge=road_edge(data,(self.c,self.u,self.v))
        self.garden_path,=[r for r in data["road_surfaces"] if r["key"]==GARDEN_ID]
        self.rot=math.atan2(self.u.y,self.u.x)
        self.col=collection("B006 · 教5楼 | 东门轴线与北侧入口",self.root.users_collection[0])
        self.col["参考站号及立方体面"]=REFS
        self.col["全景图集"]=PANO
        self.col["校方照片"]=PAGE
        self.col["校方旧航拍"]=AERIAL
        self.col["2025 年正面实景"]=AXIAL
        self.col["精度说明"]="校前东向及北面可辨段参照公开照片。保留四角控制；中段进深、窗距、高度、屋面均为估设。西、南仅作低精度延续。"
        self.root["教5楼全景"]=REFS
        self.root["校方平面图别名"]="教5楼"
        self.root["屋面版本依据"]="校方旧图有红色中英文字。063、060 全景与 2025-03-17 实景均见旗杆而不见顶字，选此版；东门校名不变。"
        self.root["立面与楼层说明"]="首层暗红基座、上方四排浅色竖墩和红棕窗裙；窗排不是院系楼层分配。中段退进，翼部前伸。"
        self.root["题字说明"]="只近似手写全景 063 可辨的门上学院名；落款、门侧小牌、楼号等细字不补写。"
        self.b=Batches(self.col)
        self.mat=palette()
        self.rng=random.Random(171762249)

    def finish(self):
        # Supersede exactly this shell and the separate 2020-era grid study.
        # The gate, its twelve curve letters, sculpture, roads and cameras are not touched.
        for o in self.old.objects:
            o.hide_render=o.hide_viewport=True
        mask=self.root.vertex_groups.new(name="原教5楼四角（保留）")
        mask.add(list(range(len(self.root.data.vertices))),1,"REPLACE")
        mod=self.root.modifiers.new("隐藏原长方体","MASK")
        mod.vertex_group=mask.name
        mod.invert_vertex_group=True
        report=super().finish()
        report.update(letters=len(TITLE),superseded=len(self.old.objects))
        return report


class Face:
    """Vertical plane: t = right, n = outward, h = up. Cut openings before filling."""
    def __init__(self,g,name,pos,axis,span):
        self.g,self.name=g,name
        self.x,self.d=pos
        self.tx,self.td=axis
        self.span=span
        self.openings=[]
        self.serial=0

    def xy(self,t,n):
        return self.x+self.tx*t-self.td*n,self.d+self.td*t+self.tx*n

    def box(self,name,key,t,n,z,w,r,h):
        assert min(w,r,h)>0
        self.g.box(self.name+" · "+name,key,*self.xy(t,n),z,w if self.tx else r,r if self.tx else w,h)

    def pipe(self,name,key,a,b,r,n=7):
        self.g.tube(self.name+" · "+name,key,(*self.xy(*a[:2]),a[2]),(*self.xy(*b[:2]),b[2]),r,n=n)

    def reserve(self,t,w,z,h):
        self.openings.append((t-w/2,t+w/2,z,z+h))

    def wall(self,lo,hi,key):
        z=sorted({lo,hi}|{z for a,b,c,d in self.openings for z in (c,d) if lo<z<hi})
        for a,b in zip(z,z[1:]):
            gaps=sorted((x,y) for x,y,c,d in self.openings if c<(a+b)*.5<d)
            p=-self.span/2
            for s,e in gaps+[(self.span/2,self.span/2)]:
                assert p<=s+.0001,(self.name,s,p)
                if s-p>.0001:
                    self.box("米石竖墩" if lo else "石红首层",key,(p+s)/2,-.198,(a+b)/2,s-p,.396,b-a)
                p=e

    def courses(self,raised=False):
        self.wall(0,BASE,"garnet")
        self.wall(BASE,TOP,"stone")
        for h in (.39,1.30,4.70,4.92):
            self.box("基座压脚","flint" if h<4.7 else "plinth",0,.011,h,self.span,.053,.061)
        for z in (7.63,9.00,11.12,12.49,14.61,15.98,18.1):
            self.box("横向勾缝","joint",0,.004,z,self.span,.009,.016)
        for z,w,d,key in ((18.31,.09,.21,"stripe"),(18.48,.25,.15,"cornice"),(18.71,.11,.23,"stripe"),
                          (18.83,.09,.40,"joint"),(19.13,.225,.51,"stripe")):
            self.box("叠檐",key,0,d/2-.015,z,self.span,d,w)
        if raised:
            for j in range(round(self.span/1.92)):
                t=-self.span/2+(j+.5)*self.span/round(self.span/1.92)
                self.box("檐下方椽","stripe",t,.39,18.89,.096,.80,.132)

    def condenser(self,t,z,side=1):
        name="外机"
        w,h=.79,.55
        self.box(name+"罩","ac",t,.375,z,w,.342,h)
        self.box(name+"风栅","mesh",t-.065*side,.551,z,.554,.026,.436)
        for k in range(-5,6):
            self.box(name+"叶片","ac",t-.065*side,.57,z+k*.037,.547,.012,.011)
        for q in (-.26,.26):
            self.box(name+"托架","frame",t+q,.278,z-.302,.052,.57,.048)
            self.pipe(name+"撑杆","frame",(t+q,.037,z-.55),(t+q,.456,z-.30),.018)
        u=t+side*w/2
        points=[(u,.35,z-.11),(u+.23*side,.27,z-.19),
                (u+.41*side,.115,z-.10),(u+.52*side,.055,z+.17),(u+.65*side,.025,z+.71)]
        for a,b in zip(points,points[1:]):self.pipe("空调弯管","wire",a,b,.016)

    def light(self,t,w,z,h,kind="常窗",n=2,slant=False,trim=True):
        self.serial+=1
        self.reserve(t,w,z,h)
        kind+=" · "
        self.box(kind+"室内衬","dark",t,-.253,z+h/2,w,.065,h)
        for q in (-1,1):
            self.box(kind+"凹口","reveal",t+q*(w/2-.036),-.079,z+h/2,.071,.183,h)
        for j in range(n+1):
            self.box(kind+"竖框","frame",t+(w-.15)*(j/n-.5),-.119,z+h/2,.052,.075,h)
        for j in range(n):
            c=t+(w-.15)*((j+.5)/n-.5)
            idx=self.g.rng.randrange(6,10) if z<BASE else self.g.rng.randrange(6)
            self.box(kind+"窗玻璃","glass"+str(idx),c,-.168,z+h/2,(w-.15)/n,.027,h-.075)
        for dz in (.034,h*.764,h-.035):
            self.box(kind+"横框","frame",t,-.107,z+dz,w-.135,.061,.064)
        if slant:
            for dx in (0.,(w-.15)/n-.05):
                self.pipe("微开上悬窗","frame",(t-w/2+.091+dx,-.076,z+h*.764),
                          (t-w/2+.091+dx,.119,z+.086),.03)
            self.box("微开窗扇","frame",t-(w-.15)*.25,.119,z+.09,(w-.15)/2,.076,.063)
        if trim:
            self.box("浅色挑沿","stripe",t,.013,z-.027,w+.087,.28,.063)

    def axis(self,t,w=1.74,ac=(),n=2,base=True,band=False,angle=False):
        if base:self.light(t,w*.964,1.58,1.83,"首层",n,trim=False)
        for i in range(4):
            z=FIRST+i*PITCH
            self.light(t,w,z,H,n=n,slant=angle and i==1)
            bottom=BASE+.07 if i==0 else z-1.49
            top=z-.05
            self.box("红棕窗裙","red",t,.029,(bottom+top)/2,w+.145,.074,top-bottom)
            if i:
                self.box("浅色长芯" if band else "方形浅芯","stripe",t,.072,(bottom+top)/2,
                         w*.62 if band else .296,.029,.285)
            if i in ac:
                q=1 if t<0 else -1
                self.condenser(t+q*(w/2-.186),z-.13,q)

    def rainpipe(self,x):
        self.pipe("落水管","ac",(x,.134,.20),(x,.134,18.85),.043,12)
        for z in (1.4,4.35,7.63,11.36,15.10,18.14):
            self.box("落水管支箍","frame",x,.10,z,.105,.193,.052)


def canopy_roof(g,name,x0,x1,d0,d1,cap):
    w=x1-x0;dx=d1-d0
    g.box(name+"平屋顶","roof",(x0+x1)/2,(d0+d1)/2,19.127,w,dx,.59)
    g.box(name+"高低檐板","stripe",(x0+x1)/2,(d0+d1)/2,19.013,w+1.21,dx+1.18,.24)
    g.box(name+"挑檐暗线","joint",(x0+x1)/2,(d0+d1)/2,19.144,w+1.125,dx+1.11,.034)
    for x in (x0+.11,x1-.11):
        g.box(name+"女儿墙","stone",x,d0+dx*.5,19.415,.21,dx,cap)
    for d in (d0+.112,d1-.112):
        g.box(name+"女儿墙","stone",x0+w*.5,d,19.415,w-.42,.213,cap)


def east_wall(g):
    face=Face(g,"东中段",(0,0),(1,0),CENTRE*2)
    mask=((1,2,3),(0,1,2,3),(0,1,3),(1,2,3),(0,2),(0,1,2,3))
    for side in (-1,1):
        for j in range(6):
            t=side*(5.09+j*3.53)
            mount=mask[j if side==1 else 5-j]
            face.axis(t,1.13 if j==5 else 1.77,mount,1 if j==5 else 2,
                      base=j>0,angle=(j in (2,4)))
        face.rainpipe(14.34*side)
        for t in (3.56,14.24):
            face.box("竖墩顶托","stripe",side*t,.073,18.16,1.41,.177,.32)
    for i in range(4):
        z=FIRST+i*PITCH
        for x in (-1.846,0.,1.846):face.light(x,1.615,z,H,"中轴三联")
        if i:
            face.box("中央窗裙","red",0,.032,z-.792,5.661,.077,1.441)
            face.box("中央浅长芯","stripe",0,.082,z-.792,3.91,.025,.29)
            face.condenser(2.15,z-.163,1)
    face.condenser(-2.24,FIRST+3*PITCH-.175,-1)
    face.courses(True)
    # Shallow folds either side of the middle and the deeper wings at both ends.
    for s,prefix in ((-1,"南"),(1,"北")):
        x=s*(INNER+CENTRE)/2
        link=Face(g,prefix+"退段",(x,LINK),(1,0),INNER-CENTRE)
        for q in (-1,1):link.axis(q*1.70,1.71)
        link.courses()
        g.box(prefix+"退段转角","ash",s*(CENTRE-.17),LINK/2,9.411,.32,-LINK,18.82)
        wall=Face(g,prefix+"内折面",(s*INNER,(WING+LINK)/2),(0,s),WING-LINK)
        for j in (-1,0,1):wall.axis(j*3.43,1.69,(1,3) if j==0 else ())
        wall.courses()
        wing=Face(g,prefix+"翼端",(s*(OUTER+INNER)/2,WING),(1,0),OUTER-INNER)
        for j in (-1.5,-.5,.5,1.5):
            t=j*2.61
            wing.axis(t,1.68)
            wing.box("通高竖带","stripe",t+1.23,.068,11.53,.139,.18,13.19)
        wing.courses(True)
        # Behind the real recesses: low-detail infill, not invented rooms.
        d=(REAR+WING)/2
        g.box(prefix+"翼内体","ash",s*(INNER+OUTER)/2,d,9.39,OUTER-INNER-.82,WING-REAR-.86,18.78)
        g.box(prefix+"翼后墙示意","ash",s*(INNER+OUTER)/2,REAR+.21,9.415,OUTER-INNER,.40,18.83)
        g.box(prefix+"翼后勒脚示意","garnet",s*(INNER+OUTER)/2,REAR+.07,BASE/2,OUTER-INNER,.19,BASE)
        lo,hi=sorted((s*INNER,s*OUTER))
        canopy_roof(g,prefix+"端翼",lo,hi,REAR,WING,.493)
        lo,hi=sorted((s*CENTRE,s*INNER))
        canopy_roof(g,prefix+"退段",lo,hi,-16.75,LINK,.074)
    g.box("低细节后墙示意","ash",0,-8.59,9.40,2*CENTRE,16.31,18.80)
    g.box("西面暗红勒脚延续","garnet",0,-16.77,BASE/2,2*INNER,.14,BASE)
    for s in (-1,1):
        g.box("退段内体","ash",s*(INNER+CENTRE)/2,-9.24,9.40,INNER-CENTRE,15.01,18.80)
        g.box("西侧凹口估设","ash",s*(INNER+.21),(REAR-16.70)/2,9.407,.45,-16.70-REAR,18.81)
    canopy_roof(g,"中段", -CENTRE,CENTRE,-16.75,0,.56)
    # 2025-03-17 and 063 agree: one mast, no historic rooftop letters.
    g.box("屋面杆脚","roof",0,-1.08,19.66,.71,.71,.52)
    g.tube("屋面旗杆","frame",(0,-1.08,19.78),(0,-1.08,27.49),.067,.037,12)
    g.tube("旗杆端部","stripe",(0,-1.08,27.48),(0,-1.08,27.59),.049,n=12)


def double_door(f,t,n,z,w,h):
    f.box("门内暗衬","dark",t,n-.145,z+h/2,w,.065,h)
    for q in (-1,1):
        u=t+w*.245*q
        f.box("双开门扇","glass"+str(7+(q>0)),u,n-.048,z+h*.386,w*.478,.038,h*.76)
        for dz,r in ((.04,.079),(.337,.167),(.756,.092)):
            f.box("门框横料","frame",u,n+.029,z+dz*h,w*.471,.074,r)
        for v in (-1,1):
            f.box("门框竖料","frame",u+v*(w*.243-.032),n+.015,z+h*.387,.071,.106,h*.764)
        x=t+q*.095
        f.pipe("拉手","mesh",(x,n+.147,z+.89),(x,n+.147,z+1.32),.019)
        for v in (.89,1.32):
            f.pipe("拉手座","mesh",(x,n+.033,z+v),(x,n+.15,z+v),.021)
    f.box("门上亮子","glass6",t,n-.043,z+h*.881,w,.035,h*.229)
    f.box("门框横楣","frame",t,n,z+h-.028,w,.092,.057)


def entrance(g):
    f=Face(g,"东门廊",(0,0),(1,0),14.2)
    # The three doorway pairs are set between the front pillars, on the rear wall.
    f.box("后檐浅石","cream",0,.180,(LEVEL+BASE)/2,11.22,.44,BASE-LEVEL)
    for t in (-1.86,0,1.86):
        double_door(f,t,.642,LEVEL,1.538,2.682)
        for side in (-1,1):
            f.box("后檐门套","cream",t+side*.828,.545,LEVEL+1.35,.116,.365,2.75)
    f.box("学院门楣","metal",0,.552,4.620,3.698,.21,.629)
    f.box("后檐水平沿","cream",0,.411,4.303,5.34,.43,.084)
    # Leave unreadable plaques, the small signature and reflections unlettered.
    f.box("左门小蓝底","blue",-1.83,.68,3.697,.38,.033,.222)
    for side in (-1,1):
        x=side*3.384
        f.box("门侧铭板","metal",x,.419,3.12,.68,.051,.47)
        f.box("门侧竖板","cap",side*4.844,.433,3.03,.59,.069,.82)
        f.box("檐柱内墩","cream",side*5.82,1.11,3.203,1.114,1.11,3.34)
        f.box("侧板","cap",side*5.82,1.68,3.084,.764,.045,.65)
    f.box("入口小面板","mesh",2.835,.508,2.878,.091,.155,.183)
    for x in (-6.005,-3.108,3.108,6.005):
        f.box("前排方柱","cream",x,5.885,3.171,1.125,1.18,3.276)
        f.box("四柱红脚","plinth",x,5.885,1.697,1.161,1.21,.321)
        for j in (2.412,3.313,4.206):
            f.box("石面细缝","stripe",x,6.48,j,1.112,.016,.014)
    f.box("檐下梁","cream",0,3.33,4.955,13.393,6.601,.302)
    f.box("檐口深灰","frame",0,3.407,5.22,13.51,6.81,.36)
    f.box("银色挑檐","cap",0,3.586,5.556,14.604,7.25,.386)
    f.box("后退一层","cap",0,3.297,5.841,13.508,6.85,.227)
    for i in range(-5,6):
        f.box("银檐分缝","mesh",i*1.279,7.215,5.549,.011,.014,.378)
        f.box("上檐分缝","mesh",i*1.279,6.731,5.846,.011,.014,.211)
    for x in (-4.4,-1.75,1.75,4.4):
        f.box("檐下方灯","lamp",x,2.502,4.78,.63,.63,.027)
    f.box("入户平台","floor",0,DECK/2,LEVEL/2,13.47,DECK,LEVEL)
    for j in range(STAIRS):
        d=DECK+(j+.5)*RUN
        z=LEVEL-j*DROP
        # True separate dark stone risers, not treads floating above the stairs.
        for a,b,key in ((-6.735,-3.73,"floor"),(-3.73,-3.441,"track"),
                        (-3.441,3.441,"floor"),(3.441,3.73,"track"),(3.73,6.735,"floor")):
            f.box("深色分隔石" if key=="track" else "浅石踏步",key,(a+b)/2,d,z/2,b-a,RUN,z)
        f.box("踢面阴线","joint",0,d+RUN/2+.002,z-.011,13.405,.008,.011)
    for s in (-1,1):
        # Sloping cheeks, with seated lower face rather than floating rails.
        x=s*6.956
        for start,end,z0,z1 in ((.06,6.37,1.847,1.847),(6.37,10.54,1.847,.521),(10.54,10.89,.521,.521)):
            verts=[(x+t,d,z) for t in (-.208,.208) for d,z in
                   ((start,.016),(end,.016),(end,z1),(start,z0))]
            g.surf("两侧石栏","floor",verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])


def north_wall(g):
    f=Face(g,"北立面",(OUTER,FLANK),(0,-1),WING-REAR)
    for q in (-1,1):
        for j in range(4):
            f.axis(q*(4.11+3.337*j),1.14 if j==3 else 1.71,
                   (0,2) if j==1 else (1,3),1 if j==3 else 2)
        f.rainpipe(q*9.303)
    f.axis(0,3.23,(1,2,3),3,False,True)
    f.courses()
    for j in (-1,1):
        f.box("白石后墙","cream",j*3.13,.091,3.03,2.92,.30,3.86)
        f.box("后墙侧窗","glass7",j*2.924,.276,2.945,1.373,.071,2.31)
        f.box("后窗上亮","frame",j*2.924,.319,3.771,1.399,.062,.058)
        double_door(f,j*.751,.276,1.366,1.403,2.564)
    f.box("门套","cream",0,.099,4.274,3.56,.265,.702)
    f.box("灰平檐","roof",0,1.314,4.907,10.46,2.714,.277)
    for x in (-4.33,-2.039,2.039,4.33):
        f.box("白石柱","cream",x,1.875,3.008,.934,.947,3.42)
        f.box("白石柱暗脚","mesh",x,1.875,1.467,.977,.978,.236)
        for i in range(6):f.box("柱缝","joint",x,2.356,1.711+i*.47,.936,.022,.014)
    f.box("次门门台","track",0,1.274,.683,10.379,2.591,1.366)
    for k in range(10):
        h=1.366-.132*k
        f.box("北门石阶","walk",0,2.57+.33*(k+.5),h/2,10.38,.33,h)
    # Join both GIS roads along the foot of the steps, south of the planted
    # garden, with no changes to the existing shrubs, trees or bench.
    path=[Vector((*pt,0))-g.c for pt in g.garden_path["polygon"][0]]
    ring=[(pt.dot(g.u),pt.dot(g.v)) for pt in path]
    def inner(x):
        return max(b+(x-a)*(e-b)/(t-a) for (a,b),(t,e) in zip(ring,ring[1:]+ring[:1])
                   if (a<=x<t) or (t<=x<a))
    l,r=OUTER+5.826,OUTER+8.97
    corners=[(l,inner(l)-.04),(l,g.edge(l)+.04),(r,g.edge(r)+.04),(r,inner(r)-.04)]
    g.surf("北立面 · 北面园路衔接","walk",[(x,d,.054) for x,d in corners])
    for x in (l+.19,r-.19):
        g.box("园路收边","floor",x,(inner(x)+g.edge(x))*.5,.054,.104,g.edge(x)-inner(x),.012)
    for j in range(-15,11):
        g.box("园路板缝","track",(l+r)*.5,j*1.44-.038,.056,r-l-.45,.017,.005)
    for d,w in ((-17.19,7.67),(5.62,7.66)):
        g.box("北立面基脚绿地","turf",OUTER+2.889,d,.015,5.835,w,.049)
        garden(g,OUTER+3.524,d,w=1.33,depth=w-.35,height=.703,base=.039,kind="leaf")
    for q in (-1,1):
        x=q*6.56
        f.box("两侧花池","garnet",x,3.864,.336,2.64,3.967,.686)
        f.box("花池浅边","plinth",x,3.864,.683,2.713,4.013,.099)
        garden(g,OUTER+3.772,FLANK-x,3.77,2.364,1.728,.737,"leaf")
    # No new south entrance: only a low-detail massing continuation.
    g.box("南墙低精度","ash",-OUTER+.212,FLANK,9.44,.417,WING-REAR,18.88)
    g.box("南面暗红基座","garnet",-OUTER+.109,FLANK,BASE/2,.26,WING-REAR,BASE)


# Hand-drawn skeletons of the one clearly readable line above the three doors.
# Coordinates are local to each letter, y downward. No VIS outlines or font asset.
INK={
 "地":"0,4 4,3;2,1 1.7,8;0,9 4,7;3,6 9.5,3 9.2,6 8.5,6;7,.2 6.6,8;5,2 4.7,8.5 5.5,9.7 9,9.6 10,8",
 "球":"0,2 3.6,1.3;0,5 3.1,4.5;1.7,2 1.4,8.5;.1,9 3.4,7.5;3.8,3.4 9.8,2.7;6.5,.2 6.6,8.9 6,9.7 4.8,9;4,4.6 5,5.7;3.3,8 5.6,6;9.4,4 7.6,5.7;6.8,4.8 8.4,7.4 10,8.4;8.3,.6 9.1,1.5",
 "物":"1.2,1 .1,4.2;.7,3.3 3.9,2.8;2.6,.2 2.4,9.8;.2,7 4.1,5.3;5.7,.4 4.4,2.7 3.5,4;5,2.5 9.8,2.1 9.2,7.8 8.4,9.7 7.2,9;6.7,2.6 5.8,4.7 4,6.7;8.2,2.6 7,6.2 4.4,9",
 "理":"0,1.8 3.2,1.4;.2,5.1 3.1,4.6;1.7,2 1.5,8.6;0,9 3.3,7.8;4,.8 4,5.7;4.1,1.1 9.4,.6 9,5.3;4.2,3.5 9,3;4,5.5 8.8,5;6.7,.9 6.4,9.3;4,7.5 9.1,7;2.8,9.9 10,9.4",
 "与":"3,.7 2.1,5 8.9,4.5 8,8.5 7,9.8 5.2,9.2;3,2.7 8.9,1.8;.1,7.3 6.7,6.7",
 "信":"3,.3 1.4,3.3 .1,4.8;1.9,3.2 1.8,9.8;5.3,.1 6.5,1.3;3.1,2.6 9.9,1.9;4.2,4 8.6,3.6;4.3,5.8 8.7,5.4;4.3,7.2 4.5,9.9;4.4,7.5 8.9,7 8.4,9.6;4.7,9.6 8.4,9.3",
 "息":"5.2,0 4.2,1.4;2.5,1.4 2.4,6.6;2.6,1.6 8,1 7.6,6.2;2.8,3.2 7.9,2.8;2.6,4.8 7.6,4.4;2.4,6.3 7.7,5.9;1.6,7.1 .4,9;3.1,7.3 3.4,9.4 6.3,9.8 7.3,8.6;4.6,6.7 5.9,8;8.1,6.9 9.7,8.7",
 "技":"0,3.4 3.6,3;.2,7 3.9,5;2,.1 2.1,9.5 .9,9.2;4,2.7 9.8,2;6.6,.2 6.6,4.6;4.7,4.9 9.1,4.4 7.3,7.3 3.7,9.9;5,5.6 7.6,8.4 9.9,9.3",
 "术":"1,3.3 9.3,2.6;5,.3 4.9,9.8;4.7,3.4 2.8,6.3 .1,8.9;5.3,3.6 7.6,6.3 10,8;7.1,.6 8.4,1.5",
 "学":"1.7,1 2.9,2.5;4.1,.4 5.1,2.2;8,.6 6.4,2.7;.8,3.1 .3,4.9;1,3.3 9.8,2.8 9.1,4.6;2.4,5.4 7.2,4.7 5.2,6.5 5.2,9.3 4.5,9.9 3.3,9.1;.5,7.4 9.5,6.7",
 "院":".4,1 .5,9.9;.6,1.3 3,.9 2,3.6 3.1,5.6 2.8,7 1.7,6.8;6,.4 7,1.6;4,2.1 3.6,3.5;4.1,2.2 9.8,1.7 9.3,3.2;4.6,4.1 8.7,3.6;3.8,6.2 9.4,5.6;5.6,6.3 5.1,8.3 3.8,9.8;7.3,6.1 7.5,9.2 9.5,9.3 9.9,8"
}


def inscription(g):
    for j,char in enumerate(TITLE):
        name="B006 · 学院门楣 %02d · %s"%(j+1,char)
        crv=bpy.data.curves.new(name,"CURVE")
        crv.dimensions="3D"
        crv.bevel_resolution=2
        crv.bevel_depth=.0098
        crv.use_fill_caps=True
        for line in INK[char].split(";"):
            path=[tuple(map(float,p.split(","))) for p in line.split()]
            wire=crv.splines.new("POLY")
            wire.points.add(len(path)-1)
            for i,(x,y) in enumerate(path):
                p=wire.points[i]
                p.co=((x-5+.18*(5-y))*.0232,(5-y)*.0248,0,1)
                p.radius=.78 if i==0 else (1.16 if i<len(path)-1 else .94)
        obj=bpy.data.objects.new(name,crv)
        g.col.objects.link(obj)
        obj.data.materials.append(g.mat["black"])
        obj["立面归属"]="B006"
        obj["题字"]=char
        obj["字序"]=j+1
        obj["字形说明"]="据 063 可辨正文近似手绘，不是院方原件。"
        pose=Matrix((g.u,Vector((0,0,1)),g.v)).transposed().to_4x4()
        pose.translation=g.p((j-5)*.286,.683,4.655)
        obj.parent=g.root
        obj.matrix_world=pose


def foliage(g,x,d,z,rx,rd,rz,kind,n):
    key="B006 · "+("小叶" if n==21 else "常绿" if n==68 else "枝叶")+" "+str(n)
    g.b.leaf(key,g.mat[kind],*g.p(x,d,z),rx,rd,rz)


def garden(g,x,d,w,depth,height,base,kind):
    # Structural volume plus an irregular shell of native folded-leaf instances.
    g.box("修剪绿篱",kind,x,d,base+height*.462,w,depth,height*.91)
    for _ in range(int((w*depth+(w+depth)*height)*13)):
        dx=g.rng.uniform(-.5,.5)*w
        dd=g.rng.uniform(-.5,.5)*depth
        z=height*g.rng.uniform(.89,.99)
        if g.rng.random()<.56:
            z=height*g.rng.uniform(.09,.93)
            if g.rng.random()<.50:dx=math.copysign(w*.5,dx)
            else:dd=math.copysign(depth*.5,dd)
        s=g.rng.uniform(.065,.145)
        foliage(g,x+dx,d+dd,z+base,s,s,s,g.rng.choice((kind,kind,"sprig","leaf")),21)


def conifer(g,x,d,h,r):
    g.tube("桧柏主干","bark",(x,d,.064),(x,d,h*.96),.14,.037,n=10)
    for j in range(124):
        a=j*2.4
        t=j/124
        z=h*(.123+t*.848)
        reach=r*(1-t)**.65*g.rng.uniform(.42,.89)
        dx=reach*math.cos(a)
        dd=reach*math.sin(a)
        g.tube("桧柏枝","bark",(x,d,z-.54),(x+dx,d+dd,z),.039,.012,n=5)
        for q in (.62,1.0):
            size=r*g.rng.uniform(.136,.321)*(1-t*.77)
            foliage(g,x+dx*q,d+dd*q,z,size,size,size*1.56,
                    g.rng.choice(("deep","pine","pine","leaf")),68)
            for k in range(5):
                v=g.rng.random()*math.tau
                foliage(g,x+dx*q+math.cos(v)*size,d+dd*q+math.sin(v)*size,
                        z+size*g.rng.uniform(-.74,1.52),size*.30,size*.30,size*.42,"deep",21)


def planted_edge(g):
    # The original GIS street remains in place. Fit only the piece inside it,
    # including the small bend in the western street edge.
    xs=(-8.40,g.edge.kink,8.40)
    for a,b in zip(xs,xs[1:]):
        path=[(a,END-.022,GRADE),(a,g.edge(a)+.044,GRADE),
              (b,g.edge(b)+.044,GRADE),(b,END-.022,GRADE)]
        g.surf("入口接路", "walk",path)
    # Garden between the approach road and existing gate lawn. Below the
    # old footways so they remain visible; nothing extends into the gate.
    grass=((-39.72,21.21),(-35.85,40.37),(-29.92,52.04),(-13.1,55.53),(13.13,55.39),
           (17.74,51.05),(29.24,35.91),(40.31,21.21))
    g.surf("门前树下草地","turf",[(a,b,.024) for a,b in grass])
    for side in (-1,1):
        g.box("门前短黄线","metal",side*4.09,11.94,.066,3.01,.116,.012)
        g.box("花池土面","turf",side*19.06,6.94,.012,23.77,10.76,.091)
        g.box("侧边铺地","walk",side*7.693,8.22,.03,1.105,5.12,.053)
        # Additional hedge at each wing foot avoids a strip of bare terrain
        # below the strongly projecting gables.
        g.box("翼端基脚土面","turf",side*39.99,12.66,.009,15.68,4.71,.074)
        garden(g,side*39.99,13.313,13.94,1.24,.914,.043,"leaf")
        conifer(g,side*34.50,12.71,9.18,1.454)
        conifer(g,side*44.51,12.90,10.66,1.75)
        garden(g,side*14.88,11.82,12.51,1.074,.73,.046,"leaf")
        garden(g,side*14.13,5.38,8.68,1.43,.94,.046,"leaf")
        conifer(g,side*17.67,7.42,9.68,1.95)
        conifer(g,side*26.99,8.74,8.41,1.723)
        for j in range(11):
            x=side*(8.4+j*1.545)
            d=g.rng.uniform(7.53,10.06)
            height=g.rng.uniform(1.46,3.63)
            g.tube("灌丛细枝","bark",(x,d,.054),(x+.102,d+.053,height*.74),.067,.012)
            for i in range(42):
                f=i/42
                a=i*2.4
                r=g.rng.uniform(.22,1.11)*(1-f*f*.65)
                sz=g.rng.uniform(.22,.531)
                foliage(g,x+r*math.cos(a),d+r*math.sin(a),height*(.46+.59*f),sz,sz,sz,
                        g.rng.choice(("leaf","deep","sprig")),68)
        # A three-globe path light on each side, distinct from the high gate masts.
        x,d=side*11.33,8.34
        g.tube("庭灯杆","mesh",(x,d,.051),(x,d,3.79),.070,.041)
        for k,h in ((-1,3.294),(0,3.91),(1,3.294)):
            g.tube("灯臂","frame",(x,d,2.88),(x+k*.565,d,3.256),.032)
            g.tube("灯座","frame",(x+k*.565,d,3.234),(x+k*.565,d,h),.054)
            g.b.ellipsoid("B006 · 三球灯罩",g.mat["white"],*g.p(x+k*.565,d,h+.216),.211,.211,.216)


def reuse_leaves(g):
    # The previous Yifu stage already contains editable leaf meshes. Share them
    # by reference without editing Yifu or generating another canopy library.
    for obj in g.col.objects:
        if not obj.modifiers or obj.modifiers[0].type!="NODES":continue
        points=int(obj.name.split(".")[0].split(" ")[-1])
        prototype=bpy.data.objects["逸夫楼 · 折叶原型 "+str(points)]
        group=obj.modifiers[0].node_group
        geo=group.nodes.new("GeometryNodeObjectInfo")
        geo.transform_space="ORIGINAL"
        geo.inputs["Object"].default_value=prototype
        m=next(n for n in group.nodes if n.bl_idname=="GeometryNodeSetMaterial")
        group.links.new(geo.outputs["Geometry"],m.inputs["Geometry"])
        group.nodes.remove(next(n for n in group.nodes if n.bl_idname=="GeometryNodeMeshIcoSphere"))
        obj["共用折叶原型"]=points


VIEWS={
    "teaching5-axis":("教5楼 · 东门中轴",(503.96,13.27,1.744),(414.17,8.32,9.63),27),
    "teaching5-court":("教5楼 · 三区退进及窗裙",(460.74,-10.40,2.02),(415.10,4.52,8.56),19.71),
    "teaching5-entry":("教5楼 · 四柱与双深石带",(437.67,9.00,1.621),(414.18,8.32,6.48),17.47),
    "teaching5-name":("教5楼 · 手绘学院楣字",(419.73,8.45,3.098),(414.74,8.33,3.476),29.1),
    "teaching5-north":("教5楼 · 北侧花池与次门",(406.59,69.15,1.885),(406.89,56.0,8.23),12.01),
}


def apply_teaching_5(scene,data):
    g=School(scene,data)
    east_wall(g)
    entrance(g)
    north_wall(g)
    inscription(g)
    planted_edge(g)
    result=g.finish()
    reuse_leaves(g)
    scene["教5楼 · 东北两向"]=result["objects"]+result["letters"]
    return result
