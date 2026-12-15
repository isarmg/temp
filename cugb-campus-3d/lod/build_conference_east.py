"""Editable Blender scene: only B023 and the campus to its east."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path[:0]=[str(HERE),str(ROOT)]
from build_blender import collection,mesh,cube,prism,surface,in_ring
import build_east_gate as gate
from satellite_layer import add_satellite

EAST=HERE/"conference-east"
R=random.Random(39107)
SLOPE=-.039920623
BORDER=-105.427784

def east(x,y):
    return x>=BORDER+SLOPE*y-.012

def camera(group,name,loc,target,lens):
    c=bpy.data.cameras.new(name); c.lens=lens;c.sensor_width=36;c.clip_end=1800
    ob=bpy.data.objects.new(name,c);group.objects.link(ob)
    ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob

def conference(group,m):
    """Recognisable structural composition, no purported measured elevation."""
    old=next(o for o in bpy.context.scene.objects if o.get("地图ID")=="w299166909")
    for o in list(old.children_recursive):bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.objects.remove(old,do_unlink=True)
    parent=bpy.data.objects.new("B023 · 地大国际会议中心 · 照片参照",None)
    group.objects.link(parent)
    parent["档案编号"]="B023"; parent["地图ID"]="w299166909"
    parent["高度来源"]="照片体量估设；无公开实测高度，旧 OSM 层数不用于整体拉高。"
    parent["基础范围"]="保留整栋，西侧不创建广场、背景建筑或道路。"
    parent["立面资料"]="https://www.cugb.edu.cn/xyfg2/39107.jhtml"
    batch=gate.Batches(group)
    c=(-140.02,169.54);a=math.atan(.04)
    def w(x,y,z):
        return (c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a),z)
    def box(name,mat,x,y,z,dx,dy,dz):
        batch.box(name,m[mat],*w(x,y,z),dx,dy,dz,a)
    # North tower and a lower south building, not a solid block at the OSM levels.
    tower=43.8
    box("北楼 · 石材主塔","limestone",10.8,22.4,tower/2,31,43.8,tower)
    box("西侧通高洞口 · 北端实体","limestone",-16.0,38.9,tower/2,22.0,10.8,tower)
    box("西侧门框 · 南石柱","limestone",-24.0,4.6,tower/2,5.1,6.0,tower)
    box("通高石门框 · 顶部门梁","limestone",-22.6,21.8,tower-2.7,8.3,40.0,5.4)
    box("门框背后深色顶板","soffit",-13.1,20.4,tower-4.3,15.6,27.7,.48)
    box("框内竖向内凹玻璃","facade_glass",-5.28,20.2,19.5,.20,27.8,35.9)
    for i in range(15):
        yy=6.55+i*1.94
        box("框内玻璃 · 立挺","dark_brass",-5.49,yy,19.5,.19,.083,36.1)
    for j in range(12):
        zz=2.18+j*3.12
        box("框内玻璃 · 横格栅","dark_brass",-5.46,20.1,zz,.19,28.1,.12)
    for i in range(9):
        yy=6.1+i*3.52
        box("框顶半透网状构件","dark_brass",-14.5,yy,tower-4.08,15.8,.126,.17)
    for i in range(9):
        xx=-22.3+i*1.96
        box("框顶半透网状构件","dark_brass",xx,20.4,tower-4.09,.128,28.3,.16)
    # East elevation and the visible north/south side are built with deep returns.
    for east in (True,False):
        for j in range(12):
            z=3.9+3.25*j
            if east: bays=[3.8+i*4.34 for i in range(10)];xx=26.33
            else: bays=[35.1+i*2.94 for i in range(3)];xx=-27.1
            for y in bays:
                k="东侧" if east else "西侧北端"
                box(k+" · recessed windows","soffit",xx,y,z,.23,2.71,2.34)
                box(k+" · blue-gray glass","facade_glass",xx+(.14 if east else -.14),y,z,.08,2.47,2.08)
                box(k+" · vertical metal mullions","dark_brass",xx+(.23 if east else -.23),y,z,.12,.087,2.16)
                box(k+" · deep horizontal stone sill","limestone",xx+(.64 if east else -.64),y,z-1.13,1.28,2.86,.19)
    for side in (-1,1):
        yy=44.3 if side==1 else .38
        for j in range(12):
            z=4.2+j*3.24
            for i in range(7):
                xx=-1.5+i*4.0
                box("侧立面窗洞与退台","soffit",xx,yy+side*.1,z,2.60,.21,2.39)
                box("侧立面蓝灰双层窗","facade_glass",xx,yy+side*.24,z,2.43,.08,2.13)
                box("侧立面分格窗梃","dark_brass",xx,yy+side*.33,z,.11,.15,2.18)
                box("侧立面石材水平窗台","limestone",xx,yy+side*.48,z-1.18,2.91,.96,.19)
    # Thin visible cladding joints on the camera-facing tower frame.
    for xx in (-24.7,-17.6,-9.0,-2.6):
        for j in range(12):
            z=3.45+j*3.46
            box("北侧浅米色石材分缝","mortar",xx,44.37,z,6.35,.025,.019)
    for j in range(10):
        box("门框下沿的竖缝","mortar",-26.79,5.4+j*3.76,tower-3.28,.02,.022,4.16)
    # Low southern auditorium volume; no fabricated interior or western plaza.
    box("南楼 · 低层会堂和入口基座","limestone",.50,-22.25,5.7,52.5,44.3,11.4)
    box("南楼 · 入口深色玻璃带","facade_glass",-26.0,-22.1,3.02,.18,37.5,5.12)
    for i in range(15):
        box("南楼 · 西侧入口竖梃","dark_brass",-26.17,-38.25+i*2.27,3.04,.15,.106,5.37)
    box("南楼 · 大型线性雨棚","soffit",-23.7,-23.2,5.96,7.66,39.1,.65)
    box("南楼 · 雨棚浅石压边","limestone",-27.21,-23.2,6.08,1.08,39.06,.19)
    for i in range(6):
        xx=-26.58;yy=-40.1+i*6.45
        batch.tube("南楼雨棚承托 · 圆石柱",m["limestone"],w(xx,yy,.17),w(xx,yy,5.61),.385,.385,14)
    for i in range(12):
        y=-42.9+i*3.62
        box("南楼朝东玻璃与隔柱","facade_glass",26.8,y,3.43,.16,2.91,5.05)
        box("南楼朝东竖向框","dark_brass",26.92,y-1.50,3.43,.17,.09,5.09)
        box("南楼二层窗带","facade_glass",26.8,y,8.53,.16,2.91,2.63)
    box("北向餐厅口 · 首层玻璃示意","facade_glass",-.25,44.535,2.32,14,.20,4.21)
    box("北向餐厅口 · 轻质入口构件","soffit",-.25,44.12,4.68,15.7,1.27,.22)
    for ob in batch.flush():ob.parent=parent
    parent["视觉体量顶高估计 m"]=tower

def dining_facade(group,m,data):
    """Grouped blue-glass east frontage, based on the official dining photo."""
    item=next(b for b in data["buildings"] if b["key"]=="w627109330")
    root=next(o for o in bpy.context.scene.objects if o.get("地图ID")==item["key"])
    root["东立面照片"]="https://www.cugb.edu.cn/xyfg2/39115.jhtml"
    root["东立面尺寸"]="轮廓来自地图；局部弧度、分格宽度和线脚按照片估设。"
    batch=gate.Batches(group)
    y0=202.15
    def point(y): return -50.94 + 1.28*(1-((y-y0)/12.25)**2)
    def plate(name,mat,y,z,w,h,offset=.0,depth=.24):
        slope=(point(y+.1)-point(y-.1))/.2
        batch.box(name,m[mat],point(y)+offset,y,z,depth,w,h,-math.atan(slope))
    for y in (184.45,219.65):
        batch.box("餐饮楼砖红两翼 · 照片参照",m["dining_brick"],-50.76,y,7.6,.48,4.2,15.1)
    for j in range(16):
        y=y0-11.72+j*1.56
        for k in range(4):
            z=.68+k*3.59
            plate("餐饮楼弧面玻璃", "facade_glass", y,z+1.52,1.58,2.96)
            plate("餐饮楼奶油白楼层带", "limestone", y,z+3.10,1.62,.42,.12,.34)
        plate("餐饮楼分樘铝框", "dark_brass", y-.78,7.86,.081,13.9,.19,.1)
    for y in (189.92,196.02,202.15,208.28,214.36):
        plate("餐饮楼浅石竖向柱","limestone",y,7.59,.34,15.04,.33,.62)
    for ob in batch.flush(): ob.parent=root

def plazas_and_axis(L,m,data):
    surfgroup=collection("东片区路面 · 现有线位和现场材质区分",L)
    props=collection("夏日广场 · 花岗岩板、树池和紫藤廊架",L)
    route=collection("摇篮路 · 高杨、路缘和长椅",L)
    plaza=next(s for s in data["area_surfaces"] if s["key"]=="w244249224")
    ring=plaza["polygon"]
    surface("夏日广场 · 米制花岗岩板铺纹",ring,.172,surfgroup,m["pavers"])
    batch=gate.Batches(props)
    # East-only placement; photographed/official descriptions determine typology, not dimensions.
    for x in (-40.0,-31.7,-23.4,-15.1):
        if east(x,167.2):
            for y in (164.9,170.3):
                batch.box("广场南侧廊架 · 淡石柱",m["limestone"],x,y,1.68,.44,.44,3.36)
    for y in (164.9,170.3):
        batch.box("紫藤廊 · 木色主梁",m["wood"],-27.55,y,3.41,27.05,.17,.24)
    for j in range(21):
        x=-40.12+j*1.24
        batch.box("紫藤廊 · 横梁",m["wood"],x,167.6,3.50,.113,6.08,.122)
        for i in range(7):
            xx=x+R.uniform(-.57,.57);yy=167.6+R.uniform(-2.84,2.75)
            batch.ellipsoid("紫藤叶幕",m["poplar_leaf"+str(i%3)],xx,yy,3.4+R.uniform(-.3,.22),R.uniform(.19,.53),R.uniform(.18,.56),R.uniform(.09,.38),7,4)
            if R.random()<.42:
                batch.ellipsoid("紫藤花序 ·季节示意",m["wisteria"],xx,yy,3.05,.075,.075,R.uniform(.09,.24),6,3)
    for x,y in [(-34.1,170.8),(-24.1,170.8),(-12.8,180.1),(-6.8,210.5)]:
        for i in range(4):
            batch.box("广场长椅 · 木座板",m["wood"],x,y-.205+i*.143,.49,1.84,.112,.053)
        for xx in (x-.65,x+.65):
            batch.box("广场长椅 · 石支座",m["plinth"],xx,y,.248,.102,.43,.49)
    batch.flush()
    # Apply physically sized surface materials to actual map paths, not a generic
    # colour pass. Do not create any road segments west of the scope line.
    named={"摇篮路","中北路","地大南路","成府路","学院路"}
    for ob in bpy.context.scene.objects:
        if ob.type!="MESH" or not ob.data.materials:continue
        old=ob.data.materials[0].name
        if ob.name.startswith("夏日广场"):ob.data.materials[0]=m["pavers"]
        elif any(ob.name.startswith(t) for t in named):ob.data.materials[0]=m["asphalt"]
        elif old in {"步道","广场铺装"}:ob.data.materials[0]=m["pavers"]
        elif old in {"校园地表","街区留白"}:ob.data.materials[0]=m["terrain"]
        elif old in {"车行道","街道"}:ob.data.materials[0]=m["asphalt"]
        elif old in {"运动草坪","绿地","草地"}:ob.data.materials[0]=m["lawn"]
        elif old=="概念玻璃立面":ob.data.materials[0]=m["facade_glass"]
    arterial=next(r["polygon"][0] for r in data["road_surfaces"] if r["name"]=="摇篮路")
    campus=data["campus"][0]
    building_rings=[item["polygon"][0] for item in data["buildings"]]
    def cross_at(x):
        ys=[]
        for (a,b),(c,d) in zip(arterial,arterial[1:]+arterial[:1]):
            if (a<=x<c) or (c<=x<a):
                ys.append(b+(d-b)*(x-a)/(c-a))
        if len(ys)<2:return None
        return min(ys),max(ys)
    paths=gate.Batches(route)
    def plant(x,y,height,i):
        paths.tube("摇篮路高杨 · 树皮",m["bark"],(x,y,.06),(x+.11,y-.16,height*.81),.24,.072,11)
        shade=i%3
        for a in range(7):
            z=height*(.37+.067*a)
            ang=(i*.711+a*2.39996)
            r=R.uniform(1.4,2.6)*(1-a*.065)
            xx=x+r*math.cos(ang);yy=y+r*math.sin(ang)
            paths.tube("高杨 · 次生枝",m["bark"],(x,y,z),(xx,yy,z+1.25),.073,.023,7)
            for k in range(5):
                u=xx+R.uniform(-.9,.9);v=yy+R.uniform(-.9,.9);w=z+R.uniform(.8,2.5)
                paths.leaf("高杨 · 窄冠绿色层",m["poplar_leaf"+str((shade+k)%3)],u,v,w,1.10,1.04,1.24)
        paths.leaf("高杨 · 梢头",m["poplar_leaf"+str(shade)],x,y,height*.91,1.32,1.29,1.55)
    for i,x in enumerate(range(-93,503,16)):
        sides=cross_at(x)
        if sides:
            for j,sign in enumerate((-1,1)):
                y=(sides[0] if j==0 else sides[1])+sign*2.7
                if east(x,y) and in_ring(x,y,campus) and not any(in_ring(x,y,v) for v in building_rings):
                    plant(x,y,R.uniform(12.6,16.6),i*2+j)
    for x in range(-90,504,9):
        a=cross_at(x);b=cross_at(x+9)
        if a and b:
            for j in range(2):
                y=a[j];yy=b[j]
                if east(x,y) and east(x+9,yy):
                    paths.between("路沿石 · 与地图道路轮廓一致",m["granite2"],(x,y,.118),(x+9,yy,.118),.20,.20)
    paths.flush()

def setup(args):
    data=json.load(gzip.open(args.layers,"rt"))
    if "scope" not in data or data["scope"]["centre_id"]!="w299166909":
        raise ValueError("Must build from the verified east-only data slice")
    bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()))
    scene=bpy.context.scene;scene.name="B023 国际会议中心及以东 · 真实感近景"
    # Never accept the earlier full-campus native scene as the east-only base.
    originals=[o for o in scene.objects if o.get("档案编号") and o.get("校区边界内")]
    if len(originals)!=data["summary"]["campus_building_objects"]:
        raise ValueError("Wrong base .blend; full-campus backgrounds are not allowed.")
    studio=bpy.data.collections.get("90 · 相机、灯光与渲染台")
    studio.hide_render=True;studio.hide_viewport=True
    L=collection("LOD · 会议中心整栋与以东，西侧未建")
    for ob in bpy.data.objects:
        if ob.name.startswith("东门 · 弧形石柱列") or ob.name.startswith("中国地质大学东门 ·"):
            ob.hide_render=True; ob.hide_set(True)
    m=gate.create_materials()
    extra={
     "limestone":("会议中心米色石灰岩","a99c7e","e4d8bc",.77,7,160,.005),
     "soffit":("深色雨棚吊顶","292d30","575f59",.64,4,130,.006),
     "facade_glass":("幕墙蓝黑反射玻璃","273e50","7198ae",.20,3,240,.001,.33),
     "mortar":("石材饰面缝","827e74","a29b8a",.82,6,80,.004),
     "dark_brass":("深色铝型材","40434a","686963",.52,6,100,.003,.27),
     "dining_brick":("食堂暖红面砖","7d4b3d","a4735c",.84,9,140,.009),
     "wood":("设色木梁","664c3f","9a7756",.80,15,115,.009),
     "wisteria":("紫藤花序色","7c6c93","c2a8d5",.86,16,87,.004),
     "terrain":("校园平整地面近似","acaa9a","c6c3ae",.91,2.6,100,.021),
     "poplar_leaf0":("杨树深处叶片","354223","617743",.89,16,120,.010),
     "poplar_leaf1":("杨树中层叶片","436030","859958",.88,14,130,.008),
     "poplar_leaf2":("杨树受光叶片","617844","9cb46a",.86,13,120,.007)}
    for k,v in extra.items():m[k]=gate.noise_mat(*v)
    glass=m["facade_glass"].node_tree
    p=glass.nodes.get("Principled BSDF")
    for target in (p.inputs["Base Color"],p.inputs["Normal"]):
        for wire in list(target.links):glass.links.remove(wire)
    p.inputs["Base Color"].default_value=gate.rgb("527286")
    p.inputs["Metallic"].default_value=.20;p.inputs["Roughness"].default_value=.135
    p.inputs["Transmission Weight"].default_value=.12
    conference(collection("01 · B023 会议中心复合体",L),m)
    dining_facade(collection("B036 · 餐饮中心弧形玻璃东立面",L),m,data)
    plazas_and_axis(L,m,data)
    font=bpy.data.fonts.load(str(HERE/"campus-plaque-glyphs.otf"))
    wingcol=collection("04 · 东门双弧石门、雕像、护栏",L)
    gate.porch_and_road(collection("东门路面",wingcol),m)
    gate.wing(-1,wingcol,m,font);gate.wing(1,wingcol,m,font)
    gate.security_fence(wingcol,m);gate.sculpture(wingcol,m)
    gate.teaching_5(scene,collection("教五楼朝东实拍线索",L),m,font,False)
    gate.branches(collection("东门轴线树木（晚春示意）",L),m,True)
    rigs=collection("90 · 出图相机与晴天日照",L)
    add_satellite(L)
    gate.setup_sun(scene,rigs,True)
    g=gate.CFG
    takes={
        "conference":camera(rigs,"01 · 会议中心石门框近景",(-213,137,4.1),(-144,187,21.3),31),
        "plaza":camera(rigs,"02 · 夏日广场沿廊架",(-14.3,166.1,1.67),(-51,199.1,5.7),26),
        "axis":camera(rigs,"03 · 摇篮路向会议中心", (337,119.2,1.7),(-40,126.7,4.0),32),
        "east-gate":camera(rigs,"04 · 东门视线与教五楼",g["camera_local_utm_m"],(502,g["gate_centre_y_local_m"],4.28),24),
    }
    for c in takes.values():c["构图说明"]="根据公开照片和格局线索建立的晴天预览，非实地相机／材质标定。"
    scene.camera=takes["conference"]
    scene["范围声明"]="只保留整个B023和东外墙线以东；没有春晖广场及其他西侧场景。"
    scene["整体精度"]="会议中心、夏日广场、摇篮路和东门为高辨识样板，其他可编辑建筑沿用有标注的地图体量。"
    scene["镜头"]="视角相机不是额外建筑或地物；会议中心近景须从西侧方向看其本体。"
    scene.render.engine="CYCLES";scene.cycles.samples=args.samples;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=7
    scene.render.resolution_x=args.width;scene.render.resolution_y=round(args.width*2/3)
    scene.render.resolution_percentage=100;scene.render.threads_mode="FIXED";scene.render.threads=12
    scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=94
    scene.view_settings.view_transform="AgX";scene.view_settings.exposure=.23
    try:scene.view_settings.look="AgX - Medium High Contrast"
    except TypeError:pass
    scene.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=="VIEW_3D":a.spaces.active.region_3d.view_perspective="CAMERA"
    args.out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/"cugb-conference-east.blend"),compress=True)
    for k in args.views:
        scene.camera=takes[k]
        scene.render.filepath=str(args.out/(k+".jpg"))
        bpy.ops.render.render(write_still=True)
    print("East-only detail scene saved.",len(originals),"campus reference objects before the centre replacement.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=EAST/"base"/"cugb-xueyuan.blend")
    p.add_argument("--layers",type=Path,default=EAST/"scope-layers.json.gz")
    p.add_argument("--out",type=Path,default=EAST)
    p.add_argument("--width",type=int,default=1332)
    p.add_argument("--samples",type=int,default=40)
    p.add_argument("--views",nargs="*",choices=["conference","plaza","axis","east-gate"],default=["conference","plaza","east-gate"])
    setup(p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
