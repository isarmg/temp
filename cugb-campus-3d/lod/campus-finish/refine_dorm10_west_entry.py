"""School 10 residence (B015): observed west short face below/around its old balconies."""
from __future__ import annotations

from collections import defaultdict
from math import cos, sin, tau
import bpy
from mathutils import Vector

TARGET=("B015","w244249226")
COL="B015 · 学10楼 | 西门与西端实景"
PREFIX="学10西端实景 · "
MOD="B015 西门浅凹 · 精确差集"
CUTTER=PREFIX+"浅凹校准刀"
SOURCES=(
 "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820826/imgs/mobile_f.jpg",
 "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820827/imgs/mobile_l.jpg",
 "https://hqjt.cugb.edu.cn/c/2024-08-23/807923.shtml",
)
VIEW=("学10楼 · 西门与原三层小阳台",(-109,137,7.0),(-93.95,136.75,6.4),29.)
MAT={
 "brick":"北面暖砖墙薄壳",
 "concrete":"浅灰腰线 · 层梁",
 "foot":"北面深蓝灰板石勒脚",
 "shadow":"红砖框格内灰窗 · 暗口",
 "glazing":"红砖框格内灰窗 · 玻璃",
 "al":"红砖框格内灰窗 · 竖扇",
 "metal":"北面窗侧可见外机 · 布点估设 · 锚固斜架",
 "unit":"北面窗侧可见外机 · 布点估设 · 象牙白壳体",
}
VISIBLE={
 "暖红砖与西窗退边","蓝灰板石勒脚","板石细缝","两端灰柱与阳台侧框","浅灰外伸层梁和收檐",
 "西侧窄窗玻璃","窗台与铝分格","门洞左右石返边","门洞压顶","门口门槛","进深玻璃门",
 "暗色门框与上亮格","浅色把手","门内暗衬","灰白落水管与固定箍","西侧可见外机","外机暗格及支架",
}
BANDS=(3.08,5.97,8.86,11.75,14.62)
# The northern flank is visible from two directions. The southern flank
# is masked by a tree in both and gets no invented glazing.
WINDOWS=((5.17,2.01,1.18,1.30),
         (5.02,6.63,1.26,1.52),(5.02,9.60,1.26,1.52),(5.02,12.57,1.26,1.52))

class Face:
    def __init__(self,root):
        points=[root.matrix_world@v.co for v in root.data.vertices]
        foot=[q for q in points if abs(q.z-.04)<.025]
        assert len(points)==24 and len(foot)==12,(len(points),len(foot))
        a,b=sorted(sorted(foot,key=lambda q:q.x)[:2], key=lambda q:-q.y)
        assert (a-Vector((-93.836,144.680,.04))).length<.045
        assert (b-Vector((-93.388,129.149,.04))).length<.045
        self.a=a.copy(); self.a.z=0
        u=b-a; u.z=0
        self.length=u.length; self.u=u.normalized(); self.out=Vector((self.u.y,-self.u.x,0))
        assert self.out.x<-.998 and 15.480<self.length<15.61
    @property
    def center(self): return self.length*.51
    @property
    def mouth(self): return (self.center-1.046,self.center+1.046,.049,2.835)
    def p(self,u,d,z): return self.a+u*self.u+d*self.out+Vector((0,0,z))
    def local(self,q):
        q=Vector(q)-self.a
        return (self.u.dot(q),self.out.dot(q),q.z)


class Meshes:
    def __init__(self,layer,root,face):
        self.layer,self.root,self.face=layer,root,face
        self.parts=defaultdict(lambda:([],[]))
        self.materials={}
        for key,name in MAT.items():
            refs=[o for o in root.children_recursive if o.type=="MESH" and
                  o.data.materials and (o.name==name or o.name.startswith(name+"."))]
            assert refs,(key,name)
            self.materials[key]=min(refs,key=lambda o:o.name).data.materials[0]
    def part(self,name,key,coords,faces):
        verts,polys=self.parts[(name,key)]; off=len(verts)
        verts.extend(coords);polys.extend(tuple(i+off for i in idx) for idx in faces)
    def box(self,name,key,a,b,c,d,z0,z1):
        assert b>a and d>c and z1>z0,(name,a,b,c,d,z0,z1)
        # Face.u/Face.out is a left-handed pair; reverse outward box faces.
        self.part(name,key,[self.face.p(u,v,z) for z in (z0,z1)
                  for u,v in ((a,c),(b,c),(b,d),(a,d))],
                  ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
    def rod(self,name,key,a,b,r,sides=10):
        v1,v2=self.face.p(*a),self.face.p(*b)
        axis=(v2-v1).normalized(); e0=axis.cross(Vector((0,0,1)))
        if e0.length<.01: e0=axis.cross(Vector((0,1,0)))
        e0.normalize();e1=axis.cross(e0)
        vs=[p+r*(cos(tau*j/sides)*e0+sin(tau*j/sides)*e1) for p in (v1,v2) for j in range(sides)]
        fs=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        fs.extend((j,(j+1)%sides,(j+1)%sides+sides,j+sides) for j in range(sides))
        self.part(name,key,vs,fs)
    def flush(self):
        result={}
        for (tag,key),(v,p) in self.parts.items():
            name=PREFIX+tag
            assert name not in bpy.data.objects and tag not in result,name
            m=bpy.data.meshes.new(name)
            m.from_pydata([self.root.matrix_world.inverted()@q for q in v],[],p)
            assert not m.validate()
            m.update()
            obj=bpy.data.objects.new(name,m)
            obj.parent=self.root;self.layer.objects.link(obj)
            if key: m.materials.append(self.materials[key])
            result[tag]=obj
        return result


def _panels(b,f):
    L=f.length; u,v,lo,high=f.mouth
    for a,e,z0,z1 in ((0.,u,.023,15.20),(v,L,.023,15.20),
                       (u,v,high,15.20),(u,v,.023,lo)):
        b.box("暖红砖与西窗退边","brick",a,e,-.008,.044,z0,z1)
    for a,e in ((0.,u-.007),(v+.007,L)):
        b.box("蓝灰板石勒脚","foot",a,e,.032,.157,.021,1.36)
        for z in (.51,1.02):
            b.box("板石细缝","metal",a,e,.156,.162,z-.005,z+.005)
        m=max(1,round((e-a)/1.32))
        for k in range(1,m):
            x=a+(e-a)*k/m
            b.box("板石细缝","metal",x-.0045,x+.0045,.157,.162,.065,1.355)
    for x,width in ((.195,.39),(L-.195,.39),(f.center-1.90,.22),(f.center+1.90,.22)):
        # Keep a slim visible shadow seam between the old stacked panel blocks.
        for z0,z1 in ((.030,1.36),(1.364,3.182),(3.188,5.974),(5.980,8.866),
                      (8.872,11.758),(11.764,14.621),(14.627,15.20)):
            b.box("两端灰柱与阳台侧框","concrete",x-width/2,x+width/2,.037,.209,z0,z1)
    for height in BANDS:
        if height in (3.08,14.62):
            cells=((0.,L),)
        else:
            cells=((0.,f.center-1.536),(f.center+1.536,L))
        for a,e in cells:
            b.box("浅灰外伸层梁和收檐","concrete",a,e,.036,.221,height-.103,height+.103)
    b.box("浅灰外伸层梁和收檐","concrete",-.025,L+.025,.039,.314,15.006,15.211)
    b.box("浅灰外伸层梁和收檐","concrete",-.035,L+.035,.110,.376,15.186,15.233)

def _openings(b,f):
    for i,(x,z,w,h) in enumerate(WINDOWS):
        a,e=x-w/2,x+w/2;lo,hi=z-h/2,z+h/2
        b.box("暖红砖与西窗退边","brick",a-.09,e+.09,.043,.093,lo-.096,hi+.092)
        b.box("西侧窄窗玻璃","glazing",a+.027,e-.027,.094,.122,lo+.025,hi-.025)
        for u in (a,a+(e-a)*.49,e):
            b.box("窗台与铝分格","al",u-.025,u+.025,.089,.157,lo,hi)
        for g in (lo, hi, hi-.31):
            b.box("窗台与铝分格","al",a-.026,e+.026,.089,.157,g-.021,g+.021)
        b.box("窗台与铝分格","al",a-.081,e+.081,.075,.203,lo-.071,lo-.022)

    a,e,z0,z1=f.mouth;u=f.center
    b.box("暗色门框与上亮格","metal",a-.071,a+.028,-.067,.147,z0,z1+.04)
    b.box("暗色门框与上亮格","metal",e-.028,e+.071,-.067,.147,z0,z1+.04)
    for l,r in ((a-.076,a+.013),(e-.013,e+.076)):
        b.box("门洞左右石返边","foot",l,r,-.599,.112,z0,z1)
    b.box("门洞压顶","concrete",a-.13,e+.13,-.626,.152,z1-.013,z1+.075)
    b.box("门口门槛","foot",a-.119,e+.119,-.556,.392,.020,.096)
    # Door lies inside the recess; don't invent a route into the building.
    for l,r in ((a+.085,u-.035),(u+.035,e-.085)):
        b.box("进深玻璃门","glazing",l,r,-.533,-.502,.393,2.222)
        b.box("进深玻璃门","glazing",l,r,-.560,-.520,2.278,2.736)
        b.box("暗色门框与上亮格","metal",l,r,-.561,-.490,.098,.394)
    for x in (a+.062,u,e-.062):
        b.box("暗色门框与上亮格","metal",x-.028,x+.028,-.553,-.476,.100,2.781)
    for high in (.128,.397,2.25,2.762):
        b.box("暗色门框与上亮格","metal",a+.027,e-.027,-.559,-.473,high-.025,high+.025)
    for x in (u-.104,u+.104):
        b.rod("浅色把手","al",(x,-.448,1.155),(x,-.448,.933),.014)
        for z in (.957,1.134): b.rod("浅色把手","al",(x,-.479,z),(x,-.438,z),.012)
    b.box("门内暗衬","shadow",a+.006,e-.006,-.657,-.613,.082,2.817)

def _fittings(b):
    pipe=[(.65,.292,.388),(.65,.291,2.601),(.56,.288,2.803),(.56,.284,10.29),
          (.61,.285,10.50),(.61,.285,14.60),(.49,.293,14.86),(.33,.315,14.91)]
    for a,e in zip(pipe,pipe[1:]): b.rod("灰白落水管与固定箍","al",a,e,.047)
    for x,z in ((.65,1.32),(.56,3.63),(.56,7.02),(.56,9.80),(.61,13.12)):
        b.rod("灰白落水管与固定箍","al",(x,.16,z),(x,.309,z),.055)
    b.box("西侧可见外机","unit",3.50,4.24,.13,.406,2.06,2.61)
    b.box("外机暗格及支架","metal",3.554,3.918,.404,.414,2.142,2.527)
    # Keep the round fan hood legible at close view, without imagery.
    b.rod("外机暗格及支架","metal",(3.738,.411,2.337),(3.738,.422,2.337),.167,24)
    for z in (2.205,2.245,2.285,2.325,2.365,2.405,2.445):
        half=max(.032,(.154**2-(z-2.337)**2)**.5)
        b.box("西侧可见外机","unit",3.738-half,3.738+half,.421,.426,z-.004,z+.004)
    for x in (3.59,4.129):
        b.rod("外机暗格及支架","metal",(x,.101,2.001),(x,.415,2.018),.025)
        b.rod("外机暗格及支架","metal",(x,.101,1.863),(x,.406,2.019),.021)


def target(scene):
    r,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==TARGET]
    assert r.type=="MESH"
    return r

def apply_dorm10_west_entry(scene):
    root=target(scene)
    old=bpy.data.collections.get(COL)
    if old is not None:
        assert root.modifiers.get(MOD) and len(old.objects)==len(VISIBLE)+1
        return old
    f=Face(root)
    layer=bpy.data.collections.new(COL)
    # Use original building-detail parent when present; visibility remains independent.
    sibling=next((c for c in bpy.data.collections if c.children.get("B015 · 宿舍公开外立面")),None)
    (sibling or scene.collection).children.link(layer)
    things=Meshes(layer,root,f)
    _panels(things,f);_openings(things,f);_fittings(things)
    a,e,z0,z1=f.mouth
    things.box("浅凹校准刀",None,a,e,-.680,.30,z0,z1)
    made=things.flush()
    assert set(made)==VISIBLE|{"浅凹校准刀"}
    cutter=made["浅凹校准刀"]
    cutter.display_type="WIRE";cutter.hide_render=True
    assert bpy.context.window.scene==scene
    bpy.context.view_layer.update()
    cutter.hide_set(True)
    cut=root.modifiers.new(MOD,"BOOLEAN");cut.operation="DIFFERENCE";cut.solver="EXACT";cut.object=cutter
    layer["证据"] = "107/f + 108/l；2020 后勤定位，2024 后勤确认西门"
    layer["范围"] = "学10西短面，保留三个旧挑阳台和北门；西门浅凹，非室内/尺寸测绘"
    bpy.context.view_layer.update()
    return layer
