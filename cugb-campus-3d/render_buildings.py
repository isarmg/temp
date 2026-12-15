"""Render actual Blender meshes individually. Add --all to render every campus building."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from build_blender import material,cube

SAMPLES=("w299166889","w244249228","w171762248","w244249227","w171762249","w244249220")

def render(args):
    scene=bpy.context.scene
    if not any(o.get("档案编号") for o in scene.objects):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/"model/cugb-xueyuan.blend"))
        scene=bpy.context.scene
    bodies=[o for o in scene.objects if (o.get("档案编号") or "").startswith("B")]
    by_code={o["档案编号"]:o for o in bodies}
    by_src={o["地图ID"]:o for o in bodies}
    if args.all:
        bodies=sorted(bodies,key=lambda o:o["档案编号"])
    elif args.ids:
        bodies=[by_code[i] for i in args.ids]
    else:
        bodies=[by_src[s] for s in SAMPLES]
    settings=scene.render
    settings.resolution_x=480;settings.resolution_y=335;settings.resolution_percentage=100
    settings.image_settings.file_format="JPEG";settings.image_settings.quality=91
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=False
    studio=bpy.data.collections["90 · 相机、灯光与渲染台"]
    matte=material("近景背景", "dce4da",.95)
    floor=cube("单体预览背景", (0,0,-.6), (3200,3200,1),studio,matte)
    cam=scene.camera
    rendered=[]
    for b in bodies:
        meshes=[b]+[x for x in b.children_recursive if x.type=="MESH"]
        for ob in scene.objects:
            if ob.type=="MESH":ob.hide_render=(ob not in meshes and ob!=floor)
        bbox=[ob.matrix_world@Vector(p) for ob in meshes for p in ob.bound_box]
        mins=[min(p[i] for p in bbox) for i in range(3)]
        maxs=[max(p[i] for p in bbox) for i in range(3)]
        loc=Vector([(lo+hi)/2 for lo,hi in zip(mins,maxs)])
        v=(1,-.36,.48) if b["地图ID"]=="w171762249" else (.62,-.91,.57)
        v=Vector(v).normalized()
        cam.location=loc+v*520
        cam.rotation_euler=(-v).to_track_quat("-Z","Y").to_euler()
        right,up=[cam.rotation_euler.to_matrix()@Vector(a) for a in ((1,0,0),(0,1,0))]
        X=[(p-loc).dot(right) for p in bbox];Y=[(p-loc).dot(up) for p in bbox]
        cam.location+=right*((min(X)+max(X))/2)+up*((min(Y)+max(Y))/2)
        cam.data.ortho_scale=max((max(X)-min(X)),(max(Y)-min(Y))*480/335)*1.22
        code=b["档案编号"]; path=args.out/(code+".jpg")
        settings.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        rendered.append({"id":code,"name":b["地图名称"] or "未标名建筑","file":path.name,
                         "height":b["高度 m"],"source":b["高度来源"]})
    (args.out/"render-index.json").write_text(json.dumps(rendered,ensure_ascii=False,indent=2)+"\n")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ids",nargs="*")
    p.add_argument("--all",action="store_true")
    p.add_argument("--samples",type=int,default=14)
    p.add_argument("--out",type=Path,default=ROOT/"preview/individual")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    a.out.mkdir(parents=True,exist_ok=True)
    render(a)
