"""Native editable Teaching Buildings 2/4 additions for the east campus only."""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
CEREMONY="https://www.cugb.edu.cn/xynews/43283.jhtml"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
PLAN="https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2023/03/22/217688.pdf#page=3"
VIEWS={
    "teaching2-court":("教2楼 · 南院宽檐与学院牌",(397,170.2,3.9),(401.4,187.8,6.12),23),
    "teaching4-road":("教4楼 · 摇篮路侧与玻璃门罩",(315.2,121.2,3.0),(329.7,144.0,6.12),23),
}
EXPECTED={"B009":"w171762556","B029":"w381398540"}


def _deps():
    for root in (HERE.parent/"cugb-campus-3d",HERE.parent.parent,HERE.parent):
        sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod"/"campus-finish")]
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_east_signs import box as plaque_box, text as plaque_text, circle as plaque_disc
    return collection,Batches,noise_mat,plaque_box,plaque_text,plaque_disc


class Face:
    def __init__(self,a,b,no=1.):
        self.a=Vector((*a,0.))
        V=Vector((*b,0.))-self.a
        self.width=V.length
        self.t=V.normalized()
        self.n=self.t.cross(Vector((0,0,1)))*no
        self.angle=math.atan2(self.t.y,self.t.x)
    def xyz(self,x,d,z):
        return self.a+x*self.t+d*self.n+Vector((0,0,z))
    def box(self,g,k,m,x,d,z,u,v,w):
        return g.box(k,m,*self.xyz(x,d,z),u,v,w,self.angle)
    def tube(self,g,k,m,a,b,r0,r1=None):
        return g.tube(k,m,self.xyz(*a),self.xyz(*b),r0,r0 if r1 is None else r1,8)
    def pose(self,x,d,z):
        vertical=Vector((0,0,1))
        h=vertical.cross(self.n)
        m=Matrix((h,vertical,self.n)).transposed().to_4x4()
        m.translation=self.xyz(x,d,z)
        return m


def palette(noise):
    specs={
      "brick2":("教2楼 · 暖赭红砖","934e3e","b87763",.87,10,145,.005),
      "brick4":("教4楼 · 暗桃红砖","853e34","b26757",.89,10,145,.006),
      "cream":("校园早期教学楼浅石","a6a28b","d6d1b7",.75,6,141,.006),
      "cream_in":("浅米灰 · 凹窗裹边","a1a088","c9c2a8",.80,7,138,.005),
      "joint":("红砖浅缝","ad9b90","c2aca0",.87,12,144,.002),
      "stone":("教2教4 · 炭灰石质勒脚","383b39","686b64",.80,7,130,.006),
      "sill":("教2教4 · 门槛和石阶","89897a","a9a998",.76,9,121,.006),
      "glass":("教2教4 · 反射青灰玻璃","30494e","6b939b",.22,3,210,.001,.18),
      "dark":("教2教4 · 暗灰门框","2e3333","505b55",.67,10,160,.002,.20),
      "occl":("教2教4 · 窗洞阴影","242c2a","3d4844",.81,15,168,.003),
      "clear":("教4楼 · 淡蓝透明门罩","92b2b2","bacdca",.26,3,135,.001),
      "white":("旧楼蓝白标牌 · 白色面","ced1cb","edece3",.59,12,180,.002),
      "blue":("旧楼蓝白标牌 · 砖墙蓝","195479","44799f",.52,12,180,.002),
      "mirror":("学院名牌 · 磨面亮钢","969b96","c0c2b9",.26,9,200,.001,.73),
      "ink":("学院名牌 · 黑印字","343530","434744",.62,20,200,.001),
    }
    m={k:noise(*v) for k,v in specs.items()}
    for k,c in (("glass",(.100,.175,.190,1)),("clear",(.329,.50,.52,1))):
        nt=m[k].node_tree;b=nt.nodes.get("Principled BSDF")
        for key in ("Base Color","Normal"):
            for link in list(b.inputs[key].links):nt.links.remove(link)
        b.inputs["Base Color"].default_value=c
        b.inputs["Coat Weight"].default_value=.48 if k=="glass" else .33
        b.inputs["Roughness"].default_value=.215
        if k=="clear":b.inputs["Transmission Weight"].default_value=.78
    return m


def win(g,e,m,k,u,z,w,h,d=.22,n=2):
    e.box(g,k+" · 深窗洞",m["occl"],u,d-.029,z,w+.085,.082,h+.08)
    e.box(g,k+" · 玻璃门窗",m["glass"],u,d+.030,z,w,.033,h)
    for i in range(n+1):
        e.box(g,k+" · 深灰竖分框",m["dark"],u-w/2+w*i/n,d+.074,z,.059,.084,h+.07)
    for zz in (z-h/2,z+h*.21,z+h/2):
        e.box(g,k+" · 横窗梃",m["dark"],u,d+.074,zz,w+.058,.084,.066)
    e.box(g,k+" · 浅石窗台",m["cream"],u,d+.07,z-h/2-.045,w+.19,.23,.088)


def side_panels(e,g,m,brick,k,width,entrance=None,scheme=2):
    # Above the gray plinth, a continuous cream spandrel/grid emphasizes No. 2.
    # No. 4 instead has a predominantly warm red field and narrower insert panels.
    e.box(g,k+" · 红砖主体面",m[brick],width/2,.051,7.30,width,.101,14.61)
    e.box(g,k+" · 炭灰石基",m["stone"],width/2,.116,.68,width,.157,1.36)
    e.box(g,k+" · 连续石腰带",m["cream"],width/2,.132,3.83,width,.289,.52)
    e.box(g,k+" · 浅石挑出檐口",m["cream"],width/2,.152,14.69,width+.046,.340,.61)
    n=max(2,math.floor(width/(3.50 if scheme==2 else 3.34)))
    spacing=(width-.53)/n
    for i in range(n):
        beg=.265+i*spacing
        u=beg+spacing*.5
        if scheme==2:
            e.box(g,k+" · 浅米色高挑窗格分区",m["cream_in"],u,.108,9.07,
                  spacing-.10,.17,9.64)
        else:
            e.box(g,k+" · 窄浅色窗竖带",m["cream_in"],u,.121,9.0,spacing*.59,.19,9.48)
        for j,z in enumerate((2.30,5.66,8.94,12.20)):
            w=(spacing*.72 if scheme==2 else spacing*.51)
            if j==0 and entrance:
                # On B029 the neighboring template window intruded into the real
                # door's brick jamb. Test the entire window and its projecting sill.
                half=(w+.19)/2 if scheme==4 else 0.
                if u+half>entrance[0] and u-half<entrance[1]:
                    continue
            win(g,e,m,k,u,z,w,1.45 if j==0 else 1.62,d=.245,n=2)
            if 0<j<3:
                wid=(spacing*.77 if scheme==2 else spacing*.56)
                e.box(g,k+" · 奶灰窗裙嵌板",m["cream"],u,.214,z-1.49,wid,.075,.69)
                e.box(g,k+" · 窗裙二次收边",m["cream_in"],u,.256,z-1.49,wid-.17,.030,.52)
        if i%max(1,scheme-1)==0:
            e.box(g,k+" · 砖红竖向分隔墩",m[brick],beg,.183,9.21,.48 if scheme==2 else .67,.28,9.92)
    for z in (.49,.97):
        e.box(g,k+" · 石勒脚分层线",m["dark"],width/2,.199,z,width,.019,.015)


def grade(g,e,m,u,width,step_count,tag,d):
    step=.145
    for i in range(step_count):
        z=(i+1)*step
        ext=d-.31*i
        e.box(g,tag+" · 原生几何灰石台阶",m["sill"],u,ext*.5,z*.5,width,ext,z)
        e.box(g,tag+" · 石质踏沿",m["cream_in"],u,ext,z-.035,width+.025,.114,.071)


def doors(e,g,m,u,w,cols,height,threshold,tag):
    e.box(g,tag+" · 入口暗影",m["occl"],u,.067,threshold+height/2,w+.08,.129,height+.047)
    for i in range(cols):
        x=u+(i-(cols-1)*.5)*w/cols
        win(g,e,m,tag,x,threshold+height/2,w/cols-.024,height-.123,d=.23,n=2)
        for f in (-1,1):
            e.tube(g,tag+" · 金属门把手",m["mirror"],(x+f*.117,.358,threshold+1.02),
                   (x+f*.117,.358,threshold+1.62),.021)


def signage(g,e,m,fonts,number,u,z,dept=None,english=None):
    _,_,_,pb,pt,pd=_deps();sans,serif=fonts
    # Follows independently photographed Blue/White separate face shares; no seat of unverified small text.
    P=e.pose(u,.424,z)
    pb(g,f"教{number}楼 · 白背板",m["white"],P,1.34,.53,.035,x=.09,y=-.108)
    pb(g,f"教{number}楼 · 蓝色前牌",m["blue"],P,1.08,.57,.039,x=-.166,y=.042,z=.028,rounded=True)
    pt(g,f"教{number}楼 · 楼名活字",f"教{number}楼",sans,m["white"],P,.251,-.256,.051,.073,maxw=.65)
    from campus_crest import add_crest
    add_crest(g,f"教{number}楼南牌 · 校徽",P@Matrix.Translation((.245,.075,.069)),.148,m["white"],m["blue"])
    pt(g,f"教{number}楼 · 大号楼号",str(number),sans,m["blue"],P,.44,.560,-.10,.044,maxw=.265)
    if dept:
        Q=e.pose(dept[0],dept[3],dept[1])
        pb(g,"学院 · 亮金属实物牌（几何）",m["mirror"],Q,.75,.54,.029)
        for side in (-1,1):
            pd(g,"学院 · 双标徽轮廓不复刻",m["white"],Q,side*.277,.142,.052,.031,.004)
        pt(g,"学院名 · 已校核中文",dept[2],serif,m["ink"],Q,.076,0,-.026,.036,1.23,maxw=.648)
        if english:
            pt(g,"学院名 · 已校核英文",english,serif,m["ink"],Q,.032,0,-.120,.036,maxw=.645)


def teaching2(add,m,r,sign_col,fonts):
    N=r["polygon"][0]
    S=Face(N[8],N[7]); g=add()
    assert 68<S.width<71 and S.n.y<-.99
    start=S.width/2; opening=13.35; head=3.49
    side_panels(S,g,m,"brick2","教2 · 南院浅石窗裙正立面",S.width,
                (start-opening/2,start+opening/2),2)
    # Jointing pattern stays planar and is visually secondary to the colonnaded wider plinth.
    S.box(g,"教2 · 南门宽米灰悬挑雨棚",m["cream"],start,1.28,4.47,opening+3.66,2.68,.74)
    S.box(g,"教2 · 雨棚深灰层下阴影",m["stone"],start,1.22,4.069,opening+3.57,2.62,.093)
    for a in (-7.42,7.42):
        S.box(g,"教2 · 门两侧暖红砖墩",m["brick2"],start+a,.45,2.05,.92,.96,4.11)
    for j in range(9):
        S.box(g,"教2 · 门棚嵌灯",m["white"],start-6.45+j*1.62,1.61,4.015,.29,.35,.033)
    grade(g,S,m,start,opening+3.18,4,"教2南院大门",2.56)
    for a in (-4.00,0,4.00):
        doors(S,g,m,start+a,3.04,1,head,.58,"教2 · 门斗多联深框玻璃")
    for a in (-1.95,1.95):
        S.box(g,"教2 · 学院门牌所附中央红砖墩",m["brick2"],start+a,.22,2.16,.90,.45,3.23)
    S.box(g,"教2 · 南院石铺局部衔接",m["sill"],start,2.84,.091,opening+3.10,1.19,.177)
    for a,b in ((N[10],N[9]),(N[6],N[5])):
        E=Face(a,b)
        # Short wing south/east is observed; avoid inserting another guessed door.
        side_panels(E,g,m,"brick2","教2 · 砖红端楼浅格窗",E.width,scheme=2)
    signage(sign_col,S,m,fonts,2,S.width-.81,8.03,
            (start+1.95,2.56,"地球科学与资源学院",.474),"School of Earth Sciences and Resources")
    return g


def teaching4(add,m,r,sign_col,fonts):
    N=r["polygon"][0]
    S=Face(N[8],N[7]);g=add()
    u=11.25
    side_panels(S,g,m,"brick4","教4 · 临路红砖窄窗正段",S.width,(u-2.08,u+2.08),4)
    W=Face(N[10],N[9]);E=Face(N[6],N[5]);north=Face(N[2],N[1])
    for F,tag in ((W,"教4临路西端"),(E,"教4临路东端"),(north,"教4北院照片中的窗列")):
        if F.n.y>.6 or F.n.y<-.6:
            side_panels(F,g,m,"brick4",tag,F.width,scheme=4)
    # Red masonry leaves a compact, single bay door plus adjacent plaque.
    for a in (-2.05,2.08):
        S.box(g,"教4 · 紧邻小门的砖墙侧垛",m["brick4"],u+a,.130,1.60,.61,.270,3.12)
    doors(S,g,m,u,3.48,1,2.36,.29,"教4 · 单组深框玻璃入口")
    grade(g,S,m,u,4.29,2,"教4临路小门",.89)
    # 2022 unveiling photograph: frameless transparent hood on angled brackets.
    # Upper window is a separate two-light opening, not a door transom.
    # Keep the existing horizontal stone band continuous above the window.
    w=4.78
    p=[S.xyz(u-w/2,.13,2.95),S.xyz(u+w/2,.13,2.95),
       S.xyz(u+w/2,1.65,2.81),S.xyz(u-w/2,1.65,2.81)]
    g.surf("教4 · 照片实证透明悬臂雨罩",m["clear"],p,[(0,1,2,3)])
    for a in (-1.76,-.59,.59,1.76):
        S.tube(g,"教4 · 玻璃门罩斜撑与悬臂",m["dark"],(u+a,.26,2.90),(u+a,1.44,2.79),.048)
        S.tube(g,"教4 · 玻璃门罩斜撑与悬臂",m["dark"],(u+a,.24,2.70),(u+a,1.47,2.80),.033)
        S.tube(g,"教4 · 罩下锁紧夹头",m["mirror"],(u+a,1.48,2.72),(u+a,1.48,2.81),.055)
    k="教4 · 临路小门上方双格气窗"
    S.box(g,k+" · 暗洞",m["occl"],u,.124,3.315,3.40,.072,.438)
    for offset in (-.816,.816):
        S.box(g,k+" · 青灰玻璃",m["glass"],u+offset,.168,3.315,1.568,.032,.329)
    for offset in (-1.666,0,1.666):
        S.box(g,k+" · 暗色竖框",m["dark"],u+offset,.202,3.315,.078,.090,.422)
    for z in (3.134,3.496):
        S.box(g,k+" · 暗色横框",m["dark"],u,.202,z,3.40,.090,.065)
    S.box(g,k+" · 浅色独立窗台",m["cream"],u,.225,3.079,3.91,.273,.094)
    S.box(g,"教4 · 临路门前窄铺装",m["sill"],u,1.30,.091,4.44,1.1,.176)
    signage(sign_col,S,m,fonts,4,S.width-1.22,8.03,(u+2.24,2.23,"经济管理学院",.296))
    return g


def apply_teaching_24(scene,parent,data,asset_dir=None):
    collection,Batches,noise,*_=_deps()
    root=collection("12 · 教2与教4 · 分栋实证立面",parent)
    root["独立核对"]=CEREMONY+" ; "+PLAN+" ; "+PANO
    root["精度说明"]="在原楼栋和地图边界上补立面；照片可辨入口和字号据实判读，其余比例、旧楼高度、安装坐标和字体是视觉估设。"
    m=palette(noise)
    here=Path(asset_dir or HERE)
    f=[bpy.data.fonts.load(str(here/name),check_existing=True) for name in
       ("Teaching24SignSans.otf","Teaching24SignSerif.otf")]
    for font in f:
        if not font.packed_file:font.pack()
        font.filepath="//"+Path(font.filepath).name
    bpy.data.texts.new("教2教4牌 · 替代字体及 SIL OFL").write((here/"OFL-Teaching24.txt").read_text(encoding="utf-8"))
    for code,fn,ename,views in [
        ("B009",teaching2,"教2楼 · 地球科学与资源学院","014/6664904（朝北观察南院）"),
        ("B029",teaching4,"教4楼 · 经济管理学院","013/6664905、040/6664878、009/6664909、教4/10221975（双格气窗 b）与校团委 214816.jpg")]:
        row=next(i for i in data["buildings"] if i["archive_code"]==code)
        assert row["key"]==EXPECTED[code]
        obj=next(o for o in scene.objects if o.get("档案编号")==code and o.get("地图ID")==row["key"])
        old=[o for o in obj.children_recursive if o.type=="MESH"]
        for q in old:q.hide_viewport=True;q.hide_render=True
        obj["照片和全景"]=CEREMONY+" ; "+PANO+" "+views
        obj["视觉核对名"]=ename
        c=collection(code+" · "+ename,root)
        c["旧罩面隐藏"]=len(old);c["全景机位"]=views
        model=collection("01 · 建筑入口和砖石面",c)
        signs=collection("02 · 铺板楼牌与学院活字",c)
        batch=fn(lambda:Batches(model),m,row,signs,f)
        batch.flush()
        for part in c.all_objects:
            world=part.matrix_world.copy()
            part.parent=obj;part.matrix_parent_inverse=obj.matrix_world.inverted()
            part.matrix_world=world
    return root


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    data=json.load(gzip.open(a.layers,"rt"))
    root=apply_teaching_24(scene,scene.collection,data)
    for g in root.children:
        parts=list(g.all_objects)
        print(g.name, sum(o.type=="MESH" for o in parts),sum(o.type=="FONT" for o in parts))
        assert all(not o.get("档案编号") and not o.animation_data for o in parts)
        assert all(o.data.font.packed_file for o in parts if o.type=="FONT")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True)
    for v in a.views:
        title,eye,at,lens=VIEWS[v]
        bpy.ops.object.camera_add(location=eye)
        camera=bpy.context.object;camera.name=title;camera.data.lens=lens
        camera.rotation_euler=(Vector(at)-camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=camera;scene.render.engine="CYCLES";scene.cycles.samples=18
        scene.cycles.use_denoising=False;scene.render.resolution_x=1030;scene.render.resolution_y=690
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(v+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
