"""CUGB B025: photographed upper wall above the southeast entrance."""
from collections import defaultdict
import bpy
from mathutils import Vector

COL = "B025 · 测试楼 | 东南实景上墙"
MASK = "B025 · 实景上墙替换东侧旧示意片"
LOW_WINDOWS = "测试楼东南 · 冷灰青浅退实验窗"
SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
VIEWS = {"test11-east-upper": ("测试楼 · 东南上墙", (413.6,-90.35,4.75), (400.70,-91.3,9.75), 28)}
LOB, HIB = .075, 15.91
BASE_Z, TOP_Z = 9.11, 12.72
CUBE = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
MAT = {
    "cream":"测试楼 · 暖白浅板饰面", "sill":"测试楼 · 浅灰露窗台",
    "bronze":"测试楼 · 门浅褐檐带", "shade":"测试楼 · 入口背后暗沟",
    "frame":"测试楼 · 淡灰窗框合金", "glass":"测试楼 · 浅绿铝窗反射玻璃",
    "glass_dark":"测试楼 · 墨绿色低反玻璃",
}

class Frame:
    def __init__(self, root):
        self.root = root
        verts = [root.matrix_world @ v.co for v in root.data.vertices]
        def corner(x,y):
            p=Vector((x,y,0))
            a=min((Vector((q.x,q.y,0)) for q in verts),key=lambda q:(q-p).length)
            if (a-p).length>.25:
                raise ValueError("B025 east footprint changed")
            return a
        self.a=corner(400.822,-98.933)
        self.u=(corner(400.013,-64.807)-self.a).normalized()
        self.n=Vector((self.u.y,-self.u.x,0))

    def coords(self,p):
        q=p-self.a
        return q.dot(self.u),q.dot(self.n),p.z

    def world(self,s,d,z):
        return self.a+s*self.u+d*self.n+Vector((0,0,z))

    def box(self, names, label, key, a,b,c,d,e,f):
        if not (a<b and c<d and e<f):
            raise ValueError(f"Bad B025 extrusion: {label}, {(a,b,c,d,e,f)}")
        vv,ff=names[label,key]
        off=len(vv)
        vv.extend(self.world(s,n,z) for z in (e,f) for (s,n) in ((a,c),(b,c),(b,d),(a,d)))
        # u cross outward points down, so reverse the canonical winding.
        ff.extend(tuple(off+i for i in reversed(face)) for face in CUBE)

def frame(scene):
    roots=[o for o in scene.objects if o.get("档案编号")=="B025" and o.get("地图ID")=="w338591561"]
    if len(roots)!=1:
        raise ValueError("B025 is not uniquely identified")
    return Frame(roots[0])

def lower_bays(scene,f):
    obj=scene.objects.get(LOW_WINDOWS)
    if not obj or obj.parent!=f.root:
        raise ValueError("B025 requires its earlier verified east entrance geometry")
    xyz=[f.coords(obj.matrix_world@v.co) for v in obj.data.vertices]
    links=defaultdict(list)
    for e in obj.data.edges:
        a,b=e.vertices
        links[a].append(b);links[b].append(a)
    unseen=set(range(len(xyz)))
    boxes=[]
    while unseen:
        i=unseen.pop(); component=[i]
        for u in component:
            for v in links[u]:
                if v in unseen:
                    unseen.remove(v);component.append(v)
        x=[xyz[i] for i in component]
        boxes.append((min(p[0]for p in x),max(p[0]for p in x),min(p[2]for p in x),max(p[2]for p in x)))
    first=sorted((a,b) for a,b,lo,hi in boxes if hi<3.0)
    levels=sorted(set(round(lo,3) for _,_,lo,_ in boxes))
    if len(first)!=4 or len(levels)!=3 or first[0][0]<4.8 or first[-1][1]>15.65:
        raise ValueError(f"B025 lower bays changed: {first!r}, {levels!r}")
    y0=levels[2]+(levels[2]-levels[0])/2
    if not 9.7<y0<10.7:
        raise ValueError(f"B025 fourth-window datum changed: {y0:.3f}")
    return tuple(first),y0,y0+1.52

def legacy_scope(f):
    old,=[o for o in f.root.children if o.name.endswith("示意门窗")]
    coords=[f.coords(old.matrix_world@v.co) for v in old.data.vertices]
    polys=[p for p in old.data.polygons if all(
        -.03<coords[i][1]<.12 and LOB<coords[i][0]<HIB and BASE_Z<coords[i][2]<TOP_Z
        for i in p.vertices)]
    selected={i for p in polys for i in p.vertices}
    ids={p.index for p in polys}
    if len(ids)!=4 or len(selected)!=16 or any(p.index not in ids and selected.intersection(p.vertices) for p in old.data.polygons):
        raise ValueError(f"B025 expected four isolated legacy windows; got {len(ids)}")
    return old,selected

def apply_test11_east(scene):
    f=frame(scene)
    col=bpy.data.collections.get(COL)
    if col:
        if len(col.objects)>10 and all(o.parent==f.root for o in col.objects):
            return col
        raise ValueError("B025 upper patch partly exists; not overwriting")
    mats={k:bpy.data.materials.get(v) for k,v in MAT.items()}
    if not all(mats.values()):
        raise ValueError("B025 late release palette is missing")
    bays,z0,z1=lower_bays(scene,f)
    old,selected=legacy_scope(f)
    names=defaultdict(lambda:([],[]))
    def box(label,key,s0,s1,d0,d1,zlo,zhi):
        f.box(names,label,key,s0,s1,d0,d1,zlo,zhi)
    # Existing lower axes, with solid wall webs and genuine recessed reveals.
    x=LOB
    for l,h in bays:
        box("四轴间米白墙","cream",x,l,-.018,.196,z0,z1)
        x=h
    box("四轴间米白墙","cream",x,HIB,-.018,.196,z0,z1)
    box("连续下幅米白墙","cream",LOB,HIB,-.016,.196,BASE_Z,z0)
    box("连续上幅米白墙","cream",LOB,HIB,-.016,.196,z1,TOP_Z)
    for i,(l,h) in enumerate(bays):
        box("实验窗后腔","shade",l,h,.012,.029,z0,z1)
        box("实验窗外挑石台","sill",l-.11,h+.11,.02,.283,z0-.091,z0+.004)
        box("实验窗暖灰窄楣","sill",l-.095,h+.095,.042,.255,z1-.02,z1+.088)
        for v in (l,h):
            box("实验窗石质深返","cream",v-.032,v+.034,.029,.207,z0,z1)
        tr=z0+1.12
        for z in (z0+.037,tr,z1-.035):
            box("实验窗铝窗横档","frame",l+.033,h-.034,.087,.134,z-.020,z+.020)
        for j in range(3):
            a=l+(h-l)*j/3; b=l+(h-l)*(j+1)/3
            for lo,hi,tag in ((z0+.058,tr-.027,"分扇"),(tr+.025,z1-.060,"上亮")):
                box("实验窗浅青玻璃"+tag,"glass_dark" if (i+j)%5==2 else "glass",
                    a+.041,b-.040,.057,.091,lo,hi)
        for s in (l+.033,l+(h-l)/3,l+2*(h-l)/3,h-.034):
            box("实验窗铝窗竖梃","frame",s-.016,s+.016,.093,.141,z0+.035,z1-.035)
    # Narrow overhang seen above the plain south entrance shaft. The roof mass
    # and the partly obscured lettering are not inferred from the photograph.
    box("入口素墙上缘暖赭底","bronze",.095,4.70,-.024,.634,12.18,12.40)
    box("入口素墙上缘浅灰滴水","sill",.085,4.73,-.022,.674,12.39,12.49)
    for a,b in ((4.97,7.59),(7.77,10.22),(10.51,13.00),(13.25,15.80)):
        box("浅褐层带","bronze",a,b,.188,.223,9.31,9.40)
    col=bpy.data.collections.new(COL)
    f.root.users_collection[0].children.link(col)
    col["实景"] = SOURCE+"63820756/imgs/mobile_b.jpg ; "+SOURCE+"63820755/imgs/mobile_l.jpg ; "+SOURCE+"63820755/imgs/mobile_b.jpg"
    col["学校楼名"] = "https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2026/03/20/301194.pdf#page=3"
    col["范围"] = "东长墙南端16米内，三层已建护窗以上可见一排；入口上方素墙及浅挑边。树挡高层和屋顶不改。"
    col["精度"] = "以下三排现有实景窗立轴和层距为基准；宽深和局部檐边高度为照片估形，不补未辨红字。"
    col["可恢复旧窗"] = 4
    grp=old.vertex_groups.new(name=MASK)
    grp.add(sorted(selected),1,"REPLACE")
    mod=old.modifiers.new(name=MASK,type="MASK")
    mod.vertex_group=grp.name
    mod.invert_vertex_group=True
    inv=f.root.matrix_world.inverted()
    for (label,key),(vs,faces) in sorted(names.items()):
        name="B025 · 东南上墙 · "+label
        pivot=sum(vs,Vector((0,0,0)))/len(vs)
        mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(p-pivot) for p in vs],[],faces)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        col.objects.link(ob)
        ob.parent=f.root;ob.matrix_parent_inverse=inv;ob.location=pivot
        mesh.materials.append(mats[key])
    return col
