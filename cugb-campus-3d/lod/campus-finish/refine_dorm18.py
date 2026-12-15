"""B013 only: re-add exact original footprint as an explicit school exception."""
from __future__ import annotations
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOTS=(HERE.parent.parent,HERE.parent/"cugb-v16"/"cugb-campus-3d")
for root in ROOTS:
    sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod"/"campus-finish")]

from build_blender import collection,prism
from build_east_gate import Batches,noise_mat
from refine_teaching_1 import Front

KEY="w244249223"
CODE="B013"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39117.jhtml"
VIEWS={
    "dorm18-southeast":("学18楼 · 2023全景所见浅格栅阳台",( -92.0,230.0,9.8),(-148.0,281.0,22.1),34),
}


def materials():
    p={
        "wall":("学18 阳光下暖黄外墙","b19159","d1b374",.83,8,159,.005),
        "deck":("学18 浅色阳台外缘","aba99a","d4d0bc",.79,8,163,.005),
        "roof":("学18 无证屋面体量底色","7e817f","969895",.91,8,129,.005),
        "rear":("学18 未核面 · 原体量底色","978569","b8a58a",.84,8,154,.004),
        "stone":("学18 首层两排灰石基座","5c6366","838b8e",.78,9,148,.006),
        "bal":("学18 阳台暗墙和立柱缝","514e45","726c59",.86,9,160,.004),
        "bar":("学18 细竖金属栏杆","596261","88968f",.68,9,151,.002,.17),
        "frame":("学18 阳台门浅铝框","a5a49a","cfcdc2",.67,9,168,.002),
        "blue":("学18 灰蓝玻璃","414c52","667a83",.42,9,163,.001,.14),
    }
    return {k:noise_mat(*v) for k,v in p.items()}


def balcony(e,g,m,tag,x,z,w):
    e.box(g,tag+" · 背墙",m["bal"],x,.076,z+1.42,w,.153,2.81)
    e.box(g,tag+" · 薄楼板",m["deck"],x,.465,z,w+.045,.96,.173)
    e.box(g,tag+" · 双扇阳台玻璃",m["blue"],x,.188,z+1.02,w*.47,.046,2.03)
    for i in (-1,0,1):
        e.box(g,tag+" · 窄框",m["frame"],x+w*.235*i,.232,z+1.02,.058,.048,2.105)
    for zz in (.012,2.04):
        e.box(g,tag+" · 窄横框",m["frame"],x,.235,z+zz,w*.48,.05,.052)
    n=max(8,round(w/.164))
    for i in range(n+1):
        e.box(g,tag+" · 实体阳台栏杆",m["bar"],x+w*(i/n-.5),.903,z+.595,.028,.035,.94)
    for zz in (.144,1.058):
        e.box(g,tag+" · 横扶杆",m["bar"],x,.897,z+zz,w+.02,.053,.048)


def observed(e,g,m,n,strip,strip_left):
    w=e.w
    base=6.27
    e.box(g,"浅灰基座裹面",m["stone"],w/2,.058,base/2,w,.137,base)
    e.box(g,"偏暖墙带",m["wall"],w/2,.044,(44.75+base)/2,w,.093,44.75-base)
    if strip_left:
        start,land=.22+strip,.30
    else:
        start,land=.22,w-strip+.02
    tile=(w-strip-.48)/n
    for j in range(n+1):
        x=start+j*tile
        e.box(g,"分隔阳台 · 浅色连续立柱",m["deck"],x,.516,24.72,.235,.891,40.05)
    for floor in range(14):
        z=.51+floor*3.10
        for j in range(n):
            x=start+(j+.5)*tile
            balcony(e,g,m,"西楼 · 阳台实景分格",x,z,tile-.21)
        e.box(g,"黄色满墙旁浅色水平分缝",m["deck"],land+strip*.5,.101,z,strip-.03,.172,.117)
        x=land+(.63 if strip_left else strip-.79)
        e.box(g,"黄色窄带边竖线窗",m["blue"],x,.115,z+1.38,.59,.053,1.44)
        e.box(g,"窄白阈线",m["frame"],x,.15,z+.63,.72,.15,.08)


def apply_dorm18(scene,parent,scoped,full):
    """Append B013 from the uncut file; do not mutate the old clipping data."""
    assert full["utm_origin"]==scoped["utm_origin"] and full["crs"]==scoped["crs"]
    assert not any(b["key"]==KEY for b in scoped["buildings"])
    assert not any(o.get("档案编号")==CODE or o.get("地图ID")==KEY for o in scene.objects)
    b,=[b for b in full["buildings"] if b["key"]==KEY and b["name"]=="学18楼"]
    ring=b["polygon"][0]
    scope=scoped["scope"]
    def signed(p):
        x,y=p
        return x-scope["boundary_x_at_y_zero_m"]-scope["x_per_y_slope"]*y
    assert len(ring)==8 and max(map(signed,ring))< -2.6
    height=b["height"]
    assert height==44.75
    group=collection("22 · 学18楼 B013 · 西界外单栋例外",parent)
    m=materials()
    root=prism(f"{CODE} · 学18楼 · {KEY}",b["polygon"],.04,height,group,m["rear"],m["roof"])
    for prop,val in {
        "档案编号":CODE,"地图名称":"学18楼","地图ID":KEY,"高度 m":height,
        "高度来源":"保留完整底图 OSM 换算估高；校方文档 16 与 17 口径不一",
        "轮廓来源":"OpenStreetMap（完整底图原足迹）","占地 m²":b["area"],"地图层数":b["levels"],
        "校区边界内":True,"东区单栋例外":True,"校方参考链接":OFFICIAL,
        "公开全景证据":PANO+"；102/6664816 b/l、101/6664817 l 证实浅色阳台格栅、暖黄纵带。",
        "外立面保留范围":"只按公开影像重建南/东阳台与浅灰基座，不复原室内，不推定准确层数或屋面。",
    }.items():root[prop]=val
    group["范围"]="独立恢复 B013，不恢复西部道路、周边其他楼、校医院或场地。"
    group["西界有符号距离 m"]=max(map(signed,ring))
    groups={}
    for i,n,strip,l in [(1,9,5.18,False),(2,5,4.22,True)]:
        a,bp=ring[i],ring[i+1]
        side=Front(a,bp)
        assert (side.n.y<-.99 if i==1 else side.n.x>.99)
        facade=collection("B013 · "+("南墙阳台" if i==1 else "东墙阳台"),group)
        batch=Batches(facade); observed(side,batch,m,n,strip,l)
        for x in batch.flush():
            world=x.matrix_world.copy();x.parent=root;x.matrix_parent_inverse=root.matrix_world.inverted();x.matrix_world=world
        groups[i]=facade
    return group


def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--full",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    group=apply_dorm18(scene,parent,json.load(gzip.open(a.layers,"rt")),json.load(gzip.open(a.full,"rt")))
    print("DORM18",len(group.all_objects))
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
