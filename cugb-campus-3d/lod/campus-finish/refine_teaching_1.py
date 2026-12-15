"""CUGB B007: observed south elevation along the wooded student path."""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39111.jhtml"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
PLAN="https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2023/03/22/217688.pdf#page=3"
ROOMS="https://bm.cugb.edu.cn/dwbwb/c/2022-06-28/757671.shtml"
SCHOOL_ADDRESSES="https://cms.cugb.edu.cn/yjsyzsb/upload/resources/file/2024/11/20/254409.pdf#page=8"
VIEWS={
 "teaching1-south":("教1楼 · 森园一侧浅灰窗裙与红砖", (351.0,269.0,5.5),(390.0,283.0,6.8),21),
 "teaching1-path":("教1楼 · 近地连廊与菱格窗", (414.0,270.4,1.75),(426.0,284.2,3.0),27),
}


def deps():
    for root in (HERE.parent/"cugb-campus-3d",HERE.parent.parent,HERE.parent):
        sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod"/"campus-finish")]
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    return collection,Batches,noise_mat


class Front:
    def __init__(self,a,c):
        self.a=Vector((*a,0))
        delta=Vector((*c,0))-self.a
        self.v=delta.normalized()
        self.n=self.v.cross(Vector((0,0,1)))
        self.w=delta.length
        self.theta=math.atan2(self.v.y,self.v.x)
    def p(self,x,y,z):
        return self.a+x*self.v+y*self.n+Vector((0,0,z))
    def box(self,g,k,m,x,y,z,dx,dy,dz):
        g.box(k,m,*self.p(x,y,z),dx,dy,dz,self.theta)
    def tube(self,g,k,m,a,b,r0,r1=None):
        g.tube(k,m,self.p(*a),self.p(*b),r0,r0 if r1 is None else r1,6)
    def capsule(self,g,k,m,u,d,z,w,h,t):
        r=min(h*.22,.20)
        geom=[]
        for x,y,s in ((u+w/2-r,z+h/2-r,0),(u-w/2+r,z+h/2-r,90),
                      (u-w/2+r,z-h/2+r,180),(u+w/2-r,z-h/2+r,270)):
            for q in range(5):
                a=math.radians(s+q*22.5)
                geom.append((x+r*math.cos(a),y+r*math.sin(a)))
        v=[tuple(self.p(x,d+dy,y)) for dy in (-t/2,t/2) for x,y in geom]
        n=len(geom)
        g.surf(k,m,v,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])


def materials(noise):
    colors={
      "brick":("教1旧暖红砖","8f604d","bc8669",.84,9,162,.006),
      "brick_rib":("暖砖墙墩","9d6655","b88267",.81,11,154,.004),
      "cement":("教1浅青灰窗框","a2aaab","d0d2c6",.80,8,131,.006),
      "shadow":("教1压花浅板暗边","8a979c","b2bcb7",.84,9,132,.004),
      "cement_light":("教1浅灰嵌板","b1bdba","d6d8c9",.80,12,130,.005),
      "foot":("教1灰石勒脚","79858a","a2aaab",.85,7,138,.008),
      "foot_joint":("旧灰石板缝","647277","879294",.82,9,145,.003),
      "glass":("低对比青蓝反射","40575a","708f92",.23,5,201,.003,.22),
      "opening":("窗口旧槽阴影","313c40","566265",.78,8,155,.003),
      "frame":("铝窗扇与雨管","899a9c","bfc8c0",.57,8,160,.003,.16),
      "wire":("防护菱格钝灰金属","686f67","8c9490",.53,10,140,.001,.31),
      "dark_wire":("外墙电缆深灰钝面","4d5758","687276",.63,9,150,.001),
      "ac":("象牙白外机和支架","b8beb0","e1dfcc",.73,7,140,.004),
      "path":("教1立面脚前低灰石条","a3a69a","bfc0af",.88,8,135,.007),
    }
    m={k:noise(*v) for k,v in colors.items()}
    g=m["glass"];p=g.node_tree.nodes.get("Principled BSDF")
    for name in ("Base Color","Normal"):
        for wire in list(p.inputs[name].links):g.node_tree.links.remove(wire)
    p.inputs["Base Color"].default_value=(.110,.172,.183,1)
    p.inputs["Roughness"].default_value=.26
    p.inputs["Metallic"].default_value=.17
    p.inputs["Coat Weight"].default_value=.43
    return m


def glass_panel(e,g,m,k,u,z,w,h,normal=.24):
    e.box(g,k+" · 凹槽",m["opening"],u,normal-.08,z,w+.085,.162,h+.087)
    e.box(g,k+" · 窗面玻璃",m["glass"],u,normal+.017,z,w,.031,h)
    for x in (-w/2,0.,w/2):
        e.box(g,k+" · 铝合金竖分格",m["frame"],u+x,normal+.056,z,.058,.057,h+.049)
    for y in (-h/2,h*.27,h/2):
        e.box(g,k+" · 三横窗梃",m["frame"],u,normal+.059,z+y,w+.066,.064,.063)
    e.box(g,k+" · 窗台浅石挑沿",m["cement_light"],u,normal+.076,z-h*.5-.059,w+.22,.246,.093)


def diamond(e,g,m,u,z,w,h,k):
    def clip(a,b,c,d):
        lo,hi=0.,1.
        for P,Q in ((-(c-a),a),((c-a),w-a), (-(d-b),b),((d-b),h-b)):
            if abs(P)<1e-8:
                if Q<0:return None
                continue
            k=Q/P
            if P<0:lo=max(lo,k)
            else:hi=min(hi,k)
            if lo>hi:return None
        return(a+(c-a)*lo,b+(d-b)*lo,a+(c-a)*hi,b+(d-b)*hi)
    for direction in (-1,1):
        for j in range(math.ceil((w+2*h+.20)/.173)):
            x=-h-.08+j*.173
            result=clip(x,h,x+direction*h,0)
            if result:
                a,b,c,d=result
                e.tube(g,k,m["wire"],(u-w/2+a,.337,z-h/2+b),(u-w/2+c,.337,z-h/2+d),.006)
    for v in (-w/2,w/2):
        e.box(g,k+" · 黑色护格边框",m["wire"],u+v,.334,z,.029,.033,h)


def straight(e,g,m,u,z,w,h,k):
    n=24
    for i in range(n+1):
        e.box(g,k,m["wire"],u-w/2+i*w/n,.347,z,.012,.020,h)
    for d in (-h/2,-h*.2,h/2):
        e.box(g,k,m["wire"],u,.347,z+d,w,.019,.030)


def condenser(e,g,m,x,z,tag):
    e.box(g,tag+" · 象牙白壳体",m["ac"],x,.39,z,.70,.34,.463)
    e.box(g,tag+" · 暗色圆扇后腔",m["opening"],x-.023,.558,z,.404,.025,.404)
    for j in range(14):
        R=.18*math.sin(math.pi*(j+.55)/14)+.012
        e.box(g,tag+" · 风扇面板横栅",m["frame"],x-.023,.577,z-.19+.028*j,2*R,.026,.011)
    for sign in (-1,1):
        u=x+sign*.26
        e.tube(g,tag+" · 锚固斜架",m["dark_wire"],(u,.194,z-.39),(u,.536,z-.23),.014,.016)
    e.tube(g,tag+" · 外露回路线示意",m["dark_wire"],(x+.30,.22,z),(x+.45,.20,z-.168),.014,.012)
    e.tube(g,tag+" · 外露回路线示意",m["dark_wire"],(x+.45,.20,z-.168),(x+.48,.14,z-.283),.012,.010)


def south_elevation(e,construction,fixtures,m):
    L=e.w
    e.box(construction,"南向灰石板勒脚",m["foot"],L/2,.111,.65,L,.201,1.30)
    e.box(construction,"南向浅石勒脚帽",m["cement"],L/2,.148,1.318,L,.265,.088)
    for z in (.43,.89):
        e.box(construction,"灰石块分横缝",m["foot_joint"],L/2,.213,z,L,.014,.013)
    for j in range(math.floor(L/.88)):
        e.box(construction,"灰石块分竖缝",m["foot_joint"],.43+j*.88,.213,.66,.014,.017,1.275)
    e.box(construction,"暖红砖首层与柱墩通底",m["brick"],L/2,.061,7.21,L,.122,12.108)
    e.box(construction,"浅灰长度向连续檐线",m["cement_light"],L/2,.205,13.12,L+.045,.441,.273)
    e.box(construction,"浅灰较深的檐线下饰带",m["cement"],L/2,.141,12.930,L,.33,.132)
    e.box(construction,"首层上缘淡灰长石带",m["cement"],L/2,.201,3.54,L,.441,.406)
    e.box(construction,"首层长石带压脚斜口",m["shadow"],L/2,.240,3.32,L,.379,.09)
    e.box(construction,"立面脚窄灰石散水带",m["path"],L/2,.386,.093,L,.745,.164)
    n=24
    pitch=(L-1.22)/n
    for i in range(n):
        x=.61+(i+.50)*pitch
        focus="近景窗组" if i<11 else "延续窗组（窗距估设）"
        e.box(construction,"砖红立柱 · 砖色连续",m["brick_rib"],x-pitch/2,.146,7.95,.47,.237,9.54)
        e.box(construction,"暖砖首层窗边墩",m["brick"],x-pitch/2,.123,2.208,.66,.22,1.92)
        for z in range(14):
            e.box(construction,"少量砖墙条缝以体现砌体",m["brick_rib"],x-pitch/2,.236,
                  1.42+.119*z,.67,.019,.012)
        w=pitch*.69
        glass_panel(e,construction,m,"首层"+focus,x,2.27,w,1.64,.254)
        if i in {3,4,7,9,14,19,23}:
            straight(e,fixtures,m,x,2.27,w-.04,1.53,"首层独立细直格")
        else:
            diamond(e,fixtures,m,x,2.27,w-.036,1.57,"首层独立防护菱网")
        for lv,z in enumerate((4.94,8.03,11.08)):
            e.box(construction,"浅灰窗间高框",m["cement"],x,.118,z-.37,pitch-.32,.192,2.82)
            glass_panel(e,construction,m,"楼上"+focus,x,z,w,1.67,.270)
            if lv<2:
                e.capsule(construction,"独立圆角窗裙的底阴线",m["shadow"],x,.218,z-1.292,w+.10,.620,.043)
                e.capsule(construction,"独立圆角浅色嵌板",m["cement_light"],x,.250,z-1.292,w+.019,.543,.036)
                if i%3==0 and lv==0:
                    for q in (-1,1):
                        e.box(construction,"部分窗裙几何小饰角",m["cement"],x+q*(w*.51),.300,z-1.29,.13,.086,.19)
            else:
                e.box(construction,"顶层窗下乳灰细条",m["cement_light"],x,.223,z-.99,w+.24,.108,.114)
    for i in (1,3,5,6,10,15,18,21):
        condenser(e,fixtures,m,.75+i*pitch,.9 if i<10 else 1.03,"散列首层外机（位置估设）")
    for i,z in ((2,3.96),(6,7.08),(9,6.98),(13,4.04),(16,7.02),(21,3.97)):
        condenser(e,fixtures,m,.83+i*pitch,z,"散列挑装小外机（位置估设）")
    for i in (1,5,10,15,20,23):
        x=.49+i*pitch
        e.tube(fixtures,"浅色落水管",m["frame"],(x,.29,.32),(x,.29,12.97),.041)
        e.tube(fixtures,"浅色落水管弯头",m["frame"],(x,.29,.32),(x,.42,.23),.041)
        for z in (2.8,5.5,8.2,10.9):
            e.box(fixtures,"管箍及附墙支承",m["frame"],x,.27,z,.145,.14,.047)
    for j in range(3):
        for a,b in ((.32,L*.47),(L*.47,L-.31)):
            e.tube(fixtures,"少量沿浅灰腰线的深色服务线",m["dark_wire"],
                   (a,.343,3.642-j*.041),(b,.343,3.624-j*.040),.012)

def west_mass(e,g,m):
    L=e.w
    e.box(g,"西侧低精度延续暖砖面",m["brick"],L/2,.046,7.12,L,.089,12.20)
    e.box(g,"西侧低精度勒脚靠角",m["foot"],L/2,.093,.680,L,.179,1.35)
    e.box(g,"西侧低精度檐口靠角",m["cement"],L/2,.127,13.11,L+.09,.266,.302)
    e.box(g,"西侧低精度腰线靠角",m["cement"],L/2,.098,3.55,L,.218,.410)
    for i in range(5):
        u=L*(i+.52)/5
        for z in (2.26,5.0,8.1,11.15):
            glass_panel(e,g,m,"西端低精度延续窗列",u,z,2.75,1.58,.194)


def apply_teaching_1(scene,parent,data):
    collection,Batches,noise=deps()
    r=next(b for b in data["buildings"] if b["archive_code"]=="B007")
    assert r["key"]=="w171762553"
    obj=next(o for o in scene.objects if o.get("档案编号")=="B007" and o.get("地图ID")==r["key"])
    root=collection("13 · B007 教1楼 · 南立面全景实证",parent)
    root["普查校方文档"]=OFFICIAL+" ; "+ROOMS+" ; "+PLAN
    root["南立面证据"]=PANO+" 070 / 6664848 近地南走道；071 / 6664847 路口西南对照（2023 发布）"
    root["院系身份不等于牌匾"]=SCHOOL_ADDRESSES+" ；地块属于土地科学技术学院和水资源与环境学院；未核实牌匾位置或字面，不新建实体字牌。"
    root["有证和无证"]="高：南长立面灰色分区、砖墩、底格窗、部分外机。低：西端未知枝节，只有规则留形。不猜入口或牌匾，不改路网和园路。"
    obj["楼栋证据"]=root["普查校方文档"]+" ; "+root["南立面证据"]
    obj["当前确认使用院系"]="土地科学技术学院；水资源与环境学院"
    obj["牌匾说明"]="尚未确认现状楼号或院牌的位置、字体与安装形式；主场景只在档案显示名称。"
    obj["层级依据"]="公开消防通知覆盖1–4层；全景南段可见4排；几何高度沿原楼体模型，不是实测。"
    old=[o for o in obj.children_recursive if o.type=="MESH"]
    for o in old:o.hide_render=True;o.hide_viewport=True
    root["旧示意面隐藏"]=len(old)
    m=materials(noise)
    r0=r["polygon"][0]
    S=Front(r0[2],r0[1]);W=Front(r0[3],r0[2])
    assert S.n.y<-.999 and 91<S.w<93
    A=collection("01 · 可辨南立面、窗列与窗裙",root)
    F=collection("02 · 可辨菱格、外机与管线",root)
    L=collection("03 · 西端低精度建筑化留形",root)
    a,f,l=Batches(A),Batches(F),Batches(L)
    south_elevation(S,a,f,m)
    west_mass(W,l,m)
    for g in (a,f,l):
        for part in g.flush():
            world=part.matrix_world.copy()
            part.parent=obj;part.matrix_parent_inverse=obj.matrix_world.inverted();part.matrix_world=world
    return root


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    root=apply_teaching_1(scene,scene.collection,json.load(gzip.open(a.layers,"rt")))
    assert all(o.type=="MESH" and not o.get("档案编号") and not o.animation_data for o in root.all_objects)
    print("Editable B007",len(root.all_objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True)
    for view in a.views:
        title,eye,at,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        c=bpy.context.object;c.name=title;c.data.lens=lens
        c.rotation_euler=(Vector(at)-c.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=c
        scene.render.engine="CYCLES";scene.cycles.samples=18;scene.cycles.use_denoising=False
        scene.render.resolution_x=1030;scene.render.resolution_y=690
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
