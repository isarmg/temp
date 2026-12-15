"""B024 学9楼: visible south elevation along the main campus road."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_dorm16 import collection, Batches, noise_mat, Front, condenser, attach_meshes

CODE="B024"
KEY="w312370921"
GROUP="31 · 学9楼 · 主路所见南长墙"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
SCHOOL="https://xyjs.cugb.edu.cn/c/2022-10-12/762766.shtml"
HEIGHT=13.08
VIEWS={
    "dorm9-south":("学9楼 · 主路朝北的南面灰梁红墙",(83.0,113.0,9.0),(84.0,130.8,6.47),15),
}


def materials():
    p={
      "brick":("学9 · 暖砖旧红饰面","8d5746","b77c67",.87,10,162,.006),
      "beam":("学9 · 浅灰框架梁柱","949893","bcbfb5",.83,8,150,.006),
      "foot":("学9 · 暗灰蓝石脚","434c53","626b6e",.87,8,149,.004),
      "frame":("学9 · 米灰铝框","aeb2a5","ced0c3",.72,9,155,.002,.13),
      "opening":("学9 · 退后窗阴槽","343e40","5d6462",.78,8,166,.003),
      "glass":("学9 · 浅深不一蓝灰窗","314d55","698182",.32,8,164,.001,.17),
      "wire":("学9 · 首层金属花格","595f5a","858d80",.68,9,149,.002,.16),
      "ac":("学9 · 米白室外机","bfc2b6","d3d4ca",.78,8,148,.003),
      "dark_wire":("学9 · 室外机旧支架","494f4d","646c66",.67,8,149,.002),
    }
    return {k:noise_mat(*v) for k,v in p.items()}


def opening(e,g,m,u,z,w,h,guard):
    e.box(g,"离散旧窗 · 阴口",m["opening"],u,.087,z,w+.15,.075,h+.09)
    e.box(g,"离散旧窗 · 玻璃",m["glass"],u,.126,z,w,.035,h)
    for x in (-w*.5,.0,w*.5):
        e.box(g,"离散旧窗 · 米灰立框",m["frame"],u+x,.168,z,.063,.057,h+.041)
    for v in (-h/2,.35*h,h/2):
        e.box(g,"离散旧窗 · 米灰横框",m["frame"],u,.168,z+v,w+.072,.057,.059)
    e.box(g,"下翻旧窗台",m["beam"],u,.211,z-h/2-.060,w+.188,.283,.103)
    if guard:
        # Criss-cross upper wire texture as editable segments, stationed behind
        # the facade line of the thicker enclosing safety grille.
        z0=z-h*.47
        xs=[u+w*(i/8-.5) for i in range(9)]
        for x in xs:
            e.tube(g,"一层外窗直栏",m["wire"],(x,.278,z0),(x,.278,z0+.94*h),.011)
        for jj in range(4):
            for i in range(8):
                lo=z0+h*(jj*.235)
                hi=lo+h*.235
                p,q=xs[i],xs[i+1]
                e.tube(g,"一层外窗交叉细格",m["wire"],(p,.277,lo),(q,.277,hi),.0063)
                e.tube(g,"一层外窗交叉细格",m["wire"],(q,.277,lo),(p,.277,hi),.0063)
        for zz in (z0,z0+.456*h,z0+.94*h):
            e.tube(g,"一层外窗横栏",m["wire"],(xs[0],.280,zz),(xs[-1],.280,zz),.017)


def apply_dorm9(scene,parent,data):
    b,=[b for b in data["buildings"] if b.get("archive_code")==CODE and b["key"]==KEY]
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    if bpy.data.collections.get(GROUP):
        raise ValueError("B024 already refined")
    assert root["高度 m"]==b["height"]==7
    for x in root.children:
        x.hide_render=x.hide_viewport=True
    original_roof=max(v.co.z for v in root.data.vertices)
    bottom=min(v.co.z for v in root.data.vertices)
    for v in root.data.vertices:
        if v.co.z>bottom+.50:
            assert abs(v.co.z-original_roof)<1e-5
            v.co.z=bottom+HEIGHT
    root.data.update()
    m=materials()
    root.data.materials[0]=m["brick"]
    root["底图粗块估高 m"]=float(b["height"])
    root["高度 m"]=HEIGHT
    root["高度来源"]="校方改造说明涉及1–4层，主路参考可见四排；按估算层距约13.08m，不是实测"
    root["立面证据"]=PANO+"；119/6664799 的 l/b 看主路北侧学9楼南面"
    root["校方参考链接"]=SCHOOL
    root["观察限制"]="仅南长墙，门位、其他侧面、屋面全景未核，不将首层窗认作门。"
    ring=b["polygon"][0]
    e=Front(ring[2],ring[1])
    assert e.n.y<-.999 and e.w>60.5
    parent=collection(GROUP,parent)
    parent["可见窗层"]=4
    wall=Batches(collection("南长墙 · 公开可见",parent))
    ac=Batches(collection("南长墙 · 历史照片外机",parent))
    w=e.w
    e.box(wall,"南面微凸暖砖",m["brick"],w/2,.042,HEIGHT/2,w,.088,HEIGHT)
    e.box(wall,"基座暗灰横石段",m["foot"],w/2,.106,.68,w,.198,1.35)
    for join in range(1,26):
        e.box(wall,"下基座竖缝",m["opening"],join*w/26,.212,.68,.012,.013,1.33)
    bands=(3.43,6.42,9.38,12.03)
    for z in bands:
        e.box(wall,"浅灰水平梁",m["beam"],w/2,.206,z,w+.039,.410,.47)
    e.box(wall,"宽平檐挑板",m["beam"],w/2,.415,HEIGHT-.22,w+.144,.918,.318)
    e.box(wall,"檐前窄灰收边",m["beam"],w/2,.589,HEIGHT-.049,w+.166,.251,.073)
    for x in (0,.97,11.35,24.15,37.03,49.35,w-.42):
        e.box(wall,"浅灰旧框柱",m["beam"],x,.237,6.785,.46,.489,12.57)
    n=17
    pitch=(w-2.61)/n
    for j in range(n):
        x=1.31+(j+.5)*pitch
        for k,z in enumerate((2.260,4.872,7.884,10.783)):
            opening(e,wall,m,x,z,pitch*(.54 if j%5!=2 else .62),1.46,k==0)
            if (j*3+k)%5 not in (1,4):
                condenser(e,ac,m,x+pitch*.363,z-.29,"南面外机（按组估设）")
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
    g=apply_dorm9(scene,parent,json.load(gzip.open(a.layers,"rt")))
    print("DORM9",len(g.all_objects))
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
        scene.render.image_settings.file_format="JPEG";scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
