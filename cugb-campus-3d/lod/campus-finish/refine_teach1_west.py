"""B007 west return: seven paired window bands and the verified shaded base."""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teaching_1 import Front, condenser, deps, diamond, glass_panel

SCOPE="13b · 教1楼 · 西短面实景"
OLD_SCOPE="03 · 西端低精度建筑化留形"
MARK="B007西端实景"
MASK="教1西端低精度置换罩"
VG="B007 · 仅旧西端留形"
LOW,HEIGHT=-.027,13.25
PITCHES=7
STORY=(5.18,8.24,11.27)
# Only photographically readable ground panes. Other bays keep a dark sealed base.
LOWER_GLAZED=(3,4,5,6)
CLERESTORY=(1,2,3,4,5,6)
CANOPY_A,CANOPY_B=.34,24.696
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
LINKS=(PANO+"63820790/imgs/mobile_f.jpg",PANO+"63820790/imgs/mobile_u.jpg",
       PANO+"63820791/imgs/mobile_b.jpg",PANO+"63820791/imgs/mobile_l.jpg")
LIMIT=("071/f 西南斜看与072/b 跨路近正视独立互证；西面砖墩、三道窗带、浅色窗裙、"
       "矮横窗和灰绿色斜棚；窗高、轴距、檐出和下部细节估配，遮挡处不补门牌、出入口与小井。"
       "不改南、东、北和道路、树、院墙，屋顶和原13.25m名义高度不变。")


def frame(data):
    row,=[x for x in data["buildings"] if x["archive_code"]=="B007" and x["key"]=="w171762553"]
    a=row["polygon"][0]
    fs=[Front(v,u) for u,v in zip(a,a[1:]+a[:1])]
    f=fs[2]
    assert f.n.x<-.999 and f.v.y<-.999 and abs(f.w-25.038)<.013
    return f,fs


def root_of(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B007" and o.get("地图ID")=="w171762553"]
    assert len(root.data.vertices)==8 and root["高度 m"]==HEIGHT
    return root


def old_west(root):
    c=bpy.data.collections[OLD_SCOPE]
    nodes=tuple(c.objects)
    assert len(nodes)==9 and not c.children
    assert all(o.type=="MESH" and o.parent==root and not o.hide_render and not o.hide_viewport
               and (o.name.startswith("西侧低精度") or o.name.startswith("西端低精度延续窗列")) for o in nodes)
    return nodes


def apply_old_masks(root):
    for o in old_west(root):
        assert MASK not in o.modifiers and VG not in o.vertex_groups
        group=o.vertex_groups.new(name=VG)
        group.add(list(range(len(o.data.vertices))),1.,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK")
        mod.vertex_group,mod.invert_vertex_group,mod.use_smooth=VG,True,False


def materials(noise):
    named={
        "brick":"教1旧暖红砖","brick_rib":"暖砖墙墩","cement":"教1浅青灰窗框","shadow":"教1压花浅板暗边",
        "cement_light":"教1浅灰嵌板","foot":"教1灰石勒脚","foot_joint":"旧灰石板缝",
        "glass":"低对比青蓝反射","opening":"窗口旧槽阴影","frame":"铝窗扇与雨管",
        "wire":"防护菱格钝灰金属","dark_wire":"外墙电缆深灰钝面","ac":"象牙白外机和支架",
    }
    m={k:bpy.data.materials[v] for k,v in named.items()}
    p={
       "warm":"教1西侧旧赭砖","pier":"教1西侧橙砖竖墩","shade":"教1西棚钝灰绿波板",
       "shade_edge":"教1西棚风化绿灰压边","base":"教1西侧暗青灰首层石墙",
    }
    vals={
       "warm":("a3715b","baa082",.87,8,175,.004),
       "pier":("aa7457","c29472",.84,8,179,.004),
       "shade":("545e51","747e69",.77,8,144,.004),
       "shade_edge":("666f63","879080",.73,8,150,.003),
       "base":("415154","687775",.84,8,132,.005),
    }
    m.update({k:noise(name,*vals[k]) for k,name in p.items()})
    return m


def bays(f):
    a,b=.36,f.w-.37
    p=(b-a)/PITCHES
    return [(a+j*p,a+(j+1)*p) for j in range(PITCHES)]


def wall(f,g,m):
    for tag,Z0,Z1,k,d,w in (("西端 · 暖砖三排上窗墙",3.54,13.134,"warm",.069,.162),
                            ("西端 · 下部暗青灰背墙",LOW,3.54,"base",.061,.147),
                            ("西端 · 立面灰石接地勒脚",LOW,.665,"foot",.158,.222)):
        f.box(g,tag,m[k],f.w/2,d,(Z0+Z1)/2,f.w-.041,w,Z1-Z0)
    f.box(g,"西端 · 连续外挑灰色檐口",m["cement"],f.w/2,.16,13.108,f.w-.07,.385,.222)
    f.box(g,"西端 · 上檐下细青灰影线",m["shadow"],f.w/2,.262,12.928,f.w-.085,.22,.091)
    for dz,d,w in ((3.572,.257,.324),(3.687,.213,.282),(3.796,.177,.225)):
        f.box(g,"西端 · 三道浅灰连续腰带",m["cement_light"],f.w/2,d,dz,f.w-.062,w,.085)
    # Apparent edge pipes and selected cabling; no street furniture is modeled here.
    for u in (5.92,15.99,23.39):
        f.tube(g,"西端 · 贴墙老落水管",m["frame"],(u,.229,.135),(u,.229,12.98),.034)
        for z in (1.82,4.09,6.93,9.94,12.36):
            f.box(g,"西端 · 落水管固定卡",m["frame"],u,.205,z,.097,.112,.050)
    for z in (3.632,3.739):
        f.tube(g,"西端 · 腰带上一段细线",m["dark_wire"],(.590,.435,z),(f.w-.634,.439,z-.018),.013)


def windows(f,g,m):
    bars=bays(f)
    for j,(a,b) in enumerate(bars):
        x,p=(a+b)*.5,b-a
        sw=p-.748
        f.box(g,"西端 · 暖橙竖砖墩",m["pier"],a,.176,8.452,.574,.295,9.135)
        if j==len(bars)-1:
            f.box(g,"西端 · 暖橙竖砖墩",m["pier"],b,.176,8.452,.569,.295,9.135)
        f.box(g,"西端 · 上部浅灰连续嵌板轴",m["cement"],x,.151,8.368,sw,.214,9.042)
        for k,z in enumerate(STORY):
            w=sw-.246
            h=1.603 if k<2 else 1.462
            glass_panel(f,g,m,"西端 · 三排浅框大窗",x,z,w,h,.288)
            f.box(g,"西端 · 窗脊深缝",m["shadow"],x,.290,z+.89,w+.14,.088,.081)
            # A pair of shallow plaques wraps the window skirt; it isn't painted geometry.
            pz=z-h*.5-.479
            f.capsule(g,"西端 · 实体圆角窗裙阴里",m["shadow"],x,.273,pz,w-.118,.503,.064)
            f.capsule(g,"西端 · 凸浅水泥窗裙",m["cement_light"],x,.307,pz,w-.251,.379,.052)
        if j in CLERESTORY:
            glass_panel(f,g,m,"西端 · 矮横窗",x,3.280,sw-.253,.382,.279)
        if j in LOWER_GLAZED:
            # These are non-opening plain windows, not hypothetical entrances behind bikes.
            zz=1.758
            glass_panel(f,g,m,"西端 · 棚下实见暗青窗",x,zz,sw-.177,1.319,.294)
            diamond(f,g,m,x,zz,sw-.225,1.279,"西端 · 棚下窗菱形护网")
        if j in (2,4):
            condenser(f,g,m,x+.508,7.064 if j==2 else 4.292,"西端 · 确证外机")
    # Short protective metal mesh visible from 071, not extrapolated to the other bays.
    diamond(f,g,m,(bars[5][0]+bars[5][1])*.5,STORY[0],2.14,1.565,"西端 · 上层实见菱格")


def canopy(f,g,m):
    # Actual slope forms the long grey-green edge underneath the short windows.
    # This lightweight mesh remains on the west façade; no grading or paving authored.
    def shell(a,b,dl,dr,zl,zr,thick,key,k):
        vs=[f.p(u,d,z+zoff) for zoff in (0,thick)
            for u,d,z in ((a,dl,zl),(a,dr,zr),(b,dr,zr),(b,dl,zl))]
        g.surf(key,m[k],vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    shell(CANOPY_A,CANOPY_B,.166,1.331,3.023,2.795,.070,
          "西端 · 灰绿色通长坡棚","shade")
    f.box(g,"西端 · 坡棚通长包边",m["shade_edge"],(CANOPY_A+CANOPY_B)/2,
          1.317,2.793,CANOPY_B-CANOPY_A,.157,.222)
    for u in (1.24,8.40,15.33,21.98,24.17):
        f.box(g,"西端 · 坡棚细金属支柱",m["shade_edge"],u,1.21,(2.81+LOW)/2,.089,.093,2.81-LOW)
        f.box(g,"西端 · 支柱窄脚座",m["foot"],u,1.21,.070,.201,.190,.194)
    for j,(a,b) in enumerate(bays(f)):
        u=(a+b)/2
        # One shallow rib per visible alignment; no texture dependencies.
        shell(u-.024,u+.024,.175,1.295,3.087,2.852,.022,
              "西端 · 坡棚可编辑接缝筋","shade_edge")


def apply_teach1_west(scene,parent,data):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("教1楼西端已经精修")
    scene.view_layers[0].update()
    root=root_of(scene)
    f,_=frame(data)
    collection,Batches,noise=deps()
    col=collection(SCOPE,parent or scene.collection)
    col["依据"]="校方071西南斜看与072跨路近正视"
    col["照片"]="\n".join(LINKS)
    col["范围及估值"]=LIMIT
    apply_old_masks(root)
    g=Batches(col)
    m=materials(noise)
    wall(f,g,m)
    windows(f,g,m)
    canopy(f,g,m)
    for o in g.flush():
        w=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=w
        o[MARK]="071+072 西宽面照片"
    return col


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as s:return json.load(s)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    col=apply_teach1_west(scene,None,read_layers(a.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("TEACH1_WEST",len(col.objects),a.output)


if __name__=="__main__":
    cli()
