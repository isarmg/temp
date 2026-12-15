"""B012's exterior west wall on Zhongbei Road, mapped from paired official panoramas."""
from __future__ import annotations
import bpy
from refine_priority_dorms import attach_meshes,dependencies,pane
from refine_dorm19_arcades import WEST, TOP, _surface, geometry_signature, root_of
from refine_dorm19_street import frames,mats

SCOPE="23e · 学19楼 · 中北路西立面"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE=tuple(PANO+f"{p}/imgs/mobile_{face}.jpg" for p,face in
               ((63820797,"f"),(63820797,"u"),(63820807,"r"),(63820807,"u"),(63820807,"f")))
VIEWS={"dorm19-west-exterior":("学19楼 · 中北路外西墙",(121.3,286.0,12.1),(145.9,304.1,18.5),20)}
HEIGHT=44.75
FLOOR=-.027
SIDES_KEEP_NORTH=10.90

def setup(data):
    f=frames(data)[10]
    assert f.n.x<-.999 and abs(f.w-46.55)<.04
    def y2u(y):return (y-f.a.y)/f.v.y
    u0,u1=y2u(WEST[3]),y2u(WEST[2])
    # Give panels a small lateral buffer at the real west arcade opening.
    assert SIDES_KEEP_NORTH<u0<u1<f.w
    return f,u0,u1

def upper(f,g,m):
    top=TOP["西"]
    f.box(g,"学19外西 · 暖赭上部基墙",m["wall"],f.w/2,.061,(HEIGHT+top)/2,
          f.w,.134,HEIGHT-top)
    p=(f.w-3.5)/10
    # The deep grey balcony projection reads quite differently from B021's
    # warm corten/brown apron; retain the narrow red piers seen from both ends.
    for j in range(10):
        u=1.02+(j+.5)*p
        for k in range(9):
            zz=16.25+k*3.05
            w=p*.755
            f.box(g,"学19外西 · 凸阳台深灰背衬",m["bar"],u,.218,zz+1.238,w+.20,.572,2.546)
            f.box(g,"学19外西 · 深灰凸阳台承板",m["bar"],u,.474,zz+.039,w+.250,.884,.184)
            f.box(g,"学19外西 · 凸阳台深灰窗裙",m["bar"],u,.621,zz+.455,w+.031,.592,.765)
            pane(f,g,m,"学19外西 · 上层蓝灰封阳台",u-.03,.908,zz+1.654,w-.25,1.387,
                 "glass2" if (j+k*2)%5==2 else "glass",2)
            for q in (-1,1):
                f.box(g,"学19外西 · 凸窗深灰回框",m["bar"],u+q*w*.487,.541,zz+1.712,.135,.766,1.41)
            f.box(g,"学19外西 · 赭色阳台间竖壁",m["wall"],u+p*.47,.120,zz+1.44,.242,.263,2.84)
            if j in (0,9):
                f.box(g,"学19外西 · 端列窄槽深色反边",m["dark"],u-p*.382,.246,zz+1.46,.094,.352,2.56)
    f.box(g,"学19外西 · 女儿墙下窄反边",m["bar"],f.w/2,.151,44.55,f.w-.165,.302,.093)

def lower(f,g,m,u0,u1):
    top=TOP["西"]
    for a,b in ((SIDES_KEEP_NORTH,u0-.16),(u1+.16,f.w)):
        f.box(g,"学19外西 · 两侧保留低段暖砖",m["wall"],(a+b)/2,.063,(FLOOR+top)/2,b-a,.141,top-FLOOR)
    # The low dark stone and ordinary window band is just north of the walkway;
    # the photographed northern vehicle entries are deliberately not inferred
    # from the general wall profile or assigned a fictional garage geometry.
    a,b=SIDES_KEEP_NORTH,u0-.39
    f.box(g,"学19外西 · 低层深石外基",m["stone"],(a+b)/2,.139,1.58,b-a,.248,3.178)
    widths=(b-a)/5
    for j in range(5):
        u=a+(j+.48)*widths
        pane(f,g,m,"学19外西 · 深石段白框窗",u,.292,2.14,widths*.70,1.58,
             "glass2" if j==2 else "glass",3)
        f.box(g,"学19外西 · 深灰墙墩",m["stone"],u-widths*.40,.204,1.59,.272,.238,3.18)
    f.box(g,"学19外西 · 北段外石细线",m["slab"],(a+b)/2,.216,3.279,b-a,.184,.087)
    # Visible white individual window walls in the three low storey-like
    # rows below the projecting upper façade, not an asserted count of storeys.
    p=(f.w-3.5)/10
    for j in range(10):
        u=1.02+(j+.5)*p
        for k,z in enumerate((6.54,9.86,13.21)):
            if 1<=j<=9 or k>=1:
                pane(f,g,m,"学19外西 · 暖砖白框普通窗",u,.197,z,p*.62,1.736,
                     "glass2" if (j+k)%6==1 else "glass",2)
                f.box(g,"学19外西 · 低窗浅石滴水台",m["slab"],u,.247,z-.954,p*.71,.214,.106)
            if (j+3*k)%7==2:
                # Only sparse unbranded equipment bodies where the panorama shows condensers.
                f.box(g,"学19外西 · 可见零星外机",m["slab"],u+p*.22,.299,z-1.201,.61,.356,.401)
                g.tube("学19外西 · 外机深风口",m["bar"],f.p(u+p*.22,.47,z-1.20),
                       f.p(u+p*.22,.487,z-1.20),.123,.123,16)

def mask_west(root,f,u0,u1):
    old,=[o for o in root.children if "示意门窗" in o.name]
    selected=[]
    for tri in old.data.polygons:
        xyz=[old.matrix_world@old.data.vertices[j].co for j in tri.vertices]
        if not all(abs((v-f.a).dot(f.n))<.185 for v in xyz):continue
        u=sum((v-f.a).dot(f.v) for v in xyz)/len(xyz)
        if not (0<u<f.w):continue
        z=min(v.z for v in xyz)
        in_opening=(u0-.30<u<u1+.30)
        if z<4.55 and (u<SIDES_KEEP_NORTH or in_opening):
            # The earlier arcade mask stays in force; do not replace either
            # the portal mask or the separate little-known garage-end base.
            continue
        selected.extend(tri.vertices)
    if selected:
        attr=old.vertex_groups.new(name="B012 · 外西实墙替换区")
        attr.add(sorted(set(selected)),1.0,"REPLACE")
        mod=old.modifiers.new("B012 · 外西实墙后旧示意窗遮罩","MASK")
        mod.vertex_group=attr.name;mod.invert_vertex_group=True
    return len(selected)//4

def apply_dorm19_west(scene,parent,data):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("B012 中北路西墙已处理")
    scene.view_layers[0].update()
    f,u0,u1=setup(data);root=root_of(scene)
    collection,Batches,_,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["证据链接"]="\n".join(EVIDENCE)
    col["已处理"]="中北路外西长墙 i10；暖赭竖砖，深灰凸阳台、蓝灰封窗与低白框窗、北段深石基。"
    col["尚未处理"]="靠中北门低段照片显示车库进出牌和洞口，幅面与坡道仍未测。本批未把这段画成新入口。保持原中段通廊和尽端。"
    col["原体量签名"]=geometry_signature(root)
    col["停显之旧窗组数量"]=mask_west(root,f,u0,u1)
    g=Batches(col);m=mats()
    upper(f,g,m);lower(f,g,m,u0,u1)
    attach_meshes(g,root)
    return col

def check_dorm19_west(scene,data):
    v=scene.view_layers[0];v.update()
    d=v.depsgraph
    r=root_of(scene);col=bpy.data.collections[SCOPE];f,u0,u1=setup(data)
    assert geometry_signature(r)==col["原体量签名"] and len(r.data.vertices)==24
    assert abs(r["高度 m"]-44.75)<1.e-5
    assert col["停显之旧窗组数量"]>100
    all_bvhs={o.name:_surface(o,d) for o in col.objects}
    assert all(o.parent==r and o.type=="MESH" for o in col.objects)
    def hit(u,z):
        a,b=f.p(u,1.50,z),f.p(u,-.035,z)
        out=[]
        for n,t in all_bvhs.items():
            if t:
                q=t.ray_cast(a,(b-a).normalized(),(b-a).length)
                if q[0] is not None:out.append((q[3],n))
        return min(out)[1] if out else None
    p=(f.w-3.5)/10
    for j in range(10):
        u=1.02+(j+.49)*p-.30
        for k in (0,4,8):
            assert (hit(u,16.25+k*3.05+1.82) or "").startswith("学19外西 · 上层蓝灰封阳台 · 玻璃"),(j,k)
        if j>0:
            for z in (6.68,9.99,13.34):
                assert (hit(u,z) or "").startswith("学19外西 · 暖砖白框普通窗 · 玻璃"),(j,z)
    for u in (u0+.22,(u0+u1)/2,u1-.21):
        for z in (.25,1.92,3.16,4.55):
            assert hit(u,z) is None,(u,z,hit(u,z))
    assert hit(SIDES_KEEP_NORTH-1,2.22) is None
    return dict(editable_mesh_groups=len(col.objects),visible_facade="west i10",balcony_glass_probes=30,
                plain_window_probes=27,arcade_front_layer_clear_probes=12,raw_footprint_points=12)
