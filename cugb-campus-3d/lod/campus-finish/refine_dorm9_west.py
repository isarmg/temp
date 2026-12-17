"""CUGB 学9楼 B024: photo-verified west end, independently editable."""
from collections import defaultdict
from math import cos, sin, tau
import bpy
from mathutils import Vector

COL = "B024 · 学9楼 | 西端入口与实景收边"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
VIEW = ("学9楼 · 西端实景", (35.8,144.5,4.5), (50.6,137.0,5.7), 34)
BAYS = ((2.69,3.62),(8.71,9.81)) # along the short wall, from SW toward north
ROWS = (4.142,7.154,10.053)     # continue the finished south plane's datum
WINDOW_H = 1.46
GRADE = -.027
STEPS = ((1.82,2.14,.36),(2.14,2.47,.24),(2.47,2.80,.12))
CUBE = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
MAT_PARTS = {
    "brick":"南面微凸暖砖", "cement":"浅灰旧框柱", "plinth":"基座暗灰横石段",
    "frame":"离散旧窗 · 米灰立框", "glass":"离散旧窗 · 玻璃",
    "shade":"离散旧窗 · 阴口", "ivory":"南面外机（按组估设） · 象牙白壳体",
}

class Frame:
    def __init__(self, scene):
        roots=[o for o in scene.objects if o.get("档案编号")=="B024" and o.get("地图ID")=="w312370921"]
        if len(roots)!=1 or abs(roots[0].get("高度 m",0)-13.08)>.15:
            raise ValueError("B024 requires the documented four-row south assembly")
        self.root=roots[0]
        v=[self.root.matrix_world @ p.co for p in self.root.data.vertices]
        def nearest(x,y):
            p=Vector((x,y,0))
            a=min((Vector((t.x,t.y,0)) for t in v),key=lambda q:(q-p).length)
            if (a-p).length>.26:
                raise ValueError("B024 west footprint changed")
            return a
        self.a=nearest(51.05,129.634)
        end=nearest(50.608,144.977)
        self.u=(end-self.a).normalized()
        self.n=Vector((-self.u.y,self.u.x,0))
        self.width=(end-self.a).length

    def point(self,s,d,z):
        return self.a+self.u*s+self.n*d+Vector((0,0,z))

    def project(self,p):
        q=p-self.a
        return q.dot(self.u),q.dot(self.n),p.z

    def box(self, groups, name, mat, s0,s1,d0,d1,z0,z1):
        if not (s0<s1 and d0<d1 and z0<z1):
            raise ValueError((name,s0,s1,d0,d1,z0,z1))
        vs,fs=groups[name,mat]
        at=len(vs)
        vs.extend(self.point(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        fs.extend(tuple(at+i for i in f) for f in CUBE)

    def vane(self, groups, name, mat, s,d,z,r):
        vs,fs=groups[name,mat]
        at=len(vs)
        vs.extend(self.point(s+r*cos(tau*i/16),d,z+r*sin(tau*i/16))for i in range(16))
        fs.append(tuple(at+i for i in reversed(range(16))))

def frame(scene):
    return Frame(scene)

def apply_dorm9_west(scene):
    f=frame(scene);root=f.root
    existing=bpy.data.collections.get(COL)
    if existing:
        if len(existing.objects)>20 and all(o.parent==root for o in existing.objects):
            return existing
        raise ValueError("B024 west detail partly present; not overwriting")
    mats={}
    for k,prefix in MAT_PARTS.items():
        obj=next((o for o in root.children if o.name.startswith(prefix)),None)
        if obj is None or len(obj.data.materials)==0:
            raise ValueError(f"B024 source material missing from {prefix}")
        mats[k]=obj.data.materials[0]
    g=defaultdict(lambda:([],[]))
    def B(name,mat,s0,s1,d0,d1,z0,z1):
        f.box(g,name,mat,s0,s1,d0,d1,z0,z1)
    l,h=.025,f.width-.035
    B("深灰石勒脚","plinth",l,h,-.022,.196,GRADE,.59)
    B("深灰石勒脚细顶","cement",l,h,.161,.219,.586,.622)
    # Retain the original roof datum and continue only the visible frame rhythm.
    for z in (3.195,6.185,9.145,11.795):
        B("可见浅灰横梁","cement",l,h,.018,.268,z,z+.41)
    for s,w in ((.280,.51),(6.23,.29),(f.width-.315,.55)):
        B("西端旧混凝土纵柱","cement",s-w/2,s+w/2,-.018,.242,.60,12.988)
    B("西端浅灰挑檐","cement",-.015,h+.045,-.023,.642,12.704,13.058)
    B("西端檐前封边","frame",-.043,h+.071,.625,.666,12.958,13.069)
    for z in ROWS:
        z1=z+WINDOW_H
        for a,b in BAYS:
            B("细砖窗侧收口","brick",a-.18,a-.006,.005,.171,z-.071,z1+.091)
            B("细砖窗侧收口","brick",b+.006,b+.18,.005,.171,z-.071,z1+.091)
            B("西面窄窗退槽","shade",a,b,.015,.023,z-.017,z1+.047)
            B("西面暖灰挑窗台","cement",a-.102,b+.103,-.006,.237,z-.088,z-.016)
            for s0,s1 in ((a+.041,(a+b)/2-.024),((a+b)/2+.024,b-.041)):
                B("西面窄窗浅青玻璃","glass",s0,s1,.056,.094,z+.067,z1-.065)
            for s in (a+.023,(a+b)/2,b-.023):
                B("西窄窗竖梃","frame",s-.019,s+.019,.071,.122,z+.024,z1-.022)
            for x in (z+.043,z+1.06,z1-.044):
                B("西窄窗横档","frame",a+.013,b-.013,.073,.125,x-.021,x+.021)
        # Three outdoor boxes seen in a stack on the south side of the west wall.
        s=1.85; y=z+.16
        B("西端可见外机外壳","ivory",s-.305,s+.305,.164,.466,y-.204,y+.205)
        f.vane(g,"西端可见外机圆腹","shade",s-.03,.467,y,.153)
        for h1,w in ((-.096,.105),(-.048,.137),(0,.15),(.048,.137),(.096,.105)):
            B("西端可见外机栅板","frame",s-.03-w,s-.03+w,.469,.485,y+h1-.008,y+h1+.008)

    # The original ground photograph shows a shallow glazed entrance enclosure.
    # It is a small separate structure against the west wall, not a deep hollow
    # cut into the dorm.
    B("西端玻璃门斗实底","plinth",.81,7.12,-.012,1.821,GRADE,.36)
    for d0,d1,z in STEPS:
        B("西端门斗三级实体踏步","cement",.78,7.16,d0,d1,GRADE,z)
        B("西端门斗踏步薄前缘","frame",.765,7.175,d1-.025,d1+.022,z-.032,z+.003)
    B("西端门斗浅灰平檐","cement",.76,7.17,-.025,1.957,2.956,3.156)
    B("门斗正面低灰腰板","plinth",.84,7.08,1.617,1.757,.361,.542)
    B("门斗正面银灰门楣","frame",.82,7.10,1.648,1.796,2.827,2.974)
    B("门斗正面银灰横梃","frame",.84,7.08,1.662,1.783,2.31,2.357)
    posts=(.86,2.10,3.23,4.37,5.62,7.06)
    for s in posts:
        B("门斗正面银灰立梃","frame",s-.033,s+.033,1.653,1.793,.393,2.942)
    for a,b in zip(posts,posts[1:]):
        B("门斗正面可见玻璃","glass",a+.038,b-.038,1.681,1.717,.549,2.819)
    for a,b in ((.828,.887),(7.021,7.087)):
        B("门斗侧面玻璃","glass",a,b,.091,1.666,.553,2.863)
        for d0 in (.106,.892,1.655):
            B("门斗侧梃","frame",a-.029,b+.031,d0-.024,d0+.025,.411,2.933)
        B("门斗侧面薄踢板","plinth",a-.020,b+.02,.048,1.68,.361,.56)
    for s in (3.31,4.29):
        B("门斗短银拉手","frame",s-.019,s+.019,1.787,1.876,1.16,1.43)
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col["来源"] = PANO+"63820833/imgs/mobile_l.jpg ; "+PANO+"63820832/imgs/mobile_b.jpg"
    col["校方档案"] = "https://xyjs.cugb.edu.cn/c/2022-10-12/762766.shtml"
    col["范围"] = "114站斜看，113站在主路旁补证西南转角、门斗地脚。复原西短墙的红砖混凝土框格、可见窄窗外机和玻璃入口罩。"
    col["精度"] = "沿用已建楼体的四层标高；不修改已核南长墙或屋顶。台阶和门斗进深按照片估形，不作疏散门认定。"
    inv=root.matrix_world.inverted()
    for (name,mat),(vs,fs) in sorted(g.items()):
        full="B024 · 西端 · "+name
        pivot=sum(vs,Vector((0,0,0)))/len(vs)
        mesh=bpy.data.meshes.new(full)
        mesh.from_pydata([tuple(v-pivot) for v in vs],[],fs);mesh.update()
        ob=bpy.data.objects.new(full,mesh)
        col.objects.link(ob);ob.parent=root;ob.matrix_parent_inverse=inv;ob.location=pivot
        ob.data.materials.append(mats[mat])
    return col
