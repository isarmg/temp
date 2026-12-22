"""B095 West Athletic Field outdoor seating, based on verified views."""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

CODE, KEY = "B095", "w1046049776"
GROUP = "B095 · 西运动场看台 · 波浪棚与分区座席"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
EVENT = "https://www.cugb.edu.cn/xynews/52635.jhtml"
IMAGE = "https://www.cugb.edu.cn/u/cms/www/202611/01143452m4f7.jpg"
VIEWS = {
    "west-field-stand": ("西运动场看台 · 东侧看台正面",(246,13,4.9),(166,2,5.8),19),
}
# Full-width 2023 school photograph resolves both ends; 2026 close front
# confirms the three center arches and one narrow transition per wing.
CANOPY_WEIGHTS=(1.,)*7+(.65,)+(1.,)*3+(.50,)*3+(1.,)*3+(.65,)+(1.,)*7
CANOPY_SOURCE="https://www.cugb.edu.cn/u/cms/www/202304/21203608nt0w.jpg"
ROWS=12
RISE=.315
ROW0=2.94
TREAD=.91
D0=-2.86
BASE=-.027
PLINTH=.55
FRONT=-.095
BACK=-15.52


def make_materials(noise):
    specs = {
        "wall": ("看台台基浅米灰墙","b6b1a3","d8d2be",.87,10,150,.004),
        "concrete": ("看台灰预制阶梯","858b89","abb0a9",.87,10,150,.005),
        "edge": ("看台台阶踏口浅面","a4a69d","bcbcb0",.84,10,149,.004),
        "rail": ("看台银白护栏","bfc0b4","d3d5cc",.59,10,150,.002,.20),
        "opening": ("台下窗暗口","3c4848","545c54",.79,10,150,.003),
        "glass": ("台下窗带灰玻璃","485a5b","768c8b",.32,10,150,.002,.15),
        "red": ("中区浅红翻边独立座","a21224","c5283a",.51,10,150,.002),
        "yellow": ("中翼黄色独立座","e6b611","f4d347",.51,10,150,.002),
        "blue": ("端翼蓝色独立座","164679","2b76b0",.51,10,150,.002),
        "roof": ("看台白米色膜面","b6ad96","d8cdb0",.71,10,150,.002),
        "structure": ("棚下奶灰格构","919087","b4ac98",.67,10,150,.003,.20),
    }
    mat={k:noise(*v) for k,v in specs.items()}
    # The photo shows a light diffusing membrane, not a thick opaque concrete roof.
    nt=mat["roof"].node_tree
    bs=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    out=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL")
    trans=nt.nodes.new("ShaderNodeBsdfTranslucent")
    trans.inputs["Color"].default_value=(.82,.77,.65,1)
    mix=nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value=.39
    nt.links.new(bs.outputs[0],mix.inputs[1])
    nt.links.new(trans.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs["Surface"])
    return mat


def transform(e,u,d,z):
    return tuple(e.p(u,d,z))


def rail(e,g,m,a,b,z,d,label):
    n=max(1,math.ceil((b-a)/2.40))
    for j in range(n+1):
        u=a+(b-a)*j/n
        e.tube(g,label,m,(u,d,z),(u,d,z+.73),.021)
    for dz in (.16,.41,.73):
        e.tube(g,label,m,(a,d,z+dz),(b,d,z+dz),.018)


def stand_axis(poly,Front):
    face=Front(poly[7],poly[6])
    assert face.n.x>.998 and 151<face.w<153
    return face


def seat(e,g,m,u,d,z,label):
    # Backless molded pad with small rollover, seen directly in Oct. 2026.
    vertices=[
        (-.208,.168,.018),(-.176,.202,.018),(.176,.202,.018),(.208,.168,.018),
        (.208,-.166,.026),(.175,-.203,.026),(-.175,-.203,.026),(-.208,-.166,.026),
    ]
    V=[transform(e,u+x,d+y,z+t+lift) for lift in (0,.047) for x,y,t in vertices]
    faces=[tuple(reversed(range(8))),tuple(range(8,16))]+[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)]
    g.surf(label,m,V,faces)
    e.box(g,label,m,u,d-.167,z+.086,.353,.066,.079)


def terraces(e,g,seats,m):
    L=e.w
    e.box(g,"上层前廊 · 浅米混凝土挑檐",m["wall"],L/2,-1.20,2.81,L-.20,2.18,.28)
    e.box(g,"背沿上层 · 浅灰过道",m["concrete"],L/2,-14.70,ROW0+(ROWS-1)*RISE-.10,L-1.40,1.60,.30)
    e.box(g,"背沿低挡墙 · 未建背面门窗",m["wall"],L/2,-15.46,ROW0+(ROWS-1)*RISE+.26,L-1.4,.18,.50)
    aisle=[.175,.342,.5,.658,.825]
    rail(e,g,m["rail"],.4,L-.4,2.94,FRONT-.015,"前沿银白双线栏杆")
    riser_tag="B095看台实心阶梯"
    for row in range(ROWS):
        z=ROW0+row*RISE
        dst=D0-row*TREAD
        depth=dst+.455-BACK
        e.box(g,riser_tag,m["concrete"],L/2,dst+.455-depth/2,(z+2.77)/2,L-1.40,depth,z-2.77)
        e.box(g,"各阶浅色短缘",m["edge"],L/2,dst+.425,z-.024,L-1.40,.072,.042)
        for q in aisle:
            u=L*q
            e.box(g,"分区踏步 · 补半级的小步",m["edge"],u,dst+.563,z-RISE*.265,1.84,.378,.153)
            if row and row%2==0:
                e.tube(g,"分区扶手",m["rail"],(u-.83,dst,z),(u-.83,dst,z+.69),.018)
                e.tube(g,"分区扶手",m["rail"],(u-.83,dst,z+.69),(u-.83,dst-2*TREAD,min(z+2*RISE,ROW0+(ROWS-1)*RISE)+.69),.018)
        for j in range(math.floor((L-2.15)/.535)):
            u=1.11+j*.535
            frac=u/L
            if any(abs(u-L*q)<1.12 for q in aisle):
                continue
            # Three palette classes and mirrored order externally verified; sector extents are estimates.
            dist=abs(frac-.5)
            name="blue" if dist>.361 else "yellow" if dist>.183 else "red"
            if name=="red" and abs(u-L/2)<7.8 and row<3:
                continue
            seat(e,seats,m[name],u,dst-.078,z+.016,"分区独立低靠翻边座 · "+m[name].name)


def undercroft(e,g,m):
    # The regular light pavilion, guarded dark openings and two stair transitions are visible.
    L=e.w
    e.box(g,"台下浅米灰连续墙面",m["wall"],L/2,-1.88,1.42,L-.18,.40,2.85)
    e.box(g,"台阶后低台基",m["wall"],L/2,-8.23,1.61,L-1.40,12.62,2.42)
    e.box(g,"台下近地灰踢面",m["concrete"],L/2,-.026,.277,L-.18,.040,.553)
    for i in range(27):
        u=(i+.5)*L/27
        if (abs(u-L*.365)<6.1 or abs(u-L*.635)<6.1):
            continue
        e.box(g,"台下已见类型 · 模拟窗洞",m["opening"],u,-1.668,1.64,2.06,.032,1.07)
        e.box(g,"台下窗玻璃",m["glass"],u,-1.653,1.64,1.91,.027,.92)
        for j in range(9):
            e.box(g,"可见铁栏窗棂",m["rail"],u-.9+j*.225,-1.632,1.64,.026,.029,.98)
        for j in (-.45,.45):
            e.box(g,"可见铁栏横棂",m["rail"],u,-1.631,1.64+j,1.92,.029,.030)
    # Publicly seen diagonal access flights, clipped to the concourse envelope.
    for s in (-1,1):
        center=L*(.365 if s<0 else .635)
        for i in range(16):
            z=.18*(i+1)
            u=center+s*(-5.1+.67*i)
            e.box(g,"台前侧向楼梯 · 实体梯级",m["concrete"],u,-.95,z/2,.68,1.58,z)
        for i in range(0,15,3):
            u=center+s*(-5.1+.67*i)
            z=.18*(i+1)
            e.tube(g,"台前楼梯银白扶手",m["rail"],(u,-.22,z),(u,-.22,z+.79),.022)
            e.tube(g,"台前楼梯银白扶手",m["rail"],(u,-.22,z+.79),(u+s*2.01,-.22,z+1.33),.022)


def canopy(e,g,s,m):
    # Variable-width scallops; a small central group visibly nests between wider modules.
    weights=CANOPY_WEIGHTS
    L=e.w-.70
    full_width=L/sum(weights)
    u0=.35
    for i,wt in enumerate(weights):
        w=L*wt/sum(weights)
        def shape(a,t):
            d=BACK+(FRONT-BACK)*t
            z=7.31+3.01*math.sin(t*math.pi/2)+(.52+.44*t)*(w/full_width)**.63*math.sin(math.pi*a)**.81
            return (u0+w*a,d,z)
        nu,nv=12,12
        pts=[transform(e,*shape(k/nu,j/nv)) for j in range(nv+1) for k in range(nu+1)]
        quads=[]
        for j in range(nv):
            for k in range(nu):
                ia=j*(nu+1)+k
                quads.append((ia,ia+nu+1,ia+nu+2,ia+1))
        g.surf("拱形轻质膜罩 · 小分幅" if wt<1 else "拱形轻质膜罩 · 宽分幅",m["roof"],pts,quads)
        def bar(a,b,th):
            offset=max(.054,th+.035)
            a=tuple((*a[:2],a[2]-offset))
            b=tuple((*b[:2],b[2]-offset))
            e.tube(s,"棚下管桁格构",m["structure"],a,b,th)
        for k in range(0,nu+1,3):
             for j in range(nv):
                 bar(shape(k/nu,j/nv),shape(k/nu,(j+1)/nv),.078 if k in (0,nu) else .033)
        for j in range(0,nv+1,2):
            for k in range(nu):
                bar(shape(k/nu,j/nv),shape((k+1)/nu,j/nv),.056 if j in (0,nv) else .032)
            if j<nv:
                for k in (0,3,6,9):
                    bar(shape(k/nu,j/nv),shape((k+3)/nu,(j+2)/nv),.024)
        for end in ([0,1] if i==len(weights)-1 else [0]):
            u=u0+w*end
            # Visible rear column / rising cantilever, deliberately not a structural fabrication model.
            a=(u,-15.12,6.32); mid=(u,-12.6,7.35)
            e.tube(s,"后承柱与斜撑",m["structure"],a,mid,.16)
            for t in (.18,.43,.70,.93):
                b=shape(end,t)
                p=tuple((*b[:2],b[2]-.13))
                e.tube(s,"后承柱与斜撑",m["structure"],mid,p,.086 if t<.5 else .062)
        u0+=w


def apply_grandstand(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_1 import Front
    rec=next(i for i in data["buildings"] if i["archive_code"]==CODE)
    assert rec["key"]==KEY and rec["kind"]=="grandstand"
    assert bpy.data.collections.get(GROUP) is None
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    bpy.context.view_layer.update()
    zs=[(root.matrix_world@v.co).z for v in root.data.vertices]
    lo,hi=min(zs),max(zs)
    assert hi-lo>13
    inv=root.matrix_world.inverted()
    mats=make_materials(noise_mat)
    for v,z in zip(root.data.vertices,zs):
        p=root.matrix_world@v.co
        p.z=PLINTH if z>(lo+hi)/2 else BASE
        v.co=inv@p
    root.data.update()
    root.data.materials.clear()
    root.data.materials.append(mats["wall"])
    for f in root.data.polygons:
        f.material_index=0
    for o in root.children_recursive:
        if o.type=="MESH":
            o.hide_render=o.hide_viewport=True
    root["结构识别"]="西运动场看台 · B095，原地图XY未改变"
    root["官方时相证据"]=EVENT+"；"+PANO+" 操场1–3 / 10100534–36"
    root["非测绘说明"]="波浪形拱棚、三色分区顺序及座型有证据；25棚面分跨的顺序有实景证据；各宽度、12级、座位数量与标高用于陈列估设，不作为测绘或结构依据。"
    c=collection(GROUP,parent)
    c["正面证据"]=IMAGE
    c["棚面分跨证据"]=CANOPY_SOURCE
    c["棚面分跨数"]=len(CANOPY_WEIGHTS)
    c["净空界限"]="看台主体及棚架留在原图东边线上或以内；未改跑道和球场。"
    e=stand_axis(rec["polygon"][0],Front)
    def batch(title):
        return Batches(collection(title,c))
    g=batch("01 · 座阶、银白栏杆与台下")
    s=batch("02 · 可编辑低靠翻边座")
    r=batch("03 · 波浪拱棚")
    f=batch("04 · 后承支柱与棚下格构")
    terraces(e,g,s,mats)
    undercroft(e,g,mats)
    canopy(e,r,f,mats)
    for b in (g,s,r,f):
        for obj in b.flush():
            mx=obj.matrix_world.copy()
            obj.parent=root
            obj.matrix_parent_inverse=root.matrix_world.inverted()
            obj.matrix_world=mx
    bpy.context.view_layer.update()
    canopy_high=max((obj.matrix_world @ v.co).z for obj in c.all_objects for v in obj.data.vertices if obj.name.startswith("拱形轻质膜罩"))
    root["原底图估高 m"]=rec["height"]
    root["高度 m"]=round(canopy_high-BASE,2)
    root["高度来源"]="由公开实景的波浪顶和相对层级作陈列估设，未实测；底沿至棚顶"
    return c


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--lod",type=Path,required=True)
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    lod=a.lod.resolve()
    sys.path[:0]=[str(lod.parent),str(lod),str(lod/"campus-finish")]
    scene=bpy.context.scene
    apply_grandstand(scene,scene.collection,json.load(gzip.open(a.layers,"rt")))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for v in a.views:
        title,eye,at,lens=VIEWS[v]
        bpy.ops.object.camera_add(location=eye)
        cam=bpy.context.object
        cam.name=title
        cam.data.lens=lens
        cam.rotation_euler=(Vector(at)-cam.location).to_track_quat("-Z","Y").to_euler()
        scene.camera=cam
        scene.render.engine="CYCLES";scene.cycles.samples=20;scene.cycles.use_denoising=False
        scene.render.resolution_x=1160;scene.render.resolution_y=710
        scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(v+".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
