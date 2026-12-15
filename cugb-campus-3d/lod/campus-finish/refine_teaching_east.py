"""Editable and evidence-graded B008/B011 exterior overlay for CUGB east campus.
Call apply_east_teaching(parent_collection, scope_layers) after loading the base.
All architecture generated from OSM facade edges + visual references, no photo texture.
"""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SOURCES={
    "B008":("https://xyjs.cugb.edu.cn/c/2022-09-21/766575.shtml","https://www.cugb.edu.cn/xynews/43283.jhtml","019 / 6664899"),
    "B011":("https://www.cugb.edu.cn/xyfg2/39114.jhtml","https://tsfwzx.cugb.edu.cn/c/2024-09-18/809208.shtml","072 / 6664846; 064 / 6664854"),
}
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
PLAN="https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2023/03/22/217688.pdf#page=3"


def modules():
    try:
        from build_blender import collection
        from build_east_gate import Batches,noise_mat
    except ImportError:
        # Scratch QA and campus-finish installations.
        paths=[Path(__file__).resolve().parents[1]/"cugb-campus-3d",
               Path(__file__).resolve().parents[1],
               Path(__file__).resolve().parents[2]]
        for p in paths: sys.path[:0]=[str(p),str(p/"lod")]
        from build_blender import collection
        from build_east_gate import Batches,noise_mat
    return collection,Batches,noise_mat


class Edge:
    """u along building edge, v outward; meters in the original project grid."""
    def __init__(self, start, end, side):
        self.ax,self.ay=start
        dx,dy=end[0]-start[0],end[1]-start[1]
        self.l=math.hypot(dx,dy)
        self.x,self.y=dx/self.l,dy/self.l
        self.nx,self.ny=-self.y*side,self.x*side
        self.t=math.atan2(dy,dx)

    def p(self,x,d,z):
        return (self.ax+x*self.x+d*self.nx,self.ay+x*self.y+d*self.ny,z)

    def box(self,b,key,m,x,d,z,l,w,h):
        b.box(key,m,*self.p(x,d,z),l,w,h,self.t)

    def tube(self,b,key,m,p0,p1,r0,r1,steps=7):
        b.tube(key,m,self.p(*p0),self.p(*p1),r0,r1,steps)


def patch_materials(make):
    colors={
      "brick":("教3退红砖墙","8e4e3f","ab6050",.87,16,135,.006),
      "brick_edge":("红砖壁柱受光侧","985647","c07867",.85,19,150,.004),
      "cream":("旧校舍象牙灰线脚","a9a79b","d2c9ae",.77,12,120,.004),
      "grey":("入口青灰基座","353836","575b56",.87,13,115,.007),
      "gasket":("窗框青黑铝","25292a","434c4f",.60,5,230,.001),
      "glass8":("教3深灰轻反射玻璃","38525a","617377",.31,12,170,.001),
      "glass11":("教13幕墙青灰玻璃","435a62","7e969c",.25,7,220,.001),
      "stain":("立面墙体与深窗缝","353e3c","626862",.83,10,120,.003),
      "tile":("综合楼浅灰方砖","b2b4ad","d2d4cd",.79,10,130,.004),
      "tile_edge":("综合楼浅象牙侧框","b4b2a9","dfdbd0",.76,9,120,.004),
      "joint":("综合楼薄灰板缝","96988f","bdc0b2",.83,9,180,.001),
      "brown":("综合楼首层灰棕墙","797167","a29686",.83,8,120,.006),
      "silver":("窗扇浅金属框","919b97","c4c9bd",.48,6,250,.001),
      "asphalt":("教学楼前灰沥青","777c75","959890",.84,8,135,.006),
      "paving":("教学楼前路缘灰方砖","a4a39b","bdb8a9",.86,9,145,.007),
      "curb":("路缘灰白石","9fa091","bbb8aa",.85,10,130,.005),
      "plaque":("楼名磨砂灰牌","aaaaa0","cecac0",.74,12,130,.003),
    }
    mats={k:make(*spec) for k,spec in colors.items()}
    for k in ("glass8","glass11"):
        p=mats[k].node_tree.nodes.get("Principled BSDF")
        p.inputs["Metallic"].default_value=.24
        p.inputs["Coat Weight"].default_value=.32
    return mats


def window(e,b,m,u,z,w,h,group,light=False):
    e.box(b,group+" · 洞口背衬",m["stain"],u,.043,z,w+.12,.095,h+.11)
    e.box(b,group+" · 玻璃",m["glass11" if light else "glass8"],u,.102,z,w,.027,h)
    trim=m["silver" if light else "gasket"]
    for x in (u-w*.5,u+w*.5):
        e.box(b,group+" · 立框",trim,x,.126,z,.060,.052,h+.09)
    for y in (z-h*.5,z+h*.5):
        e.box(b,group+" · 横框",trim,u,.127,y,w+.072,.052,.062)
    for k in (-1,1) if light else (0,):
        e.box(b,group+" · 窗梃",trim,u+w*k*.167,.132,z,.054,.05,h)
    e.box(b,group+" · 横向窗扇梃",trim,u,.133,z+h*.22,w,.051,.053)
    sill=m["tile_edge" if light else "cream"]
    e.box(b,group+" · 石质窗台",sill,u,.147,z-h*.5-.074,w+.28,.261,.068)


def threshold(e,b,m,u,w,dmax,steps,tag):
    for j in range(steps):
        v=dmax*(steps-j)/steps
        ztop=.18*(j+1)
        e.box(b,tag+" · 台阶",m["paving"],u,v*.5,ztop*.5,w,v,ztop)
        e.box(b,tag+" · 踏沿",m["curb"],u,v,ztop-.046,w+.034,.125,.093)


def teach3(b,m,item):
    r=item["polygon"][0]
    e=Edge(r[6],r[5],-1)
    n=Edge(r[1],r[2],1)
    L=e.l
    for edge,grounded in ((e,True),(n,False)):
        T="南正立面（全景019）" if grounded else "北院立面（推定，无照片精校）"
        l=edge.l
        edge.box(b,T+" · 低位深灰台基",m["grey"],l/2,.067,.63,l,.138,1.26)
        edge.box(b,T+" · 米灰首层贯通横带",m["cream"],l/2,.125,3.95,l,.285,.56)
        edge.box(b,T+" · 宽平檐石压边",m["cream"],l/2,.151,14.60,l+.07,.36,.66)
        sections=16 if grounded else 9
        for i in range(sections+1):
            u=.38+(l-.76)*i/sections
            edge.box(b,T+" · 砖红竖柱",m["brick_edge"],u,.105,9.17,.57,.20,9.89)
        for i in range(sections):
            u=.38+(l-.76)*(i+.5)/sections
            keep=grounded and i in (1,14)
            for j,z in enumerate((2.32,5.67,9.01,12.32)):
                if j==0 and keep: continue
                edge.box(b,T+" · 浅色凹面窗间板",m["cream"],u,.03,z-.11,2.56,.066,2.77 if j else 2.45)
                window(edge,b,m,u,z,2.00 if grounded else 1.70,1.58,T)
                if j>0:
                    edge.box(b,T+" · 浅色小窗裙",m["cream"],u,.094,z-1.13,2.39,.157,.39)
    for k,u in enumerate((L*.098,L*.902)):
        tag="两院南侧入口 "+str(k+1)+"（位置为照片和校图估设）"
        e.box(b,tag+" · 黑色双开门玻璃",m["glass8"],u,.117,1.32,2.04,.075,2.22)
        e.box(b,tag+" · 门扇中挺",m["gasket"],u,.167,1.32,.106,.09,2.22)
        e.box(b,tag+" · 上亮窗",m["glass8"],u,.165,2.91,2.08,.059,.50)
        for sign in (-1,1):
            e.box(b,tag+" · 门钢柱",m["gasket"],u+sign*1.05,.156,1.36,.127,.095,2.34)
            e.box(b,tag+" · 浅色双侧名牌",m["plaque"],u+sign*1.60,.161,1.88,.62,.077,.34)
        e.box(b,tag+" · 灰石门槛",m["paving"],u,.35,.186,2.65,.74,.37)
        e.box(b,tag+" · 路边入楼铺板",m["paving"],u,2,.094,3.04,3.75,.177)
    # Side branches of footprint are intentionally feature-mass only.
    e.box(b,"南侧原步道边带 · 局部近似",m["paving"],L/2,4.21,.092,L,.98,.158)
    e.box(b,"南侧本地灰石路缘 · 局部近似",m["curb"],L/2,4.72,.102,L,.15,.195)


def teach13(b,m,item):
    r=item["polygon"][0]
    north=Edge(r[3],r[0],1)
    east=Edge(r[1],r[0],-1)
    for e,named in [(north,"北面主入口（全景072）"),(east,"东面侧入口（全景064）")]:
        L=e.l
        e.box(b,named+" · 灰棕基座",m["brown"],L/2,.055,2.36,L,.118,4.72)
        e.box(b,named+" · 轻色方砖基面",m["tile"],L/2,.052,19.06,L,.108,28.68)
        for z in [5.15+i*.96 for i in range(29)]:
            e.box(b,named+" · 薄水平饰面缝",m["joint"],L/2,.115,z,L,.022,.014)
        for i in range(int(L/.97)):
            e.box(b,named+" · 薄竖向饰面缝",m["joint"],.52+i*.97,.115,19.21,.015,.021,28.16)
        central=e is north
        N=7 if central else 6
        for i in range(N):
            u=2.8+(L-5.6)*(i+.5)/N
            for j in range(8):
                z=6.18+j*3.21
                window(e,b,m,u,z,3.22 if central else 2.10,1.83,named,True)
        if central:
            for u in (1.89,L-1.89):
                e.box(b,"北面高出女儿墙两端浅色柱",m["tile_edge"],u,.261,17.04,3.63,.64,34.08)
                e.tube(b,"北面柱顶圆形嵌饰（照片）",m["brown"],(u,.57,32.26),(u,.659,32.26),.76,.76,32)
                e.tube(b,"北面柱顶浅石外环（照片）",m["tile_edge"],(u,.66,32.26),(u,.70,32.26),.64,.64,32)
        for u in (3.5,L-3.5):
            window(e,b,m,u,2.14,2.09,1.24,named+"首层",True)
    L=north.l
    north.box(b,"北面：照片见深色连续悬挑雨棚",m["grey"],L/2,1.26,4.25,L-7.3,2.68,.44)
    north.box(b,"北面：大堂连续落地玻璃",m["glass11"],L/2,.142,2.22,L-9.0,.13,3.04)
    for j in range(16):
        north.box(b,"北面：大堂玻璃金属梃",m["silver"],L/2-(L-9)/2+j*(L-9)/15,.239,2.21,.081,.10,3.07)
    threshold(north,b,m,L/2,L-7.2,2.10,3,"北大堂入口")
    north.box(b,"北侧门前短灰石平台",m["paving"],L/2,3.34,.13,L-.82,2.48,.237)
    north.box(b,"北侧临道路缘",m["curb"],L/2,4.62,.130,L-.82,.17,.247)
    for x in (4.23,L-4.23):
        north.box(b,"北侧图示蓝色细地面标线",m["glass8"],x,4.033,.256,4.7,.047,.009)
    u=east.l*.51
    east.box(b,"东侧宽灰白悬挑檐",m["tile_edge"],u,1.15,4.47,9.7,2.57,.39)
    east.box(b,"东侧阶上双开 玻璃门组",m["glass11"],u,.136,2.23,4.80,.13,3.03)
    for i in range(5):
        east.box(b,"东侧玻璃门扇铝竖梃",m["silver"],u-2.37+i*1.19,.221,2.23,.073,.10,3.07)
    threshold(east,b,m,u,6.7,2.45,5,"东侧侧门")
    for a in (-3.14,3.14):
        x=u+a
        for v,z in ((.34,1.74),(1.4,1.34),(2.6,1.02)):
            east.tube(b,"东侧阶梯斜扶手",m["gasket"],(x,v,z-.86),(x,v,z),.026,.026)
        east.tube(b,"东侧阶梯斜扶手",m["gasket"],(x,.34,1.74),(x,2.6,1.02),.030,.030)
    east.box(b,"东侧入口局部灰石前场",m["paving"],u,3.11,.096,7.42,1.41,.172)
    return north,east


def apply_east_teaching(parent,data):
    collection,Batches,noise_mat=modules()
    root=collection("09 · 教3楼与综合教学楼 · 核对立面及入口",parent)
    root["校园平面"]=PLAN
    root["局限"]="不是逐构件测绘；有全景的路侧做精化，背面和不可见面为地图体量或低精度规律估设。"
    objects={}
    mats=patch_materials(noise_mat)
    for code,ref in SOURCES.items():
        item=next(b for b in data['buildings'] if b['archive_code']==code)
        obj=next(o for o in bpy.context.scene.objects if o.get("档案编号")==code and o.get("地图ID")==item["key"])
        for child in list(obj.children_recursive):
            if child.type=="MESH":
                child.hide_render=True
                child.hide_viewport=True
        obj["高等级视觉参照"]=ref[0]+" ; "+PANO+" "+ref[2]
        obj["建筑文字核对"]=ref[1]
        obj["几何精度"]="实物图识别方向、颜色、形态；尺寸及未观测面非测绘。"
        if code=="B008":
            obj["主要正立面"]="朝南；全景019的标签方位、两院名牌、2022改造校图参照"
            obj.data.materials.clear()
            obj.data.materials.append(mats["brick"])
            renderer=teach3
        else:
            obj["可核对出入口"]="北主门（072）；东侧阶梯门（064）；未推断西南门"
            obj["校方层数"]="9层，另提及地下书库。"
            obj.data.materials.clear()
            obj.data.materials.append(mats["tile"])
            renderer=teach13
        sub=collection(obj.name+" · 编辑细节",root)
        sub["校方资料"]=ref[0]+" ; "+ref[1]
        sub["全景站"]=PANO+" "+ref[2]
        batch=Batches(sub)
        renderer(batch,mats,item)
        generated=batch.flush()
        for part in generated:
            world=part.matrix_world.copy()
            part.parent=obj
            part.matrix_parent_inverse=obj.matrix_world.inverted()
            part.matrix_world=world
        objects[code]=obj
    return root


def _cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--preview",choices=("B008","B011"))
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    data=json.load(gzip.open(args.layers,'rt') if args.layers.suffix=='.gz' else args.layers.open())
    scene=bpy.context.scene
    root=apply_east_teaching(scene.collection,data)
    assert all(o.type=="MESH" and o.animation_data is None and len(o.data.polygons)>0 for o in root.all_objects)
    print("east teaching ready",{c.name:len(c.objects) for c in root.children})
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()),compress=True)
    if args.preview:
        bpy.ops.object.camera_add(location=(456,130,2.0) if args.preview=="B008" else (350,277,4.6))
        ob=bpy.context.object
        target=(469.3,150.8,6.93) if args.preview=="B008" else (319.8,249,14.6)
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        ob.data.lens=25 if args.preview=="B008" else 30
        scene.camera=ob
        scene.render.engine="CYCLES"
        scene.cycles.samples=16
        scene.cycles.use_denoising=False
        scene.render.resolution_x=950
        scene.render.resolution_y=650
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(args.out.with_name(args.preview+".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    _cli()
