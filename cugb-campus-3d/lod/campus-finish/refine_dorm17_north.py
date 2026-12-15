"""Editable north long wall of CUGB dorm 17, not a clone of the south basemap."""
import math
import bpy
from mathutils import Vector
from refine_priority_dorms import (attach_meshes, dependencies, louvres, pane,
                                   suppress_generic)
from refine_dorm19_arcades import _surface, geometry_signature

SCOPE="21b · 学17楼 · 北长墙与西段门厅"
VIEW=("学17楼 · 北长墙、低座与门厅",(42.5,332.5,3.0),(68,316.9,7.4),26)
VIEWS={"dorm17-north":VIEW,
       "dorm17-north-full":("学17楼 · 从北侧看完整阳台阵列",(90.0,346.2,18),(71,313,25),22)}
PANO_PREFIX="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE=tuple(PANO_PREFIX+f"{p}/imgs/mobile_{t}.jpg" for p,t in
               ((63820809,"f"),(63820809,"u"),(63820810,"f"),(63820810,"l"),(63820811,"r"),(63820812,"r")))
DOOR_U=36.5
DOOR_W=5.34
UV_LEFT, UV_RIGHT=DOOR_U-DOOR_W/2,DOOR_U+DOOR_W/2
LOW=-.027
STAGE=4.89
FLOORS=14
BAYS=7

def root_of(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B021" and o.get("地图ID")=="w299166889"]
    return root

def frame(data):
    _,_,_,Front=dependencies()
    row,=[x for x in data["buildings"] if x["archive_code"]=="B021" and x["key"]=="w299166889"]
    ring=row["polygon"][0]
    fs=[Front(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    f=fs[11]
    assert len(fs)==12 and f.n.y>.999 and abs(f.w-45.26)<.02
    return f,fs

def get_mats():
    vals={
        "clay":"学17 暖赭主墙","band":"学17 阳台暖褐横肋","slab":"学17 阳台浅底面",
        "core":"学17 西南灰色折角","stone":"学17 基座深色石材","frame":"学17 门窗深灰铝框",
        "glass":"学17 蓝灰玻璃","glass2":"学17 浅蓝灰玻璃","silver":"学17 西南格栅浅灰",
        "shadow":"学17 灰角暗槽","tread":"学17 入口石阶"}
    return {k:bpy.data.materials[v] for k,v in vals.items()}

def opaque_segments(f,g,m):
    f.box(g,"北长墙 · 赭色主墙",m["clay"],f.w/2,.096,(STAGE+49.9)/2,f.w,.206,49.9-STAGE)
    for a,b in ((0.,UV_LEFT),(UV_RIGHT,f.w)):
        f.box(g,"北长墙 · 深灰石门窗基座",m["stone"],(a+b)/2,.087,(LOW+STAGE)/2,b-a,.214,STAGE-LOW)
        f.box(g,"北长墙 · 连续通风踢脚",m["shadow"],(a+b)/2,.220,.405,b-a,.095,.445)
        n=math.ceil((b-a)/2.6)
        p=(b-a)/n
        for j in range(n):
            u=a+p*(j+.5)
            for k in range(8):
                f.box(g,"北长墙 · 金属踢脚长格条",m["silver"],u,.272,.232+k*.041,p-.072,.025,.0125)
            xx=a+p*j
            if j:
                f.box(g,"北长墙 · 石基踢脚分柱",m["stone"],xx,.279,.38,.064,.073,.448)
    def slit_row(a,b,n):
        p=(b-a)/n
        for j in range(n):
            u=a+p*(j+.5)
            ww=p*.57
            pane(f,g,m,"北长墙 · 石基长窗",u,.244,2.63,ww,2.812,"glass2" if j%6==2 else "glass",1)
            f.box(g,"北长墙 · 赭底窗裙",m["band"],u,.238,1.013,ww,.093,.505)
            f.box(g,"北长墙 · 窗上赭色面",m["band"],u,.219,4.375,ww,.112,.66)
            if j:
                f.box(g,"北长墙 · 深灰分柱",m["stone"],a+p*j,.29,2.67,.48,.242,4.04)
    slit_row(.38,UV_LEFT-.29,13)
    slit_row(UV_RIGHT+.24,f.w-.28,4)

def entrance(f,g,m):
    z=2.4
    for u in (UV_LEFT+.24,UV_RIGHT-.24):
        f.box(g,"北门 · 独立深石宽框",m["stone"],u,.39,(STAGE+LOW)/2,.48,.80,STAGE-LOW)
    f.box(g,"北门 · 宽门过梁",m["stone"],DOOR_U,.405,4.63,DOOR_W,.798,.51)
    f.box(g,"北门 · 门洞暗影界面",m["shadow"],DOOR_U,.105,z,DOOR_W-.75,.255,4.12)
    # Set doors behind the exterior stone columns, with three fixed glazed
    # sidelights and a visible head transom rather than shading windows onto the plinth.
    for j in range(4):
        u=DOOR_U+(j-1.5)*.92
        pane(f,g,m,"北门 · 深框玻璃门",u,.318,1.86,.88,2.86,"glass2" if j in (0,3) else "glass",1)
        if j in (1,2):
            f.box(g,"北门 · 小门把",m["silver"],u+(.29 if j==1 else -.29),.407,1.62,.024,.10,.32)
    pane(f,g,m,"北门 · 深框亮窗",DOOR_U,.307,3.749,3.78,.56,"glass",3)
    for j in range(3):
        h=.522-j*.17
        f.box(g,"北门 · 接地三级灰石踏步",m["tread"],DOOR_U,.845+j*.367,
              (h+LOW)/2,DOOR_W+.51,1.48-j*.28,h-LOW)
    f.box(g,"北门 · 独立浅滴水边",m["slab"],DOOR_U,.472,4.93,DOOR_W+.22,.94,.074)

def balconies(f,g,m):
    u0,u1=1.0,f.w-1.15
    p=(u1-u0)/BAYS
    for row in range(FLOORS):
        z=5.03+row*3.09
        for j in range(BAYS):
            u=u0+p*(j+.5)
            pw=p-1.08
            open_u=u+p*.455
            f.box(g,"北高层 · 凸阳台浅混凝土承板",m["slab"],u,.403,z,pw+.11,.935,.189)
            f.box(g,"北高层 · 暖棕封阳台窗裙",m["band"],u,.829,z+.417,pw,.182,.736)
            for k in range(3):
                f.box(g,"北高层 · 连续三道暖棕腰棱",m["band"],u,.948,z+.254+k*.184,pw+.055,.070,.055)
            for off in (-pw/2+.051,pw/2-.051):
                f.box(g,"北高层 · 阳台侧收边",m["band"],u+off,.436,z+.44,.104,.83,.69)
                f.box(g,"北高层 · 封窗回折青玻",m["glass"],u+off,.470,z+1.758,.043,.714,1.884)
            lw=pw*.262
            pane(f,g,m,"北高层 · 深灰框青玻封窗",u-lw*.34,.899,z+1.780,pw-lw-.10,1.955,
                 "glass2" if (j+row)%7 in (1,3) else "glass",2)
            louvres(f,g,m,"北高层 · 窄条深百叶",u+pw*.5-lw*.52,.901,z+1.753,lw-.082,1.845,15)
            if j<BAYS-1:
                f.box(g,"北高层 · 阳台间低挑板",m["slab"],open_u,.307,z,p*.184,.66,.159)
                f.box(g,"北高层 · 狭窄设备壁龛",m["shadow"],open_u,.163,z+1.396,p*.128,.106,2.26)
                for n in range(3):
                    f.box(g,"北高层 · 矮栏杆",m["frame"],open_u,.642,z+.285+n*.249,p*.183,.034,.023)
                for off in (-.43,.43):
                    f.box(g,"北高层 · 栏杆立杆",m["frame"],open_u+off*p*.18,.641,z+.573,.027,.034,.91)
                if row in (0,2) and j in (4,5):
                    f.box(g,"北高层 · 少量可见设备体",m["silver"],open_u,.359,z+.534,.66,.346,.490)
                    g.tube("北高层 · 设备深风口",m["shadow"],
                           f.p(open_u,.535,z+.535),f.p(open_u,.556,z+.535),.157,.157,16)

def apply_dorm17_north(scene,parent,data):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("学17楼北长墙已经存在")
    scene.view_layers[0].update()
    f,fs=frame(data)
    root=root_of(scene)
    collection,Batches,_,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["北长墙依据"]="校方全景 090 f/u、091 f/l；092 r、093 r 作南侧对照，未照抄旧门。"
    col["照片链接"]="\n".join(EVIDENCE)
    col["精度边界"]="在原足迹北长墙（i11）上实现可见北门厅与带肋封阳台，跨距、窗排、压边和踏步估示。不新建东弧面、屋顶、车道、停车设施或内部。"
    col["原体量签名"]=geometry_signature(root)
    col["北墙遮罩窗面"]=suppress_generic(root,fs,{11})
    g=Batches(col)
    m=get_mats()
    opaque_segments(f,g,m);entrance(f,g,m);balconies(f,g,m)
    attach_meshes(g,root)
    return col

def check_dorm17_north(scene,data):
    f,_=frame(data)
    s=scene.view_layers[0];s.update()
    deps=s.depsgraph
    root=root_of(scene);col=bpy.data.collections[SCOPE]
    assert geometry_signature(root)==col["原体量签名"] and len(root.data.vertices)==24
    assert root.get("高度 m")==49.95
    assert all(o.type=='MESH' and o.parent==root and len(o.data.polygons)>2 for o in col.objects)
    groups={o.name:_surface(o,deps) for o in col.objects}
    def face_hit(token,u,z,d0=2.8,d1=0):
        a,b=f.p(u,d0,z),f.p(u,d1,z)
        hit=[]
        for n,bvh in groups.items():
            if bvh is None: continue
            h=bvh.ray_cast(a,(b-a).normalized(),(b-a).length)
            if h[0] is not None: hit.append((h[3],n))
        return bool(hit) and min(hit)[1].startswith(token)
    # Glazing and separators are true mesh relief and not hidden behind the old wall.
    door_rays=0
    for u in (DOOR_U-1.42,DOOR_U-.44,DOOR_U+.49,DOOR_U+1.44):
        assert face_hit("北门 · 深框玻璃门",u,2.27),u
        door_rays+=1
    window_rays=0
    step_bvh=groups["北门 · 接地三级灰石踏步"]
    ground=_surface(scene.objects["OSM 校园地表"],deps)
    for u in (DOOR_U-2.43,DOOR_U,DOOR_U+2.43):
        for dd in (.48,1.65,1.98):
            a=f.p(u,dd,.83)
            h=step_bvh.ray_cast(a,(0,0,-1),.90)
            floor=ground.ray_cast(a,(0,0,-1),.90)
            assert h[0] is not None and h[0].z>.01 and floor[0] is not None,(u,dd)
    p=(f.w-2.15)/BAYS
    for row in (0,4,8,13):
        for j in range(BAYS):
            u=1+p*(j+.5)-.53
            assert face_hit("北高层 · 深灰框青玻封窗",u,5.03+row*3.09+1.81),(row,j,u)
            window_rays+=1
    return dict(facade="north N11",mesh_groups=len(groups),portal_rays=door_rays,
                balcony_glass_rays=window_rays,preserved_archive_vertices=12,step_probes=9)
