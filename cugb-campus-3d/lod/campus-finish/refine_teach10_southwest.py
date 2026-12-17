"""B033 教10楼：学校全景 038/f 所见西南折角；035/036 确认同一西门和角部。"""
from collections import defaultdict
from math import cos, sin, tau
import bpy
from mathutils import Vector

KEY="w437731456"
COL="B033 · 教10楼 | 西南折角实景"
PREFIX="B033 · 教10西南 · "
VIEW=("教10楼 · 西南折角", (439.3,-92.7,4.2), (456.5,-80.8,7.3), 35)
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES=(PANO+"63820757/imgs/mobile_f.jpg",PANO+"63820754/imgs/mobile_b.jpg",
         PANO+"63820755/imgs/mobile_r.jpg")
CORNERS=((451.970,-80.672),(487.628,-79.158))
END=12.42
BANDS=(5.25,8.37,11.58) # tie into the already calibrated west-end datums
WINDOWS=((3.474,4.992,((.82,2.13),(3.88,5.21),(7.26,8.71))),
         (6.529,8.113,((.82,2.13),(3.88,5.21),(7.26,8.71))),
         (9.661,11.318,((3.88,5.21),(7.26,8.71))))
PIERS=(.235,2.89,6.34,9.87,END-.21)
UNITS=((2.04,3.42),(5.19,3.46),(5.20,6.34),(8.69,6.43))
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
MATS={"beige":"教10 · 旧米白油漆边","stone":"教10 · 灰青石板","dark":"教10 · 勒脚石缝或窗槽",
      "glass":"教10 · 淡灰绿外围玻璃","rail":"教10 · 深灰铝金属","unit":"窗边米白风机"}

class SouthFace:
    def __init__(self,scene):
        r=[o for o in scene.objects if o.get("档案编号")=="B033" and o.get("地图ID")==KEY]
        if len(r)!=1 or abs(r[0].get("高度 m",0)-15.20)>.08:
            raise ValueError("Need the verified Teach10 west portal and original L footprint")
        self.root=r[0]
        p=[self.root.matrix_world@v.co for v in self.root.data.vertices]
        def at(x,y):
            g=Vector((x,y,0))
            v=min((Vector((q.x,q.y,0))for q in p),key=lambda q:(q-g).length)
            if (v-g).length>.08:raise ValueError("B033 south wall datum changed")
            return v
        self.a,self.b=[at(*w)for w in CORNERS]
        self.length=(self.b-self.a).length
        self.u=(self.b-self.a).normalized()
        self.n=self.u.cross(Vector((0,0,1)))
    def p(self,s,d,z):
        return self.a+self.u*s+self.n*d+Vector((0,0,z))
    def local(self,v):
        q=v-self.a
        return q.dot(self.u),q.dot(self.n),q.z

def apply_teach10_southwest(scene):
    f=SouthFace(scene); root=f.root
    had=bpy.data.collections.get(COL)
    if had:
        if len(had.objects)==20 and all(o.parent==root for o in had.objects):
            return had
        raise ValueError("B033 southwest group already exists but is incomplete")
    original=bpy.data.materials["教10 · 旧暖红细砖和灰缝"]
    mats={k:bpy.data.materials[n] for k,n in MATS.items()}
    name="教10西南 · 与西立面同色细砖（南向走纹）"
    brick=bpy.data.materials.get(name)
    if brick is None:
        brick=original.copy();brick.name=name
    nodes=[n for n in brick.node_tree.nodes if n.bl_idname=="ShaderNodeVectorMath" and n.operation=="DOT_PRODUCT"]
    if len(nodes)!=1:raise ValueError("Original brick procedural direction was not resolved")
    nodes[0].inputs[1].default_value=f.u
    mats["brick"]=brick
    G=defaultdict(lambda:([],[]))
    def patch(k,m,V,F):
        v,faces=G[k,m]; i=len(v);v.extend(f.p(*p)for p in V)
        faces.extend(tuple(i+j for j in q)for q in F)
    def box(k,m,s0,s1,d0,d1,z0,z1):
        if not s0<s1 or not d0<d1 or not z0<z1:raise ValueError((k,s0,s1,d0,d1,z0,z1))
        patch(k,m,[(s,d,z)for z in (z0,z1)for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1))],
              [q[::-1] for q in CUBE])
    def casing(k,mat,s0,s1,d0,d1,z,r):
        v=[(s0+.5*(s1-s0)+r*cos(tau*i/16),d,z+r*sin(tau*i/16)) for d in (d0,d1)for i in range(16)]
        faces=[tuple(range(15,-1,-1)),tuple(range(16,32))]+[(i,(i+1)%16,(i+1)%16+16,i+16)for i in range(16)]
        patch(k,mat,v,faces)

    # All original objects stay in place. The existing flush schematic quads
    # in the verified interval are simply behind the actual red brick skin.
    box("暖红砖实墙","brick",.009,END,-.011,.052,.707,15.163)
    box("首层转角灰石","stone",-.012,.60,-.023,.146,-.027,2.951)
    box("可见低石勒脚","stone",.54,END,-.019,.115,-.027,.762)
    for z in (.380,.731):
        box("灰石薄水平分缝","dark",.05,END,.115,.128,z-.013,z+.013)
    for z in (1.175,1.576,1.975,2.381,2.788):
        box("灰石薄水平分缝","dark",-.002,.60,.146,.154,z-.010,z+.010)
    for z in BANDS:
        box("与西门同位白灰横带","beige",.001,END,.041,.263,z-.101,z+.119)
    for s in PIERS:
        d1=.298 if s<1. else .264
        box("浅灰突出竖肋","beige",max(-.018,s-.229),min(END,s+.236),.045,d1,2.92,14.973)
    box("檐下浅灰肩","beige",-.009,END,.047,.219,14.073,15.196)
    box("可见转角微挑檐","dark",-.021,END+.028,.119,.395,15.143,15.217)

    for row,(z0,z1,groups) in enumerate(WINDOWS):
        for i,(s0,s1) in enumerate(groups):
            box("独立窗暗槽","dark",s0-.011,s1+.011,.047,.083,z0-.023,z1+.013)
            for a,b in ((s0+.032,(s0+s1)/2-.018),((s0+s1)/2+.018,s1-.032)):
                for z,zp in ((z0+.042,z1-.449),(z1-.410,z1-.031)):
                    box("南窗退进灰绿玻璃","glass",a,b,.094,.129,z,zp)
            box("外挑旧灰窗台","beige",s0-.069,s1+.069,.057,.243,z0-.069,z0-.011)
            for z in (z0+.021,z1-.430,z1-.017):
                box("横框及上亮子","rail",s0-.019,s1+.019,.108,.154,z-.019,z+.019)
            for s in (s0+.018,(s0+s1)/2.,s1-.018):
                box("铝框细竖梃","rail",s-.018,s+.018,.109,.153,z0,z1)
            if row<2 and i<2:
                for j in range(8):
                    s=s0+.042+(s1-s0-.084)*j/7
                    box("近角可见防护细竖条","rail",s-.006,s+.006,.176,.199,z0+.049,z1-.063)
                for z in (z0+.05,z0+.62,z1-.052):
                    box("近角窗护横撑","rail",s0+.027,s1-.027,.17,.195,z-.009,z+.009)
    for s,z in UNITS:
        box("可见浅色外机壳","unit",s-.277,s+.277,.225,.535,z-.178,z+.178)
        casing("外机暗圆风扇腔","dark",s-.248,s+.248,.530,.548,z,.132)
        for dz,w in ((-.084,.087),(-.042,.119),(0.,.129),(.042,.119),(.084,.087)):
            box("外机前风栅","beige",s-w,s+w,.550,.559,z+dz-.007,z+dz+.007)
        for dx in (-.19,.19):
            box("外机支脚","rail",s+dx-.026,s+dx+.026,.081,.536,z-.219,z-.17)
        box("外机背安装接座","rail",s-.244,s+.244,.043,.241,z-.153,z+.133)

    group=bpy.data.collections.new(COL)
    root.users_collection[0].children.link(group)
    group["来源"]=" ; ".join(SOURCES)
    group["可核范围"]="学校全景038/f见教10楼号及所接西南角右侧南墙；035/b和036/r确认相同西门、角柱、勒脚、檐口。仅做靠角可见红砖、灰框带、明确分窗和少量可见外机；第二机位不负责测窗尺寸。"
    group["不推断"]="参考实景拍摄期，原足迹与楼高不动。围墙、南侧另一幢低红砖房、其他背面和被树挡住的洞口不改。"
    inv=root.matrix_world.inverted()
    for (part,mat),(ve,ff) in sorted(G.items()):
        name=PREFIX+part
        p=sum(ve,Vector((0,0,0)))/len(ve)
        m=bpy.data.meshes.new(name);m.from_pydata([v-p for v in ve],[],ff)
        if m.validate(verbose=False):raise ValueError("Invalid editable detail: "+name)
        m.update()
        o=bpy.data.objects.new(name,m)
        group.objects.link(o);o.parent=root;o.matrix_parent_inverse=inv;o.location=p
        m.materials.append(mats[mat])
    bpy.context.view_layer.update()
    return group
