"""B007 east return and B008 east stair wing, from the academy tour."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import bpy
from mathutils import Matrix,Vector

SCOPE="教学区 · 教1东面与教3东北角"
VIEWS={
    "teaching1-east":("教1楼 · 森园东端与短墙窗格",(457.9,278.8,3.2),(446.9,293.7,5.72),25),
    "teaching3-northeast":("教3楼 · 东阶梯侧入口和楼号",(512.6,182.8,2.5),(503.3,172.0,4.55),24),
}

def corners(data):
    from refine_teaching_1 import Front
    a,b=(next(r for r in data["buildings"] if r["archive_code"]==key) for key in ("B007","B008"))
    assert a["key"]=="w171762553" and b["key"]=="w171762555"
    p=a["polygon"][0];q=b["polygon"][0]
    ea,eb,nb=Front(p[1],p[0]),Front(q[5],q[4]),Front(q[4],q[3])
    assert ea.n.x>.99 and eb.n.x>.99 and nb.n.y>.99
    return ea,eb,nb

def first(e,g,a,m):
    from refine_teaching_1 import glass_panel,diamond,straight,condenser
    L=e.w
    for k,mat,d,z,w,h in (
      ("东短墙 · 暖砖面","brick",.063,7.21,.123,12.11),
      ("东短墙 · 接南墙灰石勒脚","foot",.105,.65,.192,1.30),
      ("东短墙 · 窄散水","path",.394,.093,.745,.163),
      ("东短墙 · 贯通浅灰腰线","cement",.196,3.545,.409,.408),
      ("东短墙 · 浅灰折角檐口","cement_light",.210,13.12,.429,.272)):
        e.box(g,k,m[mat],L/2,d,z,L,w,h)
    for z in (.43,.89):
        e.box(g,"东面分块石板横缝",m["foot_joint"],L/2,.209,z,L,.014,.013)
    for i in range(27):
        e.box(g,"东面分块石板竖缝",m["foot_joint"],(i+.5)*L/27,.210,.66,.014,.017,1.275)
    n=6;pitch=(L-1.26)/n
    for i in range(n):
        x=.63+(i+.5)*pitch
        e.box(g,"东面 · 暖砖竖墩",m["brick_rib"],x+pitch*.5,.131,7.98,.45,.225,9.30)
        w=pitch*.72
        glass_panel(e,g,m,"东面首层",x,2.29,w,1.62,.251)
        if i in (0,1,4):
            diamond(e,a,m,x,2.29,w-.053,1.55,"东面首层 · 外置菱格")
        else:
            straight(e,a,m,x,2.29,w-.063,1.53,"东面首层 · 外置直格")
        for row,z in enumerate((4.96,8.04,11.095)):
            e.box(g,"东面 · 带浅灰高框",m["cement"],x,.130,z-.33,pitch-.34,.224,2.71)
            glass_panel(e,g,m,"东面楼上",x,z,w,1.65,.262)
            if row<2:
                e.capsule(g,"东面 · 圆角窗裙暗边",m["shadow"],x,.267,z-1.26,w+.077,.609,.045)
                e.capsule(g,"东面 · 圆角窗裙浅芯",m["cement_light"],x,.298,z-1.26,w,.537,.035)
    for x,z in ((1.13,.63),(2.10,.56),(2.10,1.065),(5.3,.96),(16.76,3.91),(20.50,6.99)):
        condenser(e,a,m,x,z,"东侧外机分组 · 照片拟合")
    for x in (.18,7.13,15.02):
        e.tube(a,"东面浅色竖落水管",m["frame"],(x,.246,.24),(x,.244,13.02),.039)
        for z in (2.1,4.92,8.25,11.49):
            e.box(a,"东面落水管钢卡",m["frame"],x,.266,z,.135,.13,.051)
    for i in range(3):
        for lo,hi in ((.18,L*.45),(L*.45,L-.25)):
            e.tube(a,"东面走线 · 规整下垂",m["dark_wire"],
                   (lo,.352,3.43-i*.042),(hi,.355,3.45-i*.038),.012)
    e.tube(a,"东面外置外机管 · 折角",m["frame"],(1.13,.44,.9),(1.73,.411,.525),.013)
    e.tube(a,"东面外置外机管 · 折角",m["frame"],(1.73,.411,.525),(2.58,.316,.54),.013)

def third(e,n,g,m):
    from refine_teaching_east import Edge,window
    L=e.w
    for edge in (e,n):
        ell=edge.w
        for tag,mat,d,z,depth,height in (
            ("红砖实墙","brick",.064,8.00,.128,14.04),
            ("深青灰石勒脚","grey",.113,.51,.213,1.02),
            ("横向浅石腰线","cream",.180,3.84,.379,.422),
            ("浅色突出檐口","cream",.209,15.025,.445,.351),
            ("檐下连续浅灰块","tile_edge",.161,14.73,.338,.196)):
            edge.box(g,"教3东北翼 · "+tag,m[mat],ell/2,d,z,ell,depth,height)
        for z in (.34,.70):
            edge.box(g,"教3东北翼 · 槽缝",m["stain"],ell/2,.222,z,ell,.012,.012)
    # East face stair at its northern end, on constituent wing rather than south entrance.
    mouth=L-3.75
    # Existing helper expects the west wall face at d=0; move its
    # reveal forward of this wing's d=.128 brick plane.
    axis=Edge((e.a+e.n*.105).xy,(e.a+e.w*e.v+e.n*.105).xy,-1)
    for x in (2.1,5.65,9.45,13.1,16.7):
        for i,z in enumerate((2.38,5.61,8.81,12.06)):
            window(axis,g,m,x,z,1.84 if i==0 else 1.55,1.56,"教3东翼 · 深青框窗")
            if i in (1,2):
                e.capsule(g,"教3东翼 · 浅石窗裙",m["cream"],x,.115,z-1.17,1.65,.41,.087)
    for i in range(4):
        x=2.05+i*2.60
        n.box(g,"教3北翼短墙 · 凸起砖肋",m["brick_edge"],x,.241,9.16,.43,.493,9.83)
        n.box(g,"教3北翼短墙 · 腰线下砖肋",m["brick_edge"],x,.235,2.50,.43,.474,2.72)
    for x in (.33,e.w-1.15):
        e.tube(g,"教3东翼 · 深灰折脚落水管",m["gasket"],(x,.294,.21),(x,.292,14.76),.039)
        e.tube(g,"教3东翼 · 折脚组件",m["gasket"],(x,.292,.22),(x,.411,.11),.039)
    for u in (.20,n.w-.39):
        n.tube(g,"教3北端 · 深灰落水管",m["gasket"],(u,.29,.17),(u,.29,14.77),.039)

    e.box(g,"教3东门 · 门洞深框",m["stain"],mouth,.175,2.29,1.86,.226,3.09)
    for j in range(2):
        u=mouth+(j-.5)*.795
        e.box(g,f"教3东门 · 玻璃门扇 {j+1}",m["glass8"],u,.313,2.04,.768,.045,2.29)
        e.box(g,"教3东门 · 狭长拉手",m["silver"],u+(.239 if j==0 else -.239),.377,1.82,.037,.07,.39)
    e.box(g,"教3东门 · 上方通长亮窗",m["glass8"],mouth,.316,3.44,1.58,.05,.47)
    for i in (-1,0,1):
        e.box(g,"教3东门 · 烤漆门竖框",m["gasket"],mouth+i*.805,.355,2.27,.043,.065,2.79)
    for z in (.897,3.23,3.673):
        e.box(g,"教3东门 · 烤漆门横档",m["gasket"],mouth,.355,z,1.66,.069,.065)

    # Clear glazing uses existing transparent safety-glass node recipe.
    mat=bpy.data.materials.get("科研楼 · 青绿夹层玻璃")
    assert mat is not None
    top=3.685
    for i in (-1,0,1):
        x=mouth+i*.81
        e.tube(g,"教3东门 · 斜扶撑",m["silver"],(x,.22,top-.33),(x,1.60,top+.08),.029)
        e.tube(g,"教3东门 · 雨棚钢托",m["silver"],(x,.223,top),(x,1.66,top+.07),.037)
    for i in (-1,1):
        e.box(g,"教3东门 · 透明双片雨棚",mat,mouth+i*.595,.887,top+.113,1.173,1.553,.043)
    e.box(g,"教3东门 · 门槛平台",m["paving"],mouth,.77,.459,2.14,1.54,.882)
    step=.215
    for j in range(4):
        z=.031+step*(j+1); edge=3.14-j*.397
        e.box(g,"教3东门 · 独立石踏面",m["paving"],mouth,(1.50+edge)/2,z/2,2.14,edge-1.50,z)
        e.box(g,"教3东门 · 踏步浅鼻",m["curb"],mouth,edge,z-.035,2.18,.058,.07)
    x=mouth+1.045
    for a,b in (((x,3.10,.23),(x,1.55,.89)),((x,1.55,.89),(x,.37,.89))):
        for i in range(5):
            t=i/4
            uu,v,z=(p+(q-p)*t for p,q in zip(a,b))
            e.tube(g,"教3东门 · 钢扶手立杆",m["silver"],(uu,v,z),(uu,v,z+.91),.016)
        aa=(a[0],a[1],a[2]+.91);bb=(b[0],b[1],b[2]+.91)
        e.tube(g,"教3东门 · 金属斜扶手",m["silver"],aa,bb,.028)
    e.box(g,"教3东门 · 踏脚过渡",m["paving"],mouth,3.38,.071,2.65,.46,.130)
    return mouth

def placard(e,g,mouth,root):
    from refine_east_signs import basis,box,text,metal
    existing=bpy.data.objects.get("楼牌 · 中文（编辑文字）")
    assert existing and existing.data.font.packed_file
    font=existing.data.font
    blue=metal("教3东角楼牌 · 蓝色",(.019,.154,.366),.15,.38)
    white=metal("教3东角楼牌 · 乳白",(.79,.83,.81),.13,.44)
    pose=basis(e.p(mouth-2.05,.231,5.82),e.v)
    box(g,"东角楼号 · 白后板",white,pose,1.38,.605,.033,x=.078,y=-.093)
    box(g,"东角楼号 · 蓝前板",blue,pose,1.065,.625,.034,x=-.18,y=.026,z=.027,rounded=True)
    from campus_crest import add_crest
    parts=add_crest(g,"B008 教3楼东北牌 · 校徽",pose@Matrix.Translation((.234,.083,.065)),.142,white,blue)
    # Keep this historic one-mesh slot while retaining both editable ink colors.
    ink,paper=parts
    verts=[tuple(v.co) for o in parts for v in o.data.vertices]
    n=len(ink.data.vertices)
    faces=[tuple(p.vertices) for p in ink.data.polygons]
    faces.extend(tuple(n+i for i in p.vertices) for p in paper.data.polygons)
    first=len(ink.data.polygons)
    combined=bpy.data.meshes.new("教3东北牌 · 双印色网格")
    combined.from_pydata(verts,[],faces);combined.update()
    combined.materials.append(white);combined.materials.append(blue)
    for face in combined.polygons[first:]:face.material_index=1
    old=ink.data;ink.data=combined;ink.name="B008 教3楼东北牌 · 校徽"
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(paper,do_unlink=True)
    # No unverified English added.
    text(g,"东角楼号 · 教3楼","教3楼",font,white,pose,.220,-.255,.094,.069,maxw=.590)
    text(g,"东角楼号 · 大号3","3",font,blue,pose,.42,.566,-.085,.039,maxw=.30)
    for o in g.objects:
        w=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=w

def apply_teaching_corners(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_1 import materials
    from refine_teaching_east import patch_materials
    root=collection(SCOPE,parent)
    root["实景依据"]="https://www.cugb.edu.cn/pano/qjxy/b/ | 070 / 6664848 f/r/u；016 / 6664902 b、015 / 6664903 b。"
    root["精度"]="东端近景视觉估设；不把窗数量、窗饰尺寸、台阶坡度当测绘；背面及其他教学楼不改。"
    ea,e,n=corners(data)
    for code,name in (("B007","教1楼东短面"),("B008","教3楼东翼与北端转角")):
        owner,=[o for o in scene.objects if o.get("档案编号")==code]
        sub=collection(code+" · "+name,root)
        g=Batches(sub); details=Batches(sub)
        if code=="B007":
            first(ea,g,details,materials(noise_mat))
        else:
            mouth=third(e,n,g,patch_materials(noise_mat))
            placard(e,collection("B008 · 东翼蓝白楼号",sub),mouth,owner)
        for obj in [*g.flush(),*details.flush()]:
            w=obj.matrix_world.copy();obj.parent=owner
            obj.matrix_parent_inverse=owner.matrix_world.inverted();obj.matrix_world=w
    return root

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:data=json.load(f)
    sc=bpy.context.scene
    group=apply_teaching_corners(sc,sc.collection,data)
    print("Editable",[(c.name,len(c.all_objects)) for c in group.children])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for key in a.views:
        title,eye,target,lens=VIEWS[key]
        cam=bpy.data.cameras.new(title);cam.lens=lens
        ob=bpy.data.objects.new(title,cam);sc.collection.objects.link(ob);ob.location=eye
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        sc.camera=ob;sc.render.engine="CYCLES";sc.cycles.samples=22;sc.cycles.use_denoising=False
        sc.render.resolution_x=960;sc.render.resolution_y=640;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format="JPEG";sc.render.filepath=str(a.out.with_name(key+".jpg"))
        bpy.ops.render.render(write_still=True)
