"""Editable observed exterior components for CUGB priority dormitories."""
from __future__ import annotations
import argparse
import gzip
import json
import math
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
VIEWS = {
    "dorm17-southwest": ("学17楼 · 西南砖阳台与灰色折角", (22.0,227.0,29.0),(76.0,278.0,24.0),26),
    "dorm17-base": ("学17楼 · 西南折角、门前基座及楼号牌", (36.6,253.5,3.2),(56.7,272.0,8.8),27),
}
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
OFFICIAL17 = "https://www.cugb.edu.cn/xyfg2/39116.jhtml"
B021 = "B021"
B021_KEY = "w299166889"


def dependencies():
    for root in (HERE.parent.parent, HERE.parent/"cugb-v16"/"cugb-campus-3d"):
        sys.path[:0] = [str(root), str(root/"lod"), str(root/"lod"/"campus-finish")]
    from build_blender import collection
    from build_east_gate import Batches, noise_mat
    from refine_teaching_1 import Front
    return collection, Batches, noise_mat, Front


def materials(mat):
    p = {
        "clay":("学17 暖赭主墙","99593a","c18456",.83,8,164,.004),
        "band":("学17 阳台暖褐横肋","976753","bb8e76",.74,8,144,.004),
        "slab":("学17 阳台浅底面","a79c84","c7bca5",.76,8,155,.0035),
        "core":("学17 西南灰色折角","52525d","747783",.78,8,130,.004),
        "stone":("学17 基座深色石材","323a40","59636c",.75,9,149,.006),
        "frame":("学17 门窗深灰铝框","252e33","44545d",.57,9,142,.002,.17),
        "glass":("学17 蓝灰玻璃","213b49","4b7388",.31,8,148,.0015,.24),
        "glass2":("学17 浅蓝灰玻璃","3a535a","64818b",.36,8,171,.0015,.19),
        "silver":("学17 西南格栅浅灰","79818a","a9afb3",.61,9,146,.003,.14),
        "shadow":("学17 灰角暗槽","20272d","333e44",.77,8,156,.002),
        "tread":("学17 入口石阶","8a8b89","a8aaaa",.84,9,146,.004),
        "blue":("学17 楼牌蓝","1f5489","306ca0",.65,9,146,.001),
        "white":("学17 楼牌浅字","dae7e8","f0f3ed",.66,9,146,.001),
    }
    return {k:mat(*v) for k,v in p.items()}


def vec(x):
    from mathutils import Vector
    return Vector(x)


def suppress_generic(root, fs, indices):
    """Reversible mask: only original generic quads on the rebuilt faces."""
    old = next(x for x in root.children if "示意门窗" in x.name)
    pts = [old.matrix_world @ v.co for v in old.data.vertices]
    masked = []
    for face in old.data.polygons:
        c = sum((pts[i] for i in face.vertices),vec((0,0,0)))/len(face.vertices)
        def wall_metric(i):
            f=fs[i]
            t=max(0.,min(f.w,(c-f.a).dot(f.v)))
            return math.hypot(c.x-f.p(t,0,0).x,c.y-f.p(t,0,0).y)
        if min(range(len(fs)), key=wall_metric) in indices:
            masked.extend(face.vertices)
    if not masked:
        raise RuntimeError("No original generic windows matched to observed sides")
    g = old.vertex_groups.new(name=root.get("档案编号","") + " 实景替换区")
    g.add(sorted(set(masked)),1.0,"REPLACE")
    mod=old.modifiers.new("隐藏新立面后的示意窗","MASK")
    mod.vertex_group=g.name
    mod.invert_vertex_group=True
    return len(masked)//4


def pane(e,g,m,tag,x,d,z,w,h,kind="glass",divisions=2):
    e.box(g,tag+" · 玻璃",m[kind],x,d,z,w,.035,h)
    for i in range(divisions+1):
        e.box(g,tag+" · 竖框",m["frame"],x+w*(i/divisions-.5),d+.032,z,.085,.067,h+.09)
    for v in (-h/2,h/2):
        e.box(g,tag+" · 横框",m["frame"],x,d+.032,z+v,w+.095,.067,.085)


def louvres(e,g,m,tag,x,d,z,w,h,bars=7):
    e.box(g,tag+" · 阴槽",m["shadow"],x,d,z,w,.048,h)
    for j in range(bars):
        e.box(g,tag+" · 百叶",m["silver"],x,d+.052,z+h*((j+.5)/bars-.5),w+.045,.054,.034)


def bays(e,g,m,n,zroof,margin_left,margin_right):
    w=e.w
    e.box(g,"上部暖赭整墙",m["clay"],w/2,.047,(zroof+4.42)/2,w,.101,zroof-4.41)
    e.box(g,"底部深灰石墙",m["stone"],w/2,.068,2.23,w,.151,4.44)
    e.box(g,"首层勒脚",m["stone"],w/2,.161,.34,w,.211,.62)
    e.box(g,"细顶檐",m["slab"],w/2,.196,zroof-.15,w,.42,.22)
    gap=(w-margin_left-margin_right)/n
    for j in range(n):
        x=margin_left+(j+.5)*gap
        pane(e,g,m,"底层纵窗",x,.193,2.52,gap*.56,2.82,"glass2",1)
        e.box(g,"底层深灰柱",m["stone"],x-gap*.373,.275,2.23,.43,.58,4.30)
        e.box(g,"首层暖褐窗裙",m["band"],x,.235,.83,gap*.61,.13,.56)
        louvres(e,g,m,"底部透气条",x,.26,.38,gap*.53,.37,4)
        for f in range(14):
            z=4.79+f*3.105
            piece=gap*.91
            left=x-(piece-.28)*.5
            e.box(g,"凸阳台浅混凝土底板",m["slab"],x,.443,z,piece,.87,.22)
            e.box(g,"阳台暖褐窗裙",m["band"],x,.855,z+.418,piece,.172,.718)
            for k in range(3):
                e.box(g,"阳台暖棕凸横肋",m["band"],x,.969,z+.27+k*.182,piece+.018,.09,.066)
            lw=piece*.28 if (j+f)%4!=0 else piece*.22
            pane(e,g,m,"阳台封窗",x-lw*.40,.842,z+1.797,piece-lw-.07,1.99,
                 "glass2" if (j*3+f)%7==1 else "glass",2)
            louvres(e,g,m,"阳台侧深灰百叶",x+piece/2-lw/2,.846,z+1.797,lw-.054,1.98,15)
            for xx in (left,x+piece/2-.123):
                e.box(g,"阳台端折边",m["band"],xx,.412,z+.487,.15,.89,.67)


# Hand-drawn strokes reference the visible plaque rather than hardcoding system fonts.
GLYPHS={
    "学":[[(.18,.92),(.29,.80)],[(.44,.99),(.52,.84)],[(.79,1),(.68,.82)],
          [(.12,.58),(.12,.75),(.90,.75),(.90,.59)],[(.23,.58),(.77,.58),(.52,.40)],
          [(.52,.43),(.52,.10),(.45,.06),(.35,.10)],[(.08,.36),(.94,.36)]],
    "1":[[(.27,.75),(.48,.94),(.48,.10)],[(.22,.10),(.69,.1)]],
    "7":[[(.20,.90),(.80,.90),(.39,.10)]],
    "楼":[[(.13,.71),(.39,.71)],[(.26,.93),(.26,.11)],[(.26,.66),(.08,.37)],
          [(.29,.60),(.43,.46)],[(.50,.89),(.58,.77)],[(.82,.9),(.76,.78)],
          [(.47,.73),(.91,.73)],[(.68,.98),(.68,.49)],[(.64,.71),(.46,.52)],
          [(.71,.71),(.94,.54)],[(.47,.43),(.94,.43)],[(.70,.51),(.58,.27),(.88,.12)],
          [(.82,.42),(.73,.25),(.57,.11),(.45,.09)]],
}


def hand_letters(e,g,m,label,x,z,scale,d,col):
    for j,char in enumerate(label):
        for stroke in GLYPHS[char]:
            for a,b in zip(stroke,stroke[1:]):
                p=(x+(j+a[0])*scale,d,z+a[1]*scale)
                q=(x+(j+b[0])*scale,d,z+b[1]*scale)
                e.tube(g,"楼牌可编辑字形 · "+label,m[col],p,q,scale*.04)


def sign(e,g,m,x,plaque_z=4.96):
    e.box(g,"学17蓝白楼牌底片",m["white"],x,.154,plaque_z,1.38,.059,.43)
    e.box(g,"学17蓝色排字面",m["blue"],x-.19,.188,plaque_z+.027,.91,.022,.292)
    hand_letters(e,g,m,"学17楼",x-.618,plaque_z-.072,.204,.213,"white")
    hand_letters(e,g,m,"17",x+.295,plaque_z-.14,.185,.216,"blue")


def core(e,g,m,n,glaze=False,steps=False):
    w=e.w
    e.box(g,"深灰基座 · 回转面",m["stone"],w/2,.102,2.38,w,.181,4.75)
    e.box(g,"灰角上缘暖赭回转",m["clay"],w/2,.049,28.1,w,.099,43.6)
    lo=w*.16
    for k in range(7):
        z=6.1+k*6.19
        if k==2 or k==5:
            e.box(g,"折角暗带背景",m["shadow"],w/2,.255,z+1.1,w-.12,.311,4.30)
            for x in (lo,w-lo):
                e.box(g,"暗带浅窄侧柱",m["slab"],x,.624,z+1.1,.28,.39,4.25)
            continue
        e.box(g,"灰色折角 · 凸盒",m["core"],w/2,.275,z+1.02,w-.12,.62,4.59)
        for i in range(n):
            x=w*(i+.5)/n
            pane(e,g,m,"灰角窄窗",x,.611,z+1.19,w/n*.42,1.43,"glass2",1)
            e.box(g,"灰角浅阈",m["slab"],x,.682,z+.442,w/n*.48,.28,.103)
        if k in (0,3):
            e.box(g,"灰角半封格栅背板",m["shadow"],w/2,.325,z+3.57,w-.26,.32,1.87)
            for i in range(max(13,int(w/.122))):
                x=.15+(w-.3)*(i+.5)/max(13,int(w/.122))
                e.box(g,"折角细纵格栅",m["silver"],x,.551,z+3.57,.035,.067,1.92)
    if glaze:
        pane(e,g,m,"灰角底部可见玻璃",w/2,.323,2.5,w*.73,3.34,"glass",3)
        for j in range(3 if steps else 0):
            e.box(g,"折角石踏步",m["tread"],w/2,.4+j*.24,.31-j*.103,w*.76,.52,.206)
    else:
        for x in (.29,w-.28):
            e.box(g,"灰角深色竖柱",m["stone"],x,.452,2.3,.43,.7,4.51)


def attach_meshes(g,root):
    for obj in g.flush():
        world=obj.matrix_world.copy()
        obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted()
        obj.matrix_world=world
    return g.group


def apply_priority_dorms(scene, parent, data):
    collection,Batches,noise,Front=dependencies()
    b,=[b for b in data["buildings"] if b["key"]==B021_KEY and b["archive_code"]==B021]
    root,=[o for o in scene.objects if o.get("档案编号")==B021 and o.get("地图ID")==B021_KEY]
    assert abs(root["高度 m"]-49.95)<1e-6
    ring=b["polygon"][0]
    fronts=[Front(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    g=collection("21 · 学17楼 · 公开实景的西南外立面",parent)
    m=materials(noise)
    assert len(fronts)==12 and fronts[5].n.y<-.99 and fronts[10].n.x<-.99
    observed={5,6,7,8,9,10}
    g["已遮挡的原示意窗格"]=suppress_generic(root,fronts,observed)
    trim=next(x for x in root.children if x.name.endswith(" · trim"))
    trim.hide_render=trim.hide_viewport=True
    for i,n,left,right in [(5,9,2.70,.83),(10,7,.63,2.45)]:
        side=fronts[i]
        local=collection("B021 · "+("南长墙" if i==5 else "西长墙"),g)
        batch=Batches(local)
        bays(side,batch,m,n,49.94,left,right)
        if i==10:sign(side,batch,m,side.w-1.26)
        attach_meshes(batch,root)
    for i in (6,7,8,9):
        side=fronts[i]
        local=collection(f"B021 · 西南灰色折角 {i-5}",g)
        batch=Batches(local)
        if i in (7,8):
            core(side,batch,m,3,glaze=True,steps=i==8)
        else:
            side.box(batch,"灰角旁暖赭回墙",m["clay"],side.w/2,.035,27.33,side.w,.08,45.25)
            side.box(batch,"灰角旁深灰石基座",m["stone"],side.w/2,.066,2.38,side.w,.16,4.75)
            side.box(batch,"折角相邻落水管",m["silver"],side.w-.26,.224,20.0,.12,.13,39.02)
        attach_meshes(batch,root)
    g["校方全景"]=PANO+"；094/6664824 证明西南折角、蓝白楼牌及门前；095/6664823 看西侧基座与阳台。"
    g["许可边界"]="原图未打包。保留原外轮廓和屋面；仅西南方向，非实测尺寸、不推断门禁或未见室内。"
    root["西南实景参考"]=OFFICIAL17
    root["观察范围"]="校方公开外照与094/095；阳台重复数、暗带位置和标高为近似，不声称实测。"
    return {B021:g}


def cli():
    from mathutils import Vector
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",default=[],choices=VIEWS)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene,=[s for s in bpy.data.scenes if s.name.startswith("主场景")]
    bpy.context.window.scene=scene
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    data=json.load(gzip.open(a.layers,"rt"))
    groups=apply_priority_dorms(scene,parent,data)
    print("DORMS",{k:len(v.all_objects) for k,v in groups.items()})
    bpy.context.view_layer.update()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for view in a.views:
        title,eye,at,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        camera=bpy.context.object;camera.name=title;camera.data.lens=lens
        camera.rotation_euler=(Vector(at)-camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=camera
        scene.render.engine="CYCLES";scene.cycles.samples=17;scene.cycles.use_denoising=False
        scene.render.resolution_x=1152;scene.render.resolution_y=768
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
