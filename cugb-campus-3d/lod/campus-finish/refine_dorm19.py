"""B012 court-facing elevation from the public CUGB school photo."""
from __future__ import annotations
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_priority_dorms import dependencies, pane, attach_meshes, suppress_generic

OFFICIAL="https://www.cugb.edu.cn/xyfg2/39118.jhtml"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202008/18092614ou7b.png"
VIEWS={
    "dorm19-court":("学19楼 · 南凹庭、白框窗列与两端开敞阳台",(188,268,16),(188,302,21),15),
}


def materials(mat):
    p={
        "wall":("学19 暖红细砖","9d5a44","be846d",.83,8,159,.004),
        "strip":("学19 红砖墩","8d4a33","aa6047",.82,8,169,.005),
        "slab":("学19 浅色水平带","b8b6a8","d7d4bf",.80,8,160,.004),
        "stone":("学19 首层暗石基座","41464b","666f75",.84,8,146,.006),
        "frame":("学19 白色铝窗框","b7c0be","dde2d3",.63,9,149,.002,.17),
        "glass":("学19 阳台蓝灰窗玻璃","2d4852","557d8b",.31,8,148,.001,.18),
        "glass2":("学19 浅青变化玻璃","4f6667","7c979a",.38,8,169,.001,.12),
        "bar":("学19 暗灰栏杆","465053","727978",.66,9,142,.002,.17),
        "dark":("学19 开敞阳台阴影","3c3330","685345",.84,8,140,.004),
    }
    return {k:mat(*v) for k,v in p.items()}


def screened(e,g,m,tag,x,z,w):
    e.box(g,tag+" · 红砖暗背",m["dark"],x,.096,z+1.42,w,.16,2.69)
    e.box(g,tag+" · 浅挑板",m["slab"],x,.40,z,w+.02,.85,.196)
    pane(e,g,m,tag+" · 后侧玻璃门",x,.233,z+1.10,w*.58,1.97,"glass2",2)
    for i in range(11):
        e.box(g,tag+" · 金属栏杆",m["bar"],x+(i/10-.5)*w,.758,z+.537,.032,.042,.929)
    for zz in (.102,1.001):
        e.box(g,tag+" · 横栏杆",m["bar"],x,.756,z+zz,w+.02,.058,.052)


def face(e,g,m,n,mode):
    w=e.w
    e.box(g,"红砖整面",m["wall"],w/2,.044,22.39,w,.096,44.72)
    e.box(g,"底座深灰横段",m["stone"],w/2,.104,1.92,w,.195,3.86)
    p=(w-.66)/n
    for f in range(14):
        z=3.99+f*2.81
        if f%2==0 or mode=="ends":
            e.box(g,"层间浅色窄线",m["slab"],w/2,.122,z-.076,w,.161,.114)
        for j in range(n):
            x=.33+p*(j+.5)
            if (mode=="cross" and j in (0,n-1)) or (mode=="inside" and j in (0,)):
                screened(e,g,m,"凹庭开敞竖带",x,z,p*.79)
            elif mode=="ends" and j<n//2:
                continue
            else:
                push=(f>1 and mode!="ends")
                depth=.452 if push else .147
                ww=p*(.76 if push else .57)
                if push:
                    e.box(g,"白框封窗浅框",m["slab"],x,.221,z+.88,ww+.16,.412,1.83)
                    e.box(g,"外挑封窗窗台",m["slab"],x,.376,z-.082,ww+.25,.63,.138)
                pane(e,g,m,"凹庭白框封窗",x,depth,z+.94,ww,1.58,
                     "glass2" if (f+j)%5==1 else "glass",3 if push else 2)
    for j in range(n):
        x=.33+p*(j+.5)
        if mode=="ends" and j!=n-1:
            continue
        pane(e,g,m,"底部公开视线内玻璃",x,.264,2.08,p*.66,2.35,"glass",3)
        e.box(g,"暗石立墩",m["stone"],x-p*.438,.202,1.91,.30,.361,3.79)


def apply_dorm19(scene,parent,data):
    collection,Batches,noise,Front=dependencies()
    b,=[b for b in data["buildings"] if b["key"]=="w244249222" and b["archive_code"]=="B012"]
    root,=[o for o in scene.objects if o.get("档案编号")=="B012" and o.get("地图ID")=="w244249222"]
    ring=b["polygon"][0]
    fronts=[Front(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    group=collection("23 · 学19楼 · 南面凹庭公开外观",parent)
    m=materials(noise)
    assert len(fronts)==12 and fronts[7].n.y<-.99 and fronts[6].n.x<-.99 and fronts[8].n.x>.99
    conf=[(7,9,"cross"),(6,4,"inside"),(8,4,"inside"),(9,5,"ends"),(5,5,"ends")]
    group["已遮挡的原示意窗格"]=suppress_generic(root,fronts,{i for i,_,_ in conf})
    trim=next(x for x in root.children if x.name.endswith(" · trim"));trim.hide_render=trim.hide_viewport=True
    for i,n,mode in conf:
        g=Batches(collection(f"B012 · 南庭外观板块 {i}",group))
        face(fronts[i],g,m,n,mode)
        attach_meshes(g,root)
    root["南庭照片来源"]=PHOTO
    root["已核范围"]="校方照片中两翼之间的砖墙、封窗和阳台竖带；与原底图南向凹庭比对。门位、背向立面与逐跨高度未证，不加标牌。"
    group["楼层口径"]="44.75 米仍为 OSM 14 层换算。校方介绍 13 层，保卫处 2022 文件列至 14 层；渲染窗排不能佐证楼层。"
    return group


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    g=apply_dorm19(scene,parent,json.load(gzip.open(a.layers,"rt")))
    print("DORM19",len(g.all_objects))
    bpy.context.view_layer.update()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for view in a.views:
        title,eye,at,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        c=bpy.context.object;c.name=title;c.data.lens=lens
        c.rotation_euler=(Vector(at)-c.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=c
        scene.render.engine="CYCLES";scene.cycles.samples=17;scene.cycles.use_denoising=False
        scene.render.resolution_x=1152;scene.render.resolution_y=768;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG";scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
