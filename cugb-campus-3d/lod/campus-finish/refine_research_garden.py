"""B010 east near base plus garden, from limited official exterior evidence."""
import argparse
import gzip
import json
from math import cos, sin, tau
from pathlib import Path
import random
import sys
import bpy
from mathutils import Vector

SCOPE="B010 · 东南石基座与两侧植物"
VIEWS={
    "research-east-garden":("科研楼 · 东南基座与苔草地",(336.9,290.5,2.5),(326.6,305.8,3.07),25),
    "research-north-iris":("科研楼 · 北墙鸢尾条带",(308.8,326.32,1.07),(302.6,324.99,.51),32),
}

def inside(point,r):
    x,y=point; hit=False
    for a,b in zip(r,r[1:]+r[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            hit=not hit
    return hit

def garden_records(data):
    from refine_research import frame
    center,u,v,width,depth=frame(data)
    # Photos locate the east lawn, not its dimension; seasonal beds are
    # interpretable, set off building surfaces and the mapped drive accordingly.
    bed=[
        ("东侧崂峪苔草", width/2+1.20,width/2+7.65,1.10,24.10),
        ("北侧鸢尾", -27.8,27.8,depth+.52,depth+1.43),
    ]
    for n,x0,x1,y0,y1 in bed:
        for i in range(7):
            for j in range(17):
                q=center+u*(x0+(x1-x0)*i/6)+v*(y0+(y1-y0)*j/16)
                xy=(q.x,q.y)
                assert not any(inside(xy,b["polygon"][0]) for b in data["buildings"] if b["campus"]),n
                assert not any(inside(xy,r["polygon"][0]) for r in data["road_surfaces"]),n
    return bed

def apply_research_garden(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches, noise_mat
    from refine_research import frame
    from refine_teaching_east import Edge
    center,u,v,width,depth=frame(data)
    root,=[o for o in scene.objects if o.get("档案编号")=="B010" and o.get("地图ID")=="w244249220"]
    assert root.get("南立面全景") and not bpy.data.collections.get(SCOPE)
    col=collection(SCOPE,parent)
    col["实景"]="071 / 6664847 l面，东南近边石材、窄深窗及草沿可见；远处侧背及上部遮挡不补。"
    col["植物依据"]="https://www.cugb.edu.cn/xynews/45983.jhtml ; https://www.cugb.edu.cn/jdxw/42595.jhtml"
    col["精度"]="植物位置、株数、颜色及花期只为示意；窗位及宽度是近景比例拟合，未新增侧门、牌字或设施。"
    g=Batches(col)
    def material(key,name,a,b,r=.78):
        return noise_mat("科研楼东侧 · "+name,a,b,r,8,115,.003)
    wall=material("wall","浅暖石","a49889","d7ccbc")
    rim=material("rim","石质内返","9b9284","c6bcac")
    soil=material("soil","植床土","414938","687853",.91)
    turf=material("turf","既有草沿的近景表现","526635","7f924d",.92)
    base=material("base","青暖灰路沿","8a897c","b6b4a8",.85)
    shade=material("shade","窗槽阴影","2d3536","566263",.81)
    glass=material("glass","深青灰分格窗玻璃","425862","829497",.26)
    steel=material("steel","浅灰窗扇","819294","becac5",.53)
    sedge=material("sedge","崂峪苔草 · 深叶","3b6237","668a45",.93)
    sedge_lit=material("sedge_lit","崂峪苔草 · 淡叶","587d41","8aa85b",.91)
    iris=material("iris","鸢尾狭直剑叶","3e6246","58866a",.90)
    iris_light=material("iris_light","鸢尾 · 较浅剑叶","4e7951","71976d",.92)
    petal=material("petal","鸢尾花 · 季节示意","64639a","9f90cf",.70)

    # Stone bays are confined to the southeastern lower return shown by 071/l.
    start=center+u*(width/2)
    e=Edge(tuple(start.xy),tuple((start+v*depth).xy),-1)
    assert e.nx>.98
    e.box(g,"东南基座 · 石勒脚",base,7.55,.32,.255,14.50,.31,.51)
    lo,hi=.30,14.80
    sill,head=1.03,6.70
    windows=[(2.42,1.48),(6.67,1.41),(10.87,1.38)]
    # Recess backing/glass stand ahead of the legacy hinted side surface
    # (d ≤ .255 m), but remain behind the new projected stone at d=.4195.
    last=lo
    for a,w in windows:
        l,h=a-w/2,a+w/2
        e.box(g,"东南基座 · 立窗间石墙",wall,(last+l)/2,.237,3.76,l-last,.365,7.52)
        e.box(g,"东南基座 · 窗上石带",wall,a,.237,(head+7.52)/2,w,.365,7.52-head)
        e.box(g,"东南基座 · 窗下石带",wall,a,.237,sill/2,w,.365,sill)
        for x in (l+.071,h-.071):
            e.box(g,"东南基座 · 深窗石返",rim,x,.302,(sill+head)/2,.141,.254,head-sill)
        e.box(g,"东南基座 · 厚窗台",rim,a,.364,sill-.045,w+.22,.355,.12)
        e.box(g,"东南基座 · 深窗基底",shade,a,.289,(sill+head)/2,w-.26,.032,head-sill)
        for j in range(4):
            z=sill+(j+.5)*(head-sill)/4
            e.box(g,"东南基座 · 青灰窗玻璃",glass,a,.327,z,w-.315,.038,(head-sill)/4-.053)
        e.box(g,"东南基座 · 窗中竖梃",steel,a,.365,(sill+head)/2,.061,.039,head-sill)
        for j in (0,1,2,3,4):
            z=sill+j*(head-sill)/4
            e.box(g,"东南基座 · 连续分格窗横梃",steel,a,.367,z,w-.24,.049,.053)
        last=h
    e.box(g,"东南基座 · 北段过渡石板",wall,(last+hi)/2,.237,3.76,hi-last,.365,7.52)
    for z in (.77,1.95,3.08,4.18,5.31,6.43,7.51):
        for x in (.70,4.55,8.75,12.55,14.20):
            e.box(g,"东南基座 · 石板短缝",rim,x,.423,z,.52,.006,.012)

    rng=random.Random(244249220)
    angle=e.t-1.5707963267948966
    def p(x,y,z):
        return tuple(center+u*x+v*y+Vector((0,0,z)))
    def planting_box(key,mat,x0,x1,y0,y1,z0,z1):
        g.box(key,mat,*p((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),x1-x0,y1-y0,z1-z0,angle)
    for n,x0,x1,y0,y1 in garden_records(data):
        is_iris=n.startswith("北")
        planting_box(n+" · 示例植床",soil if is_iris else turf,x0,x1,y0,y1,.019,.116)
        # Frame is low and lies inside the envelope checked against roads.
        if not is_iris:
            for xa,xb,ya,yb in ((x0,x0+.10,y0,y1),(x1-.10,x1,y0,y1),
                                  (x0+.10,x1-.10,y0,y0+.10),(x0+.10,x1-.10,y1-.10,y1)):
                planting_box(n+" · 草地石缘",base,xa,xb,ya,yb,.028,.147)
        ncol,nrow=(47,2) if is_iris else (11,34)
        for i in range(ncol):
            for j in range(nrow):
                if not is_iris and rng.random()<.17: continue
                x=x0+(x1-x0)*(i+.5+rng.uniform(-.17,.17))/ncol
                y=y0+(y1-y0)*(j+.5+rng.uniform(-.17,.17))/nrow
                phase=rng.uniform(0,tau)
                h=rng.uniform(.31,.55) if is_iris else rng.uniform(.13,.28)
                gl=rng.choice((iris,iris_light) if is_iris else (sedge,sedge_lit))
                for k in range(9 if is_iris else 7):
                    a=phase+k*(.39 if is_iris else 2.4)
                    length=h*rng.uniform(.66,1.14)
                    lean=length*rng.uniform(.14,.49) if is_iris else length*rng.uniform(.49,.95)
                    w=rng.uniform(.015,.024) if is_iris else rng.uniform(.004,.008)
                    c,s=cos(a),sin(a)
                    blade=[p(x-s*w*.45,y+c*w*.45,.116),p(x+s*w*.45,y-c*w*.45,.116),
                           p(x+c*lean*.44+s*w*.55,y+s*lean*.44-c*w*.55,.116+length*.58),
                           p(x+c*lean,y+s*lean,.116+length),
                           p(x+c*lean*.44-s*w*.55,y+s*lean*.44+c*w*.55,.116+length*.58)]
                    g.surf(n+" · 可编辑叶片",gl,blade,[(0,1,2,4),(4,2,3)])
                if is_iris and rng.random()<.28:
                    top=.17+h
                    g.tube(n+" · 花茎",iris,p(x,y,.111),p(x+.018,y,top),.008,.005,6)
                    for k in range(3):
                        a=k*tau/3+phase
                        g.surf(n+" · 花片（季节示意）",petal,
                               [p(x,y,top),p(x+.048*cos(a-.42),y+.048*sin(a-.42),top+.032),
                                p(x+.072*cos(a),y+.072*sin(a),top+.009),
                                p(x+.048*cos(a+.42),y+.048*sin(a+.42),top+.032)],[(0,1,2,3)])
    for ob in g.flush():
        m=ob.matrix_world.copy();ob.parent=root
        ob.matrix_parent_inverse=root.matrix_world.inverted();ob.matrix_world=m
        ob["证据"]="071近见部件或校方植物分区；坐标估设"
    return col

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--views",nargs="*",choices=VIEWS,default=[])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:data=json.load(f)
    sc=bpy.context.scene; col=apply_research_garden(sc,sc.collection,data)
    print("B010 editable objects",len(col.objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    for key in a.views:
        title,eye,target,lens=VIEWS[key]
        cam=bpy.data.cameras.new(title);cam.lens=lens;ob=bpy.data.objects.new(title,cam)
        sc.collection.objects.link(ob); ob.location=eye;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        sc.camera=ob;sc.render.engine="CYCLES";sc.cycles.samples=22;sc.cycles.use_denoising=False
        sc.render.resolution_x=960;sc.render.resolution_y=640;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format="JPEG";sc.render.filepath=str(a.out.with_name(key+".jpg"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    main()
