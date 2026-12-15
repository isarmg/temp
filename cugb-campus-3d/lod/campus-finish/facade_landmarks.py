"""Public-panorama architectural studies on the CUGB east campus (Blender 4.x).

Call apply_facades(bpy.context.scene, data) on the integrated main scene; data is
the uncompressed scope-layers dictionary. No texture, font, network or selection
is required. All coordinates beyond the inherited footprints are visual estimates.
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

# Can live in lod/ or lod/campus-finish/. The normal integration script adds
# these paths already; don't depend on Blender's caller working directory.
for d in Path(__file__).resolve().parents:
    if (d / "build_east_gate.py").is_file():
        sys.path[:0] = [str(d), str(d.parent)]
        break
from build_blender import collection
from build_east_gate import Batches, noise_mat, rgb

SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/"
SITES = {
    "B016": ("图书馆", "6664910/r,b  6664911/r,b",
             "南向双段台阶与周年彩绘、褐色门架、上层弓形玻璃、浅石侧翼；背面按节奏补全。"),
    "B005": ("体育馆", "6664802/f  6664803/f,r  6664805/f  6664806/f,l  6664807/f,l  10221974/f",
             "东侧斜肋点式幕墙、卷板拱檐、北侧石门廊、东北梯与东南彩阶；屋面、背面按轮廓拟合。"),
}

def palette():
    mats = {}
    for key, label, a, b, rough, metal in [
        ("ivory", "象牙白砂石", "c9c1ae", "f3ecdf", .69, .01),
        ("tread", "防滑条石", "a69d8d", "d8cdbb", .77, .02),
        ("gold", "香槟铜字", "b89142", "f8d57e", .31, .58),
        ("red", "阶面朱红", "b6252c", "ed4643", .65, .0),
        ("ocher", "纪念阶面", "d6ac7b", "fad8a5", .70, .0),
        ("brown", "褐色花岗岩", "443838", "826c60", .39, .16),
        ("basalt", "深褐花岗岩", "211f21", "4f4843", .38, .08),
        ("night", "门厅暗部", "12171c", "303439", .68, .01),
        ("frame", "深灰窗框", "26323c", "46535b", .33, .49),
        ("steel", "拉丝钢", "808985", "e2e2da", .27, .75),
        ("silver", "铝镁檐口", "aeb6bc", "e2e5e5", .38, .45),
        ("edge", "亮铝板收边", "bdbeba", "faf7eb", .4, .37),
        ("palm", "苏铁新叶", "596234", "9b9b43", .72, .0),
        ("clay", "釉面陶盆", "793e23", "c98f5a", .50, .02),
    ]:
        mats[key] = noise_mat("立面 · "+label, a,b,rough,7,126,.002,metal)
    for i,col in enumerate(("314955","395460","456171","29404a","617c87","13232c")):
        mat = bpy.data.materials.new("立面 · 镀膜反射玻璃 "+str(i))
        mat.use_nodes=True
        mat.diffuse_color=rgb(col)
        p = mat.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=rgb(col)
        p.inputs["Roughness"].default_value=.105+.01*(i%3)
        p.inputs["Metallic"].default_value=.41
        if "Coat Weight" in p.inputs:
            p.inputs["Coat Weight"].default_value=.5
            p.inputs["Coat Roughness"].default_value=.072
        mats["g"+str(i)]=mat
    return mats

class Block:
    """Local x east, y north, z up; names and hidden coarse layers are reversible."""
    def __init__(self, scene, data, parent, materials, code):
        rec=next(b for b in data["buildings"] if b.get("archive_code")==code)
        self.root=next(o for o in scene.objects if o.get("档案编号")==code)
        if self.root.get("地图ID")!=rec["key"]:
            raise ValueError(f"Wrong map object for {code}")
        name,stations,note=SITES[code]
        self.id=code
        self.mat=materials
        self.col=collection(code+" · "+name+" | 立面与入口",parent)
        self.col["全景图集"]=SOURCE
        self.col["参考站号及立方体面"]=stations
        self.col["可见特征与推断"]=note
        self.col["精度说明"]="承接原建筑轮廓与估算高度。装饰、色样、进深、屋顶、窗格与梯级为视觉拟合，非实测。"
        self.root["全景校对"]=stations
        self.root["立面判读"]=note
        self.b=Batches(self.col)
        ring=rec["polygon"][0]
        a,b=max(zip(ring,ring[1:]+ring[:1]), key=lambda ab:abs(ab[1][0]-ab[0][0]))
        u=Vector((b[0]-a[0],b[1]-a[1],0)).normalized()
        if u.x<0:u=-u
        self.u=u
        self.v=Vector((-u.y,u.x,0))
        self.rot=math.atan2(u.y,u.x)
        self.c=Vector((*rec["location"],rec["base"]+.04))
        x,y=zip(*[(Vector((px,py,0))-self.c).xy for px,py in ring])
        xs=[i*u.x+j*u.y for i,j in zip(x,y)]
        ys=[i*self.v.x+j*self.v.y for i,j in zip(x,y)]
        self.x=(max(xs)-min(xs))/2
        self.y=(max(ys)-min(ys))/2
        self.h=rec["height"]-rec["base"]
        self.c += self.u*((min(xs)+max(xs))/2) + self.v*((min(ys)+max(ys))/2)
        # Only hide the superseded concept overlay. Preserve parent footprint,
        # location, map metadata, room references and any unrelated user detail.
        for obj in self.root.children:
            if obj.name.startswith(self.root.name+" · ") and obj.name.split(" · ")[-1] in {
                    "glass","research","trim","warm","gym_silver"}:
                obj.hide_viewport=True
                obj.hide_render=True

    def p(self,x,y,z):
        return self.c + self.u*x + self.v*y + Vector((0,0,z))

    def box(self,label,k,x,y,z,dx,dy,dz,angle=0):
        self.b.box(self.id+" · "+label,self.mat[k],*self.p(x,y,z),dx,dy,dz,self.rot+angle)

    def surf(self,label,k,v,f=None):
        self.b.surf(self.id+" · "+label,self.mat[k],[tuple(self.p(*p)) for p in v],
                    f or [tuple(range(len(v)))])

    def tube(self,label,k,a,b,r,d=None,n=8):
        self.b.tube(self.id+" · "+label,self.mat[k],self.p(*a),self.p(*b),r,r if d is None else d,n)

    def beam(self,label,k,a,b,w,t):
        """Rectangular section beam oriented in any plane, with a level edge."""
        a,b=self.p(*a),self.p(*b)
        axis=(b-a).normalized()
        j=Vector((0,0,1)).cross(axis)
        if j.length<.001:j=self.u
        j=j.normalized()
        f=axis.cross(j)
        verts=[tuple(p+u*j*(w/2)+v*f*(t/2)) for p in (a,b)
               for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.b.surf(self.id+" · "+label,self.mat[k],verts,
                    [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def finish(self):
        objs=self.b.flush()
        for ob in objs:
            # Batches emits site coordinates. Re-express all points in the
            # existing building's frame: edits, export and parent motion agree.
            ob.data.transform(self.root.matrix_world.inverted())
            ob.parent=self.root
            ob["立面归属"]=self.id
            ob["判断依据"]=self.col["参考站号及立方体面"]
            ob["估测"]=True
            if any(t in ob.name for t in ("收边","石栏","柱础","门框","窗台","腰梁","斜肋")):
                mod=ob.modifiers.new("微倒角","BEVEL")
                mod.width=.014;mod.segments=2;mod.limit_method="ANGLE";mod.angle_limit=.66
        return {"objects":len(objs),"faces":sum(len(ob.data.polygons) for ob in objs),
                "vertices":sum(len(ob.data.vertices) for ob in objs)}

# Hand-drafted, openly editable stroke coordinates. No photos, logos or third
# party fonts are embedded. 12 x 12, y increases down the page.
LETTERS={
 "图":"1,1 11,1 11,11 1,11 1,1;4.5,2 3,4.5;4,3 8.5,3 6,5.6 2,7;4.2,3.5 6.5,5.6 10,6.6;5.3,6.6 7,7.6;4,8.3 7.5,9.7",
 "书":"2,3 8,3 8,6.4;1,6.4 10.8,6.4 10.4,10.3 8.6,10.1;5,.4 5,11.7;9,.7 10.8,2.2",
 "馆":"2.2,.4 .3,5;1.5,2.7 4,2.7 3.5,4;2.1,4.9 2.1,10.8 4.2,9;7.2,.5 8.1,1.8;4.7,3.6 4.7,2.2 11,2.2 11,3.6;5.8,3.8 9.7,3.8 9.7,6.1 5.8,6.1;5.8,3.8 5.8,11.6;5.8,8 10.3,8 10.3,11.6;5.8,10.8 10.3,10.8",
 "我":"5.7,1 1.1,2.2;.2,4.7 11.7,4.7;3.8,1.8 3.8,11 2,11;.8,8.7 6,6.7;6.8,.4 7.5,6 9,9.2 11,11.1 11.5,9;10.4,5.4 8.5,8 5.4,10.6;9,1.2 11,3.2",
 "爱":"10.1,.5 1.4,1.7;2,2 3.4,3.7;5.2,1.9 6.2,3.7;9.7,1.5 8.5,3.7;.9,5.4 .9,4 11.1,4 11.1,5.4;1.7,6 10.4,6;4.5,4.4 3.5,8 1,10.8;3.9,7.4 9,7.4 7.5,9.5 3.5,11.5;4.4,7.7 6.9,10 11.5,11.5",
 "你":"3.8,.4 .4,5.9;2.5,3 2.5,11.6;6,.5 4,4.9;5.1,3 11.2,3 10.4,5;7.5,4.2 7.5,11 6,10.8;5.8,6 3.8,9.4;9.3,5.8 11.4,9.6",
 "北":".4,4.7 4.4,4.7;4.4,.7 4.4,11.6;.3,10 4.2,8;7.5,.7 7.5,10.1 8.1,10.8 10.6,10.8 11.4,10 11.4,8;11.3,3.6 7.7,6.3",
 "地":".4,4.2 4.1,4.2;2.3,1 2.3,9;.3,9.8 4,8;3.6,5.9 10.8,2.7 10.6,7.1 9.2,7;7.7,.4 7.7,9;5,2.1 5,10.4 5.7,11 10.8,11 11.5,9",
 "I":"2,1 10,1;6,1 6,11;2,11 10,11",
 "C":"10.4,2.9 8.7,1.1 5.7,.8 3.1,1.7 1.6,4.5 1.6,7.4 3.1,10.1 5.7,11.3 8.7,10.8 10.4,9.1",
 "U":"1.5,.8 1.5,8.5 2.5,10.2 4.6,11.2 7.4,11.2 9.5,10.2 10.5,8.5 10.5,.8",
 "G":"10.3,3 8.8,1.2 5.8,.8 3,1.7 1.4,4.4 1.4,7.6 3.1,10.3 5.8,11.3 8.3,11.1 10.4,10.1 10.4,6.8 6.4,6.8",
 "B":"1.6,11.2 1.6,.8 7.8,.8 9.8,1.7 10.1,3.6 9.6,5.2 7.9,5.9 1.6,5.9;7.9,5.9 10.5,6.8 10.7,9.2 9.2,10.8 7.7,11.2 1.6,11.2",
}

def strokes(ch):
    for chain in LETTERS[ch].split(";"):
        points=[tuple(map(float,t.split(","))) for t in chain.split()]
        yield from zip(points,points[1:])

def glyph(ch):
    """Filled 2D polygons in [0,1]. Stair risers actually split these shapes."""
    if ch=="♥":
        def pt(a):
            return (.5+.029*16*math.sin(a)**3,
                    .56+.032*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)))
        for i in range(72):
            yield [(.5,.49),pt(math.tau*(i+1)/72),pt(math.tau*i/72)]
        return
    radius=.055 if ch.isascii() else .039
    for (x,y),(a,b) in strokes(ch):
        x,y,a,b=x/12,1-y/12,a/12,1-b/12
        dist=math.hypot(a-x,b-y)
        dx,dy=radius*(a-x)/dist,radius*(b-y)/dist
        yield [(x-dx-dy,y-dy+dx),(x-dx+dy,y-dy-dx),
               (a+dx+dy,b+dy-dx),(a+dx-dy,b+dy+dx)]

def clip_y(points,z,m):
    result=[]
    for a,b in zip(points,points[1:]+points[:1]):
        ia=m*(a[1]-z)>=0
        ib=m*(b[1]-z)>=0
        if ia:result.append(a)
        if ia!=ib:
            t=(z-a[1])/(b[1]-a[1])
            result.append((a[0]+t*(b[0]-a[0]),z))
    return result

def paint(g,word,top,step,n,base,width,height,spacing):
    for idx,letter in enumerate(word):
        x=spacing*(idx-(len(word)-1)/2)
        for poly in glyph(letter):
            pts=[(x+width*(u-.5),base+height*v) for u,v in poly]
            for j in range(n):
                clipped=clip_y(clip_y(pts,j*step+.001,1),(j+1)*step-.003,-1)
                if len(clipped)<3:continue
                area=sum(a*d-b*c for (a,b),(c,d) in zip(clipped,clipped[1:]+clipped[:1]))
                if abs(area)<1e-7:continue
                if area<0:clipped.reverse()
                y=-g.y-(top-j*.33)-.014
                g.surf("台阶彩绘 "+word,"red",[(u,y,v) for u,v in clipped])

def library(g):
    """6664910 and 6664911: two distinct flights, deep reveals, bowed upper floor."""
    x,y,h=g.x,g.y,g.h
    B=g.box
    # Real depth rather than drawing windows on top of a flat reflection.
    wing=x*.55
    cut=x-wing
    floor=(h-1.2)/4
    pitch=wing/8
    def front(label,k,u,d,z,w,t,l):
        B(label,k,u,-y-d,z,w,t,l)
    def behind(label,k,x0,d,z,w,t,l):
        B(label,k,x0,y+d,z,w,t,l)
    # Replace only the material slots of the mass, not vertices or site transform.
    g.root.data.materials[0]=g.mat["ivory"]
    g.root.data.materials[1]=g.mat["tread"]
    for s in (-1,1):
        cx=s*(x+cut)/2
        front("翼墙石板底色","ivory",cx,.09,h/2,wing,.17,h)
        for row in range(4):
            z=.41+floor*(row+.5)
            for i in range(8):
                a=s*(cut+(i+.5)*pitch)
                w=pitch*.58;v=floor*.61
                front("翼墙暗窗洞","night",a,.182,z,w+.22,.046,v+.18)
                front("侧翼玻璃","g"+str((row+i)%3),a,.227,z,w,.055,v)
                front("翼窗中挺","frame",a,.27,z-v*.13,.048,.048,v*.74)
                front("翼窗亮子","frame",a,.27,z+v*.24,w,.052,.052)
                for j in (-1,1):
                    # Solid pieces above and below each opening form a reveal.
                    front("翼墙石材凹窗","ivory",a,.41,z+j*(v+floor)*.25,pitch-.015,
                          .46,(floor-v)/2-.01)
                    front("翼墙石材凹窗","ivory",a+j*(w+pitch)*.25,.41,z,(pitch-w)/2-.016,.46,v+.016)
                    front("翼窗内口收边","frame",a+j*(w/2-.019),.265,z,.052,.076,v)
                front("挑出石窗台","tread",a,.61,z-v/2,w+.04,.32,.088)
                front("窗顶反折檐","ivory",a,.695,z+v/2,w+.04,.29,.086)
                if i%2 and i<7:
                    front("每双开间的凹缝","tread",a+s*pitch/2,.676,z,.077,.094,floor-.02)
            # End walls have a restrained, explicitly idealised continuation.
            for j in range(14):
                yy=(j-6.5)*(2*y-1.28)/14
                B("侧墙窗洞","frame",s*(x+.042),yy,z,.108,1.94,2.11)
                B("侧墙蓝灰窗","g"+str((j+row*3)%3),s*(x+.115),yy,z,.056,1.79,1.97)
                B("侧墙铝梃","steel",s*(x+.18),yy,z,.056,.054,1.96)
                B("侧墙窗台","ivory",s*(x+.21),yy,z-1.08,.47,2.29,.15)
            for j in range(10):
                a=s*(.5+j)*(x-1.25)/10
                behind("背侧示意暗框","frame",a,.06,z,1.8,.14,2.0)
                behind("背侧示意玻璃","g1",a,.145,z,1.68,.072,1.92)
                behind("背侧示意窗台","ivory",a,.23,z-1.04,2.11,.49,.14)
        front("侧翼檐口","ivory",cx,.45,h-.39,wing,.94,.78)
        front("翼墙护脚","brown",cx,.42,.25,wing,1,.5)
        front("门廊内转面","ivory",s*(cut+.24),.9,h/2,.5,1.83,h)
        front("翼墙石缝","tread",cx,.65,h-.74,wing,.035,.021)
        for i in range(8):
            front("女儿墙分板","tread",s*(cut+pitch*i),.923,h-.39,.019,.03,.71)
    # A dark ground entrance, two upper glazed levels and a bowed fourth floor.
    sill=3.02
    upper=h-4.3
    n=24;bay=2*cut/n
    for i in range(n):
        u=-cut+(i+.5)*bay
        for j,(lo,hi) in enumerate(((sill,5.50),(5.50,6.71),(6.71,7.88),(7.88,9.29),(9.29,upper))):
            key=("g5" if j==0 else ("g4" if (i+3*j)%13==5 else "g"+str((i//2+j+2)%3)))
            front("门厅深色玻璃" if j==0 else "中厅镀膜分片",key,u,.6,(lo+hi)/2,bay-.02,.105,hi-lo-.012)
            if j>0 and (i+j*4)%15==4:
                # Top-hung opening light seen at the higher panorama.
                top=(u,-y-.72,hi-.07); low=(u,-y-.99,lo+.18)
                w=bay*.46
                verts=[(low[0]-w,low[1],low[2]),(low[0]+w,low[1],low[2]),
                       (top[0]+w,top[1],top[2]),(top[0]-w,top[1],top[2])]
                g.surf("外翻上悬扇","g3",verts)
                for a,b in zip(verts,verts[1:]+verts[:1]):g.beam("悬扇包边","frame",a,b,.047,.044)
        front("中厅铝竖梃","frame",u-bay/2,.706,(sill+upper)/2,.053,.142,upper-sill)
    for zz in (5.45,6.71,7.88,9.29,upper):
        front("横向压条","steel",0,.696,zz,2*cut,.105,.059)
    front("红棕花岗岩腰梁","brown",0,1.04,5.49,2*cut,.89,.43)
    for s in (-1,1):
        front("三层通柱","brown",s*4.95,1.08,(sill+upper)/2,.77,.89,upper-sill)
        front("二层短柱","brown",s*10.06,1.06,(sill+7.94)/2,.72,.86,7.94-sill)
        front("下部门框","basalt",s*3.05,1.26,4.13,.23,1.19,2.27)
    front("雨棚底板","ivory",0,1.33,5.2,6.02,1.44,.18)
    for i in range(4):
        cx=(i-1.5)*1.44
        front("门厅扇","g5",cx,1.15,4.075,1.39,.081,2.09)
        front("门框立料","steel",cx-.711,1.21,4.075,.055,.086,2.13)
        off=.47 if i%2==0 else -.47
        front("门把手","steel",cx+off,1.318,4.04,.048,.094,.66)
    def bow(u):return 1.79+2.49*(1-(u/cut)**2)
    for i in range(n):
        x0=-cut+i*bay;x1=x0+bay
        d0=bow(x0);d1=bow(x1)
        a=(x0,-y-d0);b=(x1,-y-d1)
        for key,mat,lo,hi in (("弧形下檐","ivory",upper,upper+.78),
                          ("弓窗","g"+str(1+(i//3)%2),upper+.78,h-1.05),
                          ("馆名字墙","ivory",h-1.05,h+.12)):
            g.surf(key,mat,[(*a,lo),(*b,lo),(*b,hi),(*a,hi)])
            if mat=="ivory":
                g.beam("弧面石缝","tread",(*a,lo),(*a,hi),.018,.021)
            else:
                g.beam("弓窗竖向收边","steel",(*a,lo),(*a,hi),.079,.079)
                g.beam("弓窗分格","frame",(*a,hi-.67),(*b,hi-.67),.088,.068)
        g.surf("弓檐收底","ivory",[(x0,-y,upper),(x1,-y,upper),(*b,upper),(*a,upper)])
        g.surf("弓檐顶板","tread",[(*a,h+.12),(*b,h+.12),(x1,-y,h+.12),(x0,-y,h+.12)])
    for ix,char in enumerate("图书馆"):
        xc=(ix-1)*5.55
        for (u,v),(p,q) in strokes(char):
            def letter_pos(a,b):
                x1=xc+(a-6)*.089
                return x1,-y-bow(x1)-.105,h-.49+(6-b)*.082
            g.tube("图书馆金属字","gold",letter_pos(u,v),letter_pos(p,q),.051,n=8)
    # Each stair nosing, riser, parapet and inscription is mesh geometry.
    lower=18;rise=.12;platform=rise*lower
    width=cut*2-.45
    front("入口前二级平台","tread",0,1.07,sill/2,width,2.13,sill)
    front("一层平台","tread",0,5.25,platform/2,width+6,10.5,platform)
    for i in range(8):
        ht=sill-(i+1)*(sill-platform)/9
        front("门厅短阶","ivory",0,2.12+.34*(i+.5),ht/2,width,.34,ht)
        front("短阶压口","tread",0,2.12+.34*(i+1),ht-.012,width,.032,.026)
    outer=10.5+.33*lower
    for j in range(lower):
        ht=(j+1)*rise
        d=outer-.33*j
        front("下段宽阶","ocher",0,d-.165,ht/2,width,.33,ht)
        front("踏步防滑条","tread",0,d-.014,ht+.005,width,.035,.014)
        for s in (-1,1):
            front("周年阶面边纹","red",s*(width/2-.42-.215*j),d+.005,ht-.061,.62,.01,.116)
    paint(g,"I♥CUGB",outer,rise,lower,.067,2.16,.86,2.58)
    paint(g,"我爱你北地",outer,rise,lower,1.21,1.88,.83,2.22)
    for s in (-1,1):
        u=s*(width/2+.24)
        front("大阶翼墙","brown",s*(width/2+1.45),5.32,1.32,2.94,10.6,2.64)
        front("石栏压顶","ivory",s*(width/2+1.45),5.32,2.69,3,10.6,.11)
        front("近门短栏","brown",u,3.56,2.86,.35,3.37,1.4)
        # Solid ramped granite wall, with stainless tubular rail and stanchions.
        yz=[(-y-outer,0),(-y-10.5,0),(-y-10.5,platform+.63),(-y-outer,.63)]
        g.surf("大阶石栏","brown",[(u+k,j,z) for k in (-.21,.21) for j,z in yz],
               [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        g.tube("阶梯金属扶手","steel",(u,-y-outer,1.01),(u,-y-10.5,platform+1.01),.049,n=12)
        for j in range(5):
            a=j/4
            y0=-y-outer+(outer-10.5)*a;z=.62+platform*a
            g.tube("栏杆立柱","steel",(u,y0,z),(u,y0,z+.40),.031)
        for off in (6.4,11.3):
            # Idealised potted cycads visible beside the glazed vestibule.
            a=off*s;b=-y-1.53
            g.tube("花盆","clay",(a,b,sill),(a,b,sill+.41),.26,.36,18)
            g.tube("苏铁芯","brown",(a,b,sill+.39),(a,b,sill+.67),.12,.07,9)
            for j in range(18):
                ang=j*2.399
                q=(math.cos(ang),math.sin(ang))
                r=.59+.19*math.cos(2*j)
                z=sill+.79+.21*math.sin(j*7.3)
                mid=(a+q[0]*r*.53,b+q[1]*r*.53,z+.17)
                g.surf("苏铁羽叶","palm",[(a,b,sill+.55),(mid[0]+q[1]*.08,mid[1]-q[0]*.08,z+.12),
                       mid,(mid[0]-q[1]*.08,mid[1]+q[0]*.08,z+.12),(a+r*q[0],b+r*q[1],z)],
                       [(0,1,2),(0,2,3),(1,4,2),(2,4,3)])


def gym(g):
    """6664803, 6664806, 6664807, 10221974 + school's ground-level photograph.

    Catalogue north bearings place the glass on the east and dark entrance
    on the north (6664806: -43.9-53.6 ≈ -98°; 6664807: -27.9-147.15 ≈ -175°).
    The unseen roof and south/west returns are silhouettes, not a survey.
    """
    x,y,h=g.x,g.y,g.h
    B=g.box
    g.root.data.materials[0]=g.mat["silver"]
    g.root.data.materials[1]=g.mat["silver"]
    g.col["朝向依据"]="校方全景点跳转方位减 north：6664806 看体育馆约向西，6664807 约向南。彩阶在东侧转角示意安放。"
    g.col["场馆资料"]="https://tyg.cugb.edu.cn/cggk/cgjj/"
    # The original mass ends at the old spring line. Keep its measured plan.
    # Fit one rolled silver edge to the sloping east wall instead of leaving
    # an unrelated east/west generic half-cylinder above the new facade.
    eave=h-min(h*.34,5.4)+.13
    out=x+1.58
    def fx(z):return x+.10+(out-x-.10)*z/eave
    path=[(-x,eave+.54),(-x+5.5,eave+1.46),(-x+14,eave+2.02),
          (-x+29,eave+2.41),(-x+49,eave+2.17),(-x+70,eave+2.4),
          (x-39,eave+3.2),(x-27,h-.28),(x-17,h),(x-10,h-.12)]
    path += [(out-5+5*math.cos(a*math.pi/40),eave+4.36*math.sin(a*math.pi/40))
             for a in range(20,-1,-1)]
    for i,((a,z),(b,w)) in enumerate(zip(path,path[1:])):
        # Each cap is split in strips so all top normals point outward.
        g.surf("银灰卷檐与屋面","silver",[(a,-y,z),(b,-y,w),(b,y,w),(a,y,z)])
        for s in (1,-1):
            f=[(a,s*y,eave-.22),(b,s*y,eave-.22),(b,s*y,w),(a,s*y,z)]
            g.surf("拱顶山墙板","silver",f if s==-1 else list(reversed(f)))
        if i>8:
            g.beam("横向压型金属檐板","edge",(b,-y,w+.025),(b,y,w+.025),.068,.052)
        else:
            additions=max(1,round((b-a)/1.18))
            for j in range(additions):
                xx=a+(b-a)*j/additions;zz=z+(w-z)*j/additions
                g.beam("屋面立缝","edge",(xx,-y,zz+.017),(xx,y,zz+.017),.045,.039)
    # Cap west edge without encroaching across the B023 cut plane.
    B("屋面西端封檐","silver",-x+.02,0,eave+.19,.071,y*2,.72)
    for s in (-1,1):
        # 6664805 shows paired vertical grilles in the gable. Panel seams
        # follow the crown; no grid line extends past the metal envelope.
        for row in range(1,22):
            z=row*.68
            for (a,za),(b,zb) in zip(path,path[1:]):
                if z>=max(za,zb):continue
                lo,hi=a,b
                if za<z:lo=a+(b-a)*(z-za)/(zb-za)
                if zb<z:hi=a+(b-a)*(z-za)/(zb-za)
                if z<eave:hi=min(hi,fx(z))
                if hi-lo>.009:
                    B("山墙水平分板","frame",(lo+hi)*.5,s*(y+.006),z,hi-lo,.019,.018)
        # Fill between rectangular footprint and the outward-splayed edge.
        geom=[(x,s*y,0),(fx(0),s*y,0),(out,s*y,eave),(x,s*y,eave)]
        g.surf("斜肋端板","silver",geom if s==-1 else list(reversed(geom)))
    for j in range(2):
        xc=x-2.58-2.99*j
        for k in range(3):
            z=7.82+.68*k
            B("东北山墙 · 成组方形通风口","frame",xc,y+.04,z,.88,.071,.57)
            for n in range(6):
                B("通风口细百叶","steel",xc,y+.09,z+(n-2.5)*.086,.82,.021,.024)

    # The low glass entrance sits behind point-supported, raked panes.
    # The bigger panels reflect a different part of the sky on each row.
    count=7;bay=2*y/count
    for j in range(count+1):
        yc=-y+j*bay
        g.beam("东向斜肋","edge",(fx(0)+.041,yc,.03),(out+.041,yc,eave),.465,.40)
        for zi in range(1,7):
            z=zi*1.40
            B("铝肋环缝","silver",fx(z)+.243,yc,z,.023,.46,.036)
        for (a,z),(b,w) in zip(path,path[1:]):
            if a>=x-10:
                g.beam("弧形屋面包边","edge",(a+.045,yc,z+.069),(b+.045,yc,w+.069),.465,.17)
            else:
                g.beam("跨屋面收边","edge",(a,yc,z+.041),(b,yc,w+.041),.136,.075)
    lo,hi=3.18,eave-.20
    for j in range(count):
        a=-y+j*bay;mid=a+bay*.5
        B("反光玻璃背部暗衬","night",x+.034,mid,(hi+lo)*.5,.07,bay,hi-lo+.38)
        # Keep the small south-east return clear of the coloured flight.
        gap=3.06 if j==0 else .0
        B("首层玻璃带","g5",x+.08,mid+gap*.5,1.52,.12,bay-gap,3.015)
        B("首层遮檐","basalt",x+.326,mid,2.95,.67,bay,.47)
        B("首层遮檐亮边","edge",x+.68,mid,2.74,.083,bay,.063)
        for q in range(1,6):
            f=a+q*bay/6
            if f<a+gap:continue
            B("东厅首层分格","frame",x+.181,f,1.52,.094,.069,2.93)
        if j in (2,3,4):
            B("东厅踏步","tread",x+.79,mid,.075,1.49,5.49,.15)
            B("东厅踏步","ivory",x+.61,mid,.21,1.14,5.49,.12)
            B("双开门上框","steel",x+.249,mid,2.50,.21,4.83,.113)
            for k in range(5):
                B("东厅门框","steel",x+.249,mid+(k-2)*1.18,1.40,.21,.082,2.28)
            for k in (-1,1):
                B("东厅玻璃扇","g3",x+.20,mid+1.18*k,1.38,.057,2.28,2.1)
                for offset in (-.106,.106):
                    yy=mid+1.18*k+offset
                    g.tube("东厅门拉手","edge",(x+.40,yy,1.10),(x+.40,yy,1.78),.018)
        for k in range(5):
            v0=a+bay*k/5;v1=v0+bay/5
            g.beam("斜向暗梃","frame",(fx(lo),v0,lo),(fx(hi),v0,hi),.045,.096)
            for row in range(4):
                b0=lo+(hi-lo)*row/4;b1=lo+(hi-lo)*(row+1)/4
                key=["g3","g0","g1","g2"][row]
                if (k+2*j)%4==1:key=["g0","g1","g2","g2"][row]
                g.surf("倾斜点支玻璃",key,[(fx(z)+.011,t,z) for t,z in [
                        (v0+.011,b0+.01),(v1-.011,b0+.01),(v1-.011,b1-.01),(v0+.011,b1-.01)]])
                if k and row:
                    for du in (-.074,.074):
                        for dz in (-.074,.074):
                            c=fx(b0+dz)
                            g.tube("点支幕墙不锈钢驳接头","steel",
                                   (c+.01,v0+du,b0+dz),(c+.046,v0+du,b0+dz),.024,n=6)
        for row in range(5):
            z=lo+(hi-lo)*row/4
            B("玻璃水平压缝","frame",fx(z),mid,z,.064,bay,.041)
    # A raised entrance and inclined hand rails return around the NE corner.
    xc=x-10.21
    d=2.35;rise=3.38
    B("东北悬挑雨棚","edge",xc,y+1.33,7.89,5.11,2.76,.49)
    B("东北侧厅落地窗","g5",xc,y+.12,5.39,4.59,.20,4.51)
    B("东北侧厅平台","tread",xc,y+d/2,rise/2,4.76,d,rise)
    for sign in (-1,1):
        B("东北侧厅门框","edge",xc+2.22*sign,y+1.29,5.47,.45,2.61,4.65)
        B("东北侧厅门扇","g1",xc+.73*sign,y+.32,4.53,1.39,.19,2.19)
        B("东北侧厅门框","steel",xc+.73*sign,y+.42,5.6,1.50,.15,.1)
        B("东北侧厅门框","steel",xc+1.46*sign,y+.42,4.48,.09,.15,2.24)
    B("东北侧厅门框","steel",xc,y+.42,4.48,.09,.15,2.24)
    count=21
    for i in range(count):
        ht=rise*(1-i/count)
        B("东北出入口直梯","tread",xc,y+d+.275*(i+.5),ht/2,4.49,.275,ht)
        B("直梯踏步收边","edge",xc,y+d+.275*(i+1),ht-.019,4.49,.032,.037)
    for k in (-1,0,1):
        xa=xc+2.12*k
        g.tube("东北梯扶手","steel",(xa,y+d,rise+.90),(xa,y+d+count*.275,.90),.049,n=12)
        for q in range(8):
            z=rise*(1-q/7);yy=y+d+count*.275*q/7
            g.tube("东北梯金属立柱","steel",(xa,yy,z),(xa,yy,z+.9),.031)
        if k:
            v=[(y+d,0),(y+d+count*.275,0),(y+d+count*.275,.68),(y+d,rise+.68)]
            g.surf("东北梯混凝土石栏","silver",[(xa+t,b,z) for t in (-.11,.11) for b,z in v],
                   [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # North ribbon glazing, dark stone entrance, metal sunshade: station 6664807.
    for j in range(5):
        xx=x-15.88-5.01*j
        B("北向大玻璃","g1",xx,y+.22,7.02,4.92,.24,6.71)
        B("北门外框银肋","edge",xx-2.45,y+.326,7.10,.205,.41,6.98)
        for q in range(3):
            B("北面幕墙分格","frame",xx+(q-1)*1.42,y+.374,7.02,.042,.11,6.71)
        for q in range(4):
            B("北面幕墙分格","frame",xx,y+.374,4.85+q*1.41,4.8,.11,.041)
    for j in range(7):
        xx=x-15.54-j*3.49
        B("北侧高窗","g5",xx,y+.106,2.43,2.91,.20,.75)
        B("北侧高窗分隔","silver",xx,y+.232,2.43,.098,.09,.78)
    cx=13.2
    B("北厅深色花岗岩基座","basalt",cx+7.0,y+.678,3.89,32.44,1.42,.76)
    for s in (-1,1):
        B("北厅石材外框","basalt",cx+s*7.86,y+.708,2.0,6.11,1.49,4.05)
        B("门廊柱础","tread",cx+s*7.86,y+.733,.13,6.30,1.56,.25)
    B("北厅暗底","night",cx,y+.092,1.82,10.03,.13,3.59)
    B("北厅台阶","ivory",cx,y+1.26,.077,10.09,2.53,.154)
    B("北厅台阶","tread",cx,y+1.10,.229,10.09,2.23,.152)
    B("北厅玻璃门上框","steel",cx,y+.48,2.83,5.99,.14,.14)
    for i in range(7):
        B("北厅玻璃门框","steel",cx+i-3,y+.48,1.54,.087,.18,2.49)
        if i<6:
            B("北厅门扇玻璃","g5",cx+i-2.5,y+.365,1.54,.931,.08,2.47)
            B("北厅门拉手","steel",cx+i-2.5+(-1)**i*.34,y+.63,1.49,.044,.07,.78)
    # Light relief on the less photographed central and west returns.
    for j in range(6):
        xx=17.7-6.47*j
        B("北侧挑檐立撑","edge",xx,y+1.45,7.59,.42,.46,7.45)
        for z in (5.42,8.53):
            B("北厅狭长窗","g1",xx-3.24,y+.075,z,5.19,.108,.61)
            for off in (-1.74,-.62,1.26):
                B("狭长窗铝框","edge",xx-3.24+off,y+.17,z,.083,.143,.66)
    B("北侧挑檐横梁","edge",.3,y+1.46,11.35,39.1,.4,.41)
    for j in range(183):
        B("北厅遮阳百叶","silver",19.81-.213*j,y+.70,11.30,.064,1.56,.138)
    for j in range(10):
        xx=-x+2.9+j*4.12
        for z in (2.0,5.45,8.54):
            B("北翼窗带","g1",xx,y+.104,z,2.82,.16,1.50)
            B("北翼铝梃","edge",xx,y+.237,z,.100,.14,1.59)
            B("北翼窗台","edge",xx,y+.13,z-.83,3.06,.55,.14)
    for j in range(22):
        xx=-x+3.42+j*(x*2-7)/21
        for z in (2.53,6.68):
            B("南翼窗带 · 示意","g3",xx,-y-.065,z,3.77,.11,1.31)
            B("南翼铝梃 · 示意","edge",xx,-y-.158,z,.077,.11,1.42)
    # 10221974 shows a flight with a blue-to-warm gradient, not proof of
    # exact handrail counts or a measured room alignment.
    cy=-y+1.54
    for j,co in enumerate(("3babae","67b8cc","7ab8cd","96c9da","bed6de",
                           "e5dfbd","d3bc95","87bdca","e6acba","bd9ed1",
                           "9faee2","66c9c2","a4cd83","e9cf82","e1c4c7")):
        mat=bpy.data.materials.new("体育馆 · 彩阶 "+str(j))
        mat.diffuse_color=rgb(co);mat.use_nodes=True
        mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=rgb(co)
        g.mat["step"+str(j)]=mat
    B("彩阶平台","silver",x+.91,cy,1.81,1.82,2.91,3.62)
    B("彩阶背板","edge",x+.392,cy,4.75,.59,3.15,2.26)
    B("彩阶上层入口","g5",x+.739,cy,4.71,.12,1.95,2.14)
    tread=.224  # keep the estimated stair toe east of the wall, clear of w658100016
    for j in range(23):
        ht=3.61*(23-j)/23
        xx=x+1.82+tread*j
        B("东南彩阶","tread",xx+tread/2,cy,ht/2,tread,2.56,ht)
        if j<21:
            B("彩阶色带","step"+str(int((20-j)*14/20)),xx+tread+.006,cy,ht-.081,.017,2.43,.148)
    for sign in (-1,1):
        yy=cy+sign*1.27
        g.tube("东南彩阶扶手","steel",(x+1.82,yy,4.53),(x+1.82+tread*23,yy,.92),.05,n=12)
        for j in range(24):
            t=j/23
            g.tube("东南彩阶立杆","steel",(x+1.82+tread*j,yy,3.61*(1-t)),
                   (x+1.82+tread*j,yy,3.61*(1-t)+.92),.029)


def apply_facades(scene,data):
    """Install in an unmodified outdoor stage. Separately authored interiors are untouched."""
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    title="08 · 按公开全景拟合的立面"
    if any(c.name==title for c in parent.children):
        raise ValueError("This scene already has the panorama facade stage; start from its input.")
    group=collection(title,parent)
    group["影像依据"]=SOURCE
    group["重建范围"]="局部立面观察与估测。没有在模型内嵌入全景图片或图像纹理。"
    mats=palette()
    result={}
    for code,builder in (("B016",library),("B005",gym)):
        block=Block(scene,data,group,mats,code)
        builder(block)
        result[code]=block.finish()
    bpy.context.view_layer.update()
    return result
