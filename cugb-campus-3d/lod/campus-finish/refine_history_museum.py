"""B065 west front, Academy Road campus. Blender 4.3+, no external assets.
Call refine_history_museum(scene,parent,data) after refine_zhongbei_walk.
Only the existing museum's generic window proxy is superseded. No room,
photo-texture, animated view or new building ID is created.
"""
from pathlib import Path
import argparse
import gzip
import json
import math
import sys
import bpy
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
LOD=HERE.parent if (HERE.parent/"build_east_gate.py").is_file() else HERE.parent/"cugb-campus-3d/lod"
sys.path[:0]=[str(LOD/"campus-finish"),str(LOD),str(LOD.parent)]
from build_blender import collection, prism, material
from build_east_gate import Batches, noise_mat
from refine_zhongbei_walk import camera, preview_filter

TITLE="13 · B065 校史馆 | 中北路西立面"
OFFICIAL="https://www.cugb.edu.cn/xynews/43252.jhtml"
FRONT="https://www.cugb.edu.cn/u/cms/www/202211/01230004az4r.jpg"
CANOPY="https://www.cugb.edu.cn/u/cms/www/202211/01225746ndpb.jpg"
TOUR="https://www.cugb.edu.cn/pano/qjxy/b/"
SOURCES="081/r、082/f、083/l、084/l；2022-11-01 校方揭幕近照与现场宽景"
VIEW_NAMES={"museum":"临街全貌","museum-door":"铜色门与雨篷","museum-sign":"三字面板"}
DECK=.162
LANDING=.308
NORTH=(3.395,7.365,11.365)
SOUTH=(3.515,7.905,12.045)
S_FACE=1.055
N_FACE=.247
BAND=.10
UP=Vector((0,0,1))

# Original hand-drawn lettering. Each ring starts with (x,y), then straight
# vertices or cubic 2-control-point segments, y down. These are design units
# not font glyphs. Holes are separate closed Beziers, not black overpainting.
LETTERS={
 "校":(
    (0,[(103,18),(112,11,128,21,132,26),(133,52),(136,58),(134,69,131,75,125,79),
        (124,110),(126,150,122,188,110,197),(91,196,79,183,80,169),(92,151),
        (94,125),(84,143,63,159,53,151),(44,144,50,128,59,119),(76,103,87,95,94,77),
        (74,84,59,90,61,73),(64,60,80,54,96,44),(99,33)]),
    (0,[(162,38),(162,23,180,9,194,16),(208,20,209,25,203,33),
        (224,29,233,19,246,27),(261,36,258,53,243,52),(207,55),
        (184,58,165,65,149,68),(143,65,147,54,153,49),(161,46)]),
    (0,[(207,60),(220,58,243,67,237,85),(232,100,220,92,213,83),(200,68)]),
    (0,[(164,74),(170,69,181,70,182,84),(182,91),(187,96),(195,84,206,80,213,91),
        (216,99,209,111,207,120),(225,134,249,142,281,152),(302,160,308,171,298,175),
        (268,180,237,186,221,178),(206,171,202,156,193,151),(175,160,142,171,128,168),
        (120,165,126,157,131,154),(156,145,171,137,176,131),(167,116),
        (138,123,123,122,128,110),(131,101,142,94,150,91)])),
 "史":(
    (0,[(144,9),(156,1,171,9,174,17),(171,58),(193,53,225,39,237,46),
        (260,59,219,109,207,113),(194,115,193,107,187,106),(167,109),
        (165,127,161,136,165,140),(199,164,245,168,292,180),(316,187,315,200,298,206),
        (260,219,231,219,208,210),(185,201,161,187,148,176),(126,195,80,212,61,209),
        (55,204,74,194,80,191),(111,175,122,162,127,154),(110,131,101,104,79,101),
        (65,93,74,81,91,81),(101,82),(98,68,99,52,107,50),(119,49,124,62,128,66),
        (147,62),(149,24,132,21,144,9)]),
    (1,[(120,83),(136,79),(149,80),(147,100),(136,100)]),
    (1,[(169,76),(213,65),(208,85),(168,97)]),
    (1,[(121,114),(146,111),(141,138)])),
 "館":(
    (0,[(117,10),(126,0,142,6,143,17),(141,24),(155,30,166,31,163,44),
        (156,51,141,43,128,37),(119,40),(130,50),(139,48,151,48,158,57),
        (154,79,160,99,149,112),(140,123,134,113,131,112),(104,121),(103,156),
        (125,144,128,149,120,161),(108,174,83,199,66,206),(58,204,65,187,73,177),
        (81,167,82,142,82,125),(81,80),(85,69),(62,82,53,84,56,71),
        (74,56,100,32,117,10)]),
    (1,[(99,57),(109,47),(115,55)]),
    (1,[(100,73),(137,66),(136,82),(101,88)]),
    (1,[(101,97),(132,91),(132,102),(101,109)]),
    (0,[(133,119),(139,127,142,137,157,141),(168,143,165,156,156,159),
        (137,159,128,141,126,130),(128,122)]),
    (0,[(205,27),(209,8,222,0,231,13),(239,24),(257,22,264,16,270,22),
        (294,32,306,50,292,64),(278,66,270,54,263,42),(237,43,204,47,183,50),
        (183,62,179,74,171,73),(162,67,164,45,165,36),(174,32,177,31,184,34)]),
    (0,[(185,68),(193,63,199,68,204,69),(225,66,244,52,258,65),
        (265,77,254,95,243,109),(236,115,227,108,213,113),(204,114),(204,127),
        (224,123,244,125,256,111),(274,111,282,127,276,140),(269,157,260,181,247,188),
        (240,190,233,181,223,184),(205,187),(205,204,211,217,200,219),
        (184,217,177,206,177,192),(178,151,181,111,178,90),(178,76)]),
    (1,[(203,82),(236,76),(231,95),(203,100)]),
    (1,[(202,138),(248,131),(244,148),(202,154)]),
    (1,[(202,165),(241,158),(237,172),(202,180)]))
}
# Trim/height follow the separate photographed letter envelopes, not
# a common font em square. Position is relative to the stone-panel seams.
GLYPH_FIT={"校":(1.273,.608,1.003,.006),"史":(1.228,.652,1.000,.008),
           "館":(1.182,.656,.998,.014)}


def curves(col,f,m,letter,index):
    outline=LETTERS[letter]
    raw=[(p[-2],p[-1]) for _,path in outline for p in path]
    x0=min(x for x,y in raw);x1=max(x for x,y in raw)
    y0=min(y for x,y in raw);y1=max(y for x,y in raw)
    wr,hr,at,dz=GLYPH_FIT[letter]
    pitch=(SOUTH[2]-SOUTH[1]-BAND/2)/4
    def xy(x,y):
        return (((x-x0)/(x1-x0)-.5)*wr*f.panel,
                (.5-(y-y0)/(y1-y0))*hr*pitch,0.)
    name="馆名 · "+letter+" · 手绘闭合曲线"
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="2D";curve.resolution_u=9;curve.fill_mode='BOTH'
    curve.extrude=.021;curve.bevel_depth=.0021;curve.bevel_resolution=3
    for hole,path in outline:
        start=xy(*path[0]);anchors=[[start,start,start]]
        for i,p in enumerate(path[1:],1):
            pos=xy(*p[-2:])
            left=pos
            if len(p)==6:
                anchors[-1][2]=xy(*p[:2]);left=xy(*p[2:4])
            if i==len(path)-1 and pos==start:anchors[0][1]=left
            else:anchors.append([pos,left,pos])
        area=sum(a[0][0]*b[0][1]-a[0][1]*b[0][0] for a,b in zip(anchors,anchors[1:]+anchors[:1]))
        if (area>0)==bool(hole):anchors=[[p,r,l] for p,l,r in reversed(anchors)]
        s=curve.splines.new('BEZIER')
        s.bezier_points.add(len(anchors)-1);s.use_cyclic_u=True
        for b,(p,l,r) in zip(s.bezier_points,anchors):
            b.co=p;b.handle_left_type=b.handle_right_type='FREE'
            b.handle_left=l;b.handle_right=r
    obj=bpy.data.objects.new(name,curve);col.objects.link(obj)
    pose=Matrix((f.t,UP,f.n)).transposed().to_4x4()
    pose.translation=f.point(f.break_s+2*f.panel*at,S_FACE+.024,SOUTH[2]-pitch*index+dz)
    f.attach(obj,pose)
    curve.materials.append(m["ink"])
    obj["馆名原字"]=letter;obj["字序（由上到下）"]=index
    obj["字形核对"]="以校方 2022 年揭幕正面近照判读；单独手绘近似曲线，非官方字库、非标准母版。"
    obj["近照"]=FRONT
    return obj


class Face:
    """Local coordinate u: right looking east (=south), d: towards street.
    A local mesh uses (u,-d,z) to maintain a right-handed frame.
    """
    def __init__(self,root,lot):
        self.root=root
        self.ring=lot["polygon"][0]
        self.a=Vector((*self.ring[3],0));self.end=Vector((*self.ring[2],0))
        self.length=(self.end-self.a).length
        self.t=(self.end-self.a).normalized()
        self.n=self.t.cross(UP)
        self.pose=Matrix((self.t,-self.n,UP)).transposed().to_4x4()
        self.pose.translation=self.a
        # Perspective-corrected jamb proportions on 081/r and 083/l,
        # snapped to two fields of 28 bays across the OSM front.
        self.panel=(self.length-.14)/56
        self.break_n=28*self.panel
        self.break_s=self.break_n+.14
        self.left=self.panel*22.5
        self.right=self.break_n
        self.center=(self.left+self.right)*.5
        self.width=self.right-self.left

    def point(self,u,d,z):return self.a+self.t*u+self.n*d+UP*z
    def attach(self,obj,pose):
        obj.parent=self.root
        obj.matrix_basis=self.root.matrix_world.inverted()@pose
        obj["关联楼栋"]="B065"
        return obj

    def batch(self,group):self.q=Batches(group)
    def flush(self):
        for o in self.q.flush():
            self.attach(o,self.pose)
            if "倒角" in o.name or "包边" in o.name or "压条" in o.name:
                bev=o.modifiers.new("边沿高光","BEVEL")
                bev.width=.0021;bev.segments=2;bev.harden_normals=True
                bev.limit_method='ANGLE'
        self.q=None

    def box(self,name,mat,x,d,z,w,th,h):
        assert w>0 and th>0 and h>0,(name,w,th,h)
        self.q.box("史馆 · "+name,mat,x,-d,z,w,th,h)

    def panelbox(self,name,mat,u1,u2,d1,d2,z1,z2):
        self.box(name,mat,(u1+u2)/2,(d1+d2)/2,(z1+z2)/2,u2-u1,d2-d1,z2-z1)

    def pipe(self,name,mat,a,b,r,n=12):
        self.q.tube("史馆 · "+name,mat,(a[0],-a[1],a[2]),(b[0],-b[1],b[2]),r,r,n)

    def shape(self,name,mat,verts,faces):
        self.q.surf("史馆 · "+name,mat,[(a,-b,c) for a,b,c in verts],faces)


def materials():
    rows={
        "shell":("体块 · 其余各面仅示意","b5b3a9","bcbab0",.76,.065,70,.001,0),
        "roof":("低细节屋面","8a8d87","9b9d98",.86,.73,62,.002,0),
        "pad":("浅灰入口石板","95928c","b7b5ab",.77,8,145,.002,0),
        "padedge":("入口踏步立面","777773","97968f",.83,18,128,.002,0),
        "joints":("压黑胶缝","393736","484745",.79,24,140,.0005,0),
        "trim":("通长深灰金属带","303944","495262",.42,5,124,.0002,.44),
        "recess":("暗竖槽与下口","181c21","292d32",.57,4,114,.00035,.20),
        "stone0":("浅暖灰板 A","bdbab4","c8c6bf",.77,4.1,135,.00135,0),
        "stone1":("浅暖灰板 B","bebbb5","cac8c2",.76,4.0,150,.00118,0),
        "stone2":("浅暖灰板 C","b8b5b1","c7c5bf",.78,4.6,139,.00128,0),
        "metal":("墨黑铝框","1d2125","303638",.44,7,161,.0001,.62),
        "gasket":("窗边密封条","181a1c","222529",.67,10,101,.0002,.02),
        "arm":("悬臂 · 深色涂层钢","2b3032","424748",.48,10,112,.0003,.44),
        "inox":("不锈钢","b5bcba","e7e3df",.26,8,100,.00015,.81),
        "cu":("铜色门框","c77447","efa977",.30,4,213,.00010,.31),
        "cu2":("铜色折边","dd995b","ffe5a3",.27,3.5,170,.00015,.40),
        "patina":("门边暗纹","522d1d","854423",.43,14,156,.0002,.52),
        "ink":("题字深褐金属","4c4140","5e524f",.38,18,135,.0001,.425),
    }
    m={k:noise_mat("史馆 · "+v[0],*v[1:]) for k,v in rows.items()}
    for key,desc,base,rough,metal,coat in (
        ("glass","烟色反射玻璃","8897a6",.012,.960,.31),
        ("door","铜色门净玻璃","acbfb8",.011,.968,.40),
        ("transom","双上亮","a8997d",.28,.19,.29),
        ("awning","玻璃雨篷","a1c8cb",.14,0,.3),
        ("rims","夹胶玻璃边","497172",.29,.31,.29)):
        ma=material("史馆 · "+desc,base,rough)
        bs=ma.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Metallic"].default_value=metal
        bs.inputs["Coat Weight"].default_value=coat
        bs.inputs["Coat Roughness"].default_value=.019
        if key=="awning":
            # Thin glass in the shade. Cycles keeps sun and silhouettes legible.
            nt=ma.node_tree
            mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.78
            transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
            transparent.inputs[0].default_value=(.91,.978,.97,1)
            nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(transparent.outputs[0],mix.inputs[2])
            nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
        m[key]=ma
    return m


def field(f,m,name,u0,u1,d,levels,cols,offset=0):
    """Segmented rainscreen over recessed backing. The grooves are geometry."""
    f.panelbox(name+" · 板内灰缝",m["joints"],u0,u1,-.012,d-.032,levels[0],levels[-1])
    for i in range(cols):
        a=u0+(u1-u0)*i/cols
        b=u0+(u1-u0)*(i+1)/cols
        for k,(lo,hi) in enumerate(zip(levels,levels[1:])):
            idx=(i*i+131*k+i*7+2*k*k+7*i*k+offset)%11
            surf=m["stone"+str(1 if idx==0 else 2 if idx<4 else 0)]
            f.panelbox(name+" · 倒角石板",surf,a+.006,b-.006,d-.032,d,lo+.006,hi-.006)


def west_mass(f,m,col):
    # Retain the original root mesh, name, map polygon and source height.
    # Only add simple undecorated shoulders above the very coarse 9 m mass.
    o=prism("史馆 · 素面体块补高（不推断背立面）",[f.ring],9.028,NORTH[2]-9.055,
            col,m["shell"],m["roof"])
    f.attach(o,Matrix.Identity(4))
    f.batch(col)
    # Neutral treatment of the three low-detail sides uses the original
    # mapped ground floor. Replace only the local material slot, not its shared data.
    f.root.material_slots[0].link='OBJECT'
    f.root.material_slots[0].material=m["shell"]
    for label,a,b,d,lev in (("北翼",0,f.break_n,N_FACE,NORTH),
                             ("南翼",f.break_s,f.length,S_FACE,SOUTH)):
        lo,join,top=lev
        for k,(bottom,ceiling) in enumerate(((lo,join-BAND/2),(join+BAND/2,top))):
            z=[bottom+(ceiling-bottom)*i/4 for i in range(5)]
            field(f,m,label+("中层" if not k else "顶层"),a,b,d,z,28,k*3)
        f.panelbox(label+" · 通长深灰分层缝",m["trim"],a,b,-.017,d-.014,join-.05,join+.05)
        f.panelbox(label+" · 石板包边檐口",m["joints"],a,b,-.024,d+.003,top,top+.018)
        f.panelbox(label+" · 首层上口暗槽",m["recess"],a,b,-.022,d,lo-.088,lo)
    # Southern overhang and recessed return are visible looking south in 082/f.
    f.panelbox("南翼 · 顶面内收",m["shell"],f.break_s,f.length,-.78,-.013,
               NORTH[2]-.032,SOUTH[2]-.008)
    f.panelbox("两翼间 · 暗竖缝",m["recess"],f.break_n-.01,f.break_s+.01,-.035,.071,
               NORTH[0]-.088,NORTH[2]-.10)
    f.panelbox("南翼 · 侧返背衬",m["recess"],f.break_s-.056,f.break_s,.071,S_FACE,
               SOUTH[0]-.088,SOUTH[2]+.017)
    for k,(bottom,ceiling) in enumerate(((SOUTH[0],SOUTH[1]-.05),(SOUTH[1]+.05,SOUTH[2]))):
        h=(ceiling-bottom)/4
        for i in range(4):
            f.box("南翼 · 侧返倒角石板",m["stone0"],f.break_s-.069,S_FACE-.173,
                  bottom+(i+.5)*h,.026,.334,h-.013)
    # The lower band is not continuous on the north wing. Blank piers flank
    # a high ribbon of awning windows, followed by the tall entrance glazing.
    P=f.panel
    for i,(a,b,n) in enumerate(((0,3.5,4),(10.5,15.5,5))):
        field(f,m,"北翼首层墙垛",a*P,b*P,N_FACE,[.055,1.22,2.25,NORTH[0]-.088],n,i)
    field(f,m,"北翼高窗下墙",3.5*P,10.5*P,N_FACE,[.055,1.22,2.25],7)
    field(f,m,"南翼窗下墙",f.break_s+5.5*P,f.length,N_FACE,[.055,1.212,1.574],23)
    f.flush()


def tilted(f,name,mat,x,d,mid,w,t,h,angle):
    # Tilt relative to the upper hinge, not the bottom sash.
    c,s=math.cos(angle),math.sin(angle)
    verts=[(x+i*w/2,d-c*j*t/2-s*k*h/2,mid-s*j*t/2+c*k*h/2)
           for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f.shape(name,mat,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])


def strip(f,m,key,x0,x1,lo,hi,count,tall=False):
    bay=(x1-x0)/count
    f.panelbox(key+" · 遮光衬",m["gasket"],x0,x1,.012,.058,lo,hi)
    h=hi-lo
    rows=[lo,hi]
    if tall:rows=[lo,lo+.161,1.927,hi]
    for i in range(count):
        xa=x0+bay*i;xb=xa+bay
        op=tall and i in (1,4)
        for r,(za,zb) in enumerate(zip(rows,rows[1:])):
            if tall and r==0:
                f.panelbox(key+" · 窗槛底板",m["metal"],xa,xb,.06,.154,za,zb)
                continue
            if op and r==2:za+=.655
            f.panelbox(key+" · 烟灰玻璃",m["glass"],xa+.04,xb-.04,.070,.092,za+.026,zb-.026)
            for x in (xa+.04,xb-.04):
                f.box(key+" · 玻璃压条",m["gasket"],x,.119,(za+zb)/2,.016,.067,zb-za)
        x=(xa+xb)/2
        if op:
            height=.628;theta=.265
            z0=rows[2]+.332
            d=.157+math.sin(theta)*height/2
            tilted(f,key+" · 上悬开启窗",m["glass"],x,d,z0,bay-.11,.024,height-.038,theta)
            for side in (-1,1):
                tilted(f,key+" · 开启窗立边",m["metal"],x+side*(bay/2-.067),d,z0,.051,.065,height,theta)
                tilted(f,key+" · 开启窗横边",m["metal"],x,d-side*math.sin(theta)*(height/2-.021),
                       z0+side*math.cos(theta)*(height/2-.021),bay-.105,.065,.047,theta)
            f.box(key+" · 上固定亮压条",m["metal"],x,.134,rows[2]+.65,bay-.066,.096,.065)
        elif not tall:
            f.box(key+" · 内平开副框",m["metal"],x,.149,hi-.091,bay-.116,.036,.045)
            for side in (-1,1):
                f.box(key+" · 内平开竖边",m["metal"],x+side*(bay/2-.076),.149,(lo+hi)/2,.035,.037,h-.15)
    for i in range(count+1):
        f.box(key+" · 立梃倒角",m["metal"],x0+bay*i,.114,(lo+hi)/2,.079,.144,h)
    for z in rows:
        f.box(key+" · 连续横梃",m["metal"],(x0+x1)/2,.117,z,x1-x0,.151,.076)
    if not tall:
        f.box(key+" · 窗台包边",m["metal"],(x0+x1)/2,.153,lo,x1-x0,.24,.043)


def glazing(f,m,col):
    f.batch(col)
    p=f.panel
    strip(f,m,"北翼 · 高窗带",3.5*p,10.5*p,2.26,NORTH[0]-.091,6)
    strip(f,m,"北翼 · 通高窗",15.5*p,f.left,.285,NORTH[0]-.091,5,True)
    strip(f,m,"南翼 · 通高窗",f.right,f.break_s+5.5*p,.275,SOUTH[0]-.085,5,True)
    strip(f,m,"南翼 · 低窗带",f.break_s+5.5*p,f.length,1.58,SOUTH[0]-.09,16)
    # Small flush downlights in the cantilever soffit (no lights in scene).
    for i in range(7):
        u=f.break_s+(i+.7)*(f.length-f.break_s)/7.15
        f.pipe("南翼 · 檐底圆灯框",m["inox"],(u,.545,3.411),(u,.545,3.433),.081,24)
        f.pipe("南翼 · 檐底灯芯",m["transom"],(u,.545,3.409),(u,.545,3.412),.065,24)
    f.flush()


def key_handle(f,m,sign):
    # The opposed square scrolls on the pulls can be seen in the unveiling photo.
    p=f.center+sign*.104
    z=1.421
    f.box("两扇 · 铜拉手包边",m["cu2"],p,.336,z,.045,.050,.747)
    for side in (-1,1):
        z0=z+side*.378
        f.box("两扇 · 把手底托",m["cu2"],p,.261,z0,.051,.125,.040)
        def pt(i,j):return (p+sign*i,.348,z0+side*j)
        coords=[(0,0),(-.078,0),(-.078,.088),(.022,.088),(.022,.041),(-.016,.041)]
        for pa,pb in zip(coords,coords[1:]):
            a,b=pt(*pa),pt(*pb)
            f.box("两扇 · 回纹把手折角",m["cu2"],(a[0]+b[0])/2,a[1],(a[2]+b[2])/2,
                  abs(a[0]-b[0])+.020,.025,abs(a[2]-b[2])+.020)


def bronze_door(f,m,col):
    f.batch(col)
    c=f.center;W=f.width;h=2.401
    za=LANDING;zb=za+h
    f.panelbox("门洞 · 暗底",m["patina"],f.left,f.right,.001,.051,za,NORTH[0])
    for i in (-1,1):
        jamb=c+i*(W/2-.069)
        f.box("门洞 · 铜包边",m["cu"],jamb,.147,(za+NORTH[0])/2,.128,.189,NORTH[0]-za)
        f.box("门洞 · 亮压条",m["cu2"],jamb-i*.046,.247,(za+NORTH[0])/2,.017,.014,NORTH[0]-za)
        # Full-height narrow sidelights with a bronze diamond lattice.
        inner=1.123
        outer=W/2-.125
        center=(outer+inner)*.5;w=outer-inner
        f.box("两侧 · 窄玻璃",m["glass"],c+i*center,.102,za+h*.5,w,.025,h)
        for side in (-1,1):
            f.box("两侧 · 卷边",m["cu"],c+i*center+side*(w/2-.029),.158,za+h*.5,.060,.124,h)
            f.box("两侧 · 门脚包边",m["cu"],c+i*center,.161,za+h*.5+side*(h/2-.093),w,.121,.188)
        # Clip diamonds to the glass, not the wall.
        half=(w-.122)/2
        for j in range(13):
            a=za+.18+j*(h-.36)/13
            b=za+.18+(j+1)*(h-.36)/13
            for u in (-1,1):
                x0=c+i*center+half*u
                for v in (-1,1):
                    f.pipe("两侧 · 菱格细金属花",m["cu"],(x0,.154,(a+b)/2),
                           (c+i*center,.154,a if v<0 else b),.008,5)
                    f.pipe("两侧 · 菱格细金属花",m["cu"],(x0,.155,a if v<0 else b),
                           (c+i*center,.155,(a+b)/2),.008,5)
        leaf=c+i*(inner*.5);leafw=inner-.009
        f.box("双门 · 玻璃",m["door"],leaf,.121,za+h*.5,leafw,.040,h)
        for side in (-1,1):
            x=leaf+side*(leafw/2-.059)
            f.box("双门 · 立挺倒角",m["cu"],x,.167,za+h*.5,.113,.114,h)
            f.box("双门 · 玻璃亮压条",m["cu2"],x-side*.06,.186,za+h*.5,.017,.024,h-.341)
            f.box("双门 · 玻璃横压条",m["cu2"],leaf,.191,za+h*.5+side*(h*.5-.185),leafw-.221,.028,.022)
            f.box("双门 · 门扇包边",m["cu"],leaf,.1665,za+h*.5+side*(h*.5-.083),leafw,.114,.177)
            f.pipe("双门 · 铜轴铰链",m["patina"],(c+i*inner,.223,za+h*.5+side*.805-.077),
                   (c+i*inner,.223,za+h*.5+side*.805+.077),.016,10)
        key_handle(f,m,i)
        x=c+i*(W-.24)/4;tw=(W-.24)*.5
        f.box("门头 · 暖色上亮",m["transom"],x,.089,zb+.236,tw-.08,.044,.315)
        for side in (-1,1):
            f.box("门头 · 铜色压条",m["cu2"],x,.159,zb+.24+side*.15,tw-.074,.043,.035)
            f.box("门头 · 竖向收边",m["cu"],x+side*(tw/2-.020),.133,zb+.24,.044,.118,.477)
    f.box("门头 · 门楣倒角",m["cu"],c,.163,zb+.036,W-.24,.139,.089)
    f.box("门头 · 折边",m["cu"],c,.16,zb+.486,W-.24,.139,.217)
    f.box("门头 · 上沿压条",m["cu2"],c,.211,zb+.571,W-.052,.054,.032)
    f.box("门槛 · 窄铜条",m["cu2"],c,.245,za+.006,W,.091,.012)
    f.flush()


def arm(f,m,u,back,tip):
    # A tapered web with two open slots in each of the longer cantilevers.
    span=tip-back
    top=3.901
    def pt(t,level):
        return (back+span*t,top-(.212-.134*t)*(1-level))
    def web(x0,x1,z0,z1):
        contour=[pt(x0,z0),pt(x0,z1),pt(x1,z1),pt(x1,z0)]
        v=[(u+side*.023,d,z) for side in (-1,1) for d,z in contour]
        f.shape("雨篷 · 锥形镂空悬臂",m["arm"],v,
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    f.box("雨篷 · 支臂底板",m["arm"],u,back,3.788,.144,.041,.262)
    portions=[(0,.184),(.265,.56),(.657,1.)] if span>1.15 else [(0,1)]
    for a,b in portions:web(a,b,0,1)
    for (_,a),(b,_) in zip(portions,portions[1:]):
        web(a,b,0,.27);web(a,b,.72,1)
    for a,b in ((0,1),(1,0)):
        za=top if a==0 else top-.212
        zb=top if b==1 else top-.078
        f.pipe("雨篷 · 翼缘压条",m["arm"],(u,back,za),(u,tip,zb),.021,8)
    for t in ((.20,.91) if span>1.1 else (.755,)):
        d=back+span*t
        f.pipe("雨篷 · 承爪球座",m["inox"],(u,d,top-.002),(u,d,3.95),.029)
        for s in (-1,1):
            f.pipe("雨篷 · 双爪",m["inox"],(u,d,3.938),(u+s*.104,d,3.985),.011,8)
            f.pipe("雨篷 · 玻璃扣头",m["inox"],(u+s*.104,d,3.975),(u+s*.104,d,4.037),.028)


def canopy(f,m,col):
    f.batch(col)
    p=f.panel
    # Six long and four short arms, all supporting the same front edge.
    at=[f.break_n-(10.6-2.04*j)*p for j in range(6)]+[f.break_s+(1+2.12*j)*p for j in range(4)]
    reach=1.941
    for i,u in enumerate(at):arm(f,m,u,N_FACE if i<6 else S_FACE,reach)
    f.pipe("雨篷 · 前缘连续细梁",m["arm"],(at[0],reach,3.865),(at[-1],reach,3.865),.033)
    for i,u in enumerate(at):
        f.pipe("雨篷 · 梁端套",m["arm"],(u-.039,reach,3.865),(u+.039,reach,3.865),.047)
    seams=[at[0]-.305]+at+[at[-1]+.302]
    for a,b in zip(seams,seams[1:]):
        # Split at the step rather than letting the canopy penetrate stone.
        us=[a]+([f.break_s-.078] if a<f.break_s-.078<b else [])+[b]
        for left,right in zip(us,us[1:]):
            d=(S_FACE if left>=f.break_s-.078 else N_FACE)+.003
            f.panelbox("雨篷 · 玻璃分片",m["awning"],left+.003,right-.003,d,reach+.186,3.995,4.019)
            f.panelbox("雨篷 · 夹胶青边",m["rims"],left+.003,right-.003,reach+.185,reach+.19,3.997,4.017)
    f.flush()


def approach(f,m,col):
    """Bridge directly to the retained 162 mm apron, no duplicate street plane."""
    f.batch(col)
    f.panelbox("窗墙 · 暗踢脚",m["gasket"],f.panel*15.5,f.break_s+5.5*f.panel,.003,.138,.065,.284)
    start=f.left-.276;end=f.right+.370
    ramp_end=end+2.068
    near=.183;far=1.798
    f.panelbox("入口 · 石阶背衬",m["padedge"],start,end,.105,far,.142,LANDING-.003)
    for i in range(6):
        for j in range(3):
            f.panelbox("入口 · 顶面倒角踏板",m["pad"],start+(end-start)*i/6+.001,
                       start+(end-start)*(i+1)/6-.001,.105+(far-.10)*j/3+.001,
                       .105+(far-.10)*(j+1)/3-.001,LANDING-.025,LANDING)
    # Ramp descends south, parallel to the front as seen on 083/l. A
    # very slightly buried toe avoids a floating edge against the old slabs.
    def z(u):return LANDING-(LANDING-DECK+.0005)*(u-end)/(ramp_end-end)
    def wedge(a,b,d0,d1,z0,z1,material,name):
        v=[(u,d,h) for h1,h2 in ((.126,.126),(z0,z1))
           for u,d,h in ((a,d1,h1),(b,d1,h2),(b,d0,h2),(a,d0,h1))]
        f.shape(name,material,v,
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    wedge(end,ramp_end,near,far,LANDING,DECK-.0005,m["pad"],"入口 · 馆前短坡")
    for d in (near+.105,far-.081):
        for t in (0.,.5,1.):
            u=end+(ramp_end-end)*t
            f.pipe("短坡 · 竖杆",m["inox"],(u,d,z(u)-.01),(u,d,z(u)+.858),.024,14)
            f.pipe("短坡 · 立脚圆座",m["inox"],(u,d,z(u)-.007),(u,d,z(u)+.014),.058,18)
        r=.092
        for h in (.61,.86):
            f.pipe("短坡 · 不锈钢圆扶手",m["inox"],(end-.085,d,z(end)+h),
                   (ramp_end+.085,d,z(ramp_end)+h),.024,18)
        for a,s in ((end,-1),(ramp_end,1)):
            def p(t):return (a+s*(.085+r*math.cos(t)),d,z(a)+.735+.125*math.sin(t))
            for k in range(10):
                f.pipe("短坡 · 扶手弧形回头",m["inox"],p((k-5)*math.pi/10),p((k-4)*math.pi/10),.024)
    f.flush()


def refine_history_museum(scene,parent,data):
    roots=[o for o in scene.objects if o.get("档案编号")=="B065"]
    if len(roots)!=1 or roots[0].get("地图ID")!="w980542746":raise ValueError("B065 root mismatch")
    root=roots[0]
    if root.get("西立面馆名") or any(c.name==TITLE for c in parent.children):
        raise ValueError("B065 is already present; use --inspect or build on the previous version")
    if not any(o.name.startswith("东侧 · 馆前接入铺面") for o in scene.objects):
        raise ValueError("Build Zhongbei Walk first")
    old=[o for o in root.children if "示意门" in o.name]
    if len(old)!=1:raise ValueError("Unexpected B065 proxy count")
    lot=next(b for b in data["buildings"] if b["archive_code"]=="B065")
    f=Face(root,lot)
    assert 36.26<f.length<36.28 and f.t.y<-.999 and f.n.x<-.999
    assert len(root.material_slots)>=1 and root.get("高度 m")==9
    old[0].hide_render=True;old[0].hide_viewport=True
    root["西立面馆名"]="校史館"
    root["校方资料"]=OFFICIAL
    root["底图之外的估设"]="保留原 9 米示意体块；西立面据三层观感补高，北、南局部至约 11.4 和 12.1 米。轮廓和高程未测绘。"
    root["西立面原材质"]=root.material_slots[0].material.name
    root["西立面依据"]=SOURCES
    col=collection(TITLE,parent)
    col["校方全景"]=TOUR
    col["门头字形"]=FRONT
    col["雨篷及臂架"]=CANOPY
    col["构建界限"]="仅西立面与门廊。未据照片编造室内、背面门窗、铭文、题字作者或活动装饰。"
    m=materials()
    west_mass(f,m,collection("B065 · 幕墙错台及石材分缝",col))
    glazing(f,m,collection("B065 · 临街连续玻璃带",col))
    bronze_door(f,m,collection("B065 · 铜色双扇门与菱格侧亮",col))
    canopy(f,m,collection("B065 · 夹胶玻璃及变截面支臂",col))
    approach(f,m,collection("B065 · 馆前短坡与石阶",col))
    letters=collection("B065 · 校史館 | 竖向金属题字",col)
    for i,ch in enumerate("校史館",1):curves(letters,f,m,ch,i)
    cameras=collection("B065 · 静态检查",col)
    def cam(key,a,b,lens):
        return camera(cameras,"校史馆 · "+VIEW_NAMES[key],f.point(*a),f.point(*b),lens)
    views={
      "museum":cam("museum",(9.28,11.58,1.835),(17.88,.36,5.67),23.0),
      "museum-door":cam("museum-door",(14.39,8.93,1.64),(f.center+.430,.09,2.181),37.5),
      "museum-sign":cam("museum-sign",(18.45,8.70,8.14),(f.break_s+2*f.panel,S_FACE,10.13),52),
    }
    scene["校史馆临街参照"]=SOURCES
    bpy.context.view_layer.update()
    return views


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,required=True)
    parser.add_argument("--layers",type=Path,default=LOD/"conference-east/scope-layers.json.gz")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--views",nargs="*",default=[],choices=VIEW_NAMES)
    parser.add_argument("--width",type=int,default=1260)
    parser.add_argument("--samples",type=int,default=16)
    parser.add_argument("--inspect",action="store_true")
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    with gzip.open(a.layers,"rt") as stream:data=json.load(stream)
    bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()))
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    a.out.mkdir(parents=True,exist_ok=True)
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    if a.inspect:
        views={key:scene.objects["校史馆 · "+name] for key,name in VIEW_NAMES.items()}
    else:
        views=refine_history_museum(scene,parent,data)
        target=a.out.resolve()/"museum-study.blend"
        if target==a.base.resolve():raise ValueError("Do not overwrite the input file.")
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    if a.views:
        preview_filter(scene)
        scene.render.film_transparent=False
        scene.render.resolution_x=a.width
        scene.render.resolution_y=round(a.width/1.5)
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=96
        scene.cycles.samples=a.samples
        scene.cycles.use_denoising=False
        for key in a.views:
            scene.camera=views[key]
            scene.render.filepath=str(a.out.resolve()/(key+".jpg"))
            bpy.ops.render.render(write_still=True,scene=scene.name)


if __name__=="__main__":main()
