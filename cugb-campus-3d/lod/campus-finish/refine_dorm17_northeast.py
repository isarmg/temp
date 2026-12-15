"""School-photo B021 northeast return, independent of the west upgrade."""
import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import PREFIX, frame as dorm_frame, read_layers
from refine_dorm17_north import get_mats, root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes, dependencies, pane, suppress_generic

SCOPE="21e · 学17楼 · 东北折面与格栅"
B="东北折面 · "
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39116.jhtml"
LINKS=(OFFICIAL,)+tuple(f"{PREFIX}{n}/imgs/mobile_{f}.jpg" for n,f in
                         ((63820807,"l"),(63820808,"f"),(63820807,"u"),(63820809,"u")))
FACES={0,1,2,3}
MINUS=-.027
ROOF=49.95
TOP_BASE=5.02
LEVELS=(5.13,8.33,11.53,14.73,17.93,21.13,24.33,27.53,30.73,33.93,37.13,40.33,43.53,46.73)
# Two recognizable double-height ventilation screens. Height of upper repeat is a visual estimate.
SCREENS=((9.28,15.1),(29.0,34.65))
LIMITS=("088 左近景 + 089 正面远景；i3 的浅灰窗块、银灰横肋和玻璃带、通高白竖格栅、"
        "可见深石柱与成组玻璃门。i0–i2 仅重建两机位可见返墙，色和尺寸为照片估值；"
        "不建照片遮挡的门体/楼牌，不改中北门、街面、车位、西墙、其余原楼体或内部。")


def ne_materials(noise):
    m=get_mats()
    colors={
     "pale":("学17东北浅灰玻化微砂面","aaa9a5","c1bebb",.77,8,175,.0023),
     "fold":("学17东北铝板雾灰横肋","929495","b1b4b3",.54,9,175,.0015,.21),
     "grille":("学17东北米白格栅喷涂","cec9b9","e1dbce",.55,10,164,.0011,.19),
     "stone":("学17东北灰麻石门柱","505255","696b68",.80,8,144,.0027),
     "clay":("学17东北日晒赭色回墙","9e6b42","ba8957",.82,7,158,.0023),
     "recess":("学17东北通风槽灰褐暗撑","474743","5e5b51",.84,7,155,.0023),
    }
    m.update({k:noise(*v) for k,v in colors.items()})
    return m


def elevation(f,g,m):
    box=lambda label,mat,*a:f.box(g,B+label,m[mat],*a)
    w=f.w
    # Intentionally render no platform, new free-standing rails or approach: retain street.
    box("安全接底石材基面","stone",w/2,.053,(TOP_BASE+MINUS)/2,w-.02,.13,TOP_BASE-MINUS)
    box("高塔主体灰砖底面","recess",w/2,.046,(TOP_BASE+ROOF)/2,w-.025,.116,ROOF-TOP_BASE-.03)
    box("门顶灰色浅滴边","fold",w/2,.269,TOP_BASE-.045,w-.05,.52,.09)
    # Two visible glazing banks, with a separate full-height masonry pier between.
    box("中间灰麻石通高隔柱","stone",w*.583,.182,2.512,w*.147,.392,5.06)
    box("外侧灰麻石收边","stone",w*.036,.165,2.499,w*.065,.356,5.05)
    box("外侧灰麻石收边","stone",w*.966,.165,2.499,w*.065,.356,5.05)
    for j,(a,b) in enumerate(((.54,w*.50),(w*.663,w-.57))):
        u=(a+b)/2
        pane(f,g,m,B+("地面深框固定玻璃" if j==0 else "地面深灰框玻璃门组"),u,.217,1.713,b-a,2.73,"glass",2)
        pane(f,g,m,B+"地面门组上固定玻璃",u,.217,3.897,b-a,1.476,"glass2",2)
        box("门组深框亮窗分梁","frame",u,.274,3.115,b-a+.1,.094,.105)
        if j==1:
            for x in (u-.12,u+.12):
                box("门把可编辑短拉手","silver",x,.318,1.255,.034,.095,.38)
    split=.645*w
    for j,z in enumerate(LEVELS):
        # At each screen level the opaque slate panel stops; slits are not drawn across bars.
        strikes=[(lo,hi) for lo,hi in SCREENS if min(hi,z+3.12)-max(lo,z)>.001]
        if strikes:
            for lo,hi in strikes:
                for a,b in ((z,min(lo,z+3.12)),(max(hi,z),z+3.12)):
                    if b-a>.007:
                        box("格栅上下灰色局部边板","pale",w/2,.132,(a+b)/2,w-.025,.207,b-a)
            continue
        box("浅灰竖窗墙面","pale",split*.5,.137,z+1.50,split-.027,.232,3.12)
        for u in (split*.162,split*.463,split*.763):
            pane(f,g,m,B+"灰色实体墙窄窗",u,.276,z+1.64,.58,1.08,"glass2" if j in (0,5,8) else "glass",1)
            box("窄窗浅灰实挑窗台","pale",u,.313,z+1.03,.69,.187,.115)
        a,b=split+.035,w-.032
        u=(a+b)*.5
        box("靠外灰色封窗短承板","fold",u,.197,z+.19,b-a,.41,.255)
        for kz in range(6):
            box("封窗下银灰六道横肋","fold",u,.306,z+.362+kz*.103,b-a,.095,.044)
        pane(f,g,m,B+"通宽蓝灰封玻带",u,.291,z+1.58,b-a-.061,1.24,"glass2",3)
        for kz in range(5):
            box("封窗上平行银灰横肋","fold",u,.303,z+2.40+kz*.106,b-a,.088,.04)
        box("靠外银灰窄端收边","fold",b-.049,.255,z+1.57,.121,.286,3.106)
    for lo,hi in SCREENS:
        c=.579*w
        h=hi-lo
        box("通高格栅暗面","recess",w/2,.114,(lo+hi)/2,w-.111,.098,h)
        box("格栅中央整幅灰石隔带","stone",c,.240,(lo+hi)/2,.85,.220,h)
        for a,b in ((.096,c-.435),(c+.445,w-.090)):
            for j in range(max(2,int((b-a)/.194))+1):
                n=max(2,int((b-a)/.194))
                box("米白格栅细竖条","grille",a+(b-a)*j/n,.285,(lo+hi)/2,.036,.062,h)
            for t in range(5):
                box("米白格栅横连边","grille",(a+b)/2,.284,lo+t*h*.25,b-a,.061,.068)
    box("顶压边延续轮廓","fold",w/2,.205,ROOF-.129,w-.03,.367,.205)


def returns(fs,g,m):
    for i in (0,1,2):
        f=fs[i]
        tag=("北接缝","灰芯内返","东接缝")[i]
        gbox=lambda label,mat,*a:f.box(g,B+tag+" · "+label,m[mat],*a)
        gbox("连续深灰石裙墙","stone",f.w/2,.074,(TOP_BASE+MINUS)/2,f.w-.009,.166,TOP_BASE-MINUS)
        gbox("实际颜色返墙","pale" if i==1 else "clay",f.w/2,.075,(TOP_BASE+ROOF)/2,f.w-.009,.166,ROOF-TOP_BASE-.024)
        if i!=1:
            continue
        # 089 distant view establishes the side continuation, not exact pane widths.
        for z in LEVELS:
            if any(lo < z+2.25 and hi > z+1.04 for lo,hi in SCREENS): continue
            for x in (f.w*.292,f.w*.677):
                pane(f,g,m,B+"内返窄玻",x,.183,z+1.67,.517,1.04,"glass",1)
                gbox("浅灰窗台","pale",x,.223,z+1.084,.627,.155,.08)
        for lo,hi in SCREENS:
            gbox("格栅返折暗背","recess",f.w/2,.172,(lo+hi)/2,f.w-.044,.087,hi-lo)
            for j in range(1,16):
                gbox("格栅返折竖条","grille",j*f.w/16,.242,(lo+hi)/2,.039,.064,hi-lo)
            for k in range(5):
                gbox("格栅返折横杆","grille",f.w/2,.249,lo+(hi-lo)*k/4,f.w-.044,.048,.062)


def apply_dorm17_northeast(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE),"Module already present"
    scene.view_layers[0].update()
    _,fs=dorm_frame(layers)
    assert len(fs)==12 and 9.16<fs[3].w<9.18
    assert all(fs[i].n.x>0 and fs[i].n.y>0 for i in FACES)
    root=root_of(scene)
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["实景图证"]="\n".join(LINKS)
    col["实景边界"]=LIMITS
    col["原体量签名"]=geometry_signature(root)
    col["替换粗门窗面"]=suppress_generic(root,fs,FACES)
    g=batches(col)
    m=ne_materials(noise)
    elevation(fs[3],g,m)
    returns(fs,g,m)
    attach_meshes(g,root)
    return col


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_northeast(bpy.context.scene,None,read_layers(args.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("DORM17_NE",len(col.objects),col["替换粗门窗面"])
