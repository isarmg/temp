"""Evidence-led, native editable exterior signs in the east campus only.

API apply_east_signs(parent, data[, asset_dir]); run AFTER teaching_east.
All reference imagery is outside the model. No exact VIS artwork is embedded.
"""
import argparse
import gzip
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent
GATE_REF="https://commons.wikimedia.org/wiki/File:East_gate_of_CUGB_(20250317113202).jpg"
VIS_REF="https://bm.cugb.edu.cn/vis/c/2017/05/22/493469.shtml"
TEACH_REF="https://www.cugb.edu.cn/xynews/43283.jhtml"
INFO_IMAGE="https://www.cugb.edu.cn/u/cms/www/202211/07190456r9b0.jpg"
MATH_IMAGE="https://www.cugb.edu.cn/u/cms/www/202211/07190518lz4w.jpg"
B008_IMAGE="https://www.cugb.edu.cn/u/cms/www/202211/07190356e569.jpg"
# Hand-shaped entry plaque strokes in normalized x/up/radius coordinates.
# Geometric approximation of actual cursive metal letters; no sampling raster pixels.
STROKES={
"中":[[(.16,.55,.035),(.26,.35,.053),(.31,.38,.026)],[(.22,.49,.031),(.42,.53,.046),(.72,.63,.067),(.88,.56,.051),(.75,.43,.031),(.68,.40,.016)],[(.26,.39,.027),(.42,.43,.041),(.66,.47,.034)],[(.57,.88,.046),(.55,.84,.072),(.52,.68,.051),(.51,.43,.064),(.48,.24,.056),(.49,.11,.042),(.56,.06,.014)]],
"国":[[(.25,.72,.049),(.17,.66,.042),(.15,.46,.045),(.18,.31,.054),(.19,.26,.023)],[(.26,.72,.040),(.47,.80,.053),(.69,.83,.066),(.80,.77,.067),(.80,.61,.056),(.78,.46,.050),(.78,.24,.039),(.72,.28,.030)],[(.18,.31,.043),(.35,.34,.044),(.55,.37,.039),(.72,.39,.041)],[(.32,.66,.035),(.52,.71,.036),(.60,.71,.020)],[(.48,.70,.036),(.42,.58,.033),(.37,.45,.029)],[(.34,.52,.033),(.49,.57,.047),(.60,.58,.025)],[(.53,.52,.022),(.62,.48,.035),(.67,.42,.034)]],
"地":[[(.15,.47,.035),(.27,.54,.058),(.38,.55,.027)],[(.27,.69,.051),(.24,.67,.052),(.22,.52,.042),(.20,.37,.041)],[(.10,.33,.042),(.18,.28,.062),(.33,.39,.048),(.43,.47,.027)],[(.42,.46,.037),(.61,.57,.051),(.74,.64,.059),(.82,.59,.043),(.76,.48,.036),(.66,.47,.024)],[(.64,.77,.048),(.62,.69,.045),(.58,.56,.046),(.54,.45,.031)],[(.46,.63,.045),(.42,.44,.040),(.47,.36,.044),(.56,.30,.048),(.73,.28,.058),(.88,.31,.048),(.90,.43,.018)]],
"质":[[(.29,.67,.04),(.44,.73,.062),(.58,.79,.061),(.62,.86,.048),(.72,.85,.027)],[(.32,.67,.04),(.33,.58,.045),(.23,.48,.050),(.17,.33,.046),(.12,.20,.034)],[(.23,.46,.032),(.43,.63,.050),(.66,.69,.053),(.77,.68,.030)],[(.48,.58,.030),(.43,.47,.040),(.41,.32,.041)],[(.46,.53,.048),(.60,.60,.052),(.71,.56,.055),(.69,.43,.052),(.73,.30,.030)],[(.59,.47,.047),(.57,.36,.043),(.48,.24,.040),(.37,.15,.030),(.32,.13,.017)],[(.59,.33,.045),(.71,.21,.055),(.81,.16,.054),(.89,.16,.023)]],
"大":[[(.20,.51,.048),(.35,.52,.052),(.55,.58,.061),(.72,.57,.042),(.77,.54,.020)],[(.57,.72,.058),(.54,.68,.055),(.49,.55,.051),(.40,.44,.045),(.28,.34,.047),(.16,.31,.024)],[(.48,.49,.044),(.58,.43,.045),(.69,.35,.060),(.79,.29,.047),(.90,.31,.017)]],
"学":[[(.27,.70,.047),(.26,.66,.048),(.36,.67,.040)],[(.43,.77,.040),(.45,.71,.046),(.55,.70,.026)],[(.66,.81,.047),(.77,.83,.061),(.81,.78,.047),(.72,.71,.038),(.58,.66,.026)],[(.25,.58,.053),(.17,.50,.042),(.24,.46,.021)],[(.29,.57,.047),(.45,.62,.042),(.65,.66,.054),(.79,.66,.050),(.85,.61,.041),(.76,.53,.024)],[(.42,.49,.035),(.51,.55,.046),(.65,.55,.032),(.58,.47,.034),(.51,.45,.034)],[(.34,.38,.046),(.48,.43,.053),(.67,.45,.056),(.78,.42,.047),(.70,.36,.013)],[(.53,.44,.049),(.62,.35,.042),(.62,.23,.051),(.55,.17,.055),(.39,.20,.049),(.35,.27,.037),(.47,.30,.018)]],
}


def coll(name,parent):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def metal(name,c,metallic=.0,rough=.5):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs["Base Color"].default_value=(*c,1)
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Roughness"].default_value=rough
    return m


def basis(center,side):
    t=Vector(side).normalized()
    up=Vector((0,0,1))
    n=t.cross(up)
    mat=Matrix((t,up,n)).transposed().to_4x4()
    mat.translation=Vector(center)
    return mat


def relief(c,n,contours,m,pose,depth):
    xy=[q for line in contours for q in line]
    N=len(xy)
    verts=[(x,y,z) for z in (0,depth) for x,y in xy]
    n0=0
    faces=[]
    for ring in contours:
        a=list(range(n0,n0+len(ring)))
        faces.extend((tuple(a[::-1]),tuple(x+N for x in a)))
        faces.extend((i,j,j+N,i+N) for i,j in zip(a,a[1:]+a[:1]))
        n0+=len(ring)
    g=bpy.data.meshes.new(n);g.from_pydata(verts,[],faces);g.update()
    ob=bpy.data.objects.new(n,g);c.objects.link(ob);ob.matrix_world=pose
    ob.data.materials.append(m)
    bevel=ob.modifiers.new("牌面微倒角","BEVEL");bevel.width=min(depth*.22,.004);bevel.segments=3
    return ob


def box(c,n,m,pose,w,h,d,x=0,y=0,z=0,rounded=False):
    if rounded:
        pts=[(-w/2,-h/2),(w/2,-h/2),(w/2,h*.08),(w*.485,h*.28),(w*.435,h*.43),(w*.35,h/2),(-w/2,h/2)]
    else:pts=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    return relief(c,n,[[(a+x,b+y) for a,b in pts]],m,pose@Matrix.Translation((0,0,z)),d)


def circle(c,n,m,pose,x,y,r,z,d):
    v=[(x+r*math.cos(i*math.tau/48),y+r*math.sin(i*math.tau/48)) for i in range(48)]
    return relief(c,n,[v],m,pose@Matrix.Translation((0,0,z)),d)


def text(c,n,body,font,m,pose,size,x,y,z,spacing=1,maxw=None):
    f=bpy.data.curves.new(n,"FONT")
    f.body=body;f.font=font;f.size=size;f.space_character=spacing
    f.align_x="CENTER";f.align_y="CENTER";f.extrude=.0003;f.bevel_depth=.00012
    ob=bpy.data.objects.new(n,f);c.objects.link(ob)
    ob.matrix_world=pose@Matrix.Translation((x,y,z));f.materials.append(m)
    if maxw:
        bpy.context.view_layer.update()
        local=[v[0] for v in ob.bound_box]
        actual=max(local)-min(local)
        if actual>maxw:ob.scale.x=maxw/actual
    return ob


def curls(col,char,m,pose,width,height,label):
    f=bpy.data.curves.new(label,"CURVE")
    f.dimensions="3D";f.resolution_u=16;f.bevel_depth=.052;f.bevel_resolution=4;f.use_fill_caps=True
    for stroke in STROKES[char]:
        sp=f.splines.new("BEZIER")
        sp.bezier_points.add(len(stroke)-1)
        for point,(x,y,r) in zip(sp.bezier_points,stroke):
            point.co=((x-.5)*width,(y-.5)*height,0)
            point.handle_left_type=point.handle_right_type="AUTO"
            point.radius=height*r/.052
    ob=bpy.data.objects.new(label,f);col.objects.link(ob)
    ob.matrix_world=pose
    ob.scale.z=.47
    ob["字形"]="开放照片视觉重构的编辑曲线，不是校方母版。"
    f.materials.append(m)
    return ob


def gate_signs(scene,parent,cfg):
    found=[o for o in scene.objects if o.name.startswith("石牌文字 · ")]
    if len(found)!=12:raise ValueError(f"expected 12 previous gate glyphs; got {len(found)}")
    for o in found:o.hide_render=True;o.hide_viewport=True
    wing=coll("东门 · 两翼12件定向金属题字（曲线）",parent)
    wing["照片"]=GATE_REF+" · N509FZ · CC BY-SA 4.0 · 2025-03-17 · 学院路朝西"
    wing["书法版式对照"]=VIS_REF
    wing["字形精度"]="独立可编辑笔画，按现场照片判断同中文专用标准字；保留原校名而不嵌官方原稿，不作原字精确复制或校方正式标准件。"
    face=metal("东门题字 · 钝抛光银灰中的暖色倒角",(.70,.66,.52),.77,.28)
    y0=cfg["gate_centre_y_local_m"];xi=cfg["gate_inner_x_local_m"];xo=cfg["gate_outer_x_local_m"]
    yi=cfg["inner_open_halfwidth_m"];yo=cfg["outer_end_halfwidth_m"]
    widths={"中":.74,"国":.89,"地":.94,"质":.87,"大":.94,"学":.86}
    sizes={"中":1.16,"国":1.02,"地":1.04,"质":1.04,"大":1.04,"学":1.03}
    for sign,label in [(-1,"南翼"),(1,"北翼")]:
        for j,char in enumerate("学大质地国中"):
            t=(j+.53)/6
            ph=1.25+.085*t
            v=Vector(((xo-xi)*1.64*t**.64,sign*(yo-yi),0)).normalized()
            if v.y<0:v=-v
            n=v.cross(Vector((0,0,1)))
            C=Vector((xi+(xo-xi)*t**1.64+.49,y0+sign*(yi+(yo-yi)*t),.34+ph*.50))
            pose=basis(C+.167*n,v)
            curls(wing,char,face,pose,widths[char],sizes[char],label+" · "+char+" · 独立字形")
    return wing


def b008_signs(scene,parent,data,fonts):
    lot=next(i for i in data["buildings"] if i["archive_code"]=="B008")
    p=lot["polygon"][0]
    A=Vector((*p[6],0));B=Vector((*p[5],0))
    v=(B-A).normalized();n=v.cross(Vector((0,0,1)))
    L=(B-A).length
    def wall(u,z,d=.18):
        return basis(A+v*u+Vector((0,0,z))+n*d,v)
    c=coll("B008 教3楼 · 入口字牌（面板和文字分层）",parent)
    c["主要对照照片"]=TEACH_REF+" · 2022-11-07"
    c["范围"]="官方揭牌对照南侧入口。照片中名牌与门相对位置可见；本地墙面绝对位置和尺寸估设。"
    c["字体"]="思源系 Noto Sans/Serif CJK SC (OFL) 的窄用途替代子集，非原牌字库；小字及未证校徽不照猜。"
    old_plates=[ob for ob in scene.objects if ob.parent and ob.parent.get("档案编号")=="B008"
                and ob.type=="MESH" and any(m and m.name.startswith("楼名磨砂灰牌") for m in ob.data.materials)]
    if len(old_plates)!=2:raise ValueError(f"expected 2 old B008 groups with teaching plaque material; got {len(old_plates)}")
    for ob in old_plates:
        ob.hide_render=True
        ob.hide_viewport=True
    cream=metal("白蓝楼牌 · 乳白金属底",(.79,.83,.81),.13,.44)
    navy=metal("白蓝楼牌 · 深中蓝样色",(.019,.154,.366),.15,.37)
    blue=metal("楼号 · 亮蓝",(.026,.242,.522),.12,.39)
    ink=metal("学院牌 · 深灰近黑色",(.032,.033,.031),.05,.57)
    foil=metal("学院牌 · 反光拉丝银金属",(.64,.64,.62),.68,.26)
    rough_blue=metal("学院牌 · 蓝色徽位轮廓",(.050,.211,.425),.16,.55)
    clear=metal("学院牌 · 无内容徽位",(.62,.68,.69),.31,.44)
    sans,serif=fonts
    tag=coll("01 · 蓝白教3楼号牌 2022",c)
    tag["照片"]=B008_IMAGE
    tag["识别项"]="蓝前白后叠牌，教3楼 / NO.3 TEACHING BUILDING，右侧大3，蓝底白色盾徽；白牌下带细字暂不誊录。"
    P=wall(L*.0675,8.22,.242)
    box(tag,"楼号牌 · 白后板",cream,P,1.42,.62,.035,x=.087,y=-.115)
    box(tag,"楼号牌 · 蓝色圆角前板",navy,P,1.14,.66,.037,x=-.17,y=.045,z=.03,rounded=True)
    text(tag,"楼牌 · 中文（编辑文字）","教3楼",sans,cream,P,.244,-.238,.104,.074,maxw=.64)
    text(tag,"楼牌 · 英文（编辑文字）","NO.3 TEACHING BUILDING",sans,cream,P,.070,-.238,-.119,.074,maxw=.76)
    # Ring and pale fill only; no fabricated school badge image.
    from campus_crest import add_crest
    add_crest(tag,"B008 教3楼南牌 · 校徽",P@Matrix.Translation((.267,.096,.073)),.184,cream,blue)
    text(tag,"楼牌 · 楼号3（编辑文字）","3",sans,blue,P,.465,.603,-.10,.041,maxw=.31)

    def plates(name,photo,u,body,english=None):
        s=coll(name,c)
        s["照片"]=photo
        s["文字核对"]=("中英文两行照片可辨；估等线楷衬线视觉，不声称铭牌原字体。" if english
                     else "校方证实学院名称；该图文字被红布遮挡，位置与底牌可证；英文、字型和排版原样未核，不作还原。")
        P=wall(u,2.10)
        box(s,"入口 · 有倒角镜面不锈钢底",foil,P,.68,.51,.026)
        for sign in (-1,1):
            circle(s,"入口镜面板 · 小徽位外轮廓",rough_blue,P,sign*.244,.127,.047,.027,.003)
            circle(s,"入口镜面板 · 小徽位留白",clear,P,sign*.244,.127,.042,.031,.003)
        if english:
            text(s,"入口名牌 · 已证中文（编辑文字）",body,serif,ink,P,.074,0,-.026,.034,1.26,maxw=.54)
            text(s,"入口名牌 · 已证英文（编辑文字）",english,serif,ink,P,.035,0,-.112,.034,maxw=.56)
        else:
            s["名称仅识别元数据"]=body
        return s
    # Two departments per campus map: math to west, info to east.
    # Ground opening IDs match independently reconstructed teaching portal module.
    plates("02 · 信息工程学院 · 西侧邻东入口",INFO_IMAGE,L*.902-1.59,"信息工程学院","School of Information Engineering")
    plates("03 · 数理学院 · 东侧邻西入口（遮挡保守级）",MATH_IMAGE,L*.098+1.59,"数理学院")
    return c


def apply_east_signs(parent,data,asset_dir=None,config=None):
    scene=bpy.context.scene
    here=Path(asset_dir or HERE)
    if config is None:
        paths=[here.parent/"east_gate_config.json",here/"east_gate_config.json",
               HERE.parent/"cugb-campus-3d"/"lod"/"east_gate_config.json"]
        path=next((p for p in paths if p.is_file()),None)
        if not path:raise FileNotFoundError("east_gate_config.json")
        config=json.loads(path.read_text(encoding="utf-8"))
    root=coll("10 · 东区校名与楼牌参考重构",parent)
    root["版权和估设"]="不发布照片、官方书法原稿、AI矢量版式或未授权字库；现实位置、字形与比例非测绘。"
    fonts=[bpy.data.fonts.load(str(here/f),check_existing=True) for f in
           ("EastCampusPlacardsSans.otf","EastCampusPlacardsSerif.otf")]
    for f in fonts:
        if not f.packed_file:f.pack()
    license_path=here/"OFL-EastCampusPlacards.txt"
    if not license_path.is_file():
        raise FileNotFoundError(license_path)
    license_block=bpy.data.texts.new("标牌字体 · SIL OFL 1.1 与来源")
    license_block.write(license_path.read_text(encoding="utf-8"))
    gate_signs(scene,root,config)
    b008_signs(scene,root,data,fonts)
    return root


def _cli():
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--preview",choices=("gate","b008","b008-info"))
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    data=json.load(gzip.open(a.layers,"rt") if a.layers.suffix==".gz" else a.layers.open())
    scene=bpy.context.scene
    root=apply_east_signs(scene.collection,data)
    parts=list(root.all_objects)
    assert [sum(p.type==t for p in parts) for t in ("CURVE","FONT","MESH")]==[12,5,14]
    assert all(p.animation_data is None for p in parts)
    assert not any(f.filepath!="<builtin>" and not f.packed_file for f in bpy.data.fonts)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True)
    print("Editable native sign types:",[(i,sum(o.type==i for o in parts)) for i in ("CURVE","FONT","MESH")])
    if a.preview:
        views={
            "gate":((535.0,10.65,1.85),(510.0,11.9,1.1),19),
            "b008":((444.2,141.4,7.4),(441.08,151.,8.19),65),
            "b008-info":((493.2,143.3,1.77),(496.2,151.13,2.14),65),
        }
        eye,aim,lens=views[a.preview]
        bpy.ops.object.camera_add(location=eye)
        c=bpy.context.object
        c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=lens;scene.camera=c
        scene.render.engine="CYCLES";scene.cycles.samples=16;scene.cycles.use_denoising=False
        scene.render.resolution_x=940;scene.render.resolution_y=620
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(a.preview+"-signs.jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    _cli()
