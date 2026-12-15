"""B026 学15楼: positively identified west elevation only."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_dorm16 import collection,Batches,Front,noise_mat,condenser,attach_meshes,window
from refine_priority_dorms import GLYPHS,suppress_generic

CODE="B026"
KEY="w346765171"
GROUP="32 · 学15楼 · 门牌佐证的西面"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
HEIGHT=15.2
VIEWS={
    "dorm15-west":("学15楼 · 西立面窗列与楼号牌",(42.0,162.5,8.2),(53.10,176.4,8.55),19),
    "dorm15-sign":("学15楼 · 蓝白楼号牌与窗裙",(43.2,169.0,5.6),(53.03,163.97,6.36),48),
}


def materials():
    p={
      "brick":("学15 · 烧红色墙面","a06a56","b87b6b",.85,9,170,.005),
      "spandrel":("学15 · 沿窗深粉红裙","955d50","ad7364",.86,9,149,.005),
      "frame":("学15 · 淡灰铝窗框","a6afad","d1d6c9",.65,9,156,.002,.14),
      "glass":("学15 · 蓝灰封窗","2f494f","5a7580",.31,9,168,.001,.19),
      "glass_alt":("学15 · 稍浅封窗","4b5d5c","778d90",.37,8,159,.001,.13),
      "opening":("学15 · 暗灰门窗退缝","354043","626462",.79,8,145,.003),
      "wire":("学15 · 暗灰格栅","666c65","858f86",.66,8,145,.002),
      "ac":("学15 · 灰白室外机","bcc1b8","d6d8cd",.78,8,156,.004),
      "dark_wire":("学15 · 室外机灰架","4c5754","676f68",.75,8,145,.003),
      "blue":("学15 · 蓝白楼牌深蓝","234e80","32699d",.62,8,155,.001),
      "ink":("学15 · 号码深色字","304057","4d5c71",.66,8,147,.002),
      "paper":("学15 · 牌面灰白与蓝底反白字","d5ddd9","f0f3eb",.67,8,149,.001),
    }
    return {k:noise_mat(*v) for k,v in p.items()}


def plaque(e,g,m,u,z):
    e.box(g,"蓝白楼号板（依学15楼照片）",m["paper"],u,.351,z,1.35,.057,.414)
    e.box(g,"左部蓝底文字带",m["blue"],u-.195,.381,z+.044,.94,.019,.271)
    local={**GLYPHS,"5":[[(.83,.92),(.30,.92),(.23,.53),(.55,.54),(.77,.42),(.77,.23),(.58,.10),(.28,.12),(.18,.23)]]}
    for text,begin,zz,sc,mat in (("学15楼",u-.620,z-.056,.188,"paper"),("15",u+.265,z-.136,.173,"ink")):
        for i,char in enumerate(text):
            for stroke in local[char]:
                for a,b in zip(stroke,stroke[1:]):
                    e.tube(g,"学15楼牌 · "+text,m[mat],(begin+(i+a[0])*sc,.397,zz+a[1]*sc),
                           (begin+(i+b[0])*sc,.397,zz+b[1]*sc),.0088)
    # No guessed QR code, English, crest, or small bottom identifier.


def apply_dorm15(scene,parent,data):
    b,=[b for b in data["buildings"] if b.get("archive_code")==CODE and b["key"]==KEY]
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    if bpy.data.collections.get(GROUP):
        raise ValueError("B026 already refined")
    assert abs(root["高度 m"]-HEIGHT)<1e-6
    ring=b["polygon"][0]
    fronts=[Front(y,x) for x,y in zip(ring,ring[1:]+ring[:1])]
    e=fronts[6]
    assert e.n.x<-.999 and 31<e.w<32
    old_count=suppress_generic(root,fronts,{6})
    m=materials()
    root.data.materials[0]=m["brick"]
    root["外观证据"]=PANO+"；114/6664804 b/l，蓝白牌可辨学15楼／15"
    root["外观范围"]="西面树冠上可见的上部四排，靠南端楼牌。底层与其他侧面暂不重建；保留15.2m底图估高。"
    group=collection(GROUP,parent)
    group["保留粗体量高度 m"]=HEIGHT
    group["已遮挡的原示意窗格"]=old_count
    wall=Batches(collection("西侧可证的窗与楼号牌",group))
    ac=Batches(collection("西侧外机 · 估设间距",group))
    w=e.w
    e.box(wall,"西面暖砖薄壳",m["brick"],w/2,.035,HEIGHT/2,w,.077,HEIGHT)
    e.box(wall,"顶部薄压边",m["spandrel"],w/2,.097,HEIGHT-.114,w+.035,.228,.204)
    for f,z in enumerate((4.75,7.71,10.67,13.63)):
        for lo,hi in ((.22,10.75),(19.15,w-.25)):
            e.box(wall,"白框连窗下的红色裙带",m["spandrel"],(lo+hi)/2,.160,z-1.08,hi-lo+.144,.289,.641)
            window(e,wall,m,"上部连续封窗", (lo+hi)/2,z,hi-lo,1.71,5,.29,stagger=2*f)
            for k in (1,3):
                machine_x=lo+(hi-lo)*(k+.57)/5
                if f==1 and k==3 and hi>w-1:machine_x-=1.40
                condenser(e,ac,m,machine_x,z-.855,"可见窗侧外机")
        for u in (13.11,16.31):
            window(e,wall,m,"中央红墙独立窗",u,z,2.20,1.64,1,.139,stagger=f)
    e.box(wall,"贯穿外墙细管",m["frame"],w-.38,.169,7.58,.094,.179,14.85)
    plaque(e,wall,m,w-4.09,6.553)
    attach_meshes(wall,root)
    attach_meshes(ac,root)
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
    g=apply_dorm15(scene,parent,json.load(gzip.open(a.layers,"rt")))
    print("DORM15",len(g.all_objects))
    bpy.context.view_layer.update()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for view in a.views:
        title,eye,target,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        c=bpy.context.object;c.name=title;c.data.lens=lens
        c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=c
        scene.render.engine="CYCLES";scene.cycles.samples=19;scene.cycles.use_denoising=False
        scene.render.resolution_x=1152;scene.render.resolution_y=768;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    cli()
