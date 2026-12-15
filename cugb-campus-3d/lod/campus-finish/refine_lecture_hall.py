"""B020 old lecture hall: documented west entrance and south curtain only."""
import argparse,gzip,json,sys
from pathlib import Path

import bpy
from mathutils import Vector

SCOPE="B020 · 老阶梯教室 · 两侧实景"
KEY="w299166888"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
VIEWS={
  "lecture-west":("阶梯教室 · 方砖西墙与角门",(207.4,231.8,2.8),(214.7,245.8,3.4),24),
  "lecture-south":("阶梯教室 · 南侧玻璃窗带",(236.8,224.8,2.45),(224.4,237.7,3.55),26),
}

def study_faces(layers):
    from refine_teaching_1 import Front
    match,=[r for r in layers["buildings"] if r["archive_code"]=="B020"]
    assert match["key"]==KEY and match["name"]=="阶梯教室"
    q=match["polygon"][0]
    assert len(q)==4 and match["height"]==7.0
    s,w=Front(q[1],q[0]),Front(q[2],q[1])
    assert s.n.y<-.999 and w.n.x<-.999 and s.w>25 and w.w>18
    return s,w

def square_tile(w):
    from refine_east_signs import metal
    mat=metal("阶梯教室 · 近灰绿方砖和浅缝",(.48,.51,.45),.0,.71)
    nt=mat.node_tree
    no=nt.nodes
    link=nt.links
    pos=no.new("ShaderNodeNewGeometry")
    u=no.new("ShaderNodeVectorMath");u.operation="DOT_PRODUCT";u.inputs[1].default_value=w.v
    link.new(pos.outputs["Position"],u.inputs[0])
    z=no.new("ShaderNodeSeparateXYZ");link.new(pos.outputs["Position"],z.inputs[0])
    ico=no.new("ShaderNodeCombineXYZ");link.new(u.outputs["Value"],ico.inputs["X"])
    link.new(z.outputs["Z"],ico.inputs["Y"])
    brick=no.new("ShaderNodeTexBrick");brick.offset=0;brick.squash=1
    brick.inputs["Color1"].default_value=(.31,.345,.31,1)
    brick.inputs["Color2"].default_value=(.48,.51,.455,1)
    brick.inputs["Mortar"].default_value=(.145,.171,.151,1)
    brick.inputs["Scale"].default_value=1
    brick.inputs["Brick Width"].default_value=.133
    brick.inputs["Row Height"].default_value=.133
    brick.inputs["Mortar Size"].default_value=.0037
    brick.inputs["Mortar Smooth"].default_value=.0015
    link.new(ico.outputs["Vector"],brick.inputs["Vector"])
    bs=no["Principled BSDF"]
    link.new(brick.outputs["Color"],bs.inputs["Base Color"])
    bump=no.new("ShaderNodeBump");bump.invert=True;bump.inputs["Strength"].default_value=.26
    bump.inputs["Distance"].default_value=.003
    link.new(brick.outputs["Fac"],bump.inputs["Height"]);link.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return mat

def matset(w):
    from refine_east_signs import metal
    m={
      "tile":square_tile(w),
      "foot":metal("阶梯教室 · 淡冷灰石脚",(.25,.27,.25),.02,.82),
      "glass0":metal("阶梯教室 · 暗青灰反射玻璃",(.055,.103,.123),.22,.24),
      "glass1":metal("阶梯教室 · 灰蓝透射门玻璃",(.122,.194,.207),.16,.19),
      "steel":metal("阶梯教室 · 旧铝合金浅灰",(.38,.42,.372),.5,.40),
      "trim":metal("阶梯教室 · 青灰压边铝框",(.23,.267,.238),.43,.39),
      "cream":metal("阶梯教室 · 外机浅塑壳",(.54,.55,.455),.07,.63),
      "dark":metal("阶梯教室 · 幕墙深槽",(.037,.054,.053),.02,.72),
    }
    for k,t in (("glass0",.10),("glass1",.18)):
        b=m[k].node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value=t
        b.inputs["Coat Weight"].default_value=.59
        b.inputs["IOR"].default_value=1.46
    return m

def south_curtain(f,g,m):
    a,b=.33,f.w-.47
    n=9
    p=(b-a)/n
    for label,key,d,z,w,h in (
      ("阶梯教室南面 · 后靠暗边","dark",.057,3.06,.116,5.92),
      ("阶梯教室南面 · 浅灰基脚与窗台底","foot",.16,.178,.32,.404),
      ("阶梯教室南面 · 连续灰铝收边","steel",.182,5.82,.38,.145),
    ):
        f.box(g,label,m[key],(a+b)/2,d,z,b-a,w,h)
    for j in range(n):
        u=a+(j+.5)*p
        f.box(g,"阶梯教室南面 · 暗青玻璃下栏",m["glass0"],u,.160,.803,p-.075,.047,1.037)
        f.box(g,"阶梯教室南面 · 暗青玻璃通高上栏",m["glass0"],u,.160,3.574,p-.075,.047,4.385)
    for j in range(n+1):
        f.box(g,"阶梯教室南面 · 旧细铝竖梃",m["trim"],a+j*p,.202,3.00,.083,.119,5.66)
    for z in (.27,1.351,5.765):
        f.box(g,"阶梯教室南面 · 细水平铝梃",m["steel"],(a+b)/2,.219,z,b-a+.084,.139,.077)

def doorway(f,g,m):
    u=f.w-1.81
    f.box(g,"阶梯教室西南 · 小门凹框",m["dark"],u,.141,2.76,2.70,.17,5.50)
    f.box(g,"阶梯教室西南 · 门上通高青玻璃",m["glass0"],u,.247,3.865,2.34,.049,2.917)
    for j in (-1,1):
        center=u+j*.575
        f.box(g,"阶梯教室西南 · 银框双扇门玻璃",m["glass1"],center,.282,1.315,1.068,.048,1.91)
        f.box(g,"阶梯教室西南 · 双门金属踢面",m["steel"],center,.289,.277,1.129,.070,.220)
        f.box(g,"阶梯教室西南 · 双门细拉手",m["steel"],u+j*.192,.378,1.160,.053,.100,.310)
    for x in (-1.196,1.196):
        f.box(g,"阶梯教室西南 · 门边和高窗共用通柱",m["steel"],u+x,.277,2.795,.086,.139,5.26)
    f.box(g,"阶梯教室西南 · 双门中竖框",m["steel"],u,.317,1.262,.102,.127,2.21)
    for z in (.393,2.361,5.339):
        f.box(g,"阶梯教室西南 · 门楣和门底铝框",m["steel"],u,.299,z,2.485,.152,.083)
    f.box(g,"阶梯教室西南 · 门头薄挑沿",m["trim"],u,.402,5.463,2.77,.444,.115)

def west_wall(f,g,m):
    L=f.w-3.15
    f.box(g,"阶梯教室西面 · 无窗小方砖墙",m["tile"],L/2,.087,3.46,L,.182,6.92)
    f.box(g,"阶梯教室西面 · 浅灰勒脚",m["foot"],L/2,.135,.163,L,.242,.386)
    f.box(g,"阶梯教室西面 · 顶沿压口",m["trim"],L/2,.094,6.944,L,.222,.113)
    f.box(g,"阶梯教室西面 · 门角竖沟及浅砖窄带",m["tile"],L-.097,.208,3.56,.24,.226,6.25)
    u=L-3.51
    f.box(g,"阶梯教室西面 · 照片可辨小外机壳",m["cream"],u,.342,2.940,.72,.46,.59)
    f.box(g,"阶梯教室西面 · 外机灰色前格栅",m["trim"],u,.578,2.94,.580,.031,.473)
    for i in range(7):
        f.box(g,"阶梯教室西面 · 小外机格栅叶",m["steel"],u,.603,2.766+i*.058,.56,.028,.026)
    for u2 in (u-.24,u+.24):
        f.tube(g,"阶梯教室西面 · 外机斜支架",m["steel"],(u2,.175,2.57),(u2,.550,2.65),.025)
    f.tube(g,"阶梯教室西面 · 细明线管",m["steel"],(.9,.197,4.18),(L-.31,.197,4.18),.018)
    f.tube(g,"阶梯教室西面 · 细明线管",m["steel"],(L-.31,.197,4.18),(L-.31,.199,5.42),.018)
    doorway(f,g,m)

def apply_lecture_hall(scene,parent,layers):
    from build_blender import collection
    from build_east_gate import Batches
    s,w=study_faces(layers)
    o,=[x for x in scene.objects if x.get("档案编号")=="B020" and x.get("地图ID")==KEY]
    if bpy.data.collections.get(SCOPE):raise RuntimeError("B020 study already applied")
    old,=[c for c in o.children if c.type=="MESH" and "示意门窗" in c.name]
    old.hide_render=True
    old.hide_viewport=True
    root=collection(SCOPE,parent)
    root["南面实证"]=PANO+" · 002/6664916 r：深色玻璃、细框及浅基脚。"
    root["西面实证"]=PANO+" · 001/6664917 f/l：方砖墙、南端窄玻璃门组和小外机。"
    root["未确认区域"]="北/东外墙保留原体量，不增门窗；内部未建。原轮廓/估高不改；数目和尺寸仅作可编辑视觉拟合。"
    root["场所依据"]="https://www.cugb.edu.cn/jsjysq.jhtml ; https://hqjt.cugb.edu.cn/c/2021-09-01/702407.shtml"
    m=matset(w)
    for name,f,func in (("S · 南幕墙",s,south_curtain),("W · 西方砖及玻璃门组",w,west_wall)):
        c=collection(name,root)
        g=Batches(c);func(f,g,m)
        for x in g.flush():
            world=x.matrix_world.copy()
            x.parent=o
            x.matrix_parent_inverse=o.matrix_world.inverted()
            x.matrix_world=world
    return root

def preview(scene,out,title,eye,target,lens):
    x=bpy.data.cameras.new(title)
    x.lens=lens
    o=bpy.data.objects.new(title,x)
    scene.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=o
    scene.render.engine="CYCLES"
    scene.cycles.samples=12
    scene.cycles.use_denoising=False
    scene.render.resolution_x=960;scene.render.resolution_y=640
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.filepath=str(out.resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--project",type=Path,required=True);parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--views",default=[],nargs="*",choices=VIEWS)
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:layers=json.load(f)
    scene=bpy.context.scene
    c=apply_lecture_hall(scene,scene.collection,layers)
    print("EDITABLE",len(c.all_objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for k in a.views:preview(scene,a.out.with_name(k+".jpg"),*VIEWS[k])
