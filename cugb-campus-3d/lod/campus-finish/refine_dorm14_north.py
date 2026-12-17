"""B014 学14楼: only the north elevation seen from the Summer Plaza."""
from collections import defaultdict
from math import ceil
import bpy
from mathutils import Vector

COL="B014 · 学14楼 | 夏日广场北面"
VIEW=("学14楼 · 夏日广场北面",(19.7,250.3,6.2),(17.1,227.54,6.6),35)
PREFIX="B014 · 夏日广场北面 · "
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES=(PANO+"63820817/imgs/mobile_b.jpg",PANO+"63820816/imgs/mobile_r.jpg",
         PANO+"63820815/imgs/mobile_l.jpg")
VERTS=((.710,226.507),(31.291,227.424))
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
GROUND=(-.027,1.124)
LOW=(1.124,2.742)
UP=(12.814,14.515)
VENTS=((3.33,5.02), (9.33,11.14), (16.55,18.07))
MATERIALS={
    "wall":"学14红砖窗下连续带",
    "glass":"暗绿灰窗玻璃",
    "shadow":"门窗阴影凹槽",
    "frame":"浅灰乳白铝分格",
    "rail":"钢制旧护栏网格",
}

class Facade:
    """s from northwestern corner toward northeast, d out toward the plaza."""
    def __init__(self,scene):
        opts=[o for o in scene.objects if o.get("档案编号")=="B014" and o.get("地图ID")=="w244249225"]
        if len(opts)!=1 or abs(opts[0].get("高度 m",0)-15.2)>.1:
            raise ValueError("Need the original bounded Academic Dorm 14 exterior")
        self.root=opts[0]
        original = [self.root.matrix_world@p.co for p in self.root.data.vertices]
        def find(x,y):
            goal=Vector((x,y,0.))
            q=min((Vector((v.x,v.y,0.))for v in original),key=lambda p: (p-goal).length)
            if (q-goal).length > .12:
                raise ValueError("The current north footprint differs from the reference assembly")
            return q
        self.a,self.b=[find(*p)for p in VERTS]
        self.length=(self.b-self.a).length
        self.u=(self.b-self.a).normalized()
        self.n=Vector((-self.u.y,self.u.x,0))
    def p(self,s,d,z):
        return self.a+self.u*s+self.n*d+Vector((0,0,z))
    def point(self,v):
        q=v-self.a
        return q.dot(self.u),q.dot(self.n),q.z

def vent_material():
    name="学14北面 · 粉灰烤漆百叶"
    m=bpy.data.materials.get(name)
    if m is None:
        m=bpy.data.materials.new(name)
        m.diffuse_color=(.46,.434,.395,1.)
        m.use_nodes=True
        node=m.node_tree.nodes.get("Principled BSDF")
        node.inputs["Base Color"].default_value=m.diffuse_color
        node.inputs["Metallic"].default_value=.17
        node.inputs["Roughness"].default_value=.73
    return m

def apply_dorm14_north(scene):
    f=Facade(scene); root=f.root
    old=bpy.data.collections.get(COL)
    if old is not None:
        if len(old.objects)>=19 and all(o.parent==root for o in old.objects):
            return old
        raise ValueError("North patch is already partly present; refusing to cover or duplicate it")
    mats={k:bpy.data.materials.get(name) for k,name in MATERIALS.items()}
    if any(x is None for x in mats.values()):
        raise ValueError("Existing Dorm 14 materials are unavailable")
    mats["vent"]=vent_material()
    geo=defaultdict(lambda:([],[]))
    def add(name,mat,s0,s1,d0,d1,z0,z1,fall=0.):
        if not s0<s1 or not d0<d1 or not z0<z1:
            raise ValueError((name,s0,s1,d0,d1,z0,z1))
        vs,fs=geo[name,mat]; at=len(vs)
        vs.extend(f.p(s,d,z-fall*(d==d1)) for z in (z0,z1)
                  for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        fs.extend(tuple(at+i for i in p) for p in CUBE)

    length=f.length
    add("北墙同色实面","wall",.008,length-.008,-.009,.017,GROUND[0],15.196)
    add("红褐窗下墙","wall",.012,length-.010,.010,.106,*GROUND)
    add("窗下连贯檐唇","wall",.020,length-.019,.081,.126,1.103,1.14)
    add("檐口暗红滴水线","wall",-.013,length+.015,.013,.285,14.992,15.186)
    add("低檐浅边","frame",-.009,length+.010,.183,.277,15.091,15.131)

    def ribbon(key,z0,z1,depth,guard):
        # A continuous window run, not replicated stand-alone apertures.
        lo,hi=.38,length-.38
        width=hi-lo
        ns=ceil(width/(.86 if guard else .96))
        d0=depth
        add(key+"暗槽","shadow",lo-.025,hi+.025,.016,d0-.025,z0-.013,z1+.013)
        add(key+"连续银灰窗台","frame",lo-.087,hi+.087,.037,d0+.104,z0-.076,z0+.015)
        for i in range(ns):
            a,b=lo+width*i/ns,lo+width*(i+1)/ns
            for nz,mz in ((z0+.028,z0+(z1-z0)*.70-.018),(z0+(z1-z0)*.70+.019,z1-.026)):
                add(key+"淡青玻璃","glass",a+.017,b-.017,d0-.027,d0,nz,mz)
        for z in (z0+.019,z0+(z1-z0)*.70,z1-.016):
            add(key+"铝横梃","frame",lo-.024,hi+.024,d0-.012,d0+.033,z-.018,z+.018)
        for i in range(ns+1):
            s=lo+width*i/ns; q=.021 if i%4==0 else .014
            add(key+"铝竖梃","frame",s-q,s+q,d0-.012,d0+.035,z0,z1)
        # Visible shallow pilasters retain both end joints without inventing an entry.
        for l,r in ((.018,lo-.017),(hi+.017,length-.018)):
            add(key+"端头红砖窗垛","wall",l,r,.013,d0+.016,z0-.006,z1+.008)
        if not guard:
            return
        zc=(z0+(z1-z0)*.53)
        for z in (z0+.053,zc,z1-.062):
            add("首层防护栏横撑","rail",lo-.035,hi+.035,d0+.096,d0+.130,z-.014,z+.014)
        n=ceil(width/.145)
        for i in range(n+1):
            s=lo+width*i/n
            add("首层防护栏竖条","rail",s-.009,s+.009,d0+.100,d0+.127,z0+.046,z1-.049)
        for i in range(0,ns+1,3):
            s=lo+width*i/ns
            for z in (z0+.056,z1-.064):
                add("护栏墙面锚脚","rail",s-.030,s+.030,d0+.01,d0+.131,z-.020,z+.020)

    ribbon("首层 ",*LOW,.078,True)
    ribbon("檐下五层 ",*UP,.089,False)

    for lo,hi in VENTS:
        z0,z1=.08,.984
        add("浅灰百叶深背","shadow",lo,hi,.105,.144,z0,z1)
        add("浅灰百叶边框","vent",lo,hi,.136,.188,z0,z0+.047)
        add("浅灰百叶边框","vent",lo,hi,.136,.188,z1-.047,z1)
        for s in (lo+.019,(lo+hi)/2,hi-.019):
            add("浅灰百叶边框","vent",s-.020,s+.020,.137,.194,z0+.051,z1-.051)
        for z in (z0+.084+i*.070 for i in range(11)):
            for a,b in ((lo+.045,(lo+hi)/2-.021),((lo+hi)/2+.021,hi-.045)):
                add("浅灰百叶斜片","vent",a,b,.147,.194,z,z+.025,.015)

    out=bpy.data.collections.new(COL)
    root.users_collection[0].children.link(out)
    out["来源"]=" ; ".join(SOURCES)
    out["资料"]="https://yingxin.cugb.edu.cn/cugbyx/building_x14.shtml"
    out["范围"]="北外墙广场一侧；098的14牌锚定楼号，097反向复核同一条檐下封窗和首层栏窗，096补证灰百叶与红裙。只做确认的檐下整条封窗、首层连续栏窗及三组可辨灰百叶。"
    out["估设边界"]="以现有15.2m为准，不复刻遮挡中层窗，不把百叶当作内通门洞；不改已做西端、南边和凹庭。"
    inv=root.matrix_world.inverted()
    for (part,mat),(world,faces) in sorted(geo.items()):
        name=PREFIX+part
        pivot=sum(world,Vector((0,0,0)))/len(world)
        m=bpy.data.meshes.new(name)
        m.from_pydata([v-pivot for v in world],[],faces)
        if m.validate(verbose=False):
            raise ValueError("Invalid facade mesh "+name)
        m.update()
        ob=bpy.data.objects.new(name,m)
        out.objects.link(ob)
        ob.parent=root; ob.matrix_parent_inverse=inv; ob.location=pivot
        m.materials.append(mats[mat])
    bpy.context.view_layer.update()
    return out
