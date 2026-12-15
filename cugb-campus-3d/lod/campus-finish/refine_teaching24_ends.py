"""Editable, photographed east returns for B009 教2 and B029 教4."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SCOPE="教学区 · 教2与教4 东短面"
MARKER="教2教4 · 东短面部件"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
VIEWS={
    "teaching2-east":("教2楼 · 砖石东短面与侧步道",(460.4,176.5,3.16),(450.6,195.0,5.7),23),
    "teaching4-east":("教4楼 · 东南角与东端素砖",(373.0,143.6,2.89),(365.0,154.7,5.87),23),
}

def faces(data):
    from refine_teaching_1 import Front
    from refine_teaching_24 import EXPECTED
    result={}
    for code in ("B009","B029"):
        r,=[i for i in data["buildings"] if i["archive_code"]==code]
        assert r["key"]==EXPECTED[code]
        q=r["polygon"][0]
        e=Front(q[5],q[4])
        assert e.n.x>.999 and e.v.y>.999
        result[code]=e
    return result

def palette():
    from build_east_gate import noise_mat
    from refine_teaching_1 import materials
    from refine_teaching_24 import palette
    m=materials(noise_mat)
    p=palette(noise_mat)
    m.update({k:p[k] for k in ("brick2","brick4","stone","dark","sill")})
    m["paver"]=noise_mat("教2东巷 · 灰色细铺砖","797e76","a5a99b",.88,11,140,.005)
    return m

def basic(e,g,m,brick,end=None):
    L=e.w if end is None else end
    for label,mat,d,z,dx,dy,dz in (
        ("暖红砖墙",brick,.062,7.29,L,.136,14.58),
        ("暗灰石板勒脚","stone",.155,.675,L,.175,1.35),
        ("浅灰分层腰线","cement",.183,3.59,L,.361,.42),
        ("腰线上沿","cement_light",.211,3.821,L,.415,.079),
        ("浅色转角檐口","cement_light",.195,14.61,L,.444,.38),
    ):
        e.box(g,label,m[mat],L/2,d,z,dx,dy,dz)
    for p in (.43,.87):
        e.box(g,"成块石板 · 水平细缝",m["foot_joint"],L/2,.245,p,L,.014,.013)
    n=round(L/.87)
    for row in range(3):
        lo,hi=((.05,.43),(.43,.87),(.87,1.35))[row]
        for i in range(n-1):
            u=(i+1+(row%2)*.46)*L/n
            e.box(g,"成块石板 · 错列竖缝",m["foot_joint"],u,.245,(lo+hi)/2,.016,.018,hi-lo)

def pipe(e,g,m,u):
    name="明装深灰雨水管"
    e.tube(g,name,m["dark"],(u,.412,.34),(u,.412,13.78),.058)
    e.tube(g,name,m["dark"],(u,.412,13.78),(u,.224,14.59),.058)
    e.tube(g,name,m["dark"],(u,.412,.34),(u,.55,.22),.059)
    for z in (1.08,4.07,7.52,11.2):
        e.box(g,"套箍 · 外墙雨水管",m["frame"],u,.408,z,.124,.157,.052)

def b009_bays(e):
    return tuple(5.6+i*(e.w-7.80)/6 for i in range(7))

def teaching_two(e,g,m):
    from refine_teaching_1 import glass_panel
    basic(e,g,m,"brick2")
    b=b009_bays(e)
    p=b[1]-b[0]
    for u in b:
        glass_panel(e,g,m,"教2东 · 首层平窗",u,2.43,p*.64,1.41,.235)
        e.box(g,"教2东 · 浅色竖向窗带底板",m["cement"],u,.147,8.926,p-.284,.240,9.99)
        for z in (5.39,8.55,11.79):
            glass_panel(e,g,m,"教2东 · 上层带框窗",u,z,p*.64,1.57,.288)
            e.capsule(g,"教2东 · 圆角窗裙底边",m["shadow"],u,.289,z-1.14,p*.72,.613,.068)
            e.capsule(g,"教2东 · 圆角窗裙浅板",m["cement_light"],u,.325,z-1.14,p*.69,.54,.043)
        if u<b[-1]-.25:
            e.box(g,"教2东 · 窗间薄红砖竖带",m["brick2"],u+p/2,.151,9.0,.245,.250,10.38)
    pipe(e,g,m,3.48)
    e.box(g,"教2东 · 窄灰铺砖步道",m["paver"],e.w*.46,1.49,.119,e.w*.92,2.47,.060)
    e.box(g,"教2东 · 巷边矮石路缘",m["sill"],e.w*.46,2.75,.167,e.w*.92,.138,.14)
    for i in range(1,71):
        e.box(g,"教2东 · 步道横缝",m["foot_joint"],i*e.w*.92/71,1.49,.150,.011,2.43,.005)
    for i in range(1,7):
        e.box(g,"教2东 · 步道长缝",m["foot_joint"],e.w*.46,.27+i*.35,.150,e.w*.92,.009,.005)

def b029_bays(e):
    # Only the near end and first two visible upper column positions are treated.
    return (2.86,5.73)

def teaching_four(e,g,m):
    from refine_teaching_1 import glass_panel
    basic(e,g,m,"brick4")
    for u in b029_bays(e):
        for z in (5.20,8.66,11.72):
            if u==b029_bays(e)[1] and z==11.72:
                continue  # hidden in 040/b/r; do not infer another window
            glass_panel(e,g,m,"教4东 · 红砖间深色窗",u,z,1.31,1.60,.227)
    pipe(e,g,m,.46)
    # Small gray-paved foreground apron established by 040 (not a new lane).
    e.box(g,"教4东 · 近角铺地连接",m["paver"],2.73,1.39,.126,5.46,2.19,.055)
    for i in range(1,15):
        e.box(g,"教4东 · 近角铺地砖缝",m["foot_joint"],i*5.46/15,1.39,.154,.011,2.17,.004)

def apply_teaching24_ends(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches
    root=collection(SCOPE,parent)
    root["精度"]="只补原图闭合轮廓上朝东的实景段，元件比例和铺地纹理为视觉估设，栏杆、门和新增标牌不补猜。"
    fs=faces(data)
    m=palette()
    for code,title,fn,src in (
        ("B009","教2东短面",teaching_two,"016 / 6664902 · l"),
        ("B029","教4东南角外墙",teaching_four,"040 / 6664878 · b/r"),
    ):
        owner,=[o for o in scene.objects if o.get("档案编号")==code]
        sub=collection(code+" · "+title,root)
        sub["实景依据"]=PANO+" | "+src
        g=Batches(sub)
        fn(fs[code],g,m)
        for obj in g.flush():
            w=obj.matrix_world.copy()
            obj.parent=owner;obj.matrix_parent_inverse=owner.matrix_world.inverted();obj.matrix_world=w
            obj[MARKER]=code
    return root

if __name__=="__main__":

    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:data=json.load(f)
    sc=bpy.context.scene
    group=apply_teaching24_ends(sc,sc.collection,data)
    print("Editable",[(c.name,len(c.all_objects)) for c in group.children])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for key in a.views:
        title,eye,target,lens=VIEWS[key]
        cam=bpy.data.cameras.new(title);cam.lens=lens
        ob=bpy.data.objects.new(title,cam);sc.collection.objects.link(ob);ob.location=eye
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        sc.camera=ob;sc.render.engine="CYCLES";sc.cycles.samples=22;sc.cycles.use_denoising=False
        sc.render.resolution_x=960;sc.render.resolution_y=640;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format="JPEG";sc.render.filepath=str(a.out.with_name(key+".jpg"))
        bpy.ops.render.render(write_still=True)
