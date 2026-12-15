"""Cross-anchored lower south facade for B021; preserve the existing road."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import PREFIX,frame as dorm_frame,read_layers
from refine_dorm17_north import get_mats,root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes,dependencies,pane

SCOPE="21h · 学17楼 · 南下段石柱与通风底格"
B="南墙首层 · "
LEGACY="B021 · 南长墙"
MASK="南首层局部实景替换 · 可逆"
VG="学17 i5 南首层组件范围"
LOW=-.027
TOP=4.42
L,R=1.14,46.19
# The older continuous stone backing and end strips remain, only repeated parts in this run are masked.
DETAILS=("底层纵窗","底层深灰柱","首层暖褐窗裙","底部透气条")
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39116.jhtml"
EVIDENCE=(OFFICIAL,)+tuple(f"{PREFIX}{s}/imgs/mobile_{f}.jpg" for s,f in
                         ((63820811,"r"),(63820812,"r"),(63820811,"l"),(63820812,"l"),(63820813,"r")))
LIMITS=("092/093右面朝北为学17楼南侧；反面092/093左面‘学2楼’对应B059东2楼，在B021正南，"
        "并向西至094右见明确西南灰折角。该段实景为窄高竖窗、立柱、短砖裙和连续低通风格。"
        "拟合尺寸非实测。两端遮挡及墙外人行道/坡道/自行车、台阶不做，不添加出入口。")
# x from SW toward SE on original i5. Low window heights differentiate higher western pairs.
WINDOWS=((2.38,1.08,3.24),(4.84,1.12,3.24),(7.49,1.18,3.19),
         (9.93,1.17,2.82),(12.46,1.18,2.81),(15.02,1.15,2.82),
         (17.61,1.20,2.83),(20.10,1.15,2.79),(22.62,1.18,2.81),
         (25.19,1.21,2.81),(27.74,1.17,2.79),(30.31,1.21,2.81),
         (32.85,1.16,2.79),(35.38,1.17,2.81),(37.92,1.17,2.83),
         (40.47,1.18,2.80),(43.05,1.20,2.82),(45.05,1.05,2.79))


def frame(layers):
    _,fs=dorm_frame(layers)
    f=fs[5]
    assert f.n.y<-.999 and f.v.x>.999 and 47.3<f.w<47.33
    return f


def details_to_mask(obj,f):
    verts=[obj.matrix_world@p.co for p in obj.data.vertices]
    u=[(p-f.a).dot(f.v) for p in verts]
    roots=list(range(len(u)))
    def root(i):
        while i!=roots[i]:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    for a,b in (e.vertices for e in obj.data.edges):
        roots[root(a)]=root(b)
    islands={}
    for i in range(len(u)):
        islands.setdefault(root(i),[]).append(i)
    use=[]
    for ii in islands.values():
        if min(u[j] for j in ii)>=L and max(u[j] for j in ii)<=R:
            use+=ii
    return use


def matset(noise):
    m=get_mats()
    colors={
      "dark":("学17南下实照片暗灰麻面石","303236","494c51",.79,8,128,.0025),
      "sill":("学17南下石浮灰踢面","47464a","5b6264",.79,9,133,.002),
      "glint":("学17南下上段低饱和青玻","29424e","4f7481",.27,8,153,.001,.19),
      "bar":("学17南下通风格蓝灰绿铝","495e62","779097",.49,8,161,.001,.28),
      "clay":("学17南下窗裙暖砖褐","9a6643","bd824f",.83,8,169,.0021),
    }
    m.update({k:noise(*v) for k,v in colors.items()})
    return m


def facade(f,g,m):
    def box(label,mat,*other):
        f.box(g,B+label,m[mat],*other)
    width=R-L
    center=(L+R)*.5
    # Panels are legible shadow boxes, never new doors or obstruction rails.
    box("保持原覆盖范围的深色石面基层","dark",center,.126,(TOP+LOW)/2,width,.166,TOP-LOW)
    box("连续石勒脚和贴墙低基","sill",center,.222,.086,width,.277,.220)
    box("真实格栅独立暗背","shadow",center,.209,.472,width,.035,.515)
    brackets={L+.05,R-.035}
    for j in range(20):
        a=L+width*j/20
        b=L+width*(j+1)/20
        u=(a+b)*.5
        brackets.add(a+.021)
        for row in range(8):
            box("通风格栅薄脊","bar",u,.304,.234+row*.063,b-a-.063,.072,.024)
        for hh in (.199,.725):
            box("通风格栅上下长框","bar",u,.304,hh,b-a,.119,.043)
    for u in sorted(brackets):
        box("通风分格立挺","bar",u,.316,.460,.048,.088,.536)
    for j,(u,width,h) in enumerate(WINDOWS):
        z=2.563 if j<3 else 2.609
        pane(f,g,m,B+"深槽独立青灰玻璃窄窗",u,.252,z,width,h,"glass",1)
        for split in (z+.272,z+.884):
            box("青玻窄窗分开的横铝轨","frame",u,.281,split,width+.028,.071,.056)
        box("窗高亮区反光偏青面","glint",u,.267,z+.612,width-.085,.037,.478)
        box("窗下短棕砖裙","clay",u,.244,.937,width+.028,.098,.336 if j>=3 else .178)
        if j>=3:
            box("窗上暖赭短砖压边","clay",u,.255,4.196,width+.10,.095,.374)
        box("哑光灰窗台收边","sill",u,.261,z-h*.5-.050,width+.084,.105,.088)
        if j>0:
            u2=(WINDOWS[j-1][0]+u)*.50
            box("深灰石独立宽立柱","dark",u2,.237,2.535,.669,.333,3.661)
    for u in (L+.117,R-.126):
        box("证据范围外部未改的石收边","sill",u,.243,2.575,.225,.21,3.694)


def apply_dorm17_south_lower(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE)
    scene.view_layers[0].update()
    f=frame(layers)
    root=root_of(scene)
    colfn,batches,noise,_=dependencies()
    col=colfn(SCOPE,parent or scene.collection)
    col["可证段"]=LIMITS
    col["可追溯图源"]="\n".join(EVIDENCE)
    col["原体量签名"]=geometry_signature(root)
    masks={}
    old=bpy.data.collections[LEGACY]
    for obj in old.objects:
        if obj.type!="MESH" or not obj.name.startswith(DETAILS):
            continue
        vv=details_to_mask(obj,f)
        if vv:
            assert not obj.hide_render and not obj.hide_viewport and obj.parent==root
            assert VG not in obj.vertex_groups and MASK not in obj.modifiers
            group=obj.vertex_groups.new(name=VG)
            group.add(vv,1,"REPLACE")
            m=obj.modifiers.new(MASK,"MASK")
            m.vertex_group=group.name
            m.invert_vertex_group=True
            masks[obj.name]=len(vv)
    assert len(masks)>=6
    col["原首层子件可逆遮罩数"]=len(masks)
    col["原首层被罩顶点数"]=sum(masks.values())
    g=batches(col)
    facade(f,g,matset(noise))
    attach_meshes(g,root)
    return col


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_south_lower(bpy.context.scene,None,read_layers(args.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("DORM17_SOUTH_LOWER",len(col.objects),col["原首层子件可逆遮罩数"])
