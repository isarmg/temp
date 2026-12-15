"""Editable west side of the Comprehensive Teaching Building B011."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

SCOPE = "B011 · 校方全景073西立面"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
VIEWS = {
    "teaching13-west": ("综合教学楼 · 西门与悬挑走廊", (282.7,252.2,3.1), (300.4,241.7,7.6), 23),
    "teaching13-west-access": ("综合教学楼 · 西门坡道与台阶", (290.4,248.8,2.26), (299.4,241.7,2.56), 23),
}

def west_edge(item):
    from refine_teaching_east import Edge
    r = item["polygon"][0]
    e = Edge(r[3], r[2], -1)
    assert e.nx < -.98 and 29 < e.l < 32
    return e

def ramp(e,b,key,mat,u0,u1,v0,v1,z0,z1):
    points = [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    world = [e.p(x,d,.069) for x,d in points] + [e.p(x,d,z0 if x==u0 else z1) for x,d in points]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    b.surf(key,mat,world,[tuple(reversed(f)) for f in faces])

def railing(e,b,mat,key,a,c,step=.24,high=.90):
    ua,va,za=a
    ub,vb,zb=c
    n=max(1,round(((ub-ua)**2+(vb-va)**2)**.5/step))
    for i in range(n+1):
        s=i/n; u,v,z=(x+(y-x)*s for x,y in zip(a,c))
        e.tube(b,key+" · 竖杆",mat,(u,v,z),(u,v,z+high),.013,.013,6)
    for off in (.10,high):
        e.tube(b,key+" · 通长栏杆",mat,(ua,va,za+off),(ub,vb,zb+off),.026,.026,8)

def stair_profile(floor):
    """West door treads, from farthest/lowest to nearest/highest."""
    return [(3.18+(4-i)*.34, .069+(floor-.069)*(i+1)/5) for i in range(5)]


def stair_rail(e, b, mat, mouth, floor):
    profile=stair_profile(floor)
    key="西入口阶梯斜栏杆"
    for u in (mouth-2.25, mouth+2.25):
        stations=[(front-.17,z) for front,z in profile]
        # Rail slopes continuously; post feet reach their discrete support.
        near=2.81
        far,z_far=stations[0]
        stations += [(near,floor)]
        for v,z in stations:
            t=(far-v)/(far-near)
            top=z_far+t*(floor-z_far)+.87
            e.tube(b,key+" · 竖杆",mat,(u,v,z-.006),(u,v,top),.013,.013,6)
        for off in (.23,.87):
            e.tube(b,key+" · 通长栏杆",mat,(u,far,z_far+off),(u,near,floor+off),.026,.026,8)


def apply_teaching13_west(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_east import patch_materials, window
    item=next(r for r in data["buildings"] if r["archive_code"]=="B011")
    assert item["key"]=="w244249221"
    root=next(o for o in scene.objects if o.get("档案编号")=="B011" and o.get("地图ID")==item["key"])
    assert not any(c.name==SCOPE for c in bpy.data.collections)
    col=collection(SCOPE,parent)
    col["校方样证"]=PANO+" | 073 / 6664845 r、b；072 / 6664846、064 / 6664854 仅作楼体方位比对。"
    col["取舍"]="可见三道走廊、门罩、台阶、近侧沿墙坡道。其深度和标高为视觉估设；遮挡上部和南墙不改，不补门牌。"
    col["文字交叉核对"]="https://jwc.cugb.edu.cn/c/2022-03-04/748368.shtml ; https://www.cugb.edu.cn/xxzb.jhtml"
    e=west_edge(item)
    m=patch_materials(noise_mat)
    m["brown"]=noise_mat("教13西面首层 · 灰棕石饰","777168","9c9589",.83,11,110,.003)
    m["tile_edge"]=noise_mat("教13西走廊 · 淡灰微蓝细砖","a6afaf","cbd1cf",.80,10,115,.003)
    m["canopy"]=noise_mat("教13西门薄石灰雨篷","949a97","bec3bd",.79,10,140,.004)
    g=Batches(col)
    edge_len=e.l
    e.box(g,"西墙石台基",m["brown"],edge_len/2,.049,2.39,edge_len,.106,4.78)
    e.box(g,"西墙三层可见细面",m["tile"],edge_len/2,.037,10.28,edge_len,.084,11.04)
    for u in (5.8,8.8,18.3,21.5,25.0):
        window(e,g,m,u,2.04,1.46,1.58,"首层浅框混合窗",True)
    for z in (.46,2.28,4.36,7.48,10.69,13.88):
        window(e,g,m,1.42,z,.49,.35,"转角小双分格",True)

    mouth=14.2
    for i,z in enumerate((5.15,8.35,11.55),1):
        t=f"西走廊可见层 {i}"
        a,c=3.4,27.35
        mid=(a+c)/2; span=c-a
        e.box(g,t+" · 悬挑楼板",m["tile_edge"],mid,1.08,z-.23,span,2.31,.46)
        e.box(g,t+" · 厚砖裙",m["tile_edge"],mid,2.11,z+.14,span,.23,.45)
        for u in (a+.14,c-.14):
            e.box(g,t+" · 两端砖裙",m["tile_edge"],u,1.18,z+.14,.25,1.89,.45)
            railing(e,g,m["silver"],t,(u,.29,z+.33),(u,2.11,z+.33),step=.225,high=.60)
        railing(e,g,m["silver"],t,(a+.16,2.11,z+.33),(c-.16,2.11,z+.33),step=.205,high=.60)
        for u in (5.8,9.1,12.4,15.7,19.0,22.3,25.6):
            e.box(g,t+" · 板底条灯",m["plaque"],u,1.12,z-.466,.63,.10,.04)

    floor=.75
    e.box(g,"西入口 · 较浅灰色方柱门框",m["tile_edge"],mouth,.32,2.26,4.80,.55,3.41)
    e.box(g,"西入口 · 深色玻璃后衬",m["stain"],mouth,.619,2.05,3.88,.105,2.60)
    for j in range(4):
        u=mouth+(j-1.5)*.94
        e.box(g,f"西入口玻璃 {j+1}",m["glass11"],u,.684,2.05,.872,.037,2.34)
        e.box(g,"西入口 · 金属横档",m["silver"],u,.727,2.94,.90,.048,.053)
        e.box(g,"西入口 · 短立拉手",m["silver"],u+.24,.765,1.73,.043,.047,.35)
    for j in range(5):
        e.box(g,"西入口 · 门扇金属竖梃",m["silver"],mouth+(j-2)*.94,.713,2.05,.063,.066,2.55)
    e.box(g,"西入口 · 薄平雨篷",m["canopy"],mouth,1.42,4.12,7.45,2.69,.21)
    e.box(g,"西入口 · 平台",m["paving"],mouth,1.43,(floor+.069)/2,6.85,2.85,floor-.069)
    a,c=4.2,mouth-3.425
    ramp(e,g,"西入口 · 北侧沿立面坡道",m["paving"],a,c,.87,2.07,.095,floor)
    for v in (.91,2.03):
        railing(e,g,m["silver"],"西入口坡道栏杆",(a,v,.095),(c,v,floor),step=.23,high=.87)
    e.box(g,"西入口 · 坡脚衔接",m["curb"],a-.43,1.47,.078,.87,1.20,.156)

    # Treads ascend towards the wall; the riser group touches the landing.
    for front,h in stair_profile(floor):
        e.box(g,"西入口 · 石台阶",m["paving"],mouth,(2.734+front)/2,(h+.069)/2,
              4.65,front-2.734,h-.069)
        e.box(g,"西入口 · 浅色踏沿",m["curb"],mouth,front-.005,h-.020,4.69,.042,.041)
    stair_rail(e,g,m["silver"],mouth,floor)
    e.box(g,"西入口 · 步行道侧接坡",m["paving"],mouth,4.87,.073,5.3,.68,.137)

    for o in g.flush():
        w=o.matrix_world.copy()
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        o.matrix_world=w
        o["证据等级"]="校方实景比对，尺寸估设"
    root["可核对出入口"]="北（072）；东（064）；西（073，门罩、台阶和坡道）；未推断南门"
    return col

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:
        data=json.load(f)
    sc=bpy.context.scene
    col=apply_teaching13_west(sc,sc.collection,data)
    print("B011 west editable meshes",len(col.objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for key in a.views:
        title,pos,at,lens=VIEWS[key]
        cam=bpy.data.cameras.new(title);cam.lens=lens
        ob=bpy.data.objects.new(title,cam);sc.collection.objects.link(ob)
        ob.location=pos;ob.rotation_euler=(Vector(at)-ob.location).to_track_quat("-Z","Y").to_euler()
        sc.camera=ob;sc.render.engine="CYCLES";sc.cycles.samples=10;sc.cycles.use_denoising=False
        sc.render.resolution_x=1050;sc.render.resolution_y=740;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format="JPEG";sc.render.filepath=str(a.out.with_name(key+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    main()
