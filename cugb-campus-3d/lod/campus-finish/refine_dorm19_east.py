"""B012 east long wall, upper 31.1 m only, from 072/073 and a northeast archive still."""
import argparse
import gzip
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm19_arcades import geometry_signature, root_of
from refine_dorm19_street import frames, mats
from refine_priority_dorms import attach_meshes, dependencies, pane

SCOPE="23f · 学19楼 · 东长墙上部成对灰窗"
MARK="B012东长墙上部图证"
MASK="B012 · 东墙上部之后的旧示意窗"
VG="B012 · 东长墙上部占位窗可逆罩"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
OLD_PAGE="https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html"
OLD_PHOTO="https://docs.kaoyan.com/jpg/01/1213cd796f9c1dd2.jpg"
EVIDENCE=tuple(PANO+f"{p}/imgs/mobile_{side}.jpg"
   for p,side in ((63820791,"r"),(63820792,"l"),(63820792,"u"),(63820793,"f")))+(OLD_PAGE,OLD_PHOTO)
Z_MIN, ROOF, START, STEP, ROWS = 13.65, 44.75, 14.38, 3.065, 10
SOUTH=.81
PITCH=6.35
PAIR_COUNT=6
PIERS=tuple(round(SOUTH+j*PITCH,3) for j in range(PAIR_COUNT+1))
NORTH=44.773
LIMIT=("仅原足迹第4边东长墙，标高13.65–44.75 m：校方072/073实景取南半部，"
       "东北方向存档冬照仅补证同一上部立面的纵列节奏和端列投影，不复刻历史近地层。"
       "高度、逐格位置与阳台深度均为视觉估值，原体量及先前东西真实架空开口保持。")

def frame(data):
    fs=frames(data)
    f=fs[4]
    assert 44.97<f.w<45.01 and f.n.x>.999 and f.v.y>.999
    return f,fs


def east_windows(old,fs):
    src=[old.matrix_world@v.co for v in old.data.vertices]
    def dist2(p,f):
        u=max(0.,min(f.w,(p-f.a).dot(f.v)))
        vec=p-f.p(u,0,0)
        return vec.x**2+vec.y**2
    chosen={}
    for face in old.data.polygons:
        ids=tuple(face.vertices)
        assert len(ids)==4
        pts=[src[i] for i in ids]
        if any(p.z<Z_MIN+.008 for p in pts):continue
        p=sum(pts,Vector())*.25
        if min(range(len(fs)),key=lambda i:dist2(p,fs[i]))==4:
            chosen[face.index]=ids
    return chosen


def generic(root):
    o,=[o for o in root.children if o.type=="MESH" and "示意门窗" in o.name]
    return o


def install_mask(o,fs):
    assert VG not in o.vertex_groups and MASK not in o.modifiers
    assert not o.hide_viewport and not o.hide_render
    f=east_windows(o,fs)
    assert len(f)==120
    other={o.vertex_groups[m.vertex_group].index for m in o.modifiers if m.type=="MASK"}
    ids=sorted(i for q in f.values() for i in q)
    assert len(set(ids))==len(ids) and not any(g.group in other for i in ids for g in o.data.vertices[i].groups)
    grp=o.vertex_groups.new(name=VG);grp.add(ids,1.,"REPLACE")
    mod=o.modifiers.new(MASK,"MASK")
    mod.vertex_group,mod.invert_vertex_group,mod.use_smooth=VG,True,False
    return len(f)


def materials(noise):
    m=mats()
    p={
        "base":("学19 东面橙赭砖","ab6a40","c58a57",.85,8,171,.0035),
        "pier":("学19 东面暖橙竖墩","a76139","ce8952",.83,8,173,.003),
        "ceramic":("学19 东面灰青裙砖","535c5e","747d7d",.74,8,176,.0032),
        "edge":("学19 东侧露明石灰边","777b79","a0a39c",.72,9,157,.002),
        "shade":("学19 东面凹暗烤漆","363e42","5c6668",.61,9,145,.002,.15),
        "window":("学19 东封窗风化白框","bbc6c0","d5d8cd",.58,8,167,.0017,.16),
        "refl":("学19 东向亮银蓝灰玻璃","3f5968","67838b",.31,8,147,.001,.18),
        "pale_glass":("学19 东冷光玻璃","536978","899b9b",.33,8,147,.001,.18),
        "case":("学19 东面可见外机暖灰","8f9692","b0b5a8",.71,8,148,.001),
    }
    m.update({k:noise(*v) for k,v in p.items()})
    # Reuse only names and materials already present; do not mutate old shader graphs.
    m.update(frame=m["window"],glass=m["refl"],glass2=m["pale_glass"])
    return m


def panels():
    for j,(a,b) in enumerate(zip(PIERS,PIERS[1:])):
        mid=(a+b)/2.
        yield j,False,a+.226,mid-.128
        yield j,True,mid+.128,b-.221
    yield PAIR_COUNT,False,PIERS[-1]+.251,NORTH


def broad_wall(f,g,m):
    f.box(g,"学19外东 · 暖砖上部连续墙",m["base"],f.w*.5,.074,(Z_MIN+ROOF-.083)/2,
          f.w-.047,.173,ROOF-.083-Z_MIN)
    f.box(g,"学19外东 · 墙下过渡暗檐口",m["edge"],f.w/2,.287,14.31,f.w-.53,.609,.15)
    f.box(g,"学19外东 · 单面顶边砖带",m["pier"],f.w/2,.154,44.37,f.w-.093,.342,.466)
    # Alternating continuous orange masonry piers and thinner grey seals midpoint
    # the two independent glazed balcony heads. Cornice does not expand to roof.
    for j,u in enumerate(PIERS):
        w=.552 if j==0 else .425
        f.box(g,"学19外东 · 双联组分隔橙砖竖墩",m["pier"],u,.295,29.485,w,.626,30.33)
        f.box(g,"学19外东 · 砖墩窄亮返边",m["base"],u-w*.28,.617,29.49,.084,.085,30.24)
        f.box(g,"学19外东 · 竖墩顶部浅帽",m["edge"],u,.312,44.616,w+.025,.695,.128)
    for a,b in zip(PIERS,PIERS[1:]):
        u=(a+b)/2.
        f.box(g,"学19外东 · 双联中分深灰竖肋",m["shade"],u,.398,29.565,.206,.796,30.13)
        f.box(g,"学19外东 · 暗肋顶部浅帽",m["edge"],u,.380,44.555,.222,.798,.140)


def glazed_balconies(f,g,m):
    for j,second,a,b in panels():
        w=b-a
        u=(a+b)*.5
        end=(j==PAIR_COUNT)
        # Interpret each twin separately, rather than cloning the west wall's
        # uniform full-width balcony. Slight near/far depth recorded as an estimate.
        d=.930 if end else (.826 if second else .859)
        for row in range(ROWS):
            z=START+STEP*row
            f.box(g,"学19外东 · 深灰阳台凹底背墙",m["shade"],u,.372,z+1.382,w-.028,.727,2.74)
            f.box(g,"学19外东 · 阳台暗灰封窗承板",m["ceramic"],u,d*.502,z+.110,w+.043,d*1.056,.220)
            f.box(g,"学19外东 · 突出深灰窗下裙",m["ceramic"],u,d-.093,z+.566,w-.017,.202,.751)
            f.box(g,"学19外东 · 窗裙下阴影滴水线",m["shade"],u,d+.032,z+.274,w+.030,.083,.127)
            f.box(g,"学19外东 · 窗裙上细水平台",m["edge"],u,d+.019,z+.962,w+.029,.137,.107)
            h=1.29
            center=z+1.647
            glaze_w=w-(.274 if end else .229)
            pane(f,g,m,"学19外东 · 成对亮白框蓝灰封窗",u,d+.008,center,glaze_w,h,
                 "glass2" if (j*3+row+second*2)%7==1 else "glass",4 if end else 3)
            # Upper silver transom, visible in the daylight close-ups. Position
            # low reflectance inside white frame keeps the reading dark-gray.
            f.box(g,"学19外东 · 白框短上亮横梃",m["window"],u,d+.046,center+.264,glaze_w+.035,.058,.045)
            for sign in (-1,1):
                f.box(g,"学19外东 · 凹槽雨屏灰侧返",m["shade"],u+sign*(w/2.-.037),.449,center,.103,.769,1.714)
            f.box(g,"学19外东 · 凸玻上暗梁",m["shade"],u,d-.104,center+.796,w+.004,.374,.203)
        # Pale air units only in the few identifiable southern-window niches.
        # North half of the image has glare and later vegetation, not a count.
        for row in (() if end or j>=4 else ((2,4) if second and j in (0,2) else (3,) if not second and j in (1,3) else ())):
            z=START+STEP*row+.642
            ux=u+w*.180
            f.box(g,"学19外东 · 可见零星外机壳",m["case"],ux,d+.025,z,.553,.268,.378)
            g.tube("学19外东 · 外机哑黑圆风罩",m["shade"],
                   f.p(ux+.061,d+.151,z),f.p(ux+.061,d+.175,z),.109,.109,14)
            for k in (-1,0,1):
                f.box(g,"学19外东 · 外机浅格栅",m["case"],ux+.061,d+.176,z+k*.047,.168,.014,.017)


def apply_dorm19_east(scene,parent,data):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("学19楼东长墙上部已存在")
    scene.view_layers[0].update()
    r=root_of(scene)
    assert r["高度 m"]==ROOF and len(r.data.vertices)==24
    f,fs=frame(data)
    collection,Batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["主要依据"]="校方072/r、073/l+u南半全景，东北方向档案冬照核同一上墙；074/f架空转角对照。"
    col["照片来源"]="\n".join(EVIDENCE)
    col["范围及估值"]=LIMIT
    col["原体量签名"]=geometry_signature(r)
    col["东高段停显旧窗"]=install_mask(generic(r),fs)
    g=Batches(col)
    m=materials(noise)
    broad_wall(f,g,m)
    glazed_balconies(f,g,m)
    attach_meshes(g,r)
    for ob in col.objects:
        ob[MARK]="东侧072+073实景和东北冬照；仅上部"
    return col


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as s:return json.load(s)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    c=apply_dorm19_east(scene,None,read_layers(a.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("DORM19_EAST",len(c.objects),c["东高段停显旧窗"],a.output)


if __name__=="__main__":
    cli()
