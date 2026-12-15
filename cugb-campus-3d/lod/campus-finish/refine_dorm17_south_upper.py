"""Editable south upper face of B021. Keep the original, obscured ground floor."""
import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import PREFIX, frame as dorm_frame, read_layers
from refine_dorm17_north import get_mats, root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes, dependencies, pane

B="南长墙上部 · "
SCOPE="21f · 学17楼 · 南长墙上段六纵列"
LEGACY="B021 · 南长墙"
STAGE=4.42
ROOF=49.95
REPEATS=14
PITCH=3.195
# u progresses southwest to southeast as projected on original i5.
BAYS=((3.4,9.02),(10.62,16.12),(17.73,23.21),
      (24.81,30.27),(31.93,37.35),(38.94,44.31))
LOWER_LEGACY=("底部深灰石墙","首层勒脚","底层纵窗","底层深灰柱","首层暖褐窗裙","底部透气条")
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39116.jhtml"
EVIDENCE=(OFFICIAL,)+tuple(f"{PREFIX}{p}/imgs/mobile_{f}.jpg" for p,f in
                         ((63820813,"u"),(63820815,"r"),(63820816,"l")))
LIMITS=("i5 南长墙上段。097 左与096 右看西南灰角以东六纵列；094 上佐证凸窗下底、"
        "窗裙肋板和蓝灰封窗返角。窗口间距、层距和色值视觉估拟，保留原南侧全部首层对象；"
        "现有树和低屋遮挡，南侧首层不作已核，屋顶、院落、门、坡道和道路不改。")


def frame(layers):
    _,fs=dorm_frame(layers)
    f=fs[5]
    assert f.n.y<-.999 and f.v.x>.999 and 47.30<f.w<47.33
    return f


def south_materials(noise):
    m=get_mats()
    colors={
      "clay":("学17南向金赭实墙","a77c52","c7a276",.82,7,174,.0024),
      "band":("学17南向暖灰棕窗裙","a58662","c1a17a",.79,8,168,.0026),
      "rib":("学17南向窗裙浅灰暖棕棱","ad906d","c7ad8e",.75,8,166,.0023),
      "slab":("学17南向浅米色阳台底","b0ad9a","d0cbb4",.80,8,145,.0022),
      "slot":("学17南向窄退槽砖暗处","654b37","846951",.81,7,147,.0025),
      "vent":("学17南向深金属百叶","666d70","8b9498",.49,8,156,.001,.28),
    }
    m.update({k:noise(*v) for k,v in colors.items()})
    return m


def elevation(f,g,m):
    box=lambda label,mat,*a:f.box(g,B+label,m[mat],*a)
    box("暖赭全高挂墙","clay",f.w/2,.044,(ROOF+STAGE)/2,f.w-.026,.117,ROOF-STAGE-.018)
    for i,(a,b) in enumerate(BAYS):
        u=(a+b)*.5
        w=b-a
        d=.822
        for row in range(REPEATS):
            z=4.86+row*PITCH
            box("阳台实心浅石承板","slab",u,.414,z+.02,w+.072,1.010,.177)
            box("暖灰棕窗裙底板","band",u,d-.061,z+.433,w,.176,.742)
            for k in range(3):
                box("经西南上照可见凸肋","rib",u,d+.062,z+.249+k*.186,w+.035,.091,.048)
            # Each return is a real recessed glazing plane rather than a clipped front pane.
            for x in (a+.057,b-.057):
                box("凸窗深框侧返青玻","glass2",x,.430,z+1.749,.035,.722,1.97)
                for dx in (.113,.423,.784):
                    box("深铝侧返竖挺","frame",x,dx,z+1.749,.063,.047,2.055)
                for h in (z+.788,z+2.710):
                    box("深铝侧返收头","frame",x,.430,h,.065,.734,.050)
            # Broad, light 3-part window with narrower inset grey panel on its east end.
            left=a+.12
            right=b-.12
            lw=w*.21
            split=right-lw-.062
            pane(f,g,m,B+"深框三分面窗",.5*(left+split),d-.055,z+1.750,split-left,1.888,
                 "glass2" if (i+2*row)%7 in (0,2,5) else "glass",3)
            box("右端窄窗百叶暗背","shadow",.5*(right+split),d-.059,z+1.749,right-split,.045,1.89)
            for k in range(18):
                box("右端窄窗金属百叶","vent",.5*(right+split),d-.009,z+.877+k*.101,right-split+.012,.071,.023)
            for x in (split,right):
                box("金属百叶独立边框","frame",x,d+.016,z+1.749,.052,.070,1.958)
            box("窗头小过梁及浅滴边","slab",u,.397,z+2.769,w+.015,.895,.142)
            if i==len(BAYS)-1:
                continue
            j=BAYS[i+1][0]
            x=.5*(b+j)
            gap=j-b-.078
            box("窗组间退槽砖底","slot",x,.120,z+1.46,gap,.149,2.658)
            box("退槽底浅板","slab",x,.190,z+.069,gap,.451,.128)
            pane(f,g,m,B+"退槽内侧瘦竖窗",x,.222,z+1.679,gap-.350,1.808,"glass",1)
            for zz in (z+.352,z+.652,z+.889):
                box("退槽小截面护边","frame",x,.437,zz,gap-.039,.031,.025)
            for dx in (-.35,0.,.35):
                box("退槽细立梃","frame",x+gap*dx,.437,z+.543,.035,.041,.756)
        box("各凸窗列薄顶压边","band",u,.405,4.86+(REPEATS-1)*PITCH+2.831,w,.828,.079)


def apply_dorm17_south_upper(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE),"South upper already installed"
    scene.view_layers[0].update()
    f=frame(layers)
    root=root_of(scene)
    old=bpy.data.collections[LEGACY]
    keep=[o for o in old.objects if o.name.startswith(LOWER_LEGACY)]
    superseded=[o for o in old.objects if o not in keep]
    assert len(keep)==9 and len(superseded)==12 and all(o.parent==root for o in old.objects),(len(keep),len(superseded))
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["图证"]="\n".join(EVIDENCE)
    col["范围与估值"]=LIMITS
    col["原体量签名"]=geometry_signature(root)
    col["保留首层对象"]=len(keep)
    col["可逆隐藏早期上段对象"]=len(superseded)
    for o in superseded:
        o.hide_render=o.hide_viewport=True
    g=batches(col)
    elevation(f,g,south_materials(noise))
    attach_meshes(g,root)
    return col


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_south_upper(bpy.context.scene,None,read_layers(args.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("DORM17_SOUTH_UPPER",len(col.objects),col["保留首层对象"])
