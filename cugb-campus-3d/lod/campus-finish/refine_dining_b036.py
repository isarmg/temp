"""B036 dining centre: site-aligned, editable north door and east elevation."""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent
CAMPUS="https://www.cugb.edu.cn/xyfg2/39115.jhtml"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
VIEWS={
    "dining-north":("餐饮中心 · 北门及银白格栅题字",(-66.8,241.4,2.25),(-62.2,222.1,4.03),34),
    "dining-south":("餐饮中心 · 东南弧廊及石阶",(-35.7,169.5,2.1),(-51.4,189.0,4.7),32),
    "dining-plaza":("餐饮中心 · 夏日广场朝西",(-12.4,187.8,4.7),(-51.6,201.8,7.6),26),
}

def deps():
    for project in (HERE.parent/"cugb-campus-3d",HERE.parent.parent,HERE.parent):
        sys.path[:0]=[str(project),str(project/"lod"),str(project/"lod"/"campus-finish")]
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    return collection,Batches,noise_mat


class Facade:
    def __init__(self,a,b):
        self.a=Vector((*a,0)); self.v=(Vector((*b,0))-self.a).normalized()
        self.n=self.v.cross(Vector((0,0,1)))
        self.az=math.atan2(self.v.y,self.v.x)
        self.length=(Vector((*b,0))-self.a).length

    def point(self,x,d,z):
        return self.a+x*self.v+d*self.n+Vector((0,0,z))

    def box(self,b,label,m,x,d,z,w,depth,h):
        b.box(label,m,*self.point(x,d,z),w,depth,h,self.az)

    def pose(self,p):
        up=Vector((0,0,1))
        m=Matrix((self.v,up,self.n)).transposed().to_4x4()
        m.translation=Vector(p)
        return m


def mats(noise):
    specs={
      "brick":("餐厅温红砖板","854c3c","b77460",.82,8,135,.007),
      "brick_hi":("餐厅凸出砂红瓷板","a16751","c2866f",.81,11,152,.005),
      "mortar":("餐厅浅灰红砖缝","b3a092","c6b8a5",.84,14,125,.003),
      "cement":("餐厅暖灰浅石","9c9a84","d5d0b6",.75,7,140,.006),
      "stone":("入口台阶米灰磨砂石","7d7a70","aaa497",.87,11,120,.009),
      "column":("东南弧廊圆柱暖色石材","9b7464","c5a391",.82,8,145,.004),
      "sill":("灰石踏沿","777367","96948c",.74,11,175,.003),
      "steel":("深灰幕墙金属","303637","535d5a",.53,8,150,.002,.22),
      "black":("门洞与内退暗影","181f20","313a3b",.79,14,220,.002),
      "louver":("亚光灰铝百叶","555b58","9a9e93",.60,8,145,.001,.35),
      "letters":("北门银白立体字（非校方字体）","b6b7a9","e0e0d2",.31,7,230,.001,.70),
      "glass":("餐厅青灰蓝反射玻璃","3b555a","8eabab",.24,2,250,.001,.41),
      "window":("浅色窗扇外框","989c90","bdc3b5",.50,6,190,.002,.18),
      "inside":("隔窗深色帘作视觉背景","3e4a49","5a6661",.68,14,130,.001),
    }
    out={k:noise(*v) for k,v in specs.items()}
    g=out["glass"]
    p=g.node_tree.nodes.get("Principled BSDF")
    # Glazing reads as continuous reflection, not a cloudy stone noise texture.
    for input_name in ("Base Color","Normal"):
        for wire in list(p.inputs[input_name].links):g.node_tree.links.remove(wire)
    p.inputs["Base Color"].default_value=(.105,.172,.181,1)
    p.inputs["Metallic"].default_value=.18
    p.inputs["Roughness"].default_value=.215
    p.inputs["Coat Weight"].default_value=.47
    p.inputs["Coat Roughness"].default_value=.16
    g.diffuse_color=(.105,.172,.181,1)
    return out


def window(e,b,m,u,z,w,h,group,cols,d=.22,trim="steel"):
    e.box(b,group+" · 深凹窗洞",m["black"],u,d-.082,z,w+.04,.16,h+.066)
    e.box(b,group+" · 青灰玻璃",m["glass"],u,d+.016,z,w,.036,h)
    for j in range(cols+1):
        e.box(b,group+" · 竖梃",m[trim],u-w/2+w*j/cols,d+.051,z,.060,.063,h+.058)
    for zz in (z-h/2,z+h/2,z+h*.31):
        e.box(b,group+" · 横扇框",m[trim],u,d+.055,zz,w+.071,.065,.072)


def north_portal(b,e,g,m,font):
    L=e.length
    front=10.0;w=11.72
    e.box(b,"北门 · 连续的深化基座",m["stone"],front,.33,.29,w+.76,.76,.56)
    # Four low, gray stone risers are visible on the official station 100 photo.
    for j in range(4):
        d=1.63-.32*j; top=.14*(j+1)
        e.box(b,"北门 · 四级石板踏步",m["stone"],front,d*.50,top*.50,w+.77,d,top)
        e.box(b,"北门 · 每级灰石踏沿",m["sill"],front,d,top-.029,w+.82,.08,.058)
    e.box(b,"北门 · 深框凹廊",m["black"],front,.055,2.66,w,.102,4.25)
    across=[front-w/2+(w/8)*i for i in range(9)]
    for u in across:
        e.box(b,"北门 · 黑灰直竖主框",m["steel"],u,.31,2.64,.119,.32,4.12)
    for z in (.57,3.20,4.70):
        e.box(b,"北门 · 黑灰横档",m["steel"],front,.329,z,w,.238,.116)
    for i,(a,c) in enumerate(zip(across,across[1:])):
        u=(a+c)/2;q=c-a
        window(e,b,m,u,3.96,q-.101,1.35,"北门 · 独立固定上亮窗",1,d=.23)
        if i in (0,7):
            window(e,b,m,u,1.85,q-.11,2.48,"北门 · 边部固定玻璃",1,d=.20)
        else:
            for cut in (-1,1):
                x=u+cut*q*.247
                e.box(b,"北门 · 多联玻璃活动扇",m["glass"],x,.235,1.86,q*.46,.061,2.47)
                e.box(b,"北门 · 活动扇底横框",m["steel"],x,.283,.663,q*.46,.061,.085)
                e.box(b,"北门 · 活动扇框边",m["steel"],x+cut*q*.217,.288,1.86,.073,.09,2.51)
                b.tube("北门 · 不锈钢拉手",m["louver"],e.point(x-cut*q*.13,.393,1.43),
                       e.point(x-cut*q*.13,.393,2.07),.021,.021,10)
    e.box(b,"北门 · 题字后深色安装基架",m["black"],front,.208,5.16,w+.10,.28,.82)
    for i in range(8):
        e.box(b,"北门 · 水平条形安装格栅",m["steel"],front,.421,4.81+i*.10,w+.18,.19,.048)
    for j,char in enumerate("地大餐饮中心"):
        u=front+(j-2.5)*1.45
        f=bpy.data.curves.new("北门 · 门头原文 "+char,"FONT")
        f.body=char;f.font=font;f.align_x="CENTER";f.align_y="CENTER";f.size=.74
        f.extrude=.024;f.bevel_depth=.009;f.bevel_resolution=3
        o=bpy.data.objects.new("地大餐饮中心 · 独立活字 "+char,f);g.objects.link(o)
        o.matrix_world=e.pose(e.point(u,.558,5.14))
        o["版式出处"]="校方全景100：横向格栅承托独立银白字。字形为开放替代，源照片近手写，非校方字形。"
        o["参考"]=PANO+" 100 / 6664818"
        f.materials.append(m["letters"])
        for q in (-.115,.115):
            b.tube("北门 · 字背安装连接示意",m["louver"],e.point(u+q,.494,5.12),
                   e.point(u+q,.554,5.12),.024,.024,8)
    for u,w0 in ((1.44,2.36),(17.24,2.35)):
        e.box(b,"北门 · 红砖凸出侧柱",m["brick_hi"],u,.267,7.40,w0,.54,14.80)
    # Station 100 also shows two broad, independently framed upper bands above the portal.
    e.box(b,"北门上部 · 暖红瓷板背墙",m["brick"],front,.063,8.75,w-.22,.118,6.35)
    e.box(b,"高位浅色石板与门斗交接",m["cement"],front,.104,13.70,w-.14,.23,2.97)
    for z in (6.49,10.04):
        window(e,b,m,front,z,w-1.12,1.83,"北门顶上 · 青灰连续窗带",8,d=.255)
        e.box(b,"北门顶上 · 深灰连续滴水挑沿",m["louver"],front,.238,z-.97,w-.97,.460,.113)
    for u,w0 in ((1.44,2.36),(17.24,2.35)):
        for j in range(23):
            e.box(b,"北门凸柱 · 暖红板材横细缝",m["mortar"],u,.540,.55+j*.58,w0,.016,.011)
        for sign in (-1,1):
            e.box(b,"北门凸柱 · 暖红板材竖细缝",m["mortar"],u+sign*.390,.540,7.35,.010,.016,14.69)
    for u in (2.88,17.35):
        for j in range(53):
            e.box(b,"北门 · 竖向灰铝百叶叠条",m["louver"],u,.281,3.92+j*.171,.64,.20,.052)
    for u in (20.0,25.34,30.67,36.01,41.34,46.65):
        for z in (2.5,6.2,9.9,13.6):
            window(e,b,m,u,z,3.56,1.82,"北面侧段 · 青灰组合窗",3,d=.177)
    north_west_ribs(b,e,m)
    for z in (4.04,7.70,11.40,15.32):
        e.box(b,"北面 · 装修外包连贯楼带",m["cement"],(L+18)*.5,.116,z,L-18,.241,.25)


# North wall i7 runs rightwards (west) from the signed north entry.
# 101/b resolves the low ribs; 100/f binds the same line to the brick core.
NORTH_WEST_RIBS=(22.20,27.54,32.87,38.21,43.54,48.85)
NORTH_WEST_SPLIT=(0,2,3)
NORTH_WEST_HEAD=8.18
NORTH_WEST_GROUP="北墙西段 · "

def north_west_ribs(b,e,m):
    for j,u in enumerate(NORTH_WEST_RIBS):
        def add(label,mat,x,z,w,h,d0,d1):
            e.box(b,NORTH_WEST_GROUP+label,m[mat],x,(d0+d1)*.5,z,w,d1-d0,h)
        if j in NORTH_WEST_SPLIT:
            # Back face and flanks are separate meshes with real depth difference.
            add("浅石肋基脚","cement",u,.288,.86,.496,.035,.351)
            add("凹缝暗底","louver",u,(.536+NORTH_WEST_HEAD)*.5,.052,
                NORTH_WEST_HEAD-.536,.178,.282)
            for k in (-1,1):
                add("双面浅石竖肋","cement",u+k*.228,(.536+NORTH_WEST_HEAD)*.5,
                    .404,NORTH_WEST_HEAD-.536,.035,.351)
        else:
            add("浅石竖肋","cement",u,(.04+NORTH_WEST_HEAD)*.5,.86,
                NORTH_WEST_HEAD-.04,.035,.351)
    xa,xb=19.96,e.length-.045
    e.box(b,NORTH_WEST_GROUP+"贯通深灰滴水挑檐",m["louver"],(xa+xb)*.5,.324,
          NORTH_WEST_HEAD+.086,xb-xa,.656,.203)

def extend_north_west_ribs(scene,layers):
    """Apply the identical newly built subassembly to a previously verified blend."""
    _,Batches,_=deps()
    row=next(r for r in layers["buildings"] if r["archive_code"]=="B036")
    e=Facade(row["polygon"][0][0],row["polygon"][0][7])
    owner,=(ob for ob in scene.objects if ob.get("档案编号")=="B036")
    old,=(o for o in owner.children_recursive if o.name.startswith("北面侧段 · 淡石竖向隔垛"))
    group,=old.users_collection
    cement,=old.data.materials
    louver=next(o for o in group.objects if o.name.startswith("北门顶上 · 深灰连续滴水挑沿")).data.materials[0]
    bpy.data.objects.remove(old,do_unlink=True)
    b=Batches(group)
    north_west_ribs(b,e,{"cement":cement,"louver":louver})
    new=b.flush()
    for ob in new:
        world=ob.matrix_world.copy()
        ob.parent=owner
        ob.matrix_parent_inverse=owner.matrix_world.inverted()
        ob.matrix_world=world
    return new

def east_elevation(b,e,m):
    L=e.length
    # Coordinates run from square's southeast edge toward north.
    # Preserve the rounded southern mass from the dated campus photo; do not paint the full facade one material.
    span=13.6
    b0=-.70
    def face(x):
        return 1.06+(1-((x-span*.5)/(span*.5+.2))**2)*1.56
    def panel(name,mat,a,c,za,zc,d0,depth):
        pa=e.point(a,face(a)+d0,0);pb=e.point(c,face(c)+d0,0)
        mid=(pa+pb)*.5;mid.z=(za+zc)*.5
        v=(pb-pa)
        b.box(name,mat,*mid,v.length+.030,depth,zc-za,math.atan2(v.y,v.x))
    # 106/l shows three upper glazing rows over a recessed, accessible ground level.
    # 107/l confirms the return and upper bowed stone strips, not the concealed opening details.
    arcade_head=3.51
    for j in range(15):
        a=b0+j*span/15;c=a+span/15
        panel("餐饮楼弧面玻璃 · 上部连续浅石弧面",m["cement"],a,c,arcade_head,15.15,-.384,.78)
        # The shell is retained at the original plan line. Its external layer is
        # a recessed masonry skin, so no surveyed interior or unverified doors.
        panel("东南弧廊 · 后退暖石围护",m["cement"],a,c,.25,arcade_head,-1.09,.105)
        for k in range(3):
            z0=.115*k
            panel("东南弧廊 · 三道连续石阶",m["stone"],a,c,z0,z0+.115,-.51-.10*k,1.65-.20*k)
        for z in (5.87,9.32,12.88):
            panel("东弧段 · 深窗洞",m["black"],a+.02,c-.02,z-.76,z+.78,.058,.116)
            panel("东弧段 · 可编辑玻璃窗分樘",m["glass"],a+.04,c-.04,z-.700,z+.713,.124,.044)
            panel("东弧段 · 窗扇分户立框",m["window"],c-.055,c,z-.74,z+.76,.173,.059)
            panel("东弧段 · 浅窗条与提梁",m["window"],a,c,z-.76,z-.68,.17,.089)
            panel("东弧段 · 深灰反光带",m["steel"],a,c,z+.15,z+.19,.161,.056)
        for z in (4.26,7.76,11.23,14.98):
            panel("东弧段 · 淡暖水平石带",m["cement"],a,c,z-.20,z+.20,.10,.26)
    for u in (2.42,6.38,10.50):
        d=face(u)-.39
        b.tube("东南弧廊 · 三根圆柱",m["column"],
               e.point(u,d,.345),e.point(u,d,arcade_head+.018),.265,.265,28)

    # Local red horizontal-window box and gray louver ends validated by the plaza panorama.
    u0,u1=12.87,24.27;cen=(u0+u1)*.5
    e.box(b,"中段 · 红砖横窗盒体",m["brick"],cen,.94,5.94,u1-u0,1.86,11.76)
    e.box(b,"中段 · 薄灰檐帽",m["louver"],cen,1.01,11.87,u1-u0+.36,2.125,.22)
    for z in (2.10,5.43,8.95):
        window(e,b,m,cen,z,9.50,1.68,"中段 · 红窗裙间的落地横窗",7,d=1.96)
        e.box(b,"中段 · 暖红上下窗裙",m["brick_hi"],cen,1.928,z-1.20,9.75,.25,.62)
    for u in (u0+.19,u1-.19):
        for j in range(40):
            e.box(b,"中段 · 银灰立边百叶",m["louver"],u,2.018,.27+j*.286,.68,.24,.099)
    for u in (14.3,18.75,22.6):
        window(e,b,m,u,13.25,3.03,1.32,"主墙高层 · 浅石窗带",3,d=.28,trim="window")
    e.box(b,"中部浅暖宽压檐",m["cement"],19.12,.304,14.59,12.8,.53,.48)
    e.box(b,"北侧红砖竖向楼梯体量",m["brick_hi"],27.77,.47,8.16,4.2,1.0,16.15)
    e.box(b,"北侧核心 · 蓝青色窄竖缝",m["glass"],28.99,.988,8.24,.44,.074,14.90)
    for z in [.78+j*.64 for j in range(24)]:
        e.box(b,"核心暖红面砖水平缝",m["mortar"],27.55,.987,z,3.78,.017,.012)
    for u in (32.5,36.2,38.5):
        for z in (2.10,5.43,8.95,12.33):
            window(e,b,m,u,z,2.18,1.42,"东侧北段 · 穿孔窗",2,d=.16,trim="window")
    for z in (4.05,7.76,11.48,14.83):
        e.box(b,"东侧北段 · 浅石层间带",m["cement"],L-4.48,.168,z,8.96,.34,.303)
    # Door(s) on east facade are not attested clearly; only connect the paved edge.
    u_start=12.9
    e.box(b,"东侧衔接 · 窄浅石沿",m["stone"],(L+u_start)/2,.78,.123,L-u_start,1.36,.22)


def apply_dining_b036(scene,parent,data,asset_dir=None):
    collection,Batches,noise=deps()
    r=next(b for b in data["buildings"] if b["archive_code"]=="B036")
    assert r["key"]=="w627109330"
    obj=next(o for o in scene.objects if o.get("档案编号")=="B036" and o.get("地图ID")==r["key"])
    root=collection("11 · B036 餐饮中心 · 校方全景东面及北入口",parent)
    root["官方四层及位置"]=CAMPUS
    root["全景判读"]=PANO+" 100/6664818（北门朝南看） / 103/6664815（夏日广场朝西看） / 106/6664812 l 和 107/6664811 l（东南弧段）"
    root["精度"]="楼层、朝向及门头文字已证；非测绘。未制作室内、店名、层号标识、临时横幅和看不清的东南出入口归属及门窗线位。"
    m=mats(noise)
    legacy=[o for o in obj.children_recursive if o.type=="MESH"]
    for o in legacy:o.hide_render=True;o.hide_viewport=True
    obj["餐饮中心视觉核对"]=CAMPUS+" ; "+PANO
    obj["校方地上楼层"]=4
    assets=Path(asset_dir or HERE)
    font=bpy.data.fonts.load(str(assets/"B036DiningPlaqueSerif.otf"),check_existing=True)
    if not font.packed_file:font.pack()
    bpy.data.texts.new("B036 字牌替代字形 · SIL OFL").write((assets/"OFL-B036-Dining.txt").read_text(encoding="utf-8"))
    ring=r["polygon"][0]
    groups=[
      (collection("北门 · 四阶、多联玻璃门、格栅和题字",root),Facade(ring[0],ring[7]),north_portal),
      (collection("东侧 · 圆弧南段、红色横窗盒、石材衔接",root),Facade(ring[1],ring[0]),east_elevation)]
    for g,e,fn in groups:
        b=Batches(g)
        if fn is north_portal:fn(b,e,g,m,font)
        else:fn(b,e,m)
        b.flush()
        for ob in g.objects:
            world=ob.matrix_world.copy()
            ob.parent=obj;ob.matrix_parent_inverse=obj.matrix_world.inverted();ob.matrix_world=world
    root["替换旧罩面网格数"]=len(legacy)
    root["档案说明"]="楼栋本体仍为原 B036；新立面和活字没有档案/OSM编号，不作为独立建筑。"
    return root


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    data=json.load(gzip.open(a.layers,"rt"))
    r=apply_dining_b036(scene,scene.collection,data)
    assert "".join(o.data.body for o in r.children[0].objects if o.type=="FONT")=="地大餐饮中心"
    assert all(not o.get("档案编号") and not o.animation_data for o in r.all_objects)
    assert all(o.data.font.packed_file for o in r.all_objects if o.type=="FONT")
    print("B036 QA",len([o for o in r.all_objects if o.type=="MESH"]),r["替换旧罩面网格数"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True)
    for view in a.views:
        title,eye,aim,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        ob=bpy.context.object;ob.name=title;ob.data.lens=lens
        ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=ob;scene.render.engine="CYCLES";scene.cycles.samples=18
        scene.cycles.use_denoising=False
        scene.render.resolution_x=1030;scene.render.resolution_y=690
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
