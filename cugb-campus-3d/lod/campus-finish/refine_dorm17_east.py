"""Editable, photo-based east long wall for B021 / w299166889 only.

The original structure and other eleven sides are kept. A local modifier masks
only the original east placeholder window quads, so it can be reversed.
"""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm17_north import root_of, get_mats
from refine_priority_dorms import attach_meshes, dependencies, hand_letters, louvres, pane

SCOPE = "21c · 学17楼 · 东长墙错列封阳台与楼牌"
MARK = "B021东长墙图证"
MASK = "隐藏新立面后的示意窗 · 学17东长墙"
VG = "B021 · 东长墙占位窗可逆罩"
PREFIX = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE = tuple(PREFIX + f"{record}/imgs/mobile_{face}.jpg"
                 for record, face in ((63820797,"l"), (63820797,"u"), (63820807,"b"), (63820807,"u")))
LOW, STAGE, ROOF = -.027, 4.19, 49.95
BASE_FLOOR, FLOOR_STEP, ROWS = 4.19, 3.26, 14
# South -> north on original footprint edge i4. One narrow + four wider heads,
# separated by dark recessed bays, not alternating extra storeys.
BAYS = ((5.11,8.21), (10.13,16.29), (18.16,24.10), (26.08,31.98), (33.92,39.88))
# Only ground panels visible through/around the foliage in 078 and 088.
BASE_GLAZING = ((5.83, 7.06), (7.57, 8.83), (9.48, 10.73), (11.22, 12.50),
                (13.29, 14.61), (15.10, 16.38), (18.02, 19.20),
                (30.19, 31.42), (32.04, 33.36), (35.02, 36.26), (37.02, 38.51))
# White outer plate and larger apartment number are separately editable.
PLAQUE_U, PLAQUE_Z, PLAQUE_W, PLAQUE_H = 1.03, 7.12, 1.46, .454
TEXT_CN, TEXT_NUM = "学17楼", "17"
TITLE_CN = "东楼牌可编辑字形 · 学17楼"
TITLE_NUM = "东楼牌可编辑字形 · 17"
LIMITS = ("只重建原足迹 i4 东长墙。两机位可见的暖赭实墙、一窄四宽凸窗、四道退槽、"
          "逐层连续肋带、深石底层、蓝白楼牌与细落水管。平面位置与层高是照片配准估值。"
          "未看清的小徽内纹、小字和树后门不补；保留西、南、北、斜角、屋顶、道路和树木。")


def frame(layers):
    _,_,_,Front = dependencies()
    row, = [r for r in layers["buildings"] if r["archive_code"] == "B021" and r["key"] == "w299166889"]
    ring = row["polygon"][0]
    fs = [Front(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    f = fs[4]
    assert len(fs)==12 and 40.05<f.w<40.10 and f.n.x>.999 and f.v.y>.999
    return f,fs


def placeholder(root):
    old, = [o for o in root.children if "示意门窗" in o.name and o.type=="MESH"]
    return old


def east_placeholder_faces(old,fs):
    points = [old.matrix_world@v.co for v in old.data.vertices]
    def rank(p,f):
        u = min(f.w,max(0.,(p-f.a).dot(f.v)))
        return math.hypot(p.x-f.p(u,0,0).x,p.y-f.p(u,0,0).y)
    east = {}
    for q in old.data.polygons:
        v = tuple(q.vertices)
        assert len(v)==4
        p = sum((points[i] for i in v),Vector())*.25
        if min(range(len(fs)),key=lambda i:rank(p,fs[i]))==4:
            east[q.index] = v
    return east


def mask_placeholders(old,fs):
    verts = sorted(i for v in east_placeholder_faces(old,fs).values() for i in v)
    assert verts and len(set(verts))==len(verts) and not old.hide_render and not old.hide_viewport
    assert VG not in old.vertex_groups and MASK not in old.modifiers
    other = {old.vertex_groups[m.vertex_group].index for m in old.modifiers if m.type=="MASK"}
    assert not any(g.group in other for i in verts for g in old.data.vertices[i].groups)
    group = old.vertex_groups.new(name=VG)
    group.add(verts,1.,"REPLACE")
    mod = old.modifiers.new(MASK,"MASK")
    mod.vertex_group,mod.invert_vertex_group,mod.use_smooth = VG,True,False
    return len(verts)//4


def materials(noise):
    m = get_mats()
    palettes = {
        "brick":("学17 东墙灰金暖砖","9f754e","b68d5e",.82,7,140,.003),
        "tile":("学17 东墙接缝砖蓬","ae8961","c3a075",.78,8,170,.003),
        "groove":("学17 东向凸横带砖","9d7250","b38d67",.76,8,159,.003),
        "tile_end":("学17 东向侧返暖砖","97734d","af8c64",.81,8,157,.003),
        "stone":("学17 东向深灰勒脚","32383b","4d565c",.76,9,143,.003),
        "insert":("学17 东裾暖赭嵌板","ac7b54","be966c",.79,8,154,.003),
        "sill":("学17 东部浅灰阳台底","b0a38b","cec1a8",.85,8,140,.003),
        "recess":("学17 东向退槽深灰砖","554940","756356",.78,7,149,.003),
        "metal":("学17 东槽雾银金属","959a94","b5bbb5",.49,9,178,.002,.30),
        "pipe":("学17 东向浅牙白落水管","bfbdb6","deddd6",.47,9,143,.0015,.12),
        "plate":("学17 东标牌本白","cbd8d7","e1e6de",.67,9,160,.001),
        "logo_blue":("学17 东标牌深蓝","205687","30699b",.61,9,155,.001),
        "text_n":("学17 东标牌墨灰数字","324b51","43585b",.71,10,144,.001),
        "stripe":("学17 东标牌浅蓝横线","63a5b9","86c4d1",.63,9,159,.001),
    }
    m.update({k:noise(*v) for k,v in palettes.items()})
    m["white"]=m["plate"]
    return m


def face_prism(f,g,key,mat,contour,d0,d1):
    k=len(contour)
    v=[f.p(u,d,z) for d in (d0,d1) for u,z in contour]
    faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
    faces.extend((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))
    g.surf(key,mat,v,faces)


def deck(f,g,key,mat,profile,z0,z1):
    k=len(profile)
    v=[f.p(u,d,z) for z in (z0,z1) for u,d in profile]
    faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
    faces.extend((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))
    g.surf(key,mat,v,faces)


def lead(f,g,key,mat,start,end,z,thick,h):
    g.between(key,mat,f.p(*start,z),f.p(*end,z),thick,h)


def continuous_base(f,g,m):
    f.box(g,"东 · 砂赭整墙",m["brick"],f.w/2,.073,(ROOF-.044+STAGE)/2,
          f.w-.025,.167,ROOF-.044-STAGE)
    f.box(g,"东 · 深灰石裙墙",m["stone"],f.w/2,.089,(STAGE+LOW)/2.,f.w-.025,.206,STAGE-LOW)
    f.box(g,"东 · 深石勒脚",m["stone"],f.w/2,.191,(.34+LOW)*.5,f.w-.029,.24,.34-LOW)
    f.box(g,"东 · 阳台以下浅底连续檐带",m["sill"],(f.w+4.97)*.5,.383,STAGE+.13,
          f.w-5.04,.755,.22)
    f.box(g,"东 · 底层檐下暗边",m["recess"],(f.w+4.97)*.5,.276,STAGE-.045,
          f.w-5.03,.461,.19)
    for i in range(16):
        u=5.51+i*2.174
        if u+.36<=f.w:
            f.box(g,"东 · 檐下赭色方夹板",m["insert"],u,.292,STAGE-.34,.707,.438,.44)
    # Readable repetitive openings only. Do not turn any opaque shadows into portals.
    for a,b in BASE_GLAZING:
        u,w=(a+b)/2,b-a
        pane(f,g,m,"东 · 首层窄高玻璃",u,.267,2.134,w,2.29,"glass",2)
        # Visible amber skirt closes the glass below: non-passable even without the model shell.
        f.box(g,"东 · 首层暖赭下嵌板",m["insert"],u,.248,.603,w+.13,.137,.55)
        f.box(g,"东 · 首层暗灰窗间柱",m["stone"],a-.076,.244,2.23,.19,.259,3.46)
    for u in (4.28,):
        f.tube(g,"东 · 浅牙白竖落水管",m["pipe"],(u,.210,.02),(u,.210,47.6),.037)
        for z in (1.07,3.93,8.41,14.32,22.38,31.63,41.09,46.92):
            f.box(g,"东 · 落水管小固定扣",m["metal"],u,.18,z,.11,.146,.043)


def upper(f,g,m):
    for j,(a,b) in enumerate(BAYS):
        is_small=j==0
        shift=.04 if is_small else .50
        depth=.885 if is_small else .942
        d0=.225
        start=a+shift
        width=b-start
        raised=(a,d0); bright=(start,depth); end=(b,depth)
        outline=[(a,-.034),raised,bright,end,(b,-.034)]
        for row in range(ROWS):
            z=BASE_FLOOR+row*FLOOR_STEP
            deck(f,g,"东 · 封阳台实体浅底板",m["sill"],outline,z-.043,z+.231)
            deck(f,g,"东 · 封阳台砖裙",m["tile"],outline,z+.231,z+.962)
            for k in range(4):
                d=.034;h=.068
                pp=(a,d0+d);qq=(start,depth+d);rr=(b,depth+d)
                lead(f,g,"东 · 阳台连续四道赭横肋",m["groove"],pp,qq,z+.32+k*.171,.067,h)
                lead(f,g,"东 · 阳台连续四道赭横肋",m["groove"],qq,rr,z+.32+k*.171,.067,h)
            # Two photographed glass areas surround a vent strip on the broader bay heads.
            L,R=start+.11,b-.097
            bw=R-L
            window_h=1.854
            zw=z+1.925
            if is_small:
                pane(f,g,m,"东 · 南端窄封窗",.5*(L+R),depth-.026,zw,bw,window_h,"glass",2)
            else:
                a2=L+bw*.402
                b2=L+bw*.624
                pane(f,g,m,"东 · 大窗左组",.5*(L+a2),depth-.026,zw,a2-L-.046,window_h,
                     "glass2" if (j+row*2)%5==2 else "glass",2)
                louvres(f,g,m,"东 · 窗间整高深灰百叶",(a2+b2)*.5,depth-.046,zw,b2-a2-.066,window_h,18)
                pane(f,g,m,"东 · 大窗右组",.5*(b2+R),depth-.026,zw,R-b2-.048,window_h,
                     "glass2" if (j*3+row)%6==4 else "glass",2)
                f.box(g,"东 · 百叶分隔边框",m["frame"],a2,depth+.006,zw,.073,.06,window_h+.039)
                f.box(g,"东 · 百叶分隔边框",m["frame"],b2,depth+.006,zw,.073,.06,window_h+.039)
                lead(f,g,"东 · 凸窗转侧窄窗线",m["frame"],(a+.06,d0+.048),(start-.035,depth+.012),
                     zw,.066,window_h)
                lead(f,g,"东 · 凸窗转侧蓝灰窄玻",m["glass"],(a+.076,d0+.070),(start-.071,depth+.027),
                     zw,.053,window_h-.164)
            f.box(g,"东 · 阳台窗端砖边",m["tile_end"],b-.055,.50,z+1.909,.112,.99,2.164)
            f.box(g,"东 · 封窗上灰米色细过梁",m["sill"],(start+b)*.5,depth-.055,z+2.961,
                  width+.015,.177,.168)
        # This strip only caps the attached façade; it is not a new roof surface.
        f.box(g,"东 · 顶部外挑压线",m["tile"],(a+b)*.5,.271,ROOF-.175,b-a,.502,.253)
        if j==0:
            continue
        pa=BAYS[j-1][1]+.015
        pb=a-.017
        f.box(g,"东 · 阳台间窄退槽深墙",m["recess"],(pa+pb)*.5,.174,
              (STAGE+ROOF-.225)/2,pb-pa,.128,ROOF-.225-STAGE)
        for row in range(ROWS):
            z=BASE_FLOOR+row*FLOOR_STEP
            w=pb-pa
            f.box(g,"东 · 退槽阳台悬挑浅底",m["sill"],(pa+pb)*.5,.294,z+.068,w,.561,.231)
            pane(f,g,m,"东 · 退槽内侧蓝灰窄窗",(pa+pb)*.5,.279,z+1.598,w-.28,2.22,"glass",2)
            f.box(g,"东 · 退槽回折砖窗侧",m["tile_end"],pa+.064,.299,z+1.588,.128,.489,2.492)
            for zz in (z+.531,z+.995):
                f.box(g,"东 · 退槽银灰短护栏",m["metal"],(pa+pb)*.5,.529,zz,w-.109,.044,.043)
            for i in (.15,.50,.85):
                f.box(g,"东 · 退槽护栏立梃",m["metal"],pa+i*w,.522,z+.633,.041,.047,.786)


def plaque(f,g,m):
    x,z=PLAQUE_U,PLAQUE_Z
    w,h=PLAQUE_W,PLAQUE_H
    f.box(g,"东楼牌 · 白底长片",m["plate"],x,.179,z,w,.068,h)
    # Visible blue overplate's top-right corner bends down above the white number zone.
    a=x-w/2+.019
    contour=[(a,z-.145),(a+.982,z-.145),(a+.982,z+.028),(a+.957,z+.084),
             (a+.915,z+.136),(a+.858,z+.167),(a+.790,z+.179),(a,z+.179)]
    face_prism(f,g,"东楼牌 · 蓝底右弧角",m["logo_blue"],contour,.211,.241)
    f.box(g,"东楼牌 · 浅蓝实见下横线",m["stripe"],a+.428,.245,z-.067,.794,.011,.020)
    # Round mark's silhouette is visible, the interior graphic is unresolved.
    u=a+.795
    g.tube("东楼牌 · 未辨内纹的浅色徽圈",m["plate"],f.p(u,.240,z+.061),f.p(u,.250,z+.061),.079,.079,20)
    g.tube("东楼牌 · 未辨内纹的圆心蓝色",m["stripe"],f.p(u,.249,z+.061),f.p(u,.255,z+.061),.046,.046,20)
    hand_letters(f,g,m,TEXT_CN,a+.045,z-.031,.168,.244,"white")
    # The plate's upright sans-serif number has no foot on the "1".
    digits=(((.17,.80),(.48,.93),(.48,.10)),((.11,.90),(.83,.90),(.32,.08)))
    for j,stroke in enumerate(digits):
        for p,q in zip(stroke,stroke[1:]):
            F=lambda v:(a+.981+(j+v[0])*.228,.218,z-.168+v[1]*.351)
            f.tube(g,TITLE_NUM,m["text_n"],F(p),F(q),.013)
    # Preserve an independent native mesh object for each text run; no rasterized glyphs.
    for (key,mat),v in list(g.registry.items()):
        if key.startswith("楼牌可编辑字形 · "):
            g.registry["东"+key,mat]=v
            del g.registry[key,mat]


def apply_dorm17_east(scene, parent, layers):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("已有东长墙模块，请勿在同一文件重复生成")
    scene.view_layers[0].update()
    f,fs=frame(layers)
    root=root_of(scene)
    assert root["高度 m"]==ROOF
    collection,Batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["出处"]="校方全景 078 / 6664840 左、上；088 / 6664830 后、上"
    col["可追溯照片"]="\n".join(EVIDENCE)
    col["范围与估值"]=LIMITS
    col["东墙占位遮罩窗面"]=mask_placeholders(placeholder(root),fs)
    b=Batches(col)
    m=materials(noise)
    continuous_base(f,b,m)
    upper(f,b,m)
    plaque(f,b,m)
    attach_meshes(b,root)
    for o in col.objects:
        o[MARK]="078 + 088 岸边全景立面互证"
        if o.name in {TITLE_CN,TITLE_NUM}:
            o["文字"]=TEXT_CN if o.name==TITLE_CN else TEXT_NUM
            o["字向"]="朝东，面向墙从南向北正常阅读；笔划可编辑"
    return col


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as stream:
        return json.load(stream)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    col=apply_dorm17_east(scene,None,read_layers(a.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("DORM17_EAST",len(col.objects),col["东墙占位遮罩窗面"],a.output)


if __name__=="__main__":
    cli()
