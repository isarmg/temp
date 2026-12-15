"""B021 north-wall west entrance only: visible handrail, glass bands and notice."""
import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import read_layers
from refine_dorm17_north import DOOR_U,DOOR_W,PANO_PREFIX,frame,get_mats,root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes,dependencies

SCOPE="21i · 学17楼 · 北门贴条与西侧短扶手"
B="学17北门补件 · "
ENTRY="北门 · 接地三级灰石踏步"
RAIL_U=DOOR_U+2.791
# Coordinates from the existing true steps; keep feet on verified stone top.
FEET=((1.242,.522),(1.949,.182))
HEAD=((1.194,1.073),(2.027,.761))
STRIP_Z=1.479
STRIP_D=.351
EVIDENCE=(PANO_PREFIX+"63820810/imgs/mobile_f.jpg",
          PANO_PREFIX+"63820809/imgs/mobile_f.jpg",
          PANO_PREFIX+"63820810/imgs/mobile_l.jpg",
          "https://www.cugb.edu.cn/xyfg2/39116.jhtml")
LIMITS=("091正面标出北长墙西段凹门、西边短扶手、四扇红金门贴与白告示；090正面远视匹配北门。"
        "沿现有台阶贴边，只做一根可证西侧扶手，不铺横栏，不猜贴条小字，不补拍不到的对侧扶手，"
        "保留实装原台阶、邻北口道路、东北折角与校大门不动。")


def build_hand(f,g,m):
    def tube(tag,a,b,r,n=18):
        g.tube(B+tag,m["rail"],f.p(RAIL_U,*a),f.p(RAIL_U,*b),r,r,n)
    for d,z in FEET:
        q=HEAD[0][1]+(HEAD[1][1]-HEAD[0][1])*(d-HEAD[0][0])/(HEAD[1][0]-HEAD[0][0])
        tube("贴梯逐脚安装盘",(d,z-.012),(d,z+.026),.059)
        tube("独立支脚",(d,z+.021),(d,q),.024)
    tube("短斜银扶手",HEAD[0],HEAD[1],.032,24)
    for i,(d,z) in enumerate(HEAD):
        step=-.018 if i==0 else .016
        tube("圆管封头",(d,z),(d+step,z-.004),.033,24)


def roomdetails(f,g,m):
    for j in range(4):
        u=DOOR_U+(j-1.5)*.92
        f.box(g,B+"每扇独立酒红门贴",m["wine"],u,STRIP_D,STRIP_Z,.739,.006,.088)
        for dz in (-.035,.035):
            f.box(g,B+"金棕细边不造字",m["gold"],u,STRIP_D+.003,STRIP_Z+dz,.730,.006,.012)
    d=.244
    x=DOOR_U+1.972
    f.box(g,B+"西侧告示白页",m["notice"],x,d,1.797,.337,.017,.494)
    for dy in (-.242,.242):
        f.box(g,B+"告示细银框",m["rail"],x,d+.008,1.797+dy,.345,.016,.013)
    for du in (-.166,.166):
        f.box(g,B+"告示细银框",m["rail"],x+du,d+.008,1.797,.014,.016,.492)


def apply_dorm17_north_door(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE)
    scene.view_layers[0].update()
    f,_=frame(layers)
    root=root_of(scene)
    step,=[o for o in root.children if o.name.startswith(ENTRY)]
    assert step.parent==root and not step.hide_viewport and not step.hide_render
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["图证"]="\n".join(EVIDENCE)
    col["范围估值"]=LIMITS
    col["原北门台阶签名"]=geometry_signature(step)
    m=get_mats()
    palette={
      "rail":("学17北口矮扶手不锈钢","a8adae","d0d4d2",.36,8,163,.0008,.63),
      "wine":("学17北口原样酒红贴条","882e27","a53a2c",.57,8,148,.0006),
      "gold":("学17北口原样贴边金棕","bd9238","d6b151",.53,8,151,.0007),
      "notice":("学17北口白色告示纸面","aab0b0","d2d3c9",.73,7,158,.0005),
    }
    m.update({k:noise(*v) for k,v in palette.items()})
    g=batches(col)
    build_hand(f,g,m)
    roomdetails(f,g,m)
    attach_meshes(g,root)
    return col


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_north_door(bpy.context.scene,None,read_layers(args.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("DORM17_NORTH_DOOR",len(col.objects))
