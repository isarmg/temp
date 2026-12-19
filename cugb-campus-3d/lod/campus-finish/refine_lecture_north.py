"""B020 north casements visible from the two sides of Qiuzhen Road."""
GROUP="阶梯教室 B020 · 北侧实景窗组"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
EAST=(236.513,255.446)
WEST=(211.325,255.255)
# Distance east of the north-west corner, visible width, and first reference.
WINDOWS=((2.27,1.67,"075/l"),(4.15,1.20,"075/l"),(13.00,1.25,"074/l+075/l"),
         (18.23,1.18,"074/l"),(21.39,1.20,"074/l"),(23.15,1.05,"074/l"))
# Keep the unobserved east wall and roof independent of the north finish.
VIEWS={"lecture-north":("老阶梯教室 · 北侧实景窗组",(220.2,272.5,3.5),(224.0,255.0,3.35),22)}

def north_face(layers):
    from refine_teaching_1 import Front
    b,=[b for b in layers["buildings"] if b["archive_code"]=="B020"]
    assert b["key"]=="w299166888" and b["height"]==7.0
    q=list(map(tuple,b["polygon"][0]))
    assert (q[3],q[2])==(EAST,WEST)
    f=Front(EAST,WEST)
    assert f.n.y>.999 and 25.18<f.w<25.20
    return f

def apply_lecture_north(scene,parent,layers):
    from build_blender import collection
    from build_east_gate import Batches
    from refine_east_pair import attach
    from refine_lecture_hall import matset
    f=north_face(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B020" and o.get("地图ID")=="w299166888"]
    c=collection(GROUP,parent)
    c["实景"]=PANO+" · 074/63820793 l、075/63820794 l；以 075 f 教14楼号与东北角交叉定位。"
    c["范围"]="仅北面两向看得清的窗组。墙面连续方砖；未核窗、门、东面及屋顶不动。"
    g=Batches(c); m=matset(f)
    openings=sorted((f.w-u-w/2,f.w-u+w/2) for u,w,_ in WINDOWS)
    sill,head=2.10,3.87
    def tile(a,b,lo,hi):
        if b-a>.0001 and hi-lo>.0001:
            f.box(g,"北墙 · 连续灰绿方砖",m["tile"],(a+b)/2,.062,(lo+hi)/2,b-a,.124,hi-lo)
    tile(0,f.w,.38,sill)
    tile(0,f.w,head,6.97)
    for a,b in zip([0]+[b for _,b in openings],[a for a,_ in openings]+[f.w]):
        tile(a,b,sill,head)
    f.box(g,"北墙 · 浅灰石脚",m["foot"],f.w/2,.067,.19,f.w,.135,.38)
    for a,b in openings:
        w=b-a; u=(a+b)/2
        # Backing, separate lower/upper glazing, and visible light aluminum split members.
        f.box(g,"北窗 · 暗槽后衬",m["dark"],u,.014,2.985,w,.027,1.77)
        for lo,hi in ((2.145,3.20),(3.39,3.825)):
            for side in (-1,1):
                f.box(g,"北窗 · 退入双格玻璃",m["glass0"],u+side*w*.238,.047,(lo+hi)/2,
                      w*.476-.040,.024,hi-lo)
        for q in (a+.030,b-.030):
            f.box(g,"北窗 · 浅色框",m["steel"],q,.104,2.985,.060,.063,1.77)
        for z in (2.130,3.840):
            f.box(g,"北窗 · 浅色框",m["steel"],u,.105,z,w-.120,.062,.060)
        f.box(g,"北窗 · 交错横档",m["steel"],u,.103,3.294,w-.120,.061,.185)
        f.box(g,"北窗 · 细竖梃",m["steel"],u,.101,2.985,.055,.060,1.65)
    attach(g,root)
    return c
