"""West external end of B009: native façade and oriented live text from source panoramas."""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_blender import collection
from build_east_gate import Batches,noise_mat
from refine_east_signs import basis,box,circle,metal,text
from refine_teaching_1 import Front
from refine_priority_dorms import attach_meshes

SCOPE="15d · 教2楼 · 西端外墙与实景楼牌"
SIGN="教2西端 · 蓝白楼牌活字子集"
MARK="B009西端整墙实景"
PLATE_CN="教2西端楼牌 · 中文活字"
PLATE_NO="教2西端楼牌 · 大号数字活字"
LOW,ROOF=-.027,15.25
NORTH_MARGIN=1.83
SOUTH_RED=25.20
AXES=7
TOP_WINDOW_Z=(5.75,9.02,12.28)
BASE_AXES=(0,1,2,4,5,6)
SIGN_U=29.00
SIGN_Z=5.673
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
LINKS=tuple(PANO+f"{id}/imgs/mobile_{face}.jpg" for id,face in (
    (63820731,"b"),(63820732,"b"),(63820732,"l"),(63820783,"l"),(63820783,"b"),
))+("https://www.cugb.edu.cn/xyfg2/39112.jhtml","https://www.cugb.edu.cn/xynews/43283.jhtml")
LIMIT=("只补足迹i10外西端；三机位确认西窗面浅石、红竖墩、外挑灰檐、红端宽实墙与蓝白2牌。"
       "北侧和中段有遮挡，上窗节奏据两端共同规律视觉拟合，并非逐扇测量。"
       "不补树后入口、不补北端另牌，不增停车、场地或道路；北凹、东折面与已建南面保留。")


def frame(layers):
    r,=[r for r in layers["buildings"] if r["key"]=="w171762556" and r["archive_code"]=="B009"]
    a=r["polygon"][0]
    fs=[Front(v,u) for u,v in zip(a,a[1:]+a[:1])]
    f=fs[10]
    assert len(fs)==12 and f.n.x<-.999 and f.v.y<-.999 and 30.46<f.w<30.49
    return f,fs


def root_of(scene):
    r,=[o for o in scene.objects if o.get("档案编号")=="B009" and o.get("地图ID")=="w171762556"]
    assert r.get("高度 m")==ROOF and len(r.data.vertices)==24
    return r


def mats():
    existing={
        "red":"教2楼 · 暖赭红砖","gray":"校园早期教学楼浅石","rear":"浅米灰 · 凹窗裹边",
        "plinth":"教2教4 · 炭灰石质勒脚","dark":"教2教4 · 暗灰门框",
        "glass":"教2教4 · 反射青灰玻璃","occl":"教2教4 · 窗洞阴影",
        "mirror":"学院名牌 · 磨面亮钢",
    }
    m={k:bpy.data.materials[v] for k,v in existing.items()}
    for k,name,lo,hi,rough in (
        ("corner","教2西端砖红南墩","9e5146","be7866",.79),
        ("ledge","教2西端浅灰挑檐,哑面","b5b6aa","d1d3c5",.81),
        ("seat","教2教学楼西面杏色细窗裙","aca893","cecbb7",.83),
        ("joint","教2西端勒脚内缝","474d47","73776e",.83),
    ):
        m[k]=noise_mat(name,lo,hi,rough,8,179,.0027)
    return m


def axes():
    p=(SOUTH_RED-NORTH_MARGIN)/AXES
    return [(NORTH_MARGIN+j*p,NORTH_MARGIN+(j+1)*p) for j in range(AXES)]


def foundation(f,g,m):
    f.box(g,"西端 · 明红低层整墙",m["red"],f.w/2,.069,(.94+4.12)/2,
          f.w-.037,.165,4.12-.94)
    f.box(g,"西端 · 上部暖砖连续基墙",m["red"],f.w/2,.067,(4.11+14.8)/2,f.w-.039,.152,14.8-4.11)
    f.box(g,"西端 · 南端宽实红砖墩",m["corner"],(SOUTH_RED+f.w-.029)*.5,.111,
          (4.15+14.72)/2,f.w-SOUTH_RED-.029,.182,14.72-4.15)
    f.box(g,"西端 · 北端暖红收边",m["red"],(.025+NORTH_MARGIN)*.5,.095,
          (4.16+14.74)/2,NORTH_MARGIN-.025,.153,14.74-4.16)
    f.box(g,"西端 · 接地石基连续后衬",m["joint"],f.w/2,.109,(.99+LOW)/2,f.w-.036,.22,.99-LOW)
    for j in range(23):
        p=(f.w-.044)/23
        for z,h in ((.164,.371),(.596,.447)):
            f.box(g,"西端 · 石基错缝面板",m["plinth"],.022+p*(j+.5),.203,z,p-.022,.133,h)
    for d,z,w,h in ((.218,3.941,.453,.199),(.233,4.136,.481,.177),(.198,4.265,.331,.091)):
        f.box(g,"西端 · 檐下与基墙间三线腰带",m["ledge"],f.w/2,d,z,f.w-.034,w,h)
    # Model only the west return's soffit and fascia, not a different roof.
    f.box(g,"西端 · 大挑檐浅灰底面",m["ledge"],f.w/2,.292,14.843,f.w-.042,.656,.301)
    f.box(g,"西端 · 封檐前沉边",m["gray"],f.w/2,.443,15.072,f.w-.041,.395,.265)
    f.box(g,"西端 · 挑檐细阴线",m["rear"],f.w/2,.557,14.865,f.w-.047,.125,.061)
    u=SOUTH_RED+.122
    f.tube(g,"西端 · 宽端墩旁灰黑落水管",m["dark"],(u,.231,.903),(u,.231,14.411),.038)
    f.tube(g,"西端 · 檐口落水管斜接头",m["dark"],(u,.231,14.411),(u-.102,.381,14.713),.038,.042)
    for z in (2.17,4.12,6.82,9.06,11.19,13.32):
        f.box(g,"西端 · 落水管细箍",m["dark"],u,.217,z,.105,.123,.038)


def glazed(f,g,m,u,z,w,h,k,d=.266,n=3):
    f.box(g,k+" · 实体深灰窗洞",m["occl"],u,d-.057,z,w+.135,.125,h+.174)
    f.box(g,k+" · 玻璃",m["glass"],u,d+.027,z,w,.043,h)
    for i in range(n+1):
        f.box(g,k+" · 细深灰直梃",m["dark"],u+(i/n-.5)*w,d+.067,z,.055,.073,h+.079)
    for dz in (-h*.5,h*.245,h*.5):
        f.box(g,k+" · 深灰横梃",m["dark"],u,d+.070,z+dz,w+.069,.081,.056)
    f.box(g,k+" · 石窗台",m["ledge"],u,d+.079,z-h*.5-.057,w+.22,.286,.106)


def casement(f,g,m,u,z,w,h):
    # Only a few currently visible open side leaves are modelled.
    s=math.radians(31)
    p=lambda r,d,t:f.p(u+r*math.cos(s),.323+r*math.sin(s)+d,z+t)
    vs=[p(x,d,y) for d in (0,.023) for x,y in ((0,-h/2),(w,-h/2),(w,h/2),(0,h/2))]
    g.surf("西端 · 实景可见微开窗扇",m["glass"],vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for x in (0,w):
        g.tube("西端 · 可编辑开启扇银灰边",m["mirror"],p(x,.025,-h/2),p(x,.025,h/2),.019,.019,6)
    for y in (-h/2,h/2):
        g.tube("西端 · 可编辑开启扇银灰边",m["mirror"],p(0,.026,y),p(w,.026,y),.019,.019,6)


def facade(f,g,m):
    seq=axes()
    for i,(a,b) in enumerate(seq):
        u,w=(a+b)*.5,b-a
        w1=w-.622
        f.box(g,"西端 · 暖红垂直窗间墩",m["corner"],a+.059,.144,9.478,.574,.229,10.27)
        f.box(g,"西端 · 浅米灰整层窗轴衬板",m["rear"],u,.137,9.465,w1,.209,10.367)
        for k,z in enumerate(TOP_WINDOW_Z):
            h=1.574 if k<2 else 1.468
            glazed(f,g,m,u,z,w1-.276,h,"西端 · 浅石竖带内三排高窗",.275,3)
            # Window skirts are raised rounded relief, visibly lit from the street.
            zz=z-h*.5-(.449 if k==0 else .676)
            f.capsule(g,"西端 · 奶灰窗裙的内压暗边",m["rear"],u,.262,zz,w1-.242,.529,.072)
            f.capsule(g,"西端 · 独立圆角浅石窗裙",m["seat"],u,.294,zz,w1-.380,.401,.069)
            if (i,k) in ((5,1),(6,2)):
                casement(f,g,m,u+(w1-.24)*.31,z+.139,.439,1.035)
        if i in BASE_AXES:
            glazed(f,g,m,u,2.417,w1-.414,1.236,"西端 · 红基座内已见低窗",.183,2)


def signage(col,f,r):
    # Source wordmark has the 2 tile on the viewer's right and narrower
    # white substrate; don't duplicate the separate north-facing sign.
    asset_dir=Path(__import__("refine_teach12_sign").__file__).resolve().parent
    ft=bpy.data.fonts.load(str(asset_dir/"Teach12PlacardSans.otf"),check_existing=True)
    if not ft.packed_file:ft.pack()
    ft.filepath="//Teach12PlacardSans.otf"
    pose=basis(f.p(SIGN_U,.2004,SIGN_Z),f.v)
    pb=metal("教2西端 · 磨面钴蓝",(0.016,.075,.180),.20,.43)
    pn=metal("教2西端 · 白牌衬片",(.723,.765,.731),.14,.47)
    pw=metal("教2西端 · 米白字",(.900,.932,.891),.06,.41)
    pi=metal("教2西端 · 大号深灰数字",(.056,.083,.109),.14,.43)
    line=metal("教2西端 · 蓝牌浅线",(.220,.429,.535),.17,.46)
    box(col,"教2西端楼牌 · 下衬银白整片",pn,pose,1.239,.390,.031,.098,-.071,.001)
    box(col,"教2西端楼牌 · 左伸蓝弧角板",pb,pose,.976,.342,.030,-.192,.057,.030,rounded=True)
    box(col,"教2西端楼牌 · 见光下细青线",line,pose,.688,.018,.007,-.227,-.022,.063)
    circle(col,"教2西端楼牌 · 未辨微纹的浅色校徽轮廓",pn,pose,.113,.104,.084,.065,.006)
    circle(col,"教2西端楼牌 · 未辨微纹的凹蓝圆心",line,pose,.113,.104,.049,.071,.006)
    text(col,PLATE_CN,"教2楼",ft,pw,pose,.224,-.359,.089,.077,1.015,maxw=.531)
    text(col,PLATE_NO,"2",ft,pi,pose,.322,.472,-.051,.043,1.01,maxw=.245)
    for o in col.objects:
        w=o.matrix_world.copy()
        o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=w
        o[MARK]="013 西面近景可读；012西南独立机位同牌"
        if o.type=="FONT":o["阅读方向"]="朝西，白数字在右；不复制校徽内纹和微缩小字"


def apply_teach2_west(scene,parent,layers):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("教2西端已处理")
    r=root_of(scene)
    f,fs=frame(layers)
    c=collection(SCOPE,parent or scene.collection)
    c["来源"]="012/013 西南到西墙近拍；064 北回看用于同线辨别，北牌保留不复制"
    c["照片链接"]="\n".join(LINKS)
    c["范围与估值"]=LIMIT
    g=Batches(c)
    m=mats()
    foundation(f,g,m)
    facade(f,g,m)
    attach_meshes(g,r)
    for o in c.objects:o[MARK]="西端实景；不触东侧停车"
    s=collection(SIGN,c)
    signage(s,f,r)
    return c


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as s:return json.load(s)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    c=apply_teach2_west(bpy.context.scene,None,read_layers(a.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("TEACH2_WEST",len(c.all_objects),a.output)


if __name__=="__main__":
    cli()
