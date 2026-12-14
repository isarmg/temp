"""Finish the editable east-campus master scene; no camera animation.
Outdoor coordinates follow the existing scope. Indoor scenes retain separate
local coordinates unless surveyed floor transforms become available.
"""
import argparse
import gzip
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

LOD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(LOD),str(LOD.parent)]
from build_blender import collection,in_ring,surface
from build_east_gate import Batches,noise_mat,rgb,CFG

R=random.Random(20261214)
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"

def within(x,y,rings):
    return in_ring(x,y,rings[0]) and not any(in_ring(x,y,r) for r in rings[1:])

def inset_distance(x,y,ring):
    best=math.inf
    for (ax,ay),(bx,by) in zip(ring,ring[1:]+ring[:1]):
        dx=bx-ax;dy=by-ay
        t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1e-9)))
        best=min(best,math.hypot(x-ax-t*dx,y-ay-t*dy))
    return best

def edges(points,loop=False):
    return zip(points, points[1:]+(points[:1] if loop else []))

def landscape(parent,data):
    col=collection("06 · 东段绿化与路边设施（理想化）",parent)
    col["设计边界"]="保留地图绿地、主街和广场边界；树种表现、位置、密度与小品不是现场逐个测量。"
    col["参照全景"]=SOURCE
    m={}
    for k,n,a,b,rough,scale in [
        ("bark","浅沟棕灰树皮","44413a","746455",.90,8),
        ("leaf0","背光处深叶","233928","577348",.87,3),
        ("leaf1","中层阔叶","34502e","718e4c",.88,4),
        ("leaf2","日照叶层","466331","7a9a55",.86,4),
        ("leaf3","暖绿叶层","5b6532","9b9d52",.87,4),
        ("shrub","绿篱叶簇","29402c","587849",.89,8),
        ("ground","草地色差","536744","879769",.91,1.5),
        ("slate","广场深灰石质","606464","a2a49c",.82,7),
        ("warm","木坐板","57453a","8e6d50",.78,17),
        ("metal","深灰户外金属","2e3838","4c554e",.49,8),
        ("medal","东门蓝灰嵌石","4c686c","7e9491",.72,7)]:
        m[k]=noise_mat(n,a,b,rough,scale,110,.008 if k in ["bark","slate"] else .003)
    canopy=Batches(col)
    ground=collection("现有绿地边界内的草皮与小品",col)
    bldgs=[b["polygon"] for b in data["buildings"]]
    roads=[road["polygon"] for road in data["road_surfaces"]]
    def available(x,y,margin,local):
        scope=data["scope"]; line=scope["boundary_x_at_y_zero_m"]+scope["x_per_y_slope"]*y
        if x<line+margin or not within(x,y,local):return False
        if inset_distance(x,y,local[0])<margin:return False
        if any(within(x,y,p) or inset_distance(x,y,p[0])<margin for p in bldgs):
            return False
        return not any(within(x,y,p) or inset_distance(x,y,p[0])<margin*.45 for p in roads)
    seen=[]
    for spot in data["area_surfaces"]:
        if spot["kind"] not in {"park","garden","grass"}:continue
        if spot.get("name")=="夏日广场":continue
        rings=spot["polygon"]; ring=rings[0]
        title=spot.get("name") or spot["key"]
        surface(title+" · 原边界草皮",rings,.159,ground,m["ground"])
        x0=min(p[0] for p in ring);x1=max(p[0] for p in ring)
        y0=min(p[1] for p in ring);y1=max(p[1] for p in ring)
        area=.5*abs(sum(ax*by-ay*bx for (ax,ay),(bx,by) in edges(ring,True)))
        target=min(25,max(3,round(area/115))); put=0
        for _ in range(target*22):
            x=R.uniform(x0,x1);y=R.uniform(y0,y1)
            height=R.uniform(5.4,10.8);rad=R.uniform(1.5,3.25)
            if not available(x,y,rad+1.2,rings):continue
            if any(math.hypot(x-xx,y-yy)<r+rad+1.2 for xx,yy,r in seen):continue
            seen.append((x,y,rad));put+=1
            trunk=(x+R.uniform(-.24,.24),y+R.uniform(-.24,.24),height*.78)
            canopy.tube("自然分枝树干",m["bark"],(x,y,.16),trunk,.038*height,.011*height,8)
            for k in range(8):
                t=math.tau*(k+.35*R.random())/8
                vx=math.cos(t);vy=math.sin(t)
                z=height*(.65+.17*R.random())
                p=(x+vx*rad*.86,y+vy*rad*.86,z+R.uniform(.30,1.1))
                canopy.tube("多方向的主枝",m["bark"],(x,y,z*.81),p,.01*height,.002*height,6)
                for _ in range(11):
                    d=R.uniform(.24,1.03)*rad
                    u=t+R.uniform(-.63,.63)
                    rx=R.uniform(.21,.51)*rad
                    canopy.leaf("不规则分层阔叶",m[f"leaf{R.randrange(4)}"],
                        x+math.cos(u)*d,y+math.sin(u)*d,z+R.uniform(-.36,1.25),rx,rx*R.uniform(.69,1.03),rx*R.uniform(.46,.78))
            for _ in range(10):
                dx=R.gauss(0,rad*.26);dy=R.gauss(0,rad*.26)
                a=R.uniform(.38,.69)*rad
                canopy.leaf("亮色树冠顶部",m[f"leaf{R.choice((1,2,3))}"],x+dx,y+dy,height*.90+R.uniform(-.4,.6),a,a*.7,a*.56)
            if put>=target:break
        for (ax,ay),(bx,by) in edges(ring,True):
            d=math.hypot(bx-ax,by-ay);n=int(d/1.4)
            if n<3: continue
            dx=(bx-ax)/d;dy=(by-ay)/d
            for j in range(1,n):
                x=ax+(bx-ax)*j/n;y=ay+(by-ay)*j/n
                for sign in (1,-1):
                    xx=x+sign*.98*dy;yy=y-sign*.98*dx
                    if not available(xx,yy,.55,rings):continue
                    if R.random()<.58:
                        canopy.leaf("分段绿篱（非逐株定位）",m["shrub"],xx,yy,.48,R.uniform(.50,.67),.50,R.uniform(.33,.52))
                    break
    # Small public-space details stay inside the plaza, never in circulation lanes.
    props=Batches(ground)
    y=CFG["gate_centre_y_local_m"]
    x=512.8
    for ri,ro,w in [(.91,1.07,"medal"),(.69,.731,"medal"),(.30,.35,"slate")]:
        for i in range(96):
            a=math.tau*i/96;b=math.tau*(i+1)/96
            vs=[(x+r*math.cos(t),y+r*math.sin(t),.341) for r,t in [(ri,a),(ro,a),(ro,b),(ri,b)]]
            props.surf("校门铺地圆形嵌石（比例估计）",m[w],vs,[(0,1,2,3)])
    for x,y in [(302.9,185.4),(337.2,204.0),(362.0,243.0),(442.7,244.0),(405.0,68.7),(-58.5,260.1)]:
        if any(within(x,y,p) for p in bldgs+roads):continue
        props.box("校园长椅 · 暖木座板",m["warm"],x,y,.51,1.65,.42,.059)
        props.box("校园长椅 · 木靠背",m["warm"],x,y+.19,.84,1.65,.063,.24)
        for a in (-.62,.62):
            props.box("校园长椅 · 铸铁脚",m["metal"],x+a,y,.26,.074,.38,.48)
    canopy.flush();props.flush()
    col["补充理想化树木数量"]=len(seen)
    return len(seen)

def studio(scene,parent):
    # A coherent, softly directional afternoon rather than an unlit GIS browse.
    old=next((o for o in scene.objects if o.type=="LIGHT" and o.name.startswith("三月东门")),None)
    if old:
        target=Vector((-.64,-.55,.53))
        old.rotation_euler=(-target).to_track_quat("-Z","Y").to_euler()
        old.data.energy=2.52;old.data.angle=math.radians(1.12)
        old.data.color=(1,.88,.74)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.05
    col=collection("91 · 全局静态审阅视角（无动画）",parent)
    def still(title,eye,at,lens,ortho=None):
        camera=bpy.data.cameras.new(title);camera.lens=lens;camera.clip_end=3500
        if ortho:
            camera.type="ORTHO";camera.ortho_scale=ortho
        o=bpy.data.objects.new(title,camera);col.objects.link(o)
        o.location=eye;o.rotation_euler=(Vector(at)-o.location).to_track_quat("-Z","Y").to_euler()
        return o
    views={
       "overview":still("东段俯瞰", (760,-410,620),(286,167,1),45,980),
       "walk":still("摇篮路 · 人行视角",(405,128.65,1.74),(290,125.35,3.0),28),
       "gate":still("东校门 · 入口广场",(526,6.2,1.78),(488,6.2,4.35),24)
    }
    scene.camera=views["overview"]
    return views

def indoor(scene,paths):
    rooms=[]
    for path in paths:
        if not path.is_file():raise FileNotFoundError(path)
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            dst.scenes=sorted(src.scenes)
        for s in dst.scenes:
            s.name="室内 · "+s.name.replace("中国地质大学（北京） · 体育馆","")
            s["室外对应楼栋"]="B005 · 地大体育馆"
            s["拼接说明"]="独立局部坐标。未将推定的室内平面/层高冒充测绘后整体坐标。"
            rooms.append(s.name)
    gym=next(o for o in scene.objects if o.get("档案编号")=="B005")
    gym["打开室内"]="在 Blender 顶部的场景列表选择「室内 · …」"
    gym["可打开的室内"]= " | ".join(rooms)
    scene["体育馆室内场景数"]=len(rooms)
    return rooms

def main(a):
    with gzip.open(a.layers,"rt") as f:data=json.load(f)
    bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()))
    scene=bpy.context.scene;scene.name="主场景 · 国际会议中心及以东"
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    # Preserve the original split municipal labels, not two claims about one building.
    for obj in scene.objects:
        if obj.get("档案编号") in ("B019","B105"):
            obj["名称说明"]="地调楼=教14楼，两个底图轮廓的归属仍待地图位置核对。"
    n=landscape(parent,data)
    views=studio(scene,parent)
    names=indoor(scene,a.interior)
    scene["成景说明"]="东段建筑、主路与广场按底图；景观小品、树木和铺装作理想化。"
    scene["拍摄配置"]="仅静态视角，无关键帧、无视频。"
    a.out.mkdir(parents=True,exist_ok=True)
    bpy.context.window.scene=scene
    bpy.context.preferences.filepaths.save_version=0
    scene.render.resolution_x=1440;scene.render.resolution_y=960
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out/"cugb-campus-integrated.blend"),compress=True)
    for k in a.views:
        scene.camera=views[k]
        # Neutral background for the cut-out overview only. Ground-level
        # views retain physical atmosphere and a blue sky.
        scene.render.film_transparent=k=="overview"
        scene.use_nodes=k=="overview"
        if scene.use_nodes:
            node=scene.node_tree.nodes
            node.clear()
            layer=node.new("CompositorNodeRLayers")
            over=node.new("CompositorNodeAlphaOver")
            over.inputs[1].default_value=(.44,.46,.49,1)
            result=node.new("CompositorNodeComposite")
            scene.node_tree.links.new(layer.outputs["Image"],over.inputs[2])
            scene.node_tree.links.new(over.outputs["Image"],result.inputs["Image"])
        scene.render.resolution_x=a.width;scene.render.resolution_y=round(a.width/1.5)
        scene.cycles.samples=a.samples
        scene.render.filepath=str(a.out/(k+".jpg"))
        bpy.ops.render.render(write_still=True,scene=scene.name)
    print("Integrated:",n,"idealized trees",len(names),"editable interior scenes")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=LOD/"conference-east"/"cugb-conference-east.blend")
    p.add_argument("--layers",type=Path,default=LOD/"conference-east"/"scope-layers.json.gz")
    p.add_argument("--interior",type=Path,nargs="+",default=[
        LOD/"panorama"/"gym"/"gym-basketball.blend", LOD/"panorama"/"gym"/"gym-other-rooms.blend"])
    p.add_argument("--out",type=Path,default=LOD/"campus-finish")
    p.add_argument("--views",nargs="*",choices=["overview","walk","gate"],default=[])
    p.add_argument("--width",type=int,default=1140)
    p.add_argument("--samples",type=int,default=40)
    main(p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
