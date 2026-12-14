"""Create the editable campus scene, using only Blender and the source layer JSON."""
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from building_index import building_codes
from landmark_details import design as landmark_design, east_gate
def parse():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--layers",type=Path,default=ROOT/"model/campus-layers.json.gz")
    a.add_argument("--out",type=Path,default=ROOT/"model")
    a.add_argument("--preview",action="store_true")
    a.add_argument("--show-ids",action="store_true",help="Show building IDs in the editable scene viewport.")
    a.add_argument("--samples",type=int,default=20)
    return a.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])

def srgb(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4

def material(name,code,rough=.83):
    c=tuple(srgb(int(code[i:i+2],16)/255) for i in (0,2,4))
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1);m.use_nodes=True
    node=m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value=(*c,1)
    node.inputs["Roughness"].default_value=rough
    return m

PALETTE={
 "base":("展台底面","c5c7be"),"campus":("校园地表","e4dfcf"),"outside":("街区留白","d6dbd2"),
 "board":("渲染背景","dfe5e7"),"grounds":("草地","8da780"),"park":("绿地","aab893"),
 "pave":("广场铺装","d5c6af"),"sitework":("地图标示施工区","c9b695"),"water":("水面","6ea2a8"),
 "drive":("车行道","969d9e"),"walk":("步道","b3b4a9"),"main":("街道","758487"),
 "field":("运动草坪","6d9878"),"court":("球场","729494"),"track":("跑道","af695a"),
 "line":("场线 / 导览","e9e9d8"),"roadline":("车道标线","dfdacf"),
 "context":("背景建筑","b5bcb9"),"contextroof":("背景屋顶","c9d0cd"),
 "chalk":("学院浅灰","e8dfd1"),"warm":("教学石材","d7bb97"),
 "brick":("传统红砖","ab7462"),"brickroof":("深灰瓦色","7e6e68"),
 "sand":("宿舍与生活建筑","d4c0a9"),"cream":("浅色公共建筑","e9e0c6"),
 "research":("研究建筑","9eafb2"),"library":("图书馆暖砖","ad7764"),
 "glass":("概念玻璃立面","557988"),"glasslight":("玻璃屋顶","839fa5"),
 "roof":("灰色屋顶","c1c2b6"),"gym_silver":("体育馆银灰拱顶","aebdbf"),"charcoal":("深色基座与栏杆","41545a"),"trim":("外墙构件","e9e5d8"),
 "tree1":("树冠深绿","547762"),"tree2":("树冠中绿","6a8d70"),"tree3":("树冠亮绿","86a176"),
 "trunk":("树干","776654"),"red":("标志红","ab655a"),"north":("北向标识","42616a"),
}
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def mesh(name,verts,faces,col,mats):
    if not faces: return None
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);col.objects.link(ob)
    for m in mats: data.materials.append(m)
    return ob

def xy_area(r):
    return .5*sum(x*v-y*u for (x,y),(u,v) in zip(r,r[1:]+r[:1]))

def clean(rings):
    ans=[]
    for i,r in enumerate(rings):
        out=[]
        for q in r:
            p=tuple(q)
            if not out or p!=out[-1]:out.append(p)
        if len(out)>1 and out[-1]==out[0]:out.pop()
        if len(out)<3 or abs(xy_area(out))<1e-8:continue
        if (xy_area(out)>0)!=(i==0):out.reverse()
        ans.append(out)
    return ans

def surface(name,rings,z,col,mat):
    rings=clean(rings)
    vec=[[Vector((x,y,z)) for x,y in ring] for ring in rings]
    faces=tessellate_polygon(vec)
    vertices=[tuple(v) for ring in vec for v in ring]
    result=mesh(name,vertices,faces,col,[mat])
    return result

def prism(name,rings,z,h,col,wall,top):
    rings=clean(rings)
    n=sum(map(len,rings))
    seq=[(x,y) for r in rings for x,y in r]
    verts=[(x,y,k) for k in (z,z+h) for x,y in seq]
    faces=[]
    offset=0
    for r in rings:
        for i in range(len(r)):
            a=offset+i;b=offset+(i+1)%len(r)
            faces.append((a,b,b+n,a+n))
        offset+=len(r)
    wall_count=len(faces)
    for tri in tessellate_polygon([[Vector((x,y,z)) for x,y in r] for r in rings]):
        a,b,c=tri
        if ((seq[b][0]-seq[a][0])*(seq[c][1]-seq[a][1])-(seq[b][1]-seq[a][1])*(seq[c][0]-seq[a][0]))<0:
            b,c=c,b
        faces.append((a+n,b+n,c+n));faces.append((c,b,a))
    ob=mesh(name,verts,faces,col,[wall,top])
    if ob:
        for f in ob.data.polygons: f.material_index=int(f.index>=wall_count and (f.index-wall_count)%2==0)
    return ob

def line_verts(x,y,z,p,q,width):
    dx,dy=p-x,q-y;l=math.hypot(dx,dy)
    if l<.01:return []
    i,j=-dy*width/(2*l),dx*width/(2*l)
    return [(x-i,y-j,z),(p-i,q-j,z),(p+i,q+j,z),(x+i,y+j,z)]

def flat_lines(name,segments,z,width,col,mat):
    verts=[];faces=[]
    for a,b in segments:
        v=line_verts(*a,z,*b,width)
        if not v:continue
        k=len(verts);verts.extend(v);faces.append(tuple(range(k,k+4)))
    return mesh(name,verts,faces,col,[mat])

def in_ring(x,y,r):
    hit=False
    for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
        if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):hit=not hit
    return hit

def inside(x,y,ring):
    return in_ring(x,y,ring[0]) and not any(in_ring(x,y,r) for r in ring[1:])

def bounds(rings):
    x,y=zip(*rings[0]);return min(x),min(y),max(x),max(y)

def style(item):
    n=item["name"]
    if not item["campus"]:return "context","contextroof"
    if "国际会议" in n:return "sand","roof"
    if "图书馆" in n:return "library","brickroof"
    if "体育馆" in n:return "cream","gym_silver"
    if "科研楼" in n:return "warm","roof"
    if "逸夫" in n:return "chalk","roof"
    if "校史馆" in n or "教1楼" in n:return "brick","brickroof"
    if "综合办公" in n or "地调楼" in n:return "cream","roof"
    if item["kind"] in ("dormitory","apartments","residential") or (n.startswith("学") and "楼" in n):
        return "sand","roof"
    if "餐" in n:return "warm","roof"
    if item["height"]>32:return "chalk","roof"
    return ("chalk","roof") if sum(ord(x) for x in item["key"])%3 else ("warm","roof")

def facets(parent,item,col,mat):
    if not item["campus"] or item["height"]<5.9 or item["area"]<60:return
    ring=clean(item["polygon"])[0];verts=[];faces=[]
    base=item["base"]+.04;h=item["height"]-item["base"]
    floors=max(1,min(25,round(item["levels"] or h/3.55)))
    floor=h/floors
    n=item["name"]
    wide=3.2 if "科研" in n or "图书馆" in n else 3.85
    for a,b in zip(ring,ring[1:]+ring[:1]):
        x,y=a; dx,dy=b[0]-x,b[1]-y; length=math.hypot(dx,dy)
        if length<5.2:continue
        u,v=dx/length,dy/length
        e,f=v*.042,-u*.042
        count=max(1,int(round(length/wide)))
        sep=length/count
        ww=sep*(.65 if "科研" in n else .53)
        for i in range(count):
            center=(i+.5)*sep
            lo,hi=center-ww*.5,center+ww*.5
            L=(x+lo*u+e,y+lo*v+f);R=(x+hi*u+e,y+hi*v+f)
            for level in range(floors):
                z=base+level*floor+floor*.29
                k=len(verts)
                verts.extend([(L[0],L[1],z),(R[0],R[1],z),(R[0],R[1],z+floor*.46),(L[0],L[1],z+floor*.46)])
                faces.append((k,k+1,k+2,k+3))
    w=mesh(parent.name+" · 示意门窗",verts,faces,col,[mat])
    if w:
        w.parent=parent
        w["source"]="几何脚本示意 / 不代表实测立面"

def field_marks(obj,r,col,mat,z):
    # Only draw lines where an actual mapped sport surface exists.
    if r["kind"]!="pitch":return
    ring=clean(r["polygon"])[0]
    candidates=[(math.hypot(b[0]-a[0],b[1]-a[1]),a,b) for a,b in zip(ring,ring[1:]+ring[:1])]
    length,p,q=max(candidates)
    if length<12:return
    u,v=(q[0]-p[0])/length,(q[1]-p[1])/length
    cx=sum(x for x,_ in ring)/len(ring);cy=sum(y for _,y in ring)/len(ring)
    ux=[(x-cx)*u+(y-cy)*v for x,y in ring]
    vy=[-(x-cx)*v+(y-cy)*u for x,y in ring]
    a,b=min(ux),max(ux); c,d=min(vy),max(vy)
    span=min(b-a,d-c)
    if span<9:return
    md=min(span*.075,2.0);a+=md;b-=md;c+=md;d-=md
    def t(x,y):return (cx+x*u-y*v,cy+x*v+y*u)
    frame=[t(a,c),t(b,c),t(b,d),t(a,d)]
    if not all(in_ring(*p,ring) for p in frame):return
    mid=(a+b)*.5
    circle=[t(mid+span*.12*math.cos(k*math.tau/24),(c+d)/2+span*.12*math.sin(k*math.tau/24)) for k in range(24)]
    seg=list(zip(frame,frame[1:]+frame[:1]))+[(t(mid,c),t(mid,d))]+list(zip(circle,circle[1:]+circle[:1]))
    if (r["sport"] or "").lower() in ("soccer","football") or span>26:
        field=(b-a)*.16
        w=(d-c)*.45
        for end,direction in ((a,1),(b,-1)):
            y=(c+d-w)*.5
            p=[t(end,y),t(end+direction*field,y),t(end+direction*field,y+w),t(end,y+w)]
            seg.extend(zip(p,p[1:]))
    flat_lines(obj.name+" · 运动划线示意",seg,z,.18,col,mat)

def trees(scene,greens,buildings,road,data,mat):
    rng=random.Random(245164271)
    def blockers(objects):
        return [(bounds(k["polygon"]),k["polygon"]) for k in objects]
    avoid=blockers(buildings)+blockers(road)
    usable=[]
    for x in greens:
        p=x["polygon"]; a,b,c,d=bounds(p)
        if (c-a)*(d-b)<160:continue
        step=9.0 if (c-a)*(d-b)<4500 else 12.0
        py=b+step*.53
        while py<d-step*.22:
            px=a+step*.57
            while px<c-step*.22:
                u=px+rng.uniform(-1.9,1.9);v=py+rng.uniform(-1.9,1.9)
                if inside(u,v,p) and not any(a-2<=u<=c+2 and b-2<=v<=d+2 and inside(u,v,s) for ((a,b,c,d),s) in avoid):
                    usable.append((u,v,rng.uniform(3.6,6.8),"概念绿化"))
                px+=step
            py+=step
    for i in data["trees"]:
        usable.append((i["x"],i["y"],i.get("height") or 5.3,i["tag"]))
    stock=[]
    for i in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
        ob=bpy.context.object
        stock.append(ob.data.copy())
        stock[-1].materials.append(mat[f"tree{i+1}"])
        bpy.data.objects.remove(ob,do_unlink=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=7,radius=1,depth=1)
    ob=bpy.context.object; trunk=ob.data.copy();trunk.materials.append(mat["trunk"]);bpy.data.objects.remove(ob,do_unlink=True)
    for i,(x,y,h,src) in enumerate(usable):
        v=bpy.data.objects.new(f"树冠 {i+1:03}",stock[i%3]);scene.objects.link(v)
        scale=rng.uniform(.92,1.1); v.location=(x,y,h*.68);v.scale=(h*.45*scale,h*.41*scale,h*.48);v.rotation_euler.z=rng.uniform(0,math.tau)
        v["source"]=src
        z=bpy.data.objects.new(f"树干 {i+1:03}",trunk);scene.objects.link(z)
        z.location=(x,y,h*.21);z.scale=(.16,.16,h*.42)
    return len(usable)

def cube(name,loc,dim,col,mat):
    x,y,z=loc; a,b,c=[d*.5 for d in dim]
    vs=[(x+i*a,y+j*b,z+k*c) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return mesh(name,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,[mat])

def light(name,typ,location,target,energy,col,size=None):
    data=bpy.data.lights.new(name,typ);data.energy=energy
    if typ=="SUN":data.angle=math.radians(16)
    if size is not None:data.size=size
    ob=bpy.data.objects.new(name,data);col.objects.link(ob)
    ob.location=location;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob

def camera(name,view,box,zmax,col,aspect):
    A,B,C,D=box
    center=Vector(((A+C)*.5,(B+D)*.5,zmax*.24))
    direction=Vector(view).normalized();offset=direction*1600
    data=bpy.data.cameras.new(name);data.type="ORTHO";data.clip_end=8500
    ob=bpy.data.objects.new(name,data);col.objects.link(ob)
    ob.location=center+offset;ob.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
    right,up=[ob.rotation_euler.to_matrix()@Vector(v) for v in [(1,0,0),(0,1,0)]]
    cloud=[Vector((x,y,z)) for x in [A,C] for y in [B,D] for z in [-11,zmax]]
    x=[(v-center).dot(right) for v in cloud];y=[(v-center).dot(up) for v in cloud]
    data.ortho_scale=max((max(x)-min(x)),(max(y)-min(y))*aspect)*1.08
    ob.location+=right*((max(x)+min(x))*.5)+up*((max(y)+min(y))*.5)
    return ob

def run(args):
    read=gzip.open if args.layers.suffix==".gz" else open
    with read(args.layers,"rt",encoding="utf-8") as fp:data=json.load(fp)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        if not c.objects and not c.children:bpy.data.collections.remove(c)
    scene=bpy.context.scene
    scene.name="中国地质大学（北京）· 学院路主校区"
    scene.unit_settings.system="METRIC"
    scene["数据声明"]="地图轮廓与有标注的高度单独保留，其他高度、立面、绿化为估算或示意。"
    scene["坐标系"]=data["crs"]
    scene["局部原点 UTM"]=data["utm_origin"]
    scene["校内建筑对象数"]=data["summary"]["campus_building_objects"]
    mat={key:material(*value) for key,value in PALETTE.items()}
    master=collection("CUGB · 学院路主校区")
    slabs=collection("01 · 地台与校园边界",master)
    buildings=collection("02 · 校区建筑 / 单体可编辑",master)
    sourced=collection("按地图高度或层数",buildings); estimated=collection("高度估算",buildings)
    context=collection("03 · 邻近街区背景",master)
    terrace=collection("04 · 道路、运动场与广场",master)
    landscape=collection("05 · 绿地与示意乔木",master)
    details=collection("06 · 示意立面，可整组隐藏",master)
    portals=collection("07 · 地图门点与围栏",master)
    labels=collection("08 · 逐栋编号（可切换显示）",master)
    studio=collection("90 · 相机、灯光与渲染台")
    prism("校园与街区模型底板",data["context"],-10.5,10.4,slabs,mat["base"],mat["outside"])
    surface("OSM 校园地表",data["campus"],-.02,slabs,mat["campus"])
    greens=[]
    for r in data["area_surfaces"]:
        kind=r["kind"]
        if kind in {"park","garden","grass","meadow","flowerbed","wood","forest","recreation_ground"}:
            greens.append(r);key="park" if kind in {"garden","park"} else "grounds";z=.022;col=landscape
        elif kind=="pitch":key="field" if r["sport"] in ("soccer","football") else "court";z=.15;col=terrace
        elif kind=="track":key="track";z=.075;col=terrace
        elif kind=="construction":key="sitework";z=.035;col=terrace
        elif kind in {"water","pond","basin"}:key="water";z=.032;col=landscape
        else:key="pave";z=.065;col=terrace
        o=surface(r["name"] or f"{kind} · {r['key']}",r["polygon"],z,col,mat[key]); 
        if o and kind=="pitch":field_marks(o,r,col,mat["line"],z+.014)
    for idx,r in enumerate(sorted(data["road_surfaces"],key=lambda p:(p["width"],p["key"]))):
        kind=r["kind"];key="main" if kind in {"motorway","trunk","primary","secondary"} else "drive" if r["width"]>=3.6 else "walk"
        surface(r["name"] or f"{kind} · {r['key']}",r["polygon"],.045+idx*.00012,terrace,mat[key])
    boundary_lines=list(zip(data["campus"][0],data["campus"][0][1:]+data["campus"][0][:1]))
    flat_lines("校区参考边界",boundary_lines,.116,1.6,slabs,mat["north"])
    objects=[]
    codes=building_codes(data)
    for index,r in enumerate(data["buildings"]):
        code=codes[index]
        key1,key2=style(r)
        group=(estimated if "估算" in r["height_source"] else sourced) if r["campus"] else context
        name=code+" · "+(r["name"] or "未标名建筑")+" · "+r["key"]
        profile=r.get("landmarks",{}).get("profile")
        height=r["height"]-r["base"]
        wall_height=height-min(.34*height,5.4) if profile=="gym_vault" else height
        obj=prism(name,r["polygon"],r["base"]+.04,wall_height,group,mat[key1],mat[key2])
        if not obj:continue
        # Place each editable object origin at its own plan reference point.
        origin=Vector((*r["location"],r["base"]+.04))
        # Generate dependent detail while geometry is still in geographic local coordinates.
        if profile not in {"gym_vault","curtain_bow"}:
            facets(obj,r,details,mat["glass"])
        if profile:
            landmark_design(obj,r,clean(r["polygon"])[0],details,mat,mesh)
        for child in obj.children:
            child.location-=origin
        for v in obj.data.vertices:v.co-=origin
        obj.location=origin
        obj["档案编号"]=code
        obj["地图名称"]=r["name"];obj["地图ID"]=r["key"]
        obj["高度 m"]=r["height"];obj["高度来源"]=r["height_source"];obj["轮廓来源"]=r["source"]
        obj["校区边界内"]=r["campus"];obj["占地 m²"]=r["area"]
        if r["levels"] is not None:obj["地图层数"]=r["levels"]
        if profile:
            obj["校方参考链接"]=r["landmarks"]["source"]
            obj["立面与楼层说明"]=r["landmarks"]["note"]
            if r["landmarks"].get("levels_label"):
                obj["校方楼层口径"]=r["landmarks"]["levels_label"]
        if r["campus"]:
            label_data=bpy.data.curves.new(code,"FONT")
            label_data.body=code
            label_data.align_x="CENTER";label_data.align_y="CENTER"
            label_data.size=max(2.1,min(8.0,math.sqrt(r["area"])*.16))
            label_data.materials.append(mat["north"])
            label=bpy.data.objects.new(code+" · 屋顶编号",label_data)
            labels.objects.link(label);label.location=(*r["location"],r["height"]+1.0)
        objects.append(obj)
    for p in data["points"]:
        if not p["name"]:continue
        if p["name"]=="中国地质大学东门":
            east_gate(p,portals,mat,mesh)
            continue
        o=cube(p["name"]+" · 地图标记",(p["x"],p["y"],1.55),(2.5,2.5,3.1),portals,mat["red"])
        o["source"]="OSM 点位及示意标柱"
    for f in data["fences"]:
        pts=f["xy"]
        flat_lines("围界线 · "+f["kind"],list(zip(pts,pts[1:])),.20,.5,portals,mat["north"])
    count=trees(landscape,greens,data["buildings"],data["road_surfaces"],data,mat)
    scene["示意乔木对象数"]=count
    labels.hide_render=True
    labels.hide_viewport=not args.show_ids
    A,B,C,D=bounds(data["context"])
    cube("仅渲染用背景地面",((A+C)*.5,(B+D)*.5,-12.8),(15000,15000,2),studio,mat["board"])
    zmax=max(r["height"] for r in data["buildings"])
    cam=camera("01 斜俯 · 校区全景",(0.62,-0.93,1.03),(A,B,C,D),zmax,studio,1440/1060)
    camera("02 正北朝上 · 总平面",(0,0,1),(A,B,C,D),0,studio,1440/1060)
    scene.camera=cam
    light("主光 · 柔和日照","SUN",(-350,-250,510),(0,0,0),2.65,studio)
    world=bpy.data.worlds.new("雾灰天空");scene.world=world;world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs[0].default_value=(.72,.82,.92,1)
    world.node_tree.nodes.get("Background").inputs[1].default_value=.48
    scene.render.engine="CYCLES";scene.cycles.samples=args.samples;scene.cycles.use_denoising=False
    scene.render.resolution_x=1440;scene.render.resolution_y=1060
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False;scene.render.threads_mode="FIXED";scene.render.threads=min(12,os.cpu_count() or 4)
    try:scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast"
    except TypeError:pass
    args.out.mkdir(parents=True,exist_ok=True)
    for ob in bpy.context.selected_objects:ob.select_set(False)
    if objects:bpy.context.view_layer.objects.active=objects[0]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.shading.type="SOLID"
                area.spaces.active.shading.color_type="MATERIAL"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/"cugb-xueyuan.blend"),compress=True)
    for ob in master.all_objects:
        if ob.type=="MESH":ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(args.out/"cugb-xueyuan.glb"),export_format="GLB",
                              use_selection=True,export_extras=True,export_yup=True)
    result=dict(blender_version=bpy.app.version_string,building_meshes=len(objects),
        campus_buildings=data["summary"]["campus_building_objects"],trees_symbolic=count,
        model_objects=len(master.all_objects),units="meters",orientation="Blender X east, Y north, Z up",
        model_files=["cugb-xueyuan.blend","cugb-xueyuan.glb"])
    (args.out/"build-summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    if args.preview:
        scene.render.filepath=str(args.out/"cugb-campus-raw.png")
        bpy.ops.render.render(write_still=True)
    print(json.dumps(result,ensure_ascii=False))

if __name__=="__main__":
    run(parse())
