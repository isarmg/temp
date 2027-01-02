"""Observed public exterior of CUGB B014/015, no dormitory interiors."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
WELCOME = "https://yingxin.cugb.edu.cn/cugbyx/building_x14.shtml"
VIEWS = {
    "dorm14-court": ("学14楼 · 夏日广场东侧凹庭",(-10.0,194.0,2.7),(16.6,197.0,6.4),21),
    "dorm10-north": ("学10楼 · 朝夏日广场的北长立面",(-5,162.5,2.3),(-30,154.6,6.1),21),
}


def dependencies():
    for root in (HERE.parent/"cugb-campus-3d", HERE.parent.parent, HERE.parent, HERE):
        sys.path[:0] = [str(root),str(root/"lod"),str(root/"lod"/"campus-finish")]
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_1 import Front,condenser
    return collection, Batches, noise_mat, Front, condenser


def materials(noise):
    palette = {
        "b14":("学14庭红砖","9d523d","bb775f",.84,9,150,.006),
        "b14_band":("学14红砖窗下连续带","a95945","c28269",.84,10,150,.005),
        "b10":("学10北面暖红砖","955845","bc7f66",.84,9,131,.006),
        "grid10":("学10灰白层梁与框柱","a0a6a2","c1c5b8",.81,9,147,.006),
        "foot10":("学10深蓝灰石板基脚","485564","68747d",.83,11,158,.006),
        "foot14":("学14暖褐勒脚","876257","a77968",.85,12,143,.004),
        "edge":("门窗阴影凹槽","344348","4c5d62",.73,10,143,.004),
        "frame":("浅灰乳白铝分格","aeae9f","d2d2bf",.59,9,182,.003,.10),
        "glass":("暗绿灰窗玻璃","38535b","6c8586",.24,9,175,.002,.18),
        "screen":("钢制旧护栏网格","646760","92938a",.61,9,145,.001,.20),
        "door10":("学10北门的暖色金属扇","92896e","beb49c",.55,8,146,.002,.26),
        "entry_14":("学14凹庭玻璃门铝框","9ea496","cbd0bc",.47,9,143,.002,.28),
        "ac":("窗边米白风机","bdc0b4","e6e3d1",.71,8,145,.003),
        "dark_wire":("旧外机深灰支架","4c5658","6e776e",.66,8,149,.001),
    }
    m={k:noise(*v) for k,v in palette.items()}
    m["opening"]=m["edge"]
    return m


def opening(e,g,m,tag,x,z,w,h,pane=2,guard=False,d=.104,frame="frame"):
    e.box(g,tag+" · 暗口",m["edge"],x,d-.018,z,w+.10,.052,h+.08)
    e.box(g,tag+" · 玻璃",m["glass"],x,d+.01,z,w-.025,.021,h-.025)
    for j in range(pane+1):
        e.box(g,tag+" · 竖扇",m[frame],x+w*(j/pane-.5),d+.039,z,.051,.062,h+.04)
    for y in (-h/2,h*.23,h/2):
        e.box(g,tag+" · 横扇",m[frame],x,d+.040,z+y,w+.053,.065,.049)
    e.box(g,tag+" · 外挑窗台",m[frame],x,d+.078,z-h/2-.037,w+.13,.197,.078)
    if guard:
        ns=max(4,round(w/.135))
        for j in range(ns+1):
            e.box(g,tag+" · 旧窗护栏",m["screen"],x+w*(j/ns-.5),d+.177,z,.013,.037,h+.03)
        for y in (-h/2,-h*.12,h*.16,h/2):
            e.box(g,tag+" · 护栏横撑",m["screen"],x,d+.18,z+y,w+.04,.037,.024)


def section14(e,g,a,m,condenser,mode,roof,door=False):
    L=e.w
    e.box(g,"庭院墙体 · 暖红砖薄壳",m["b14"],L/2,.045,roof/2,L,.090,roof)
    e.box(g,"庭院首层 · 暖褐砌体基脚",m["foot14"],L/2,.101,.425,L,.137,.85)
    e.box(g,"屋面 · 红褐压边",m["b14_band"],L/2,.096,roof-.078,L+.022,.225,.157)
    if mode=="close":
        columns=max(3,round(L/1.75))
        left=.40; pitch=(L-.80)/columns
        for f in range(5):
            z=1.95+f*2.91
            e.box(g,"翼端封窗下 · 连续厚红砖裙",m["b14_band"],L/2,.123,z-1.11,L,.231,.66)
            for j in range(columns):
                x=left+(j+.5)*pitch
                opening(e,g,m,"翼端横排封窗",x,z,pitch-.040,1.58,pane=2,guard=f==0,d=.153)
    else:
        columns=max(3,round(L/3.20))
        pitch=(L-.68)/columns
        doorbay=columns//2
        for f in range(5):
            z=1.73+f*2.91
            for j in range(columns):
                x=.34+(j+.5)*pitch
                if f==0 and door and j==doorbay:continue
                opening(e,g,m,"庭内离散矩形墙窗",x,z,pitch*.64,1.36,guard=f==0)
                if (f+j*3)%5==2 and f>0:
                    condenser(e,a,m,x+pitch*.20,z-.87,"庭面可见外机 · 布点估设")
            if f>0:
                e.box(g,"庭内层间浅色窄滴水线",m["frame"],L/2,.084,z-.78,L,.119,.080)
        if door:
            x=.34+(doorbay+.5)*pitch
            opening(e,g,m,"凹庭已见玻璃入口",x,1.22,2.56,2.28,pane=4,d=.171,frame="entry_14")
            e.box(g,"凹庭入口 · 门头浅砖楣",m["b14_band"],x,.228,2.47,2.94,.462,.159)
            e.box(g,"凹庭入口 · 石门槛",m["foot14"],x,.517,.089,2.85,.94,.178)


SOUTH14_PREFIX = "学14南外墙首层"
SOUTH14_WALL = (1, 2)


def south14_near_corner(e, g, m):
    """Part visible in both 2023 panorama stations; dimensions estimated."""
    assert e.n.y < -.99 and 31 < e.w < 32
    start, end, z = e.w - 6.28, e.w - .28, 1.91
    w, mid = end - start, (start + end) / 2
    def box(label, material, *dims):
        e.box(g, SOUTH14_PREFIX + " · " + label, m[material], *dims)
    box("窗洞阴影底", "edge", mid, .018, z, w+.035, .106, 1.63)
    box("玻璃", "glass", mid, .082, z, w, .035, 1.58)
    for j in range(7):
        box("乳白竖框", "frame", start+j*w/6, .110, z, .046, .045, 1.62)
    for h in (-.79,.19,.79):
        box("乳白横框", "frame", mid, .110, z+h, w+.046, .045, .048)
    for j in range(41):
        box("钢护栏竖条", "screen", start+j*w/40, .243, z, .014, .032, 1.57)
    for h in (-.79,-.23,.33,.79):
        box("钢护栏横档", "screen", mid, .243, z+h, w+.032, .034, .023)
    for j in range(4):
        for h in (-.79,.79):
            box("护栏支座", "screen", start+j*w/3, .120, z+h, .042, .262, .033)


def section10(e,g,a,m,condenser,mode,roof,door=None):
    L=e.w
    e.box(g,"北面暖砖墙薄壳",m["b10"],L/2,.051,roof/2,L,.102,roof)
    e.box(g,"北面深蓝灰板石勒脚",m["foot10"],L/2,.114,.68,L,.178,1.36)
    for z in (.52,1.02):
        e.box(g,"石板横缝",m["dark_wire"],L/2,.207,z,L,.009,.014)
    e.box(g,"北面薄挑屋檐",m["grid10"],L/2,.17,roof-.096,L+.17,.350,.191)
    for z in (3.08,5.97,8.86,11.75,14.62):
        e.box(g,"浅灰腰线 · 层梁",m["grid10"],L/2,.174,z,L,.289,.205)
    columns=max(3,round(L/(3.28 if mode=="north" else 3.05)))
    pitch=(L-.71)/columns
    doorbay=int(columns*door) if door is not None else -1
    for j in range(columns+1):
        x=.355+j*pitch
        e.box(g,"浅灰立筋 · 砖面网架",m["grid10"],x,.186,8.24,.27,.300,13.60)
    for j in range(columns):
        x=.355+(j+.5)*pitch
        for f in range(5):
            z=2.08+f*2.89
            if f==0 and j==doorbay: continue
            opening(e,g,m,"红砖框格内灰窗",x,z,pitch*.60,1.30,pane=2,guard=mode=="north",d=.181)
            if (f*7+j)%4==1:
                condenser(e,a,m,x+pitch*.33,z-.30,"北面窗侧可见外机 · 布点估设")
    if doorbay>=0:
        x=.355+(doorbay+.5)*pitch
        e.box(g,"北面已见门口 · 深灰石门框",m["foot10"],x,.345,1.60,pitch+.45,.680,3.20)
        opening(e,g,m,"北面已见门口 · 暖金属多格门",x,1.51,pitch*.72,2.82,pane=4,d=.687,frame="door10")
        e.box(g,"北面已见门口 · 连续深石门罩",m["foot10"],x,.66,3.28,pitch+.88,1.23,.31)
        e.box(g,"北面已见门口 · 门槛",m["foot10"],x,.78,.06,pitch*.93,.71,.119)


WEST10_PREFIX = "学10西短面挑阳台"
WEST10_LEVELS = (5.15, 8.12, 11.09)
WEST10_FACE = (10, 11)


def west10_balconies(e, g, m):
    """Only the three photographed balconies and visible recess shadows."""
    assert e.n.x < -.99 and 15.4 < e.w < 15.7
    u, w, d = e.w * .51, 2.72, .82

    def box(part, mat, *dims):
        e.box(g, WEST10_PREFIX + " · " + part, m[mat], *dims)

    for z in WEST10_LEVELS:
        box("开口阴影", "edge", u, .040, z+1.19, 1.72, .073, 2.29)
        for flank in (-1, 1):
            box("灰框立边", "grid10", u+flank*.895, .096, z+1.19, .16, .15, 2.41)
        box("灰框顶楣", "grid10", u, .095, z+2.39, 1.95, .15, .17)
        box("挑板", "grid10", u, .40, z-.097, w+.17, .86, .194)
        box("前墙下部", "grid10", u, d-.058, z+.335, w, .116, .67)
        box("上沿", "grid10", u, d-.058, z+.942, w+.025, .144, .092)
        for dx in (-w/2+.095, 0., w/2-.095):
            box("前窗眼分隔", "grid10", u+dx, d-.058, z+.786, .182, .117, .24)
        for side in (-1, 1):
            box("端返墙", "grid10", u+side*(w/2-.056), .383, z+.468, .112, .766, .936)


def apply_dorm_east(scene,parent,data):
    collection,Batches,noise,Front,condenser=dependencies()
    root=collection("19 · 学14楼、学10楼 · 夏日广场周边可见立面",parent)
    root["证据范围"]=PANO+"；B014 104/6664814凹庭，105/6664813/r与114/6664804/r南外墙；B015 105/6664813、106/6664812、113/6664805；西短面107/6664811/f与108/6664810/l。"
    spec=(("B014","w244249225","学14楼"),("B015","w244249226","学10楼"))
    for code,key,name in spec:
        assert not bpy.data.collections.get(code+" · 宿舍公开外立面")
        r=next(b for b in data["buildings"] if b["archive_code"]==code);assert r["key"]==key
        o=next(x for x in scene.objects if x.get("档案编号")==code and x.get("地图ID")==key)
        group=collection(code+" · 宿舍公开外立面",root)
        old=[x for x in o.children_recursive if x.type=="MESH"]
        for x in old:
            x.hide_render = x.hide_viewport = True
        group["旧示意面隐藏"]=len(old)
        o["现状身份"]=name+" · 学院路校区；不与教14/其他北京高校同名楼混用"
        if code=="B014":
            o["层级证据"]=WELCOME+" ；校方说明5层、临夏日广场"
            o["主立面证据"]="104凹庭向东与114北南侧对照：红砖、独立窗列及翼端封窗；仅一个可见入口，非主入口认定。南外墙东端首层护栏窗另核105/114反向视角。"
        else:
            o["层级证据"]="北面旧五排窗为历史估配；东北翼按114/f及113/r实景另作四层校正，其他区域待证。"
            o["主立面证据"]="105/106为朝广场南看北长建面，113为另一侧佐证；已见的深灰门为局部入口，不认定为正门。西短面三层挑阳台经107/108两视角核对。"
        o["来源"]=root["证据范围"]
        o["存疑"]="孔位、局部标高、细部尺寸为估设；无标牌、室内、门禁、住户细节；未见的背面保持原楼体。"
        roof=r["height"]
        poly=r["polygon"][0]
        g=Batches(collection("01 · 公共可辨立面",group))
        a=Batches(collection("02 · 可编辑窗侧外机",group))
        low=Batches(collection("03 · 可见性较低的近角延伸",group))
        m=materials(noise)
        def edge(i,j):return Front(poly[j],poly[i])
        if code=="B014":
            assert edge(4,5).n.x<-.99 and edge(3,4).n.y>.99 and edge(5,6).n.y<-.99
            section14(edge(4,5),g,a,m,condenser,"flat",roof,True)
            section14(edge(3,4),g,a,m,condenser,"close",roof)
            section14(edge(5,6),g,a,m,condenser,"flat",roof)
            section14(edge(2,3),g,a,m,condenser,"close",roof)
            section14(edge(6,7),low,a,m,condenser,"close",roof)
            south14_near_corner(edge(*SOUTH14_WALL), low, m)
        else:
            assert edge(1,2).n.y>.99 and edge(3,4).n.y>.99
            section10(edge(1,2),g,a,m,condenser,"north",roof,door=.24)
            section10(edge(3,4),g,a,m,condenser,"north",roof)
            section10(edge(11,0),low,a,m,condenser,"return",roof)
            section10(edge(4,5),low,a,m,condenser,"return",roof)
            west10_balconies(edge(*WEST10_FACE), g, m)
        for batch in (g,a,low):
            for x in batch.flush():
                world=x.matrix_world.copy();x.parent=o;x.matrix_parent_inverse=o.matrix_world.inverted();x.matrix_world=world
    return root


def cli():
    arg=argparse.ArgumentParser()
    arg.add_argument("--layers",type=Path,required=True)
    arg.add_argument("--out",type=Path,required=True)
    arg.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=arg.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    group=apply_dorm_east(scene,scene.collection,json.load(gzip.open(a.layers,"rt")))
    print("Editable B014/B015",[(r.name,len(r.all_objects)) for r in group.children])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for view in a.views:
        title,eye,at,lens=VIEWS[view]
        bpy.ops.object.camera_add(location=eye)
        camera=bpy.context.object;camera.name=title;camera.data.lens=lens
        camera.rotation_euler=(Vector(at)-camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=camera
        scene.render.engine="CYCLES";scene.cycles.samples=26;scene.cycles.use_denoising=False
        scene.render.resolution_x=1060;scene.render.resolution_y=720
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(view+".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    cli()
