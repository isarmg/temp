"""Independent B031 campus health center exterior (official tour scene 102)."""
import argparse
import gzip
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent
SCOPE="B031 · 中国地质大学（北京）社区卫生服务中心"
KEY="w436059505"
ID="B031"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
OFFICIAL="https://bm.cugb.edu.cn/xyynew/yygk/yyjj/"
MAIN="中国地质大学北京社区卫生服务中心"
UNIVERSITY="中国地质大学北京"
HEALTH="社区卫生服务中心"
VIEW=("校医院 · 东端玻璃幕墙和南翼",(-108,229.3,2.75),(-124.80,245.5,5.4),32)

def geometry(full_data):
    from refine_teaching_1 import Front
    r,=[r for r in full_data["buildings"] if r["key"]==KEY]
    assert r["name"]=="中国地质大学校医院" and len(r["polygon"])==1
    q=r["polygon"][0]
    assert len(q)==4
    s,e=Front(q[1],q[2]),Front(q[2],q[3])
    assert s.n.y<-.99 and e.n.x>.99 and 44<s.w<45 and 13<e.w<14
    return r,[Vector((*p,0)) for p in q],s,e

def mats():
    from build_east_gate import noise_mat
    from refine_east_signs import metal
    p={
       "brick":noise_mat("校医院 · 暖色烧结砖","804942","a66452",.82,12,177,.003),
       "foot":noise_mat("校医院 · 浅灰石基","838985","b1b6ab",.78,8,145,.004),
       "grade":noise_mat("校医院 · 衔接外地坪","92988b","b8bfb2",.87,5,140,.003),
       "cream":noise_mat("校医院 · 旧翼浅石窗带","a7ada7","d4d7c9",.73,8,145,.003),
       "frame":metal("校医院 · 暖灰色幕墙梃",(.23,.27,.26),.52,.34),
       "seal":metal("校医院 · 深灰薄胶缝",(.11,.15,.145),.15,.61),
       "glass":metal("校医院 · 青灰色节能玻璃",(.100,.205,.256),.18,.23),
       "glass_low":metal("校医院 · 近地玻璃背光",(.068,.132,.126),.14,.26),
       "blind":metal("校医院 · 白灰条形遮阳背板",(.47,.54,.53),.0,.82),
       "teal":metal("校医院 · 青绿立体标牌字",(.022,.37,.36),.47,.34),
       "white":metal("校医院 · 象牙白十字",(.82,.92,.82),.15,.37),
       "dark":metal("校医院 · 檐后阴影",(.066,.082,.083),.12,.72),
    }
    for name,transmission in (("glass",.36),("glass_low",.36)):
        b=p[name].node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value=transmission
        b.inputs["Coat Weight"].default_value=.38
        b.inputs["IOR"].default_value=1.46
    return p

def poly_prism(g,name,m,q,z0,z1):
    n=len(q)
    vs=[(p.x,p.y,z) for z in (z0,z1) for p in q]
    ps=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    ps.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    g.surf(name,m,vs,ps)

def road_west(scoped,key,y):
    rd,=[road for road in scoped["road_surfaces"] if road["key"]==key]
    hits=[]
    for ps in rd["polygon"]:
        for (x1,y1),(x2,y2) in zip(ps,ps[1:]+ps[:1]):
            if y1<=y<y2 or y2<=y<y1:
                hits.append(x1+(y-y1)*(x2-x1)/(y2-y1))
    assert hits, (key,y)
    return min(hits)

def apron_geometry(scoped,full_data,q):
    """The idealized foreground ends just under actual scope-road west boundaries."""
    y0=q[1].y-10.9
    y1=q[3].y+1.45
    splice=[(y0,"w544569994"),(233.92,"w544569994"),(235.12,"w627111142"),
            (238.07,"w627111142"),(244.75,"w627111142"),(y1,"w627111142")]
    # 65 mm overlap at the side of the existing road, underneath its visible surface.
    edge=[Vector((road_west(scoped,k,y)+.065,y,0)) for y,k in splice]
    west=min(p.x for p in q)-2.25
    dorm,=[r for r in full_data["buildings"] if r["key"]=="w244249223"]
    assert y1+10 < min(y for x,y in dorm["polygon"][0])
    gp=[Vector((west,y1,0)),Vector((west,y0,0)),*edge]
    return gp,splice

def wing(g,s,m,south_return):
    L=s.w-south_return
    s.box(g,"校医院南翼 · 暖砖外墙",m["brick"],L/2,.010,4.34,L,.117,8.68)
    s.box(g,"校医院南翼 · 浅灰勒脚",m["foot"],L/2,.096,.29,L,.200,.58)
    for z in (2.79,5.48,8.30):
        s.box(g,"校医院南翼 · 水平浅石带",m["cream"],L/2,.12,z,L,.234,.231)
    s.box(g,"校医院南翼 · 米灰檐板",m["cream"],L/2,.13,8.60,L,.48,.36)
    s.box(g,"校医院南翼 · 檐口深影",m["dark"],L/2,.21,8.35,L,.37,.078)
    pitch=L/11
    for i in range(11):
        u=(i+.5)*pitch
        s.box(g,"校医院南翼 · 白灰壁柱",m["cream"],u+pitch*.47,.126,4.39,.267,.247,8.02)
        for row,z in enumerate((1.71,4.04,6.43)):
            w=pitch*.54
            s.box(g,"校医院南翼 · 退进窗洞",m["dark"],u,.081,z,w+.075,.118,1.626)
            s.box(g,"校医院南翼 · 普通铝窗玻璃",m["glass_low"],u,.158,z,w,.034,1.52)
            for a in (-w*.50,0.,w*.50):
                s.box(g,"校医院南翼 · 窗竖向铝杆",m["frame"],u+a,.189,z,.061,.068,1.57)
            for b in (-.76,.41,.76):
                s.box(g,"校医院南翼 · 窗横向铝杆",m["frame"],u,.190,z+b,w+.061,.069,.062)
            s.box(g,"校医院南翼 · 外挑灰色窗台",m["cream"],u,.168,z-.825,w+.209,.296,.089)
            if i in (7,8,9,10) and row in (1,2):
                s.box(g,"校医院南翼 · 近东端外机",m["cream"],u-w*.41,.323,z-1.025,.59,.57,.385)
                s.box(g,"校医院南翼 · 外机散热格面",m["seal"],u-w*.41,.616,z-1.024,.435,.021,.225)
                for k in range(5):
                    s.box(g,"校医院南翼 · 外机平行格条",m["frame"],u-w*.41,.631,z-1.112+k*.046,.435,.021,.014)

def curtain(g,f,m,lo,hi,count,back=True):
    L=hi-lo
    pitch=L/count
    heights=(.42,2.21,3.38,4.77,6.22,7.55,8.54,10.81)
    for c in range(count):
        u=lo+(c+.5)*pitch
        for row,(z0,z1) in enumerate(zip(heights,heights[1:])):
            material=m["glass_low"] if row<2 else m["glass"]
            f.box(g,"校医院幕墙 · 青灰独立玻璃片",material,u,.208,(z0+z1)/2,pitch-.061,.052,z1-z0-.053)
            if back and row in (0,2,4):
                ht=min(z1-z0-.17,.94)
                for i in range(8):
                    x=u+(i-3.5)*pitch*.079
                    f.box(g,"校医院幕墙 · 后间距遮阳窄片",m["blind"],x,-.340,z0+.115+ht/2,.069,.027,ht)
    for c in range(count+1):
        u=lo+c*pitch
        f.box(g,"校医院幕墙 · 通高暖灰立梃",m["frame"],u,.24,5.59,.083,.156,10.40)
    for z in heights:
        f.box(g,"校医院幕墙 · 窄体横梃",m["frame"],(lo+hi)/2,.240,z,L+.087,.154,.074)
    f.box(g,"校医院幕墙 · 灰石窗脚基座",m["foot"],(lo+hi)/2,.151,.212,L+.072,.342,.425)
    f.box(g,"校医院幕墙 · 上沿金属盖板",m["frame"],(lo+hi)/2,.199,10.958,L+.126,.404,.267)

def front_pose(f,u,d,z):
    h=Vector((0,0,1)).cross(f.n)
    up=Vector((0,0,1))
    mat=Matrix((h,up,f.n)).transposed().to_4x4()
    mat.translation=f.p(u,d,z)
    return mat

def signage(col,s,e,m,a,asset_dir):
    from refine_east_signs import text,box
    f=bpy.data.fonts.load(str(asset_dir/"HealthSignDisplay.otf"),check_existing=True)
    if not f.packed_file:f.pack()
    f.filepath="//HealthSignDisplay.otf"
    main=text(col,"校医院 · 东面一行青绿活字",MAIN,f,m["teal"],
              front_pose(e,e.w*.57,.332,9.75),.68,0,0,0,1.07,maxw=e.w*.79)
    for k,x,string in ((1,s.w-a*.69,UNIVERSITY),(2,s.w-a*.24,HEALTH)):
        q=text(col,f"校医院 · 南侧竖排青绿活字 {k}","\n".join(string),f,m["teal"],
              front_pose(s,x,.353,6.65),.515,0,0,0)
        q.data.space_line=1.28
        q.data.extrude=.028
        q.data.bevel_depth=.006
    main.data.extrude=.035
    main.data.bevel_depth=.006
    # Geometric visual emblem, purposefully not an official insignia reproduction.
    for fac,u,z in ((e,e.w*.071,9.77),(s,s.w-a*.46,6.36)):
        pose=front_pose(fac,u,.332,z)
        box(col,"校医院 · 青绿牌徽轮廓（几何）",m["teal"],pose,.68,.65,.051,rounded=True)
        box(col,"校医院 · 浅色十字纵向",m["white"],pose,.116,.439,.038,z=.047)
        box(col,"校医院 · 浅色十字横向",m["white"],pose,.385,.117,.038,z=.047)
    if not bpy.data.texts.get("校医院牌 · 活字替代及 SIL OFL"):
        bpy.data.texts.new("校医院牌 · 活字替代及 SIL OFL").write(
            (asset_dir/"OFL-HealthSign.txt").read_text(encoding="utf-8"))

def apply_health_center(scene,parent,scoped,full_data,asset_dir=None):
    from build_blender import collection
    from build_east_gate import Batches
    r,q,s,e=geometry(full_data)
    assert not any(q["key"]==KEY for q in scoped["buildings"])
    assert scoped["utm_origin"]==full_data["utm_origin"]
    assert not any(o.get("地图ID")==KEY for o in scene.objects)
    assert not bpy.data.collections.get(SCOPE)
    root=collection(SCOPE,parent)
    root["全景证据"]=PANO+" · 102/6664816 b 与 101/6664817 l"
    root["校方位置"]="夏日广场西北；校方介绍确认本校社区卫生服务中心及学18楼毗邻。"
    root["精度"]="保留 w436059505 底图轮廓；玻璃的分格、砖翼装饰比例和屋顶是照片视觉估设。遮挡的入口和医疗内景不猜测。"
    root["范围"]="单列补入；不将同名的 w436059504 误作同一立面，也不改国会中心固定东界规则。"
    g=Batches(root)
    m=mats()
    a=4.95
    E=e.a
    N=q[3]
    W0=E-e.n*a
    W1=N-e.n*a
    grade,_=apron_geometry(scoped,full_data,q)
    poly_prism(g,"校医院 · 原东界外一栋的局部接地基面",m["grade"],grade,-.055,-.016)
    # Reuse the preserved ring. Keep a set-back core so the east/south glass has real depth.
    poly_prism(g,"校医院 · OSM 原轮廓灰石底座",m["foot"],q,-.031,.393)
    poly_prism(g,"校医院 · 原砖翼体量和屋面",m["brick"],[q[0],q[1],W0,W1],.393,8.52)
    core=[W1,W0-s.n*1.28,E-e.n*1.28-s.n*1.28,N-e.n*1.28]
    poly_prism(g,"校医院 · 仅幕墙背衬体块",m["dark"],core,.393,10.81)
    poly_prism(g,"校医院 · 幕墙顶端封盖",m["frame"],[W1,W0,E,N],10.79,11.20)
    wing(g,s,m,a)
    curtain(g,e,m,0,e.w,8)
    curtain(g,s,m,s.w-a,s.w,2,False)
    c=E+(s.n+e.n)*.108
    g.box("校医院幕墙 · 转角通高连缝柱",m["frame"],c.x,c.y,5.623,.35,.35,10.43,s.theta)
    # Narrow glazing awning can be seen joining lower south wing; omit hidden door shape.
    u=s.w-a-1.19
    s.box(g,"校医院南侧 · 窄玻璃罩",m["glass"],u,.80,2.62,2.31,1.39,.069)
    for x in (-1.13,0,1.13):
        s.box(g,"校医院南侧 · 玻璃罩铝撑",m["frame"],u+x,.79,2.594,.052,1.42,.075)
    for y in (.113,1.487):
        s.box(g,"校医院南侧 · 玻璃罩周框",m["frame"],u,y,2.592,2.33,.069,.079)
    parts=g.flush()
    home,=[p for p in parts if p.name.startswith("校医院 · OSM 原轮廓")]
    home.name=SCOPE
    home["地图ID"]=KEY
    home["档案编号"]=ID
    home["建筑名"]="中国地质大学（北京）社区卫生服务中心"
    home["校方页面"]=OFFICIAL
    home["校区边界内"]=True
    home["东区单栋例外"]=True
    home["补入范围"]="单栋例外：按用户指定补图，不重算原东界。"
    sign_col=collection("B031 · 青绿立体可编辑活字",root)
    signage(sign_col,s,e,m,a,Path(asset_dir or HERE))
    for obj in root.all_objects:
        if obj==home:continue
        mw=obj.matrix_world.copy()
        obj.parent=home
        obj.matrix_parent_inverse=home.matrix_world.inverted()
        obj.matrix_world=mw
    return root

def render_health_preview(scene,out):
    title,eye,target,lens=VIEW
    data=bpy.data.cameras.new(title)
    data.lens=lens
    cam=bpy.data.objects.new(title,data)
    scene.collection.objects.link(cam)
    cam.location=eye
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=cam
    scene.render.engine="CYCLES"
    scene.cycles.samples=12
    scene.cycles.use_denoising=False
    scene.render.resolution_x=960
    scene.render.resolution_y=640
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.filepath=str(out.resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--preview",action="store_true");a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"model/campus-layers.json.gz","rt") as f:full_data=json.load(f)
    scene=bpy.context.scene
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:scoped=json.load(f)
    c=apply_health_center(scene,scene.collection,scoped,full_data)
    print("B031",dict(mesh=sum(o.type=="MESH" for o in c.all_objects),font=sum(o.type=="FONT" for o in c.all_objects)))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    if a.preview:
        render_health_preview(scene,a.out.with_suffix(".jpg"))
