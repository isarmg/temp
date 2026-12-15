"""B025 east wall south end: CUGB panoramas 036/037, optical envelope only."""
from __future__ import annotations

from collections import defaultdict
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SCOPE = "41d · 教11测试楼 · 东南实景入口与护窗"
LEGACY = "B025 · 测试楼（教11楼）· 东侧低部"
ARCHIVE, MAP = "B025", "w338591561"
OFF = "B025 · 旧偏位入口停显"
OLD_MASK = "B025 · 东南窗局部替代"
CUT_STYLE = "B025 · 东南浅窗龛"
CUTTER = "B025 · 东南窗与门浅凹刀"
ORIGINAL_ENTRY = (
    "浅褐入口体量后板", "入口前浅色踏缘", "下部门影凹槽", "上部浅青高玻璃", "门厅固定深色玻璃",
    "旧厅门框", "门框浅色横梃", "门拉手", "门上高窗浅竖梃", "门上高窗横压框", "浅赭门头投影", "浅灰挑檐板",
    "未辨字牌空白留样",
)
OLD_TAG, TAG = "测试楼东面 · ", "测试楼东南 · "
LEFT, HIGH, GRADE = 18.205, 9.214, -.027
PORT = (29.40, 33.96)
OPEN = (30.08, 33.276)
LANDING, STAIRS_FRONT, RISE, TREAD = .427, 2.432, .15133333333333335, .341
WINDOWS = (20.04, 22.604, 25.192, 27.756)
WINDOW_Z = ((.95, 2.545), (3.937, 5.575), (6.922, 8.594))
WIDTHS = (1.88, 1.92, 1.93, 1.92)
TEXT = ("材料科学与工程学院", "能\n源\n学\n院", "入口")
SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
PHOTOS = tuple(SOURCE+f"{img}/imgs/mobile_{cube}.jpg" for img,cube in (
    (63820756,"b"), (63820756,"l"), (63820755,"l"), (63820755,"b")))
MAPPHOTO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg"
SCHOOL_IDENT = "https://www.cugb.edu.cn/xynews/44458.jhtml"
SCHOOL_NOW = "https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2026/11/27/320665.pdf#page=10"


class Face:
    def __init__(self,a,b):
        self.a = Vector((*a,0))
        self.t = Vector((*b,0)) - self.a
        self.w = self.t.length
        self.t.normalize()
        self.n = Vector((-self.t.y,self.t.x,0))

    def p(self,u,d,z):
        return self.a + self.t*u + self.n*d + Vector((0,0,z))

    def local(self,p):
        q=p-self.a
        return q.dot(self.t),q.dot(self.n),p.z


def frame(layers):
    b,=[x for x in layers["buildings"] if x["key"]==MAP]
    q=b["polygon"][0]
    assert b["name"]=="教11楼" and len(q)==8
    p=[Face(a,b) for a,b in zip(q,q[1:]+q[:1])]
    assert 34.13 < p[1].w < 34.14 and p[1].n.x>.999
    return p[1],p


def root_of(scene):
    r,=[o for o in scene.objects if o.get("档案编号")==ARCHIVE and o.get("地图ID")==MAP]
    assert r.type=="MESH" and len(r.data.vertices)==16 and r["高度 m"]==19.55
    return r


def masked_existing(root, f):
    col=bpy.data.collections[LEGACY]
    preserved=set(col.objects)
    old=tuple(col.objects[OLD_TAG+s] for s in ORIGINAL_ENTRY)
    assert set(old)<preserved and all(o.type=="MESH" and o.parent==root for o in old)
    assert len(preserved)==25
    generic,=[o for o in root.children if o.name.endswith("· 示意门窗")]
    ids=[]
    for s in generic.data.polygons:
        assert len(s.vertices)==4
        uvz=[f.local(generic.matrix_world@generic.data.vertices[i].co) for i in s.vertices]
        u,d,z=zip(*uvz)
        if min(u)>LEFT and max(u)<f.w and min(d)>.039 and max(d)<.045 and max(z)<HIGH:
            ids.extend(s.vertices)
    assert len(ids)==48
    return old,generic,ids


def _rgb(h):
    def convert(x):
        x=x/255
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(convert(int(h[i:i+2],16)) for i in (0,2,4))+(1.,)


def mat(name,hex,rough=.72,metal=0.,tone=None):
    m=bpy.data.materials.new("B025 "+name)
    m.diffuse_color=_rgb(hex)
    m.use_nodes=True
    node=m.node_tree.nodes
    p=node.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    if tone:
        tex=node.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value=42
        coord=node.get("Texture Coordinate") or node.new("ShaderNodeTexCoord")
        m.node_tree.links.new(coord.outputs["Object"],tex.inputs["Vector"])
        ramp=node.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=m.diffuse_color
        ramp.color_ramp.elements[1].color=_rgb(tone)
        m.node_tree.links.new(tex.outputs["Fac"],ramp.inputs["Fac"])
        m.node_tree.links.new(ramp.outputs["Color"],p.inputs["Base Color"])
        bump=node.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.13
        bump.inputs["Distance"].default_value=.007
        m.node_tree.links.new(tex.outputs["Fac"],bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m


class Meshes:
    def __init__(self,f,c,r,m):
        self.f,self.c,self.r,self.m=f,c,r,m
        self.data=defaultdict(lambda:([],[]))

    def box(self,label,k,u0,u1,d0,d1,z0,z1):
        assert u0<u1 and d0<d1 and z0<z1,(label,u0,u1,d0,d1,z0,z1)
        v,p=self.data[label,k]; o=len(v)
        v.extend(self.f.p(u,d,z) for z in (z0,z1)
                 for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1)))
        p.extend(tuple(o+i for i in jj) for jj in ((3,2,1,0),(4,5,6,7),(0,1,5,4),
                                    (1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def line(self,label,k,aa,bb,r,n=7):
        v,p=self.data[label,k];o=len(v)
        a,b=self.f.p(*aa),self.f.p(*bb)
        direction=(b-a).normalized()
        x=direction.cross(Vector((0,0,1)))
        if x.length<.01:
            x=direction.cross(Vector((1,0,0)))
        x.normalize()
        y=direction.cross(x)
        v.extend(q + r*(cos(2*pi*j/n)*x+sin(2*pi*j/n)*y) for q in (a,b) for j in range(n))
        p.extend((tuple(o+i for i in reversed(range(n))),tuple(o+n+i for i in range(n))))
        for j in range(n):
            jj=(j+1)%n
            p.append((o+j,o+jj,o+n+jj,o+n+j))

    def flush(self):
        out={}
        for (name,k),(pts,loops) in self.data.items():
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(pts,[],loops)
            mesh.update()
            if k is not None:mesh.materials.append(self.m[k])
            o=bpy.data.objects.new(name,mesh)
            self.c.objects.link(o)
            o.parent=self.r
            o.matrix_parent_inverse=self.r.matrix_world.inverted()
            out[name]=o
        return out


def _mask(o,key,ids):
    assert o.modifiers.get(key) is None
    vg=o.vertex_groups.new(name=key)
    vg.add(list(ids),1.,"REPLACE")
    m=o.modifiers.new(key,"MASK")
    m.vertex_group=vg.name
    m.invert_vertex_group=True
    return m


def _cut(o,b):
    x=o.modifiers.new(CUT_STYLE,"BOOLEAN")
    x.operation="DIFFERENCE"
    x.solver="EXACT"
    x.object=b


def _text(col,root,f,font,word,kind,loc,size,m):
    c=bpy.data.curves.new(TAG+kind,"FONT")
    c.font=font
    c.body=word
    c.align_x="CENTER"
    c.align_y="CENTER"
    c.size=size
    c.space_line=1.13
    c.extrude=.006
    c.materials.append(m)
    o=bpy.data.objects.new(c.name,c)
    col.objects.link(o)
    o.parent=root
    o.matrix_parent_inverse=root.matrix_world.inverted()
    o.location=f.p(*loc)
    o.rotation_euler=Matrix((-f.t,Vector((0,0,1)),f.n)).transposed().to_euler()
    o["字据"]="官方全景037号站，门牌在照片中可读；其余细字不推定"
    return o


def _font(file):
    k=Path(__file__).resolve().with_name(file)
    font=bpy.data.fonts.load(str(k),check_existing=True)
    if not font.packed_file: font.pack()
    font.filepath="//"+file
    return font


def windows(g):
    for k,(z0,z1) in enumerate(WINDOW_Z):
        for j,x in enumerate(WINDOWS):
            w=WIDTHS[j]
            a,b=x-w/2,x+w/2
            g.box(CUTTER,None,a,b,-.329,.30,z0,z1)
            g.box(TAG+"护窗浅龛遮底","dark",a-.015,b+.015,-.341,-.318,z0-.010,z1+.013)
            g.box(TAG+"冷灰青浅退实验窗","glass",a+.061,b-.061,-.236,-.182,z0+.046,z1-.046)
            for u in (a+.058,x,b-.058):
                g.box(TAG+"旧窗银灰立梃","alu",u-.024,u+.024,-.218,-.147,z0+.023,z1-.025)
            for z in (z0+.044,z0+(z1-z0)*.72,z1-.049):
                g.box(TAG+"旧窗银灰横档","alu",a+.031,b-.031,-.220,-.142,z-.028,z+.028)
            g.box(TAG+"窄厚窗台","sill",a-.061,b+.061,-.289,.213,z0-.064,z0+.020)
            g.box(TAG+"窄压檐窗楣","sill",a-.031,b+.031,-.043,.186,z1-.009,z1+.047)
            x0,x1=a+.028,b-.029
            h0,h1=z0+.049,z1-.042
            for u in (x0,x1):
                g.line(TAG+"方护网细框","steel",(u,.094,h0),(u,.094,h1),.015,6)
            for z in (h0,h1):
                g.line(TAG+"方护网细框","steel",(x0,.094,z),(x1,.094,z),.015,6)
            pitch=.103
            for direction in (-1,1):
                for i in range(-17,20):
                    start=i*pitch
                    low,high=(max(0.,-start),min(x1-x0,h1-h0-start)) if direction==1 else (max(0.,start-(h1-h0)),min(x1-x0,start))
                    if high-low>.022:
                        g.line(TAG+"浅灰实见菱目护网","steel",
                            (x0+low,.099,h0+start+direction*low),(x0+high,.099,h0+start+direction*high),.0051,5)
            if k==2 and j in (2,3):
                gc=x+(.22 if j==2 else .40)
                g.box(TAG+"可见空调外机","ac",gc-.34,gc+.34,.128,.515,z0-.44,z0-.035)
                for u in (gc-.221,gc+.231):
                    g.line(TAG+"空调托座","alu",(u,.136,z0-.51),(u,.501,z0-.422),.019)


def entry(g):
    a,b=PORT; l,r=OPEN
    g.box(CUTTER,None,l,r,-.809,1.218,LANDING-.018,3.043)
    g.box(TAG+"屋内浅后闭合","dark",l-.006,r+.006,-.832,-.796,LANDING,3.056)
    for x,y in ((a,l),(r,b)):
        g.box(TAG+"前庭暖灰包石立帮","pietra",x,y,-.028,.931,LANDING,3.084)
    g.box(TAG+"下檐灰铜门楣","pietra",a,b,-.019,1.17,2.971,3.168)
    g.box(TAG+"外挑厅上浅褐梁","pietra",a-.076,b+.046,-.030,1.029,4.058,4.507)
    g.box(TAG+"门户凹入暗底牌场","dark",l-.32,r+.319,-.017,.761,3.098,4.053)
    g.box(TAG+"材院字牌灰铜面","badge",l+.158,r-.158,.770,.796,3.373,3.957)
    g.box(TAG+"入口蓝牌底","cyan",(l+r)/2-.181,(l+r)/2+.181,1.165,1.181,3.001,3.190)
    g.box(TAG+"能源学院竖牌底","badge",l-.462,l-.083,.929,.952,LANDING+.149,2.882)
    for i in range(3):
        d1=STAIRS_FRONT-i*TREAD
        d0=STAIRS_FRONT-(i+1)*TREAD
        z=GRADE+RISE*(i+1)
        g.box(TAG+"三级承重石阶","pietra",a-.32,b+.117,d0-.012,d1,GRADE-.008,z-.026)
        g.box(TAG+"三级浅灰踩面","sill",a-.334,b+.126,d0-.018,d1+.017,z-.027,z)
    g.box(TAG+"实心接地门前平台","pietra",a-.319,b+.120,-.795,STAIRS_FRONT-3*TREAD+.006,GRADE-.009,LANDING)
    for x in (l+.057,(l+r)/2,r-.058):
        g.box(TAG+"玻璃门暗古铜立框","bronze",x-.053,x+.053,.161,.283,LANDING,2.955)
    for x,y in ((l+.103,(l+r)/2-.048),((l+r)/2+.050,r-.104)):
        for z0,z1 in ((LANDING+.065,1.17),(1.234,2.876)):
            g.box(TAG+"门扇青灰半镜玻璃","door",x,y,.143,.182,z0,z1)
    for z in (LANDING+.09,1.198,2.898):
        g.box(TAG+"玻璃门暗古铜横框","bronze",l+.058,r-.056,.162,.282,z-.044,z+.044)
    for x in ((l+r)/2-.176,(l+r)/2+.173):
        g.line(TAG+"门扇垂向拉手","alu",(x,.294,1.182),(x,.294,1.411),.021)
    u=(a+.045,a+.803,a+2.094,b-.044)
    for x,y in zip(u,u[1:]):
        g.box(TAG+"门上浅露横向高玻璃","transom",x+.022,y-.026,.876,.971,4.505,5.942)
        g.box(TAG+"上亮深绿横窗","door",x+.008,y-.009,.900,.972,5.964,6.435)
    for x in u:
        g.box(TAG+"门上古铜高窗竖档","bronze",x-.022,x+.025,.896,1.012,4.494,6.478)
    for z in (4.511,5.941,6.442):
        g.box(TAG+"门上古铜高窗横档","bronze",a+.011,b-.012,.901,1.016,z-.029,z+.027)
    g.box(TAG+"门厅上薄浅挑板","sill",a-.095,b+.073,-.027,1.144,6.449,6.570)
    g.box(TAG+"第一第二窗跨间落水管后座","stone",26.401,26.555,.155,.237,GRADE,8.97)
    g.line(TAG+"窄白落水管","alu",(26.478,.238,.18),(26.478,.238,8.957),.049)


def apply_teach11_southeast(scene,parent,layers):
    r=root_of(scene)
    assert bpy.data.collections.get(SCOPE) is None
    scene.view_layers[0].update()
    f,_=frame(layers)
    old, generic, ids=masked_existing(r,f)
    c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    m={
        "wall":mat("象牙粉暖灰墙","ded7ba",tone="e8dfc6"),
        "stone":mat("灰绿旧基材","a59e89",tone="c2baa4"),
        "pietra":mat("浅褐入口灰石","9b8d74",tone="b5a790"),
        "sill":mat("窗沿灰和入口踩面","b7b2a2",tone="d2ccbb"),
        "band":mat("照片双道柔褐腰线","947759",tone="a78c6c"),
        "foot":mat("照片低砖棕边","8e5d49",tone="a77662"),
        "dark":mat("窗后阴暗暖灰","45433a"),
        "alu":mat("灰白微磨蚀金属","abb0a2",.51,.14),
        "steel":mat("老菱网暗银灰","89877a",.55,.15),
        "glass":mat("冷青旧窗","495c59",.26,.10),
        "door":mat("前庭青灰门片","4b5955",.23,.08),
        "bronze":mat("烟灰古铜压框","655747",.43,.18),
        "transom":mat("上部窗背帘浅灰绿","8d9991",.40,.05),
        "badge":mat("灰铜铸牌","848472",.37,.28),
        "ink":mat("门楣墨黑字","242723",.66),
        "blue":mat("能源学院蓝字","245fb3",.43,.15),
        "cyan":mat("淡蓝入口牌","469aa9",.54),
        "white":mat("入口牌白字","f4eee1",.51),
        "ac":mat("米白旧空调外盒","b4b6a5"),
    }
    g=Meshes(f,c,r,m)
    u=f.w-.013
    g.box(TAG+"已证实东墙浅米底面","wall",LEFT,u,-.042,.161,GRADE,HIGH)
    g.box(TAG+"低棕勒脚","foot",LEFT,u,.141,.201,GRADE,.322)
    for z in (2.811,3.443,5.706,6.286,8.772,9.079):
        g.box(TAG+"双道浅褐分层线","band",LEFT,PORT[0]-.046,.144,.183,z-.057,z+.057)
    windows(g)
    entry(g)
    out=g.flush()
    blade=out[CUTTER]
    blade.display_type="WIRE"
    blade.hide_render=True
    blade.hide_set(True,view_layer=scene.view_layers[0])
    _cut(r,blade)
    _cut(out[TAG+"已证实东墙浅米底面"],blade)
    for o in old:
        _mask(o,OFF,range(len(o.data.vertices)))
    _mask(generic,OLD_MASK,ids)
    serif,sans=_font("B025SignSerif.otf"),_font("B025SignSans.otf")
    l,r0=OPEN
    _text(c,r,f,serif,TEXT[0],"材料科学与工程学院 · 可编辑",((l+r0)/2,.804,3.672),.259,m["ink"])
    _text(c,r,f,sans,TEXT[1],"能源学院竖牌 · 可编辑",(l-.262,.961,1.866),.294,m["blue"])
    _text(c,r,f,sans,TEXT[2],"小入口牌 · 可编辑",((l+r0)/2,1.187,3.096),.107,m["white"])
    c["照片"] = "\n".join((*PHOTOS,MAPPHOTO,SCHOOL_IDENT,SCHOOL_NOW))
    c["范围"] = ("东长墙南端约15.93m；近景037/b及斜景036/l,b对齐同一个南端门与四轴三排护窗。"
                "门前三阶和浅窗龛，不重建室内；恢复开关为被引用对象的原入口/示意门窗MASK和两浅凹布尔。")
    c["精度"] = ("校方用语南门；北朝上的原配图修正测位，它在面东长墙南端而非南向长墙。"
                "材院、能源学院和入口已读，其余红墙字/小牌内容未判；高层、北低窗、南西北及树/路不改。")
    c["底图端点与层数"] = "w338591561；原L形足迹/19.55米估高不改，窗宽、深度、竖向与步距为照片估配。"
    c["旧偏位门罩件"] = len(old)
    c["所替换旧窗平片"] = len(ids)//4
    return c
