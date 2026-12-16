"""B021 only: attach the NE threshold and its side approach to the existing 21e door."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm17_northeast import (B as NE, SCOPE as RETURN, OFFICIAL, PREFIX,
                                     dorm_frame, read_layers, root_of)
from refine_dorm17_north import get_mats
from refine_priority_dorms import GLYPHS, attach_meshes, dependencies
from refine_dorm17_east import face_prism
from refine_dorm19_arcades import geometry_signature

SCOPE = "21j · 学17楼 · 东北门地接与侧栏"
B = "学17东北口 · "
PHOTOS = (OFFICIAL, PREFIX+"63820807/imgs/mobile_l.jpg", PREFIX+"63820809/imgs/mobile_f.jpg")
LIMIT = ("088 左面：东北右门双扇浅贴、浅石级、平台和侧向双横管；090 正面："
         "经同一块17号牌和北面深石格栅对位，外沿银扶手末端回弯。"
         "照片中车后地面不连续，沿原底模门框和地坪拟合三级、侧接坡面，"
         "级数、支柱数、坡长和管径均为视觉估值，非测绘或通行规范结论。"
         "不加无证对侧栏杆、徽纹、告示小字、车位或校门设施。")
# Coordinates follow the NE return i3: increasing u goes to the right in a
# frontal exterior view. Match the existing 21e bottom door rail at 0.3055.
BASE, GROUND, LEVEL = -.030, -.020, .310
LEFT, TURN, END = 5.977, 10.44, 18.775
BACK, EDGE, RUN = 1.840, 3.360, .344
RISE = (LEVEL-GROUND)/3
RAIL = EDGE-.074
POSTS = (10.605,12.135,13.665,15.195,16.725,18.255)
HIGH, LOW = .852, .658
SIGN_U, SIGN_Z = 2.582, 5.642
STRIP = 1.369


def slope(u):
    return LEVEL + (GROUND-LEVEL)*(u-TURN)/(END-TURN)


def finish(noise):
    m=get_mats()
    tones={
        "top":("学17东北口浅麻石", "b5b3a8","cbc9be",.81,9,172,.0019),
        "edge":("学17东北口磨石鼻线","a3a39d","b4b4ad",.68,8,149,.0008),
        "joint":("学17东北口分缝","666966","888882",.83,7,128,.0012),
        "rail":("学17东北口银灰圆管","a4acab","e3e2d8",.29,6,133,.0004,.62),
        "film":("学17东北口玻璃识别带","d9e0df","f0efe8",.55,8,138,.0006),
        "stone2":("学17东北口侧墙墨灰石","555553","6b6966",.62,8,128,.0021),
        "blue":("学17东北口蓝底搪瓷","195580","2973a2",.48,7,150,.0008),
        "line":("学17东北口水蓝细线","76bed2","9cd8e1",.51,8,122,.0006)
    }
    m.update({key:noise(*p) for key,p in tones.items()})
    return m


def landing(f,g,m):
    def block(name,mat,a,b,d0,d1,z0,z1):
        f.box(g,B+name,m[mat],(a+b)/2,(d0+d1)/2,(z0+z1)/2,b-a,d1-d0,z1-z0)
    # The uphill corner behind the platform follows i2, not a rectangle
    # buried through the existing faceted wall. Clockwise footprint in (u,d).
    def solid(name,mat,profile,bottom,top):
        n=len(profile)
        points=[f.p(u,d,z) for z in (bottom,top) for u,d in profile]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        g.surf(B+name,m[mat],points,faces)
    solid("平台承台","edge",[(LEFT,.193),(LEFT,EDGE),(TURN,EDGE),
                           (TURN,.882),(9.152,.193)],BASE,LEVEL-.036)
    solid("整幅浅石平台","top",[(LEFT,.193),(LEFT,EDGE+.014),(TURN,EDGE+.014),
                          (TURN,.882),(9.152,.193)],LEVEL-.036,LEVEL)
    # Three rises: high landing, intermediate tread, ground-side tread.
    for j in range(1,3):
        d=EDGE+(j-1)*RUN
        z=LEVEL-j*RISE
        block("级间立面","edge",LEFT,TURN,d,d+RUN,BASE,z-.028)
        block("石阶踏板","top",LEFT,TURN,d,d+RUN+.014,z-.028,z)
    for j in range(3):
        d=EDGE+j*RUN
        z=LEVEL-j*RISE
        block("踏步压边下阴缝","joint",LEFT+.015,TURN-.015,d-.002,d+.005,z-.044,z-.036)
    # The stone return bounds the side path, not the doorway.
    solid("折角实石侧壁","stone2",[(8.756,.271),(8.756,BACK),(11.444,BACK),
                       (11.444,1.508),(9.119,.271)],LEVEL-.009,2.073)
    # Footing behind the return outside the actual turn of the stair.
    solid("回墙实石支座","stone2",[(TURN,.902),(TURN,BACK),(11.444,BACK),
                        (11.444,1.508)],BASE,LEVEL-.009)
    for z in (.902,1.489):
        block("侧石板拼缝","joint",8.756,11.434,BACK-.001,BACK+.004,z,z+.008)
    # Two narrow pale strips, cut around existing uprights and pulled back
    # behind the existing handles. No unreadable warning text.
    a,b=.663*f.w,f.w-.57
    mid=(a+b)/2
    for lo,hi in ((a,mid),(mid,b)):
        block("双扇玻璃白贴","film",lo+.047,hi-.047,.233,.238,STRIP-.058,STRIP+.058)
    for x in (a,mid,b):
        block("银色门边压条","rail",x-.029,x+.029,.281,.289,.365,3.032)
    block("门楣细铝压条","rail",a-.018,b+.018,.319,.328,3.111,3.154)


def side_path(f,g,m):
    # Fill only the path under the observed side rail. Don't extend a road
    # across the forecourt behind the occluding cars.
    profile=((TURN,BASE),(END,BASE),(END,GROUND),(TURN,LEVEL))
    face_prism(f,g,B+"侧接灰石坡面",m["top"],profile,BACK,EDGE)
    def tube(name,a,b,r):
        g.tube(B+name,m["rail"],f.p(*a),f.p(*b),r,r,16)
    def path(name,a,b,r):
        tube(name,(a[0],RAIL,slope(a[0])+a[1]),(b[0],RAIL,slope(b[0])+b[1]),r)
    for x in POSTS:
        path("柱脚压盘",(x,-.014),(x,.020),.055)
        path("实心短立柱",(x,.012),(x,HIGH),.020)
    for level in (LOW,HIGH):
        path("顺坡双横管",(POSTS[0],level),(END-.204,level),.024)
    # Visible downward return on the lower end only in 090f.
    import math
    r=(HIGH-LOW)*.5
    arc=[(END-.204+r*math.sin(i*math.pi/12),LOW+r+r*math.cos(i*math.pi/12))
         for i in range(13)]
    for p,q in zip(arc,arc[1:]):
        path("北尾半圆回弯",p,q,.0245)


def low_return(f,g,m):
    # Edge i11. The north-facing short vent is in front of the old
    # continuous toe grille, below the first window, not a second entrance.
    f.box(g,B+"北端侧挡石墙",m["stone2"],.840,.784,(BASE+1.119)/2,1.770,1.290,1.119-BASE)
    f.box(g,B+"侧挡浅石压顶",m["edge"],.840,.784,1.141,1.792,1.301,.044)
    f.box(g,B+"北向通风暗衬",m["shadow"],.815,1.438,.573,1.324,.028,.436)
    for k in range(7):
        f.box(g,B+"北向七道百叶",m["silver"],.815,1.464,.393+k*.059,1.303,.033,.021)
    for x in (.161,.817,1.472):
        f.box(g,B+"格栅边骨",m["frame"],x,1.466,.572,.022,.036,.448)


def plate(f,g,m):
    # 090f and 088l resolve another blue and white 17 on i0; keep the
    # existing i4 sign in its original place at the opposite end.
    u,z=SIGN_U,SIGN_Z
    x=u-.706
    f.box(g,B+"楼牌白底",m["film"],u,.183,z,1.413,.062,.45)
    face_prism(f,g,B+"楼牌弧角蓝面",m["blue"],
               [(x,z-.131),(x+.897,z-.131),(x+.897,z+.069),
                (x+.865,z+.143),(x+.801,z+.196),(x+.736,z+.212),(x,z+.212)],.212,.238)
    f.box(g,B+"楼牌浅青线",m["line"],x+.432,.240,z-.059,.753,.006,.022)
    g.tube(B+"牌上浅斑不描徽纹",m["film"],f.p(x+.758,.237,z+.084),
           f.p(x+.758,.242,z+.084),.070,.070,24)
    for label,left,base,scale,dep,mat in (
            ("学17楼",x+.022,z-.009,.159,.243,"film"),("17",x+.904,z-.137,.252,.221,"frame")):
        for j,char in enumerate(label):
            for stroke in GLYPHS[char]:
                for a,b in zip(stroke,stroke[1:]):
                    p=lambda t:(left+(j+t[0])*scale,dep,base+scale*t[1])
                    f.tube(g,B+"楼名手绘 "+label,m[mat],p(a),p(b),scale*.041)


def apply_dorm17_ne_entry(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE)
    scene.view_layers[0].update()
    root=root_of(scene)
    _,fs=dorm_frame(layers)
    door=bpy.data.collections[RETURN].objects[NE+"地面深灰框玻璃门组 · 横框"]
    assert door.parent==root and 9.16<fs[3].w<9.18 and 3.65<fs[0].w<3.71
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["图证"]="\n".join(PHOTOS)
    col["范围与估值"]=LIMIT
    col["原门框签名"]=geometry_signature(door)
    g=batches(col)
    m=finish(noise)
    landing(fs[3],g,m)
    side_path(fs[3],g,m)
    low_return(fs[11],g,m)
    plate(fs[0],g,m)
    attach_meshes(g,root)
    return col


if __name__=="__main__":
    data,dest=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index("--")+1:])
    result=apply_dorm17_ne_entry(bpy.context.scene,None,read_layers(data))
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print("B021_NE_ENTRY",len(result.objects))
