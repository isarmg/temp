"""B012, central south-courtyard entrance. Public appearance, not interior."""
from __future__ import annotations

from collections import defaultdict
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ARCHIVE, MAP = "B012","w244249222"
SCOPE = "23g · 学19楼 · 南庭主入口实景"
TARGET = "B012 · 南庭外观板块 7"
ARCADES = "23b · 学19楼 · 东西侧有柱架空"
TAG = "学19南门 · "
CUTTER = "B012 · 南门浅视深差集刀"
CUT = "B012 · 南门局部可逆开口"
MASK = "B012 · 南门原开口内旧件停显"
GRADE, LANDING, FRONT = -.027, 1.113, 3.620
HALF_WIDTH, TREAD, COUNT = 7.570, .258, 8
RISE = (LANDING-GRADE)/COUNT
CAVITY = (-3.86,3.86,-2.81,.65,1.02,3.81)
JAMBS = (-2.82,-.94,.94,2.82)
LEAF, DOOR_TOP, REAR = .215,3.25,-2.784
CANOPY_HALF, CENTRAL, OUT, WING = 15.6,8.,2.66,1.29
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE = tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in ((63820795,"f"),(63820795,"l"),(63820794,"b"))) + (
    "https://www.cugb.edu.cn/xyfg2/39118.jhtml",
    "https://news.sina.com.cn/c/2020-09-11/doc-iivhuipp3835272.shtml",
    "https://n.sinaimg.cn/spider2020911/290/w1080h810/20200911/819a-iyywcsz6363068.jpg",
)


class Frame:
    def __init__(self,a,b):
        self.a=(a+b)/2
        self.a.z=0.
        self.t=(b-a).normalized()
        self.n=Vector((self.t.y,-self.t.x,0))
    def p(self,x,y,z):
        return self.a+self.t*x+self.n*y+Vector((0,0,z))
    def local(self,p):
        v=p-self.a
        return v.dot(self.t),v.dot(self.n),p.z


def root_of(scene):
    r,=[o for o in scene.objects if o.get("档案编号")==ARCHIVE and o.get("地图ID")==MAP]
    return r


def frame(root):
    pts=[root.matrix_world@root.data.vertices[i].co for i in (3,4)]
    for p,q in zip(pts,[(168.959,300.055,.04),(206.445,300.833,.04)]):
        assert (p-Vector(q)).length<.00009,(p,q)
    return Frame(*pts)


def existing(scene,root,f):
    c=bpy.data.collections[TARGET]
    walls=[]
    masks={}
    for o in c.objects:
        assert o.type=="MESH" and o.parent==root
        if o.name.split(".")[0] in {"红砖整面","底座深灰横段"}:
            walls.append(o)
        if not o.name.startswith(("底部公开视线内玻璃","暗石立墩")):
            continue
        # The earlier generator uses eight vertices/six faces for every
        # box. Only directly intersecting low members are made invisible,
        # including two false dark piers that otherwise block the new door.
        pts=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        assert len(pts)%8==0 and len(o.data.polygons)==6*(len(pts)//8)
        ids=[]
        for start in range(0,len(pts),8):
            x,y,z=zip(*pts[start:start+8])
            if min(x)<CAVITY[1] and max(x)>CAVITY[0] and min(y)<.50 and max(z)<CAVITY[5]:
                ids.extend(range(start,start+8))
        if ids:masks[o]=ids
    assert len(walls)==2 and len(masks)==4
    assert all(scene.objects.get(o.name)==o for o in [*walls,*masks])
    return walls,masks


def _rgba(c):
    def lin(x):
        return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(lin(int(c[i:i+2],16)/255) for i in (0,2,4))+(1.,)


def mat(name,colour,rough,metal=0.,light=None,transmission=0.):
    m=bpy.data.materials.new(TAG+name)
    m.diffuse_color=_rgba(colour)
    m.use_nodes=True
    nt=m.node_tree
    p=nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    p.inputs["Transmission Weight"].default_value=transmission
    if light:
        tex=nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value=19.
        ramp=nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=m.diffuse_color
        ramp.color_ramp.elements[1].color=_rgba(light)
        nt.links.new(tex.outputs["Fac"],ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"],p.inputs["Base Color"])
        b=nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value=.18
        b.inputs["Distance"].default_value=.012
        nt.links.new(tex.outputs["Fac"],b.inputs["Height"])
        nt.links.new(b.outputs["Normal"],p.inputs["Normal"])
    return m


SIX=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))


class Parts:
    def __init__(self,f,c,r,m):
        self.f,self.c,self.r,self.m=f,c,r,m
        self.groups=defaultdict(lambda:([],[]))
    def mesh(self,name,material,vertices,loops):
        vv,ff=self.groups[name,material]
        i=len(vv)
        vv.extend(vertices)
        ff.extend(tuple(i+k for k in q) for q in loops)
    def shell(self,name,m,pts):
        self.mesh(name,m,[self.f.p(*p) for p in pts],SIX)
    def box(self,name,m,x0,x1,y0,y1,z0,z1):
        assert x0<x1 and y0<y1 and z0<z1
        # (X east, Y south, Z up) is LEFT handed. Use locally clockwise
        # base points, yielding outward polygon normals in Blender.
        self.shell(name,m,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x0,y1),(x1,y1),(x1,y0))])
    def rod(self,name,m,a,b,r,n=8):
        a,b=self.f.p(*a),self.f.p(*b)
        w=(b-a).normalized()
        u=w.cross(Vector((0,0,1)))
        if u.length<.01:u=w.cross(Vector((1,0,0)))
        u.normalize()
        v=w.cross(u)
        vertices=[p+r*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*v) for p in (a,b) for i in range(n)]
        loops=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        loops.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.mesh(name,m,vertices,loops)
    def flush(self):
        result={}
        for (name,k),(v,f) in self.groups.items():
            m=bpy.data.meshes.new(name)
            m.from_pydata(v,[],f);m.update()
            if k:m.materials.append(self.m[k])
            o=bpy.data.objects.new(name,m);self.c.objects.link(o)
            o.parent=self.r
            o.matrix_parent_inverse=self.r.matrix_world.inverted()
            result[name]=o
        return result


def _stairs(g):
    for i in range(COUNT):
        y=FRONT-i*TREAD
        z=GRADE+(i+1)*RISE
        g.box(TAG+"八级承重花岗石","stone",-HALF_WIDTH,HALF_WIDTH,y-TREAD-.009,y,GRADE-.012,z-.031)
        g.box(TAG+"浅灰踏面与窄鼻口","slate",-HALF_WIDTH-.013,HALF_WIDTH+.013,y-TREAD-.013,y+.017,z-.033,z)
        g.box(TAG+"台阶踏鼻阴缝","seam",-HALF_WIDTH+.012,HALF_WIDTH-.012,y-.008,y+.008,z-.061,z-.032)
    g.box(TAG+"西东门阶后整平台","slate",-HALF_WIDTH-.003,HALF_WIDTH+.003,REAR-.021,FRONT-COUNT*TREAD+.008,GRADE-.012,LANDING)
    for side in (-1,1):
        x=side*(HALF_WIDTH-.185)
        pts=[]
        for i in (0,2,4,6,7):
            y=FRONT-(i+.51)*TREAD
            z=GRADE+(i+1)*RISE
            g.box(TAG+"两侧栏杆落脚片","metal",x-.072,x+.072,y-.058,y+.058,z-.008,z+.034)
            g.rod(TAG+"八阶两侧银色立管","metal",(x,y,z+.024),(x,y,z+.890),.027)
            pts.append((x,y,z+.890))
        pts.append((x,FRONT-COUNT*TREAD-.41,LANDING+.890))
        for (x,a,z0),(_,b,z1) in zip(pts,pts[1:]):
            g.rod(TAG+"八阶两侧顺坡银扶手","metal",(x,a,z0),(x,b,z1),.032)
            g.rod(TAG+"两侧斜栏中横管","metal",(x,a,z0-.411),(x,b,z1-.411),.016)
            for k in (.33,.66):
                y=a+(b-a)*k
                z=z0+(z1-z0)*k
                g.rod(TAG+"栏杆之间细矮杆","metal",(x,y,z-.711),(x,y,z-.012),.010,6)


def _windows(g):
    y0,y1=.265,.614
    spans=((-14.82,-9.112),(-8.685,-4.544),(4.608,8.724),(9.203,14.898))
    for i,(a,b) in enumerate(spans):
        low,high=(1.367,3.705) if i in (1,2) else (1.268,3.643)
        z0=LANDING if i in (1,2) else GRADE
        g.box(TAG+"两侧黑石窗底座","basalt",a-.057,b+.056,.172,y1,z0,low+.031)
        g.box(TAG+"两侧黑石窗顶","basalt",a-.069,b+.062,.163,y1,high-.014,4.214)
        g.box(TAG+"两侧侧窗凹后暗层","shadow",a-.042,b+.042,.246,.312,low,high)
        divisions=4 if i in (1,2) else 5
        v=[a+(b-a)*j/divisions for j in range(divisions+1)]
        h=[low,low+(.74 if i in (1,2) else .69),high-.463,high]
        for s,t in zip(v,v[1:]):
            for j,(z,w) in enumerate(zip(h,h[1:])):
                if i==1 and (j+int(s*11))%3==0:
                    item="blinds"
                else:item="darkglass"
                g.box(TAG+"廊侧青灰玻璃"+(" · 见浅帘" if item=="blinds" else ""),item,s+.036,t-.036,.408,.435,z+.039,w-.038)
        for a0 in v:
            g.box(TAG+"白银支窗细立梃","white",a0-.031,a0+.031,.424,.527,low-.016,high+.014)
        for h0 in h:
            g.box(TAG+"白银支窗浅横框","white",a-.017,b+.016,.418,.531,h0-.034,h0+.035)
        g.box(TAG+"窗槛薄浅石压边","stone",a-.036,b+.033,.359,.660,low-.097,low+.018)
    for a,b in ((-15.23,-14.84),(-9.128,-8.664),(-4.564,-3.838),(3.839,4.627),(8.70,9.228),(14.881,15.22)):
        g.box(TAG+"深灰石分跨立柱","basalt",a,b,.163,.679,GRADE,4.212)
    for x in (-4.178,4.216):
        g.box(TAG+"石柱正面细乳白方灯","white",x-.107,x+.107,.671,.716,2.885,3.536)
        for u in (-.064,0,.064):
            g.box(TAG+"方灯浅细竖栅","metal",x+u-.012,x+u+.012,.711,.732,2.883,3.538)
        # Public photos show a plate at the foot of each light; text is unreadable.
        g.box(TAG+"石柱无字浅灰铭牌","silver",x-.261,x+.261,.673,.719,2.174,2.575)


def _door(g):
    g.box(CUTTER,None,*CAVITY)
    g.box(TAG+"浅景深哑暗后界","shadow",-3.875,3.875,REAR-.022,REAR,LANDING,3.830)
    for a,b in ((-3.873,-3.805),(3.807,3.876)):
        g.box(TAG+"石面入口浅凹侧返","basalt",a,b,REAR+.002,.632,LANDING,3.831)
    g.box(TAG+"门斗浅灰暗顶","basalt",-3.843,3.847,REAR+.015,.632,3.757,3.850)
    g.box(TAG+"门头深灰石横梁","basalt",-4.575,4.629,.174,.689,3.813,4.215)
    # Three pairs of independent door leaves. Right pair is folded inward
    # in the photo state; this assembly does not invent a dorm interior.
    for x in JAMBS:
        g.box(TAG+"三门组铝合金门套","silver",x-.044,x+.044,.183,.258,LANDING,3.659)
    for y in (LANDING+.022,DOOR_TOP,3.681):
        g.box(TAG+"三门组门套面横梃","silver",-2.863,2.865,.180,.266,y-.022,y+.023)
    for a,b in zip(JAMBS,JAMBS[1:]):
        g.box(TAG+"三门上亮灰青玻璃","darkglass",a+.045,b-.045,.192,.230,3.285,3.660)
    for a,b in ((-3.785,-2.876),(2.878,3.785)):
        for z0,z1 in ((LANDING+.056,2.192),(2.243,3.233),(3.277,3.691)):
            g.box(TAG+"门侧窄固定深青玻璃","darkglass",a,b,.209,.253,z0,z1)
        for x in (a,b):
            g.box(TAG+"门侧窄固定浅框","silver",x-.026,x+.026,.192,.294,LANDING,3.719)
        for z in (LANDING+.034,2.213,3.252,3.708):
            g.box(TAG+"门侧固定横梃","silver",a-.029,b+.030,.198,.294,z-.022,z+.023)
    for j in range(3):
        a,b=JAMBS[j:j+2]
        for side,hinge in ((1,a+.046),(-1,b-.047)):
            # parametrized boxes along each leaf's horizontal opening axis.
            deg=(83 if side==1 else 77) if j==2 else 0
            ax=side*cos(deg*pi/180)
            ay=-sin(deg*pi/180)
            nx,ny=-side*ay,side*ax
            def prism(name,k,u0,u1,n0,n1,z0,z1):
                coords=[(hinge+ax*u+nx*n,LEAF+ay*u+ny*n,z) for z in (z0,z1)
                        for u,n in ((u0,n0),(u0,n1),(u1,n1),(u1,n0))]
                if side==-1:coords=[coords[i] for i in (3,2,1,0,7,6,5,4)]
                g.shell(TAG+name,k,coords)
            s="右双扇内开" if j==2 else "左中闭合"
            z0,z1=LANDING+.036,DOOR_TOP-.044
            for l,h in ((z0,2.151),(2.214,z1)):
                prism(s+"玻璃叶","darkglass",.019,.858,-.015,.012,l,h)
            for u in (.022,.856):
                prism(s+"青银门边","silver",u-.019,u+.019,-.027,.030,z0-.013,z1+.015)
            for h in (z0+.018,2.184,z1-.005):
                prism(s+"浅金属门横框","silver",.020,.867,-.028,.034,h-.035,h+.036)
            for x in (.785,.835):
                prism(s+"细短门拉手","silver",x-.021,x+.020,.030,.075,1.979,2.134)
    for i,x in enumerate((-1.88,0.,1.88)):
        g.box(TAG+"三块蓝底导向牌","blue",x-.218,x+.217,.263,.303,3.306,3.544)


def _canopy(g):
    def z(d):
        return 4.36-.08*d/OUT
    def panel(a,b,reach):
        panels=max(1,round((b-a)/1.67))
        axes=[a+(b-a)*i/panels for i in range(panels+1)]
        for u,v in zip(axes,axes[1:]):
            p0,p1=.041,reach-.014
            coords=[(x,y,z(y)+h) for h in (-.006,.025)
                    for x,y in ((u+.018,p0),(u+.018,p1),(v-.018,p1),(v-.018,p0))]
            g.shell(TAG+"浅绿透光雨棚玻璃","canopy",coords)
        for x in axes:
            p0,p1=.037,reach
            slabs=[(u,y,z(y)+h) for h in (-.126,-.007)
                   for u,y in ((x-.034,p0),(x-.034,p1),(x+.034,p1),(x+.034,p0))]
            g.shell(TAG+"分跨白钢棚臂","white",slabs)
        for d in (reach*.33, reach*.68,reach-.018):
            g.rod(TAG+"玻璃棚连续明钢横梁","white",(a,d,z(d)-.041),(b,d,z(d)-.041),.043,8)
        g.box(TAG+"棚背贴墙灰银安装梁","metal",a,b,.008,.134,4.152,4.391)
    panel(-CANOPY_HALF,-CENTRAL,WING)
    panel(-CENTRAL,CENTRAL,OUT)
    panel(CENTRAL,CANOPY_HALF,WING)
    for x in (-6.48,6.42):
        for dx in (-.72,.72):
            g.rod(TAG+"有据的斜拉杆与固定端","metal",(x,.052,6.436),(x+dx,OUT-.244,4.293),.027,8)
        g.box(TAG+"有据的斜拉基板","silver",x-.115,x+.117,.063,.170,6.318,6.522)


def _mesh_text(scene,c,root,f,m):
    path=Path(__file__).with_name("B012PorchPlates.otf")
    font=bpy.data.fonts.load(str(path),check_existing=True)
    if not font.packed_file:font.pack()
    font.filepath="//B012PorchPlates.otf"
    for idx,(x,what) in enumerate(((-1.88,"出口"),(0.,"出口"),(1.88,"入口"))):
        cc=bpy.data.curves.new(f"{TAG}{idx+1}号蓝牌 · {what}","FONT")
        cc.body=what;cc.font=font
        cc.align_x="CENTER";cc.align_y="CENTER"
        cc.size=.145;cc.extrude=.004
        cc.materials.append(m["white"])
        o=bpy.data.objects.new(cc.name,cc);c.objects.link(o)
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
        o.location=f.p(x,.309,3.422)
        o.rotation_euler=Matrix((f.t,Vector((0,0,1)),f.n)).transposed().to_euler()
        o["来源"]="只用学19楼076公共影像中可读蓝底字。"
    scene.view_layers[0].update()


def apply_dorm19_south_entry(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    root=root_of(scene)
    scene.view_layers[0].update()
    f=frame(root)
    walls,masks=existing(scene,root,f)
    if layers is not None:
        b,=[b for b in layers["buildings"] if b["key"]==MAP]
        assert len(b["polygon"][0])==12
    c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    m={
        "stone":mat("灰暖花岗石基材","8d8980",.79,light="aaa394"),
        "slate":mat("灰浅踏步石板","aaa696",.81,light="c4bfae"),
        "seam":mat("青灰线脚阴槽","686559",.86),
        "metal":mat("略雾银色栏杆","b9bcb4",.31,.48),
        "white":mat("旧工程铝白框","cdd0c5",.47,.17),
        "silver":mat("老铝偏灰褐饰条","a4a399",.39,.28),
        "basalt":mat("暖烟灰黑石","444642",.67,light="555650"),
        "shadow":mat("透过门内的浅哑暗景","303331",.88),
        "darkglass":mat("浅退青灰旧窗玻璃","465450",.22,.14),
        "blinds":mat("旧白窗帘在玻璃背后","899088",.39),
        "canopy":mat("泛青透光雨棚","bdccc1",.17,transmission=.82),
        "blue":mat("小蓝入口出口牌底","275381",.62),
    }
    parts=Parts(f,c,root,m)
    _stairs(parts);_windows(parts);_door(parts);_canopy(parts)
    obs=parts.flush()
    cut=obs[CUTTER]
    cut.display_type="WIRE";cut.hide_render=True
    cut.hide_set(True,view_layer=scene.view_layers[0])
    cut["作用"]="在学19南庭中段做可逆浅门洞，与两翼架空刀无关"
    for o in (root,*walls):
        p=o.modifiers.new(CUT,"BOOLEAN");p.object=cut;p.operation="DIFFERENCE";p.solver="EXACT"
    for o,ids in masks.items():
        group=o.vertex_groups.new(name=MASK)
        group.add(ids,1.,"REPLACE")
        p=o.modifiers.new(MASK,"MASK")
        p.vertex_group=group.name;p.invert_vertex_group=True
    _mesh_text(scene,c,root,f,m)
    c["照片与档案"]="\n".join(EVIDENCE)
    c["边界"]="只改学19南庭i7主门，门后仅约2.8m浅视暗景；现状八阶、玻璃棚、三对门扇、两出口一入口。"
    c["估配说明"]="尺寸为两视角与底图边线的视觉拟合，不复原宿舍内室，不猜坡道和不清铭文。"
    c["旧遮罩顶点"]=sum(map(len,masks.values()))
    c["是否移动地图边界"]=False
    return c
