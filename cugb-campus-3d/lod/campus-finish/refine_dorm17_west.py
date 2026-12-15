"""B021 west long elevation: photo-supported, reversible Blender geometry."""
import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm17_east import PREFIX, frame as dorm_frame, read_layers
from refine_dorm17_north import get_mats, root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes, dependencies, pane

SCOPE = "21d · 学17楼 · 西长墙格栅与凸窗"
OLD_SCOPE = "B021 · 西长墙"
OBS = "学17西墙实景部件"
OFFICIAL = "https://www.cugb.edu.cn/xyfg2/39116.jhtml"
EVIDENCE = (OFFICIAL,) + tuple(f"{PREFIX}{station}/imgs/mobile_{face}.jpg"
       for station, face in ((63820811,"r"),(63820811,"u"),(63820812,"r"),
                             (63820812,"u"),(63820813,"r"),(63820813,"u")))
# Original edge i10, north (u=0) to south toward the stepped entrance.
# These UV placements and repeated storey spacing are fitted estimates, not survey data.
BASE, TOP, STOREYS = 4.59, 49.95, 14
BAYS = ((1.21,6.57), (8.14,13.48), (15.08,20.53),
        (22.14,27.39), (29.02,34.47))
B = "西长墙 · "
LIMITS = ("只替换原足迹 i10。依据图证实现深灰大石柱、连续通风格栅、"
          "三道暖砖横肋、封阳台蓝灰玻璃/金属百叶及阳台之间窄回退。"
          "南北两端宽度、窗位和层位为估值；屋面、南长墙、基座外铺装、"
          "西南入口与楼牌、道路、树木及室内不动。图证未能确认格栅背后结构。")


def frame(layers):
    _, fs = dorm_frame(layers)
    f = fs[10]
    assert f.n.x < -.999 and f.v.y < -.999 and 39.33 < f.w < 39.35
    return f


def west_materials(noise):
    m = get_mats()
    palettes = {
        "stone":("学17 西墙深色麻面石材","333539","4a4f53",.76,9,128,.0025),
        "clay":("学17 西侧灰金赭砖","a87349","b68658",.82,7,161,.0028),
        "band":("学17 西侧三肋暖棕砖","98724f","b58b64",.79,9,171,.0035),
        "slab":("学17 西侧灰米色阳台底面","aba99a","c2c1ac",.84,8,142,.0018),
        "grille":("学17 西墙近地蓝灰绿金属格栅","4d6264","72888a",.51,8,140,.001,.26),
        "louvre":("学17 西侧窗深银灰百叶","58616a","7b858e",.42,8,163,.0012,.31),
    }
    m.update({k:noise(*v) for k,v in palettes.items()})
    return m


def plinth(f,g,m):
    box=lambda label,mat,*a:f.box(g,B+label,m[mat],*a)
    lo=-.027
    box("深灰石基墙","stone",f.w/2,.060,(BASE+lo)/2,f.w-.02,.15,BASE-lo)
    # A separate surface-mounted ventilated run, not a fence across circulation.
    a0,a1=.35,34.78
    for k in range(16):
        a=a0+(a1-a0)*k/16
        b=a0+(a1-a0)*(k+1)/16
        x=(a+b)/2
        cw=b-a
        box("通风长槽暗背","shadow",x,.187,.450,cw-.02,.065,.47)
        box("接地灰石通风矮基","stone",x,.211,.089,cw,.28,.235)
        for j in range(7):
            box("蓝灰绿底格栅叶","grille",x,.245,.253+j*.060,cw-.065,.043,.019)
        for h in (.214,.660):
            box("连续栅框","grille",x,.251,h,cw,.055,.041)
        box("格栅分格立挺","grille",a+.022,.261,.433,.042,.056,.489)
    box("近地格栅右收边","grille",a1,.253,.433,.045,.054,.487)
    # Raising the stone below the entrance end was not supported; keep the existing plaza.
    for j in range(15):
        a=.36+j*2.332
        b=a+2.332
        u=(a+b)*.5+.058
        tall=j in (12,13,14)
        wh=3.30 if tall else 2.79
        z=2.57 if tall else 2.61
        width=1.075 if tall else 1.20
        pane(f,g,m,B+"基座带亮窗的深槽竖窗",u,.166,z,width,wh,"glass",1)
        for zz in (z+.48,z+1.10):
            box("高竖窗横梃","frame",u,.213,zz,width,.044,.055)
        box("窗下赭棕裙砖","band",u,.157,.968,width+.005,.060,.46 if not tall else .21)
        if not tall:
            box("高窗上水平赭砖短楣","clay",u,.155,4.252,width+.14,.060,.51)
        box("通高石分柱","stone",a+.170,.186,2.495,.650,.234,4.014)


def upper(f,g,m):
    box=lambda label,mat,*a:f.box(g,B+label,m[mat],*a)
    box("全高暖赭实墙","clay",f.w/2,.047,(TOP+BASE)/2,f.w-.02,.103,TOP-BASE-.026)
    for i,(l,r) in enumerate(BAYS):
        w=r-l
        u=(r+l)/2
        box("凸窗分组檐冠","band",u,.419,TOP-.19,w+.03,.82,.193)
        for j in range(STOREYS):
            z=BASE+j*3.195
            d=.835
            box("凸窗浅混凝土承板","slab",u,.392,z+.031,w+.10,1.014,.160)
            box("三线凸窗暖棕窗裙","band",u,d-.015,z+.448,w,.162,.716)
            for k in range(3):
                box("三道独立暖棕横肋","band",u,.949,z+.265+k*.171,w+.018,.075,.054)
            # Each side return is physical glass reveal; don't stack facade windows
            # over another pane or clip them off at an outer corner.
            for p in (l+.059,r-.059):
                box("封窗端部深铝主梃","frame",p,.804,z+1.774,.092,.120,1.955)
                box("封窗侧返浅蓝灰玻","glass2",p,.470,z+1.782,.038,.676,1.87)
                for q in (.187,.452,.765):
                    box("侧返深框","frame",p,q,z+1.782,.066,.048,1.94)
                for zz in (z+.844,z+2.719):
                    box("侧返上下载轨","frame",p,.476,zz,.076,.684,.057)
            a,b=l+.12,r-.12
            lv=(b-a)*(.234 if i in (1,3) else .258)
            # Photo: one louvre panel and offset 3-4 areas of sliding glass.
            x=a+(b-a)*(.40 if i in (0,2,4) else .63)
            for ix,(l0,r0) in enumerate(((a,x-lv/2-.045),(x+lv/2+.045,b))):
                kind="glass2" if (i*7+j*3+ix)%8 in (0,3,4) else "glass"
                pane(f,g,m,B+"不等宽深框封阳台",(l0+r0)/2,d,z+1.776,r0-l0,1.887,kind,1 if ix==0 else 2)
            box("深百叶底板","shadow",x,d,z+1.778,lv,.053,1.908)
            for k in range(20):
                box("逐片金属百叶","louvre",x,d+.048,z+.909+k*.090,lv+.047,.092,.026)
            for off in (-.5,.5):
                box("百叶竖边框","frame",x+off*lv,d+.067,z+1.775,.052,.074,1.966)
            box("窗顶浅灰滴水内翻梁","slab",u,.400,z+2.823,w,.891,.155)
            if i == len(BAYS)-1:
                continue
            a,b=r+.065,BAYS[i+1][0]-.064
            u2=(a+b)*.5
            width=b-a
            box("退槽深赭砖侧躲","band",u2,.112,z+1.46,width,.119,2.73)
            box("退槽窄混凝土地板","slab",u2,.271,z+.087,width,.566,.158)
            pane(f,g,m,B+"退槽侧窗",u2,.216,z+1.738,width-.38,1.87,"glass",1)
            for zz in (z+.387,z+.632,z+.877):
                box("退槽薄暗铜横栏","frame",u2,.503,zz,width-.045,.032,.031)
            for p in (a+.068,u2,b-.068):
                box("退槽栏立挺","frame",p,.503,z+.513,.039,.034,.804)
            if (j,i) in {(1,0),(3,1),(3,3),(6,0),(9,2)}:
                box("少量可辨浅色设备箱","slab",u2+.115,.360,z+.405,.572,.308,.427)
                g.tube(B+"设备暗圆格栅",m["frame"],f.p(u2+.072,.513,z+.405),
                       f.p(u2+.072,.526,z+.405),.131,.131,16)
    # Retain original sign geometry in front of this clean SW margin.
    for u in (.30,34.74):
        f.tube(g,B+"长立缝旁细排水管",m["louvre"],(u,.227,4.7),(u,.227,48.9),.044)


def apply_dorm17_west(scene,parent,layers):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("Do not apply twice to the same file")
    scene.view_layers[0].update()
    f=frame(layers)
    root=root_of(scene)
    legacy=bpy.data.collections[OLD_SCOPE]
    preserved=tuple(o for o in legacy.objects if o.name.startswith(("学17蓝","楼牌可编辑字形")))
    assert len(preserved)==4 and all(o.parent==root for o in preserved)
    superseded=tuple(o for o in legacy.objects if o not in preserved)
    assert superseded and all(o.parent==root for o in superseded)
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["实景来源"]="\n".join(EVIDENCE)
    col["证据界限"]=LIMITS
    col["原体量签名"]=geometry_signature(root)
    col["隐藏旧西墙网格数量"]=len(superseded)
    col["旧西墙可逆"]="西长墙旧对象仅隐藏，四个可编辑蓝白楼牌对象仍可见；原门窗遮罩原样不改。"
    # Preserve legacy objects rather than deleting them; in Blender this can be reversed.
    for o in superseded:
        o.hide_render=o.hide_viewport=True
    g=batches(col)
    m=west_materials(noise)
    plinth(f,g,m)
    upper(f,g,m)
    attach_meshes(g,root)
    for o in col.objects:
        o[OBS]="学17 i10；校方全景 092/093 西墙，094 西南折角定位"
    return col


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_west(bpy.context.scene,None,read_layers(a.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("DORM17_WEST",len(col.objects),col["隐藏旧西墙网格数量"],a.output)

if __name__=="__main__":
    cli()
