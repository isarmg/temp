"""B028 学16楼 observed west entrance and courtyard return."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
for p in (HERE.parent.parent,HERE.parent/"cugb-v19-assembly"/"cugb-campus-3d"):
    sys.path[:0]=[str(p),str(p/"lod"),str(p/"lod"/"campus-finish")]
from build_blender import collection
from build_east_gate import Batches,noise_mat
from refine_teaching_1 import Front,condenser
from refine_priority_dorms import attach_meshes

CODE="B028"
KEY="w361378723"
GROUP="30 · 学16楼 · 西门台阶与院内转角"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
WELCOME="https://yingxin.cugb.edu.cn/cugbyx/building_x16.shtml"
HEIGHT=18.91
STAIR_X=9.5
STAIR_STEPS=8
VIEWS={
 "dorm16-west":("学16楼 · 西立面六层连窗",(72.0,67.0,12.0),(95.8,64.2,8.9),17),
 "dorm16-entry":("学16楼 · 可见入口与宽石阶",(80.7,70.0,2.1),(94.95,74.0,4.12),30),
}


def materials():
    p={
      "brick":("学16 · 暖玫红砖墙","a16255","b7796b",.83,10,151,.004),
      "spandrel":("学16 · 玫红窗裙","97594f","af6e60",.86,9,160,.004),
      "foot":("学16 · 深棕石脚","493d3c","645351",.86,10,153,.005),
      "frame":("学16 · 浅灰白铝窗框","a8adac","d2d4cb",.64,8,170,.003,.13),
      "glass":("学16 · 青灰窗玻璃","314d60","567889",.29,8,165,.001,.20),
      "glass_alt":("学16 · 薄雾青灰窗玻璃","425658","6d858a",.37,8,163,.001,.14),
      "opening":("学16 · 窗门灰暗槽","37444b","535a59",.75,8,159,.003),
      "wire":("学16 · 首层金属防护栏","666a65","949998",.65,8,159,.002,.20),
      "stone":("学16 · 浅灰入口梁柱","a8a7a1","c1c1b8",.84,9,146,.005),
      "tread":("学16 · 灰石台阶","797b76","a5a5a1",.85,9,148,.006),
      "ac":("学16 · 暖白空调罩","b6bbb0","d7dace",.75,8,153,.003),
      "dark_wire":("学16 · 暗灰空调支架","474c4f","6d7477",.69,8,160,.002),
      "blue":("学16 · 入口标识蓝","315b8b","4778a4",.63,8,150,.002),
      "white":("学16 · 入口标识浅字","cdd3cc","edeee7",.61,8,153,.001),
    }
    return {k:noise_mat(*v) for k,v in p.items()}


def window(e,g,m,tag,x,z,w,h,pairs,depth=.165,guard=False,stagger=0):
    e.box(g,tag+" · 阴槽",m["opening"],x,depth-.052,z,w+.09,.066,h+.073)
    count=pairs*2
    for j in range(count):
        u=x+w*((j+.5)/count-.5)
        e.box(g,tag+" · 下扇玻璃",m["glass_alt"] if (j+stagger)%7==3 else m["glass"],
              u,depth+.020,z-.216,w/count-.015,.033,h*.66)
        e.box(g,tag+" · 上亮窗",m["glass"],u,depth+.017,z+h*.348,w/count-.014,.027,h*.286)
    for j in range(count+1):
        e.box(g,tag+" · 立框",m["frame"],x+w*(j/count-.5),depth+.050,z,.053 if j%2 else .082,.073,h+.06)
    for t in (-.5,.186,.5):
        e.box(g,tag+" · 横框",m["frame"],x,depth+.052,z+t*h,w+.105,.080,.058)
    e.box(g,tag+" · 窗台",m["frame"],x,depth+.093,z-h*.5-.067,w+.154,.160,.102)
    if guard:
        n=max(8,int(w/.174)+1)
        for j in range(n+1):
            e.box(g,tag+" · 旧铁竖格",m["wire"],x+w*(j/n-.5),depth+.209,z,.016,.036,h)
        for t in (-.5,-.19,.18,.5):
            e.box(g,tag+" · 旧铁横格",m["wire"],x,depth+.214,z+t*h,w+.047,.041,.024)


def facade_base(e,g,m):
    w=e.w
    e.box(g,"微凸暖红平墙",m["brick"],w/2,.039,HEIGHT/2,w,.089,HEIGHT)
    e.box(g,"近地深色勒脚",m["foot"],w/2,.073,.37,w,.132,.73)
    e.box(g,"红砖檐线",m["spandrel"],w/2,.115,HEIGHT-.105,w+.019,.256,.185)


def strip(e,g,ac,m,lo,hi,z,j,pairs,guard=False,above_entrance=False):
    w=hi-lo
    x=(lo+hi)/2
    skirt_bottom,skirt_top=z-1.5175,z-.8425
    pieces=[(lo-.115,hi+.115,skirt_bottom,skirt_top)]
    if above_entrance:
        door_u=STAIR_X+1.91
        a,b=door_u-1.23,door_u+1.23
        lintel=STAIR_STEPS*.152+2.681
        assert lo<a<b<hi and skirt_bottom<lintel<skirt_top
        pieces=[(lo-.115,a,skirt_bottom,skirt_top),(b,hi+.115,skirt_bottom,skirt_top),
                (a,b,lintel,skirt_top)]
    for a,b,c,d in pieces:
        e.box(g,"成排封窗下玫红窗裙",m["spandrel"],(a+b)/2,.197,(c+d)/2,b-a,.347,d-c)
    window(e,g,m,"连排封窗",x,z,w,1.69,pairs,.347,guard,j)
    for n in range(pairs):
        q=lo+(n+.78)*w/pairs
        if (n*2+j)%4!=1:
            condenser(e,ac,m,q,z-.993,"立面可见外机（布置近似）")


WEST_DOOR_TRANSOM_BAYS=14
WEST_DOOR_FIELDS=((.145,.835,2),(1.060,2.075,3))
WEST_DOOR_LEAF_CENTERS=(-.528,.528)


def west_door(e,g,m,u,z):
    """The two installed leaves in the closed presentation state."""
    metal=m["dark_wire"]
    e.box(g,"西门框后暗底",m["opening"],u,.111,z+1.33,2.42,.079,2.66)
    for dx in (-1.12,1.12):
        e.box(g,"西门外框",metal,u+dx,.193,z+1.31,.078,.088,2.62)
    for h in (.017,2.23,2.64):
        e.box(g,"西门外框",metal,u,.193,z+h,2.31,.088,.053)
    for lc in WEST_DOOR_LEAF_CENTERS:
        c=u+lc
        for dx in (-.476,.476):
            e.box(g,"西门扇深色边梃",metal,c+dx,.215,z+1.126,.093,.095,2.19)
        for h,t in ((.092,.106),(.948,.225),(2.123,.096)):
            e.box(g,"西门扇实心横档",metal,c,.217,z+h,1.045,.103,t)
        for low,high,rows in WEST_DOOR_FIELDS:
            w=.859
            for i in range(3):
                for j in range(rows):
                    e.box(g,"西门扇分格玻璃",m["glass"],c+w*((i+.5)/3-.5),.173,
                          z+low+(high-low)*(j+.5)/rows,w/3-.009,.034,(high-low)/rows-.009)
            for j in (1,2):
                e.box(g,"西门扇竖向细格",metal,c+w*(j/3-.5),.214,z+(low+high)/2,
                      .024,.059,high-low)
            for j in range(1,rows):
                e.box(g,"西门扇横向细格",metal,c,.219,z+low+(high-low)*j/rows,w,.061,.024)
        near=u+(-.138 if lc<0 else .138)
        far=near+(-.153 if lc<0 else .153)
        e.tube(g,"西门扇水平执手",m["frame"],(near,.262,z+.951),(near,.324,z+.951),.017)
        e.tube(g,"西门扇水平执手",m["frame"],(near,.324,z+.951),(far,.324,z+.951),.017)
    lo,hi=2.268,2.617
    rows=(lo,lo+.081,hi-.080,hi)
    wid=2.14
    for i in range(WEST_DOOR_TRANSOM_BAYS):
        c=u+wid*((i+.5)/WEST_DOOR_TRANSOM_BAYS-.5)
        for a,b in zip(rows,rows[1:]):
            e.box(g,"西门门楣分格玻璃",m["glass_alt"],c,.172,z+(a+b)/2,
                  wid/WEST_DOOR_TRANSOM_BAYS-.005,.032,b-a-.006)
    for i in range(WEST_DOOR_TRANSOM_BAYS+1):
        e.box(g,"西门门楣竖格",m["wire"],u+wid*(i/WEST_DOOR_TRANSOM_BAYS-.5),.209,
              z+(lo+hi)/2,.016,.036,hi-lo)
    for h in rows:
        e.box(g,"西门门楣横格",m["wire"],u,.214,z+h,wid+.02,.043,.016)


def entrance(e,g,m):
    x=STAIR_X
    W=8.26
    rise=.152
    run=.337
    top=STAIR_STEPS*rise
    # Front envelope of the real raised slab, measured rise/run not known.
    for i in range(STAIR_STEPS):
        high=(i+1)*rise
        deep=3.62-i*run
        e.box(g,"西门逐级灰石台阶",m["tread"],x,deep/2,high/2,W,deep,high)
        e.box(g,"踏步石前缘",m["stone"],x,deep,high-.028,W+.018,.061,.056)
    for xx in (x-W/2+.15,x+W/2-.15):
        hand=[]
        for i in range(5):
            f=i/4
            y=3.56-f*2.91
            z=.17+f*.99
            e.tube(g,"台阶两侧白色扶手立杆",m["frame"],(xx,y,z),(xx,y,z+.85),.026)
            hand.append((xx,y,z+.85))
        for a,b in zip(hand,hand[1:]):
            e.tube(g,"台阶白色扶手",m["frame"],a,b,.028)
        e.box(g,"浅灰雨檐侧柱",m["stone"],xx,.545,2.31,.377,1.059,4.5)
    e.box(g,"西门浅色水平厚雨檐",m["stone"],x,1.087,4.40,W+.04,2.26,.66)
    e.box(g,"雨檐上部细灰收边",m["tread"],x,2.224,4.648,W+.05,.08,.11)
    door_u=x+1.91
    west_door(e,g,m,door_u,top)
    window(e,g,m,"台面旁已见窗",x-2,top+1.545,2.63,2.14,1)
    # Only the legible plain blue 入口 plaque; do not add the small temporary board.
    plaque=door_u-1.79
    e.box(g,"蓝底入口牌",m["blue"],plaque,.151,top+1.87,.63,.045,.256)
    for xx,paths in ((plaque-.141,[[(.08,.24),(-.02,.03),(-.071,-.022)],[(-.012,.235),(.111,-.022)]]),
                      (plaque+.126,[[(-.082,-.025),(-.082,.238),(.089,.238),(.089,-.025),(-.082,-.025)]])):
        for path in paths:
            for a,b in zip(path,path[1:]):
                e.tube(g,"入口牌手绘笔画",m["white"],(xx+a[0]*.67,.181,top+1.805+a[1]*.67),
                        (xx+b[0]*.67,.181,top+1.805+b[1]*.67),.0084)


def apply_dorm16(scene,parent,data):
    b,=[b for b in data["buildings"] if b.get("archive_code")==CODE and b["key"]==KEY]
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    if bpy.data.collections.get(GROUP):
        raise ValueError("B028 already refined")
    assert root["高度 m"]==b["height"]==7
    old=tuple(root.children)
    for o in old:
        o.hide_render=o.hide_viewport=True
    m=materials()
    # Root ID, planar footprint, bottom and transform are not changed. Only restore
    # the storey-based envelope; unmapped faces get neutral massing, not fabricated bays.
    original_roof=max(v.co.z for v in root.data.vertices)
    bottom=min(v.co.z for v in root.data.vertices)
    for v in root.data.vertices:
        if v.co.z>bottom+.50:
            assert abs(v.co.z-original_roof)<1e-5
            v.co.z=bottom+HEIGHT
    root.data.update()
    root.data.materials[0]=m["brick"]
    root["底图粗块估高 m"]=float(b["height"])
    root["高度 m"]=HEIGHT
    root["高度来源"]="校方六层；按可见层带和常规层距复建约18.91m，非实测"
    root["外观证据"]=PANO+"；118/6664800 f/l，楼名热点向东93.245°；西门分格 https://www.cugb.edu.cn/xynews/45968.jhtml"
    root["外观限制"]="本组件只覆盖西长面及北翼南向短回面；门扇按闭合展示，窗格与楼高按照片估设。"
    root["校方参考链接"]=WELCOME
    ring=b["polygon"][0]
    edges=[Front(y,x) for x,y in zip(ring,ring[1:]+ring[:1])]
    assert edges[2].n.x<-.999 and edges[3].n.y<-.999
    parent=collection(GROUP,parent)
    parent["可见窗层"]=6
    parent["场地范围"]="保留院内其他地物，入口台阶和扶手作为楼栋组件。"
    for i in (2,3):
        e=edges[i]
        name="西立面" if i==2 else "凹角外短回面"
        wall=Batches(collection(name,parent))
        ac=Batches(collection(name+" · 外机",parent))
        facade_base(e,wall,m)
        for j in range(6):
            z=1.91+j*3.045
            if i==2:
                if j:
                    strip(e,wall,ac,m,.26,13.67,z,j,6,above_entrance=j==1)
                else:
                    # Left of the canopy, the continuous first-floor band survives.
                    window(e,wall,m,"门廊北端首层窗",2.28,z,3.70,1.69,2,guard=True)
                for x in (15.91,19.07):
                    window(e,wall,m,"红墙离散窗",x,z,1.79,1.58,1,guard=j==0,stagger=j)
                strip(e,wall,ac,m,21.27,e.w-.19,z,j,9,guard=j==0)
            else:
                strip(e,wall,ac,m,.18,e.w-.17,z,j,3,guard=j==0)
        if i==2:
            entrance(edges[2],wall,m)
        attach_meshes(wall,root)
        attach_meshes(ac,root)
    return parent


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    g=apply_dorm16(scene,parent,json.load(gzip.open(a.layers,"rt")))
    print("DORM16",len(g.all_objects))
    bpy.context.view_layer.update()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for view in a.views:
        label,eye,target,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        c=bpy.context.object;c.name=label;c.data.lens=lens
        c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=c
        scene.render.engine="CYCLES";scene.cycles.samples=23;scene.cycles.use_denoising=False
        scene.render.resolution_x=1152;scene.render.resolution_y=768;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
