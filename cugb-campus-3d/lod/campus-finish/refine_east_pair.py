"""The photographed September 2026 corridor and the two visible exterior elevations."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector

ARTICLE="https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml"
PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314475.jpg"
GROUP="25 · 东1、东2楼新通道 · 2026照片可见范围"
IDS={"B059":"w743552440","B064":"w980542745"}
HEIGHT=9.8
BASE=-.027
TREE_STATIONS=((12.4,3.55,7.2,.25),(20.5,3.10,8.4,.33),(30.3,3.03,6.8,.22),(13.0,-8.2,7.0,.21),(41.2,-6.30,6.5,.20))
LANE=((56.1,230.40),(114.2,233.15))
VIEWS={
    "east-passage-2026":("东1东2楼 · 2026新通道",(53.8,230.3,2.12),(98.0,232.4,4.25),22),
    "east-passage-context":("东1东2楼 · 2026廊道轴线",(49.5,230.0,6.5),(88.0,232.0,5.2),25),
}


def materials(noise):
    specs={
        "east2":("东2新刷暖红墙","ac4a35","bb5b45",.86,10,150,.002),
        "east1":("东1新刷深红墙","902f28","aa4539",.87,10,145,.002),
        "edges":("廊道新灰蓝勒脚","797d87","9da1a3",.84,10,156,.002),
        "eaves":("浅色檐底","c0c1b5","d5d0bf",.82,10,152,.002),
        "roof":("薄深灰檐面","41464a","55595c",.87,10,150,.002),
        "frame":("银白更新窗框","b2b7b2","dadcd2",.60,10,150,.002),
        "opening":("廊道窗沿暗口","4f3630","676358",.81,10,154,.002),
        "glass":("新窗灰蓝玻璃","435760","6c838b",.26,10,155,.002,.18),
        "ac":("2026外机暖白外壳","c6c8be","e0e1d5",.70,10,154,.002),
        "dark_wire":("外机深孔与格栅","525e5f","70807b",.79,10,151,.001),
        "bark":("新通道乔木粗皮","5d5542","81725a",.90,11,155,.011),
        "leafa":("新通道乔木深叶","3a5623","577a30",.84,9,149,.002),
        "leafb":("新通道乔木青叶","5b7628","769244",.84,9,149,.002),
        "leafc":("新通道乔木日照叶","728336","8d9e42",.84,9,149,.002),
        "green":("新绿地 · 不拟合苗木种类","516629","778d42",.91,13,145,.008),
        "pave":("东西新通道灰米铺装","a3a69e","bbb9ab",.80,10,160,.003),
        "joint":("仿铺缝色差砖","989d95","adada2",.81,10,160,.003),
        "curb":("低矮灰路缘","afb1a8","c4c3b8",.90,10,149,.002),
    }
    return {k:noise(*spec) for k,spec in specs.items()}


def window(e,g,m,x,z,w,h):
    e.box(g,"新窗 · 阴影口",m["opening"],x,.071,z,w+.098,.049,h+.097)
    e.box(g,"新窗 · 灰蓝玻璃",m["glass"],x,.112,z,w,.032,h)
    for dx in (-w/2,.075,w/2):
        e.box(g,"新窗 · 银白竖框",m["frame"],x+dx,.137,z,.048,.070,h+.035)
    for dz in (-h/2,h*.31,h/2):
        e.box(g,"新窗 · 银白横框",m["frame"],x,.141,z+dz,w+.056,.071,.045)
    e.box(g,"新窗 · 石台",m["eaves"],x,.142,z-h/2-.055,w+.14,.207,.086)


def wall(e,g,ac,m,code,mode,condenser):
    L=e.w
    e.box(g,"2026橙红/深红墙薄壳",m["east1" if code=="B064" else "east2"],L/2,.035,HEIGHT/2,L,.070,HEIGHT)
    e.box(g,"2026浅灰勒脚",m["edges"],L/2,.101,.35,L,.146,.70)
    e.box(g,"浅檐底",m["eaves"],L/2,.176,HEIGHT-.152,L+.055,.435,.168)
    e.box(g,"深灰薄檐沿",m["roof"],L/2,.217,HEIGHT-.047,L+.072,.51,.102)
    if mode=="corner":
        xs=(L*.27,L*.72)
    else:
        n=max(2,round(L/3.18))
        xs=[.28+(j+.5)*(L-.56)/n for j in range(n)]
    for j,x in enumerate(xs):
        for f,z in enumerate((2.00,4.89,7.76)):
            window(e,g,m,x,z,1.41 if mode=="corner" else 1.49,1.43)
            # Photo shows numerous but non-uniform placements; spacing not a survey.
            if (j+f+int(code[-1]))%3!=1:
                side=1 if x<L-.97 else -1
                condenser(e,ac,m,x+side*.89,z-.42,"2026廊道侧白色外机")
    for x in (.16,L-.16):
        e.tube(g,"2026白色落水管",m["frame"],(x,.225,.17),(x,.225,HEIGHT-.12),.039)


def flatten_root(root):
    z=[(root.matrix_world@v.co).z for v in root.data.vertices]
    low,high=min(z),max(z)
    if not high-low>HEIGHT+2:
        raise ValueError("Expected the original approximate height, not a historical refinement")
    inv=root.matrix_world.inverted()
    for v,zz in zip(root.data.vertices,z):
        p=root.matrix_world@v.co
        p.z=low+HEIGHT if zz>(low+high)/2 else BASE
        v.co=inv@p
    root.data.update()


def attach(batch,root):
    for o in batch.flush():
        mx=o.matrix_world.copy()
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        o.matrix_world=mx


def walkway(group,Front,Batches,m):
    route=Front(*LANE)
    batches=Batches(group)
    L=route.w
    width=4.0
    # Only the central visible walkway and narrow verge strips modeled; no assumed outer parcel boundaries.
    def grounded(name,mat,x,y,top,l,w):
        # Preserve visible tops; extend base volumes to the original OSM grade.
        route.box(batches,name,mat,x,y,(top+BASE)/2,l,w,top-BASE)
    grounded("新通道 · 基础浅灰铺装",m["pave"],L/2,0,.0925,L,width)
    rows=round(L/.55); cols=8
    for j in range(rows):
        for i in range(cols):
            xx=(j+.5)*L/rows
            yy=(i+.5)*width/cols-width/2
            route.box(batches,"新通道 · 可编辑独立铺砖",m["joint" if (j*5+i*3)%19 in (0,1,2) else "pave"],xx,yy,.103,L/rows-.013,width/cols-.016,.025)
    for s in (-1,1):
        grounded("新通道 · 浅灰路缘",m["curb"],L/2,s*(width/2+.06),.198,L,.12)
        grounded("新通道 · 窄绿化带",m["green"],L/2,s*(width/2+.66),.1345,L,1.07)
    for x,l,side,w in ((11.0,10,+1,2.8),(13.5,14,-1,4.5),(25.6,6,+1,1.8)):
        grounded("乔木岛 · 照片近似草地",m["green"],x,side*(width/2+1.17+w/2),.1005,l,w)
    batches.flush()


def planted_trees(group,Front,Batches,m):
    route=Front(*LANE)
    batch=Batches(group)
    # Photograph shows crowns emerging from mature, narrow upright trunks. Layout is approximate.
    for j,(u,d,h,r) in enumerate(TREE_STATIONS):
        rng=random.Random(8323+127*j)
        a=route.p(u,d,.10)
        b=a+Vector((-.16,.08,.48*h))
        c=b+Vector((.24,-.16,.31*h))
        batch.tube("照片可见行道树 · 主干",m["bark"],route.p(u,d,BASE),b,r,r*.72,11)
        batch.tube("照片可见行道树 · 高主干",m["bark"],b,c,r*.72,r*.41,11)
        for k in range(11):
            direction=k*2.399963+rng.uniform(-.45,.45)
            reach=rng.uniform(.48,1.53)
            mid=b.lerp(c,.24+k*.069)
            tip=mid+Vector((math.cos(direction)*reach,math.sin(direction)*reach,h*rng.uniform(.13,.30)))
            batch.tube("照片可见行道树 · 枝",m["bark"],mid,tip,r*.27,r*.065,7)
            for _ in range(85):
                p=mid.lerp(tip,rng.uniform(.5,1.25))
                dx,dy,dz=(rng.gauss(0,s) for s in (.29,.29,.32))
                size=rng.uniform(.095,.237)
                batch.leaf("照片可见行道树 · 叶簇",m[rng.choice(("leafa","leafb","leafb","leafc"))],
                           p.x+dx,p.y+dy,p.z+dz,size,size*.85,size*.68)
    rng=random.Random(3489)
    for side in (-1,1):
        for j in range(33):
            u=.5+j*.43+rng.uniform(-.18,.18)
            a=route.p(u,side*rng.uniform(2.28,3.03),.13)
            for k in range(5):
                t=k*2.399963+rng.uniform(-.51,.51)
                reach=rng.uniform(.08,.18)
                tip=a+Vector((math.cos(t)*reach,math.sin(t)*reach,rng.uniform(.17,.33)))
                batch.tube("窄植栽带 · 低枝",m["bark"],a,tip,.008,.003,5)
                for _ in range(5):
                    x,y,z=tip+Vector((rng.gauss(0,.075),rng.gauss(0,.071),rng.gauss(0,.061)))
                    batch.leaf("窄植栽带 · 低叶簇",m[rng.choice(("leafa","leafb","leafc"))],
                               x,y,z,.044,.026,.018)
    batch.flush()


def apply_east_pair(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_1 import Front,condenser
    if bpy.data.collections.get(GROUP):
        raise ValueError("The 2026 east passage was already applied")
    result=collection(GROUP,parent)
    result["主证据"]=PHOTO
    result["时相与限制"]="2026年9月；仅建照片可见外立面与新通道中心段，不意指各栋所有立面的现状。"
    m=materials(noise_mat)
    bpy.context.view_layer.update()
    recipe={
        "B059": ((4,3,"long"),(3,2,"corner")),
        "B064": ((5,3,"long"),(6,5,"corner")),
    }
    for code,spec in recipe.items():
        b=next(x for x in data["buildings"] if x["archive_code"]==code)
        assert b["key"]==IDS[code]
        root=next(o for o in scene.objects if o.get("档案编号")==code and o.get("地图ID")==IDS[code])
        assert root.type=="MESH"
        flatten_root(root)
        for o in root.children_recursive:
            if o.type=="MESH":
                o.hide_render=o.hide_viewport=True
        root["现状立面证据"]=PHOTO
        root["现状可见范围"]="南面和朝西折角" if code=="B059" else "北面和朝西折角"
        root["估设说明"]="照片显示三排窗；建筑足迹不动，三层檐高约9.8 m为视觉估设；底面延至 -0.027 m，接地且不改屋顶估设标高；未见面保留低细节。"
        c=collection(code+" · 2026廊道可见立面",result)
        g=Batches(collection("01 · 粉刷面及银白窗",c))
        ac=Batches(collection("02 · 窗侧外机",c))
        poly=b["polygon"][0]
        for idx,(a,b,mode) in enumerate(spec):
            e=Front(poly[a],poly[b])
            assert abs(e.n.x)>.98 if idx else ((e.n.y<-.99) if code=="B059" else (e.n.y>.99))
            wall(e,g,ac,m,code,mode,condenser)
        for batch in (g,ac):
            attach(batch,root)
    route=collection("新东西向步行中轴 · 铺装、路缘、窄绿带",result)
    route["道路参照"]=ARTICLE
    route["边界精度"]="只近似照片中可见主步道，宽度和对应XY人工估设。附近屋体不在本组件移除。"
    walkway(route,Front,Batches,m)
    planted_trees(collection("绿带乔木 · 枝叶为可编辑近似",result),Front,Batches,m)
    return result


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
    apply_east_pair(scene,scene.collection,json.load(gzip.open(a.layers,"rt")))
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
        scene.render.engine="CYCLES"
        scene.cycles.samples=24
        scene.cycles.use_denoising=False
        scene.render.resolution_x=1080
        scene.render.resolution_y=720
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.filepath=str(a.out.with_name(v+".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__": main()
