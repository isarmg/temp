"""Two public, low-rise canteens west of Xue 17. Pure native geometry.
Run standalone on the v15 master or call apply_canteens() during the full build.
The four OSM anchors per root are not modified. All offsets are visual fits.
"""
import argparse
import copy
import gzip
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent)]
from build_blender import collection
from build_east_gate import Batches, noise_mat, pavement, rgb
from facade_landmarks import Block

PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
LOCATOR = "https://www.cugb.edu.cn/hqfw.jhtml"
PLAN = "https://www.cugb.edu.cn/u/cms/www/202010/210931208fyu.jpg"
# Corners in front-left, front-right, back-right, back-left order as seen
# from the short public end of each hall. Local +y goes inside the building.
SITES = {
    "B022": ("w299166891",(3,2,1,0),"教工餐厅","097:6664821/l,b · 094:6664824/f,l · 095:6664823/l",
             "南山墙双坡与双翼、玻璃出口及左右短坡；东长墙另有经草坪的入口。西面、北面与屋脊进深估设。"),
    "B027": ("w361378572",(1,0,3,2),"清真餐厅","095:6664823/f,l · 094:6664824/f",
             "东端灰百叶山墙、偏轴深色门、小雨篷和低砖附翼。退距与附翼范围估设，其余面简化。")
}
VIEWS = {
    "staff-south": ("教工餐厅 · 南面出口", (23.15,233.35,2.06), (23.12,246.6,2.73), 22),
    "staff-east": ("教工餐厅 · 草坪夹道入口", (42.55,262.67,1.88), (29.48,262.23,2.37), 21),
    "canteen-east": ("清真餐厅 · 东山墙与附翼", (42.8,284.4,2.07), (29.5,289.95,2.51), 23),
}
UP = Vector((0,0,1))


def materials():
    m = {}
    for k,label,a,b,r,metal in [
        ("terracotta","红砖","8c4936","be6d49",.81,0),
        ("carbon","底槽","232421","3a3b3d",.68,.04),
        ("light","浅色分缝板","bab7a5","e0dcc9",.67,.03),
        ("soffit","檐板","b1b4ae","dddace",.53,.09),
        ("steel","银灰铝","8d969a","c2c6c4",.42,.36),
        ("louvre","水平百叶","736f66","b7aea0",.48,.33),
        ("sash","深色窗框","262d30","444444",.35,.29),
        ("alum","铝门扇","636667","9aa2a5",.32,.51),
        ("glass","冷灰玻璃","1f323e","495758",.18,.42),
        ("shade","纱帘玻璃","646e68","9a9c88",.29,.14),
        ("sky","蓝绿贴膜","16aabb","67d4db",.50,0),
        ("stripe","警示蓝带","0c5783","1874ad",.56,0),
        ("ink","标识白","eeebe3","ffffff",.55,0),
        ("roof","橘红坡面","9b4831","d77a58",.74,.04),
        ("lip","红瓦搭接","93452c","c96745",.77,0),
        ("stone","浅灰花岗石","a19b8d","dbd3c4",.78,0),
        ("ramp","防滑坡板","6a6a61","aaa598",.71,.05),
        ("wood","木色廊架","672f23","a76141",.70,0),
        ("grass","林下草","456129","81a146",.92,0),
        ("bark","分枝树皮","4a3a2e","716149",.86,0),
        ("leaf0","背阴叶","24492a","507036",.81,0),
        ("leaf1","林冠叶","37642b","73923d",.82,0),
        ("leaf2","新叶","6b8a39","9ab441",.83,0),
    ]:
        m[k]=noise_mat("双餐厅 · "+label,a,b,r,6,134,.003,metal)
    # Vertically coursed brick on both orthogonal wall families. Working in
    # metres avoids a UV texture dependency; projection also follows the skew.
    mat=m["terracotta"]; n=mat.node_tree.nodes; e=mat.node_tree.links
    pos=next(o for o in n if o.type=="NEW_GEOMETRY").outputs["Position"]
    br=n.new("ShaderNodeTexBrick")
    for key,value in {"Scale":1.,"Brick Width":.248,"Row Height":.073,
                      "Mortar Size":.0035,"Mortar Smooth":.003,
                      "Color1":rgb("ae644b"),"Color2":rgb("904833"),
                      "Mortar":rgb("c49073")}.items():
        br.inputs[key].default_value=value
    dot=n.new("ShaderNodeVectorMath");dot.operation="DOT_PRODUCT"
    dot.inputs[1].default_value=(1,1,0); e.new(pos,dot.inputs[0])
    sep=n.new("ShaderNodeSeparateXYZ");e.new(pos,sep.inputs[0])
    comb=n.new("ShaderNodeCombineXYZ");e.new(dot.outputs["Value"],comb.inputs["X"])
    e.new(sep.outputs["Z"],comb.inputs["Y"]);e.new(comb.outputs[0],br.inputs["Vector"])
    mix=n.new("ShaderNodeMixRGB");mix.inputs[0].default_value=.82
    e.new(next(o for o in n if o.type=="VALTORGB").outputs[0],mix.inputs[1])
    e.new(br.outputs["Color"],mix.inputs[2])
    p=n.get("Principled BSDF");e.new(mix.outputs[0],p.inputs["Base Color"])
    bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.003
    bump.inputs["Strength"].default_value=.48
    e.new(br.outputs["Fac"],bump.inputs["Height"])
    e.new(next(o for o in n if o!=bump and o.type=="BUMP").outputs[0],bump.inputs["Normal"])
    e.new(bump.outputs[0],p.inputs["Normal"])
    m["pave"]=pavement("双餐厅 · 毛面石板")
    return m


class Hall(Block):
    def __init__(self,scene,parent,data,m,code):
        osm,order,title,refs,note=SITES[code]
        rec,=[b for b in data["buildings"] if b.get("archive_code")==code]
        self.root,=[o for o in scene.objects if o.get("档案编号")==code]
        assert self.root["地图ID"]==rec["key"]==osm and rec["campus"]
        assert not self.root.get("餐厅校对"),"Apply once to the v15 master or the raw build."
        self.old,=[o for o in self.root.children if o.name.endswith(" · 示意门窗")]
        self.id=code
        self.col=collection(code+" · "+title+" | 临街外部",parent)
        self.col["全景图集"]=PANO
        self.col["参考站号及立方体面"]=refs
        self.col["校方位置说明"]=LOCATOR
        self.col["校方旧图"]=PLAN
        self.col["精度说明"]=note+" 所有尺寸为目视拟合；不复原内部或未读小字。"
        self.root["餐厅校对"]=refs
        self.root["全景别名"]=title
        self.root["立面校对边界"]=self.col["精度说明"]
        self.mat=m;self.b=Batches(self.col)
        self.a,self.r,self.rb,self.ab=(Vector((*rec["polygon"][0][i],.066)) for i in order)
        self.w=(self.r-self.a).length
        self.length=((self.rb-self.r).length+(self.ab-self.a).length)*.5
        self.c=(self.a+self.r)*.5
        self.u=(self.r-self.a).normalized()
        self.v=UP.cross(self.u)
        self.rot=math.atan2(self.u.y,self.u.x)
        assert (self.rb-self.r).dot(self.v)>0 and abs(self.w-17)<1

    def at(self,x,d):
        """Interpolated footprint control; works with either building orientation."""
        return self.a.lerp(self.ab,d/self.length).lerp(
            self.r.lerp(self.rb,d/self.length),.5+x/self.w)

    def facade(self,x,start,end):
        """Local frame on a right-hand strip, +x toward the rear, +y inward."""
        f=copy.copy(self)
        a=self.at(x,start); b=self.at(x,end)
        f.c=(a+b)*.5;f.w=(b-a).length
        f.u=(b-a).normalized();f.v=UP.cross(f.u)
        f.rot=math.atan2(f.u.y,f.u.x)
        return f

    def slab(self,tag,k,xy,z0,z1):
        ring=[self.at(*p) for p in xy]
        n=len(ring)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces+=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        self.b.surf(self.id+" · "+tag,self.mat[k],
                    [tuple(p+UP*z) for z in (z0,z1) for p in ring],faces)

    def strip(self,tag,k,x0,x1,y0,y1,z0,z1):
        self.slab(tag,k,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)

    def finish(self):
        # Mask only the old 7 m mass, never alter or delete the original anchors.
        self.old.hide_render=self.old.hide_viewport=True
        vg=self.root.vertex_groups.new(name="原餐厅轮廓（可恢复）")
        vg.add(list(range(len(self.root.data.vertices))),1.,"REPLACE")
        mask=self.root.modifiers.new("隐藏原餐厅粗模","MASK")
        mask.vertex_group=vg.name;mask.invert_vertex_group=True
        return super().finish()


def parapet(g,tag,x0,x1,y0,y1,h):
    g.strip(tag+" · 平檐垫层","carbon",x0-.26,x1+.26,y0-.27,y1+.18,h-.24,h-.17)
    g.strip(tag+" · 平檐银边","steel",x0-.27,x1+.27,y0-.28,y1+.19,h-.18,h+.10)
    g.strip(tag+" · 平顶","ramp",x0-.10,x1+.10,y0-.12,y1+.05,h+.09,h+.115)
    for j in range(1,round(x1-x0)):
        x=x0+j*(x1-x0)/round(x1-x0)
        g.strip(tag+" · 檐板缝","carbon",x-.006,x+.006,y0-.285,y0-.276,h-.18,h+.10)


def gable(g,tag,x0,x1,start,eave,peak,style,end_override=None,rear_details=True):
    """Two roof slopes; clerestory fins taper to real triangular end profiles."""
    mid=(x0+x1)/2; end=g.length if end_override is None else end_override
    for d,flip in (((start,False),(end,True)) if rear_details else ((start,False),)):
        tr=[tuple(g.at(x,d)+UP*z) for x,z in ((x0,eave-.11),(x1,eave-.11),(mid,peak))]
        g.b.surf(g.id+" · "+tag+"山面",g.mat["carbon"],tr,[(2,1,0) if flip else (0,1,2)])
    for i in range(int((peak-eave)/.077)):
        z=eave+i*.077; w=(x1-x0)*(peak-z)/(peak-eave)
        g.strip(tag+" · 山面逐层百叶",style,mid-w/2,mid+w/2,start-.126,start-.004,z-.025,z+.036)
    for x in (x0,x1):
        # Solid edge, tile laps, overhang and folded silver fascia.
        side=1 if x>mid else -1
        toe=x+.26*side; heel=eave-.26*(peak-eave)/abs(x-mid)
        ridge=(mid,peak); lip=(toe,heel)
        p,q=(ridge,lip) if side==1 else (lip,ridge)
        d0,d1=start-.42,end+.14
        pt=[(p[0],d0,p[1]),(q[0],d0,q[1]),(q[0],d1,q[1]),(p[0],d1,p[1])]
        g.b.surf(g.id+" · "+tag+"坡瓦",g.mat["roof"],
                 [tuple(g.at(x,d)+UP*z) for x,d,z in pt],[(0,1,2,3)])
        for j in range(1,round(abs(x-mid)/.23)):
            t=j/round(abs(x-mid)/.23)
            a=mid+(toe-mid)*t; z=peak+(heel-peak)*t
            g.strip(tag+" · 瓦垄","lip",a-.025,a+.025,d0,d1,z-.018,z+.024)
        g.strip(tag+" · 檐底","steel",toe-.05,toe+.05,d0,d1,heel-.16,heel+.016)
        for d in ((d0,d1) if rear_details else (d0,)):
            a,b=(g.at(xx,d)+UP*(zz-.102) for xx,zz in (p,q))
            g.b.between(g.id+" · "+tag+"封檐阴线",g.mat["carbon"],a,b,.08,.08)
            g.beam(tag+" · 山墙折边","steel",g_local(g,a),g_local(g,b),.16,.252)
    g.strip(tag+" · 脊瓦","lip",mid-.078,mid+.078,start-.40,end+.13,peak-.03,peak+.068)


def g_local(g,p):
    q=p-g.c
    return q.dot(g.u),q.dot(g.v),q.z


def louvres(g,tag,x,d,h):
    g.box(tag+" · 暗芯","carbon",x,d,h*.5,.48,.45,h)
    for i in range(1,int((h-.04)/.092)+1):
        g.box(tag+" · 百叶包柱","louvre",x,d,i*.092,.62,.59,.054)
    for dx in (-.19,.19):
        g.box(tag+" · 叶片固件","sash",x+dx,d-.241,h*.504,.022,.064,h*.988)


def window(g,tag,x,d,z,w,h,n=2,curtain=False,mesh=False):
    g.box(tag+" · 退口","carbon",x,d-.023,z,w+.095,.08,h+.095)
    for i in range(n):
        ox=x+w*((i+.5)/n-.5)
        g.box(tag+" · 窗面","shade" if curtain and i%3!=1 else "glass",
              ox,d-.067,z,w/n-.02,.028,h)
        if curtain and i%3!=1:
            for j in range(5):
                g.box(tag+" · 帘褶","shade",ox+((j-2)*w/n/5),d-.085,z-.10,.024,.02,h-.26)
    for j in range(n+1):
        g.box(tag+" · 竖挺","sash",x+w*(j/n-.5),d-.09,z,.047,.064,h+.035)
    for dy in (-.5,.24,.5):
        g.box(tag+" · 横挺","sash",x,d-.095,z+h*dy,w+.04,.076,.048)
    g.box(tag+" · 窗台","soffit",x,d-.125,z-h/2-.064,w+.18,.25,.095)
    if mesh:
        for side in (-1,1):
            for k in range(-12,13):
                b=k*.26; l=max(-w/2,-h/2-b);r=min(w/2,h/2-b)
                if r-l<.02: continue
                g.tube(tag+" · 斜网","steel",(x+l,d-.14,z+(l+b)*side),
                       (x+r,d-.14,z+(r+b)*side),.006,n=4)



def waymark(g,tag,x,d,z,enter):
    # Legible large characters only, hand-drafted strokes rather than logo/font.
    g.box(tag+" · 青底","sky",x,d,z,.565,.013,.444)
    strokes=[[(.043,-.133),(.242,-.133),(.242,.056),(.043,.056),(.043,-.133)]]
    strokes+=([ [(-.19,.059),(-.145,.047),(-.105,-.053),(-.041,-.132)],
                [(-.144,.017),(-.179,-.068),(-.248,-.136)] ] if enter else
              [[(-.15,.079),(-.15,-.116)],
               [(-.224,.047),(-.224,-.028),(-.072,-.028),(-.072,.047)],
               [(-.247,-.063),(-.247,-.125),(-.047,-.125),(-.047,-.064)]])
    for chain in strokes:
        for a,b in zip(chain,chain[1:]):
            g.beam(tag+" · "+("入口" if enter else "出口")+"笔画","ink",
                   (x+a[0],d-.010,z+a[1]),(x+b[0],d-.010,z+b[1]),.015,.028)


def vestibule(g,tag,base,wall,front,enter):
    """Metal-framed draught lobby; use only a shaded return, not a real interior."""
    w=3.12; h=2.85; top=base+h; depth=wall-front
    g.box(tag+" · 内侧暗墙","carbon",0,wall-.04,base+1.42,3.23,.11,2.93)
    g.box(tag+" · 内门轮廓","alum",0,wall-.11,base+1.16,2.08,.08,2.32)
    g.box(tag+" · 门厅内玻璃","glass",0,wall-.165,base+1.10,1.94,.042,2.2)
    g.box(tag+" · 门厅顶板","soffit",0,front+depth/2-.076,top+.056,w+.55,depth+.43,.155)
    g.box(tag+" · 金属挑檐","steel",0,front+depth/2-.18,top+.167,w+.59,depth+.45,.323)
    for i in (-1,0,1):g.box(tag+" · 檐分缝","sash",i,front-.407,top+.167,.009,.007,.319)
    for s in (-1,1):
        x=s*1.193
        g.box(tag+" · 玻璃侧片","glass",x,front+.018,base+h/2,.674,.026,h-.046)
        g.box(tag+" · 玻璃回边","glass",s*1.535,front+depth/2,base+h/2,.032,depth-.025,h-.028)
        for i in (0,.5,1):
            g.box(tag+" · 帘墙立梃","alum",s*1.539,front+depth*i,base+h/2,.064,.065,h)
        for y in (.027,2.177,h-.04):
            g.box(tag+" · 回边横梃","alum",s*1.54,front+depth/2,base+y,.066,depth,.056)
        g.box(tag+" · 警示贴","stripe",x,front-.031,base+1.003,.7,.022,.087)
        g.box(tag+" · 侧扇镶框","alum",s*.846,front-.019,base+h/2,.068,.105,h)
    g.box(tag+" · 门上亮","glass",0,front+.012,base+2.504,1.65,.045,.613)
    for z in (.046,2.18,h-.044):
        g.box(tag+" · 门头横梃","alum",0,front-.040,base+z,w,.083,.068)
    for s in (-1,1):
        x=s*.408
        g.box(tag+" · 正门玻璃","glass",x,front-.037,base+1.09,.787,.052,2.11)
        for k in (-1,1):
            g.box(tag+" · 门扇包条","alum",x+.373*k,front-.075,base+1.09,.059,.090,2.10)
        for z in (.082,.989,2.106):
            g.box(tag+" · 门扇横挡","alum",x,front-.078,base+z,.793,.09,.112)
        g.box(tag+" · 闭门器","steel",x+s*.19,front-.148,base+2.077,.287,.084,.069)
        g.tube(tag+" · 门把","steel",(s*.094,front-.214,base+.72),
               (s*.094,front-.214,base+1.36),.015)
        for z in (.73,1.35):
            g.tube(tag+" · 门把","steel",(s*.094,front-.214,base+z),
                   (s*.094,front-.107,base+z),.015)
        waymark(g,tag,s*(1.193 if enter else .408),front-.045 if enter else front-.089,base+1.402,enter)


def steps(g,tag,x,d,w,n,rise,run):
    for j in range(1,n+1):
        g.box(tag+" · 石阶","stone",x,d+run*(j-.5),rise*j/2,w-(j-1)*.098,run,rise*j)
        for k in (1,2):
            g.box(tag+" · 防滑槽","ramp",x,d+run*(j-1)+.024*k,rise*j+.002,
                  w-(j-1)*.098-.12,.009,.004)


def clerestory(g,tag,x,d,h):
    for s in (-1,1):
        g.box(tag+" · 浅石挂面","light",x+s*.185,d-.107,h/2,.355,.227,h)
    for z in (1.22,2.45,3.67,4.87):
        if z<h:g.box(tag+" · 浅石分缝","ramp",x,d-.222,z,.73,.016,.010)


STAFF_ROOF_START=2.45
STAFF_ROOF_RIDGE_START=6.45
STAFF_ROOF_NORTH_RUN=4.25
STAFF_ROOF_EAVE=3.86
STAFF_ROOF_PEAK=5.90
STAFF_ROOF_OVERHANG=.18
STAFF_ROOF_THICKNESS=.085

def staff_main_hip_roof(g,w):
    """Photo-bounded red hipped main roof; no unknown north wall detail.

    Two genuinely different captures (2025-04-23 and 2026-01-11)
    show both red broad slopes, north and south hips, and a long central
    north-south ridge. Replace only the old guessed exposed flat rear
    roof and narrow isolated side tiles; preserve the south entrance
    gable, already observed east and west wall glazing, and the base.
    """
    a=-w-STAFF_ROOF_OVERHANG;b=w+STAFF_ROOF_OVERHANG
    d0=STAFF_ROOF_START;d1=g.length+.14
    r0=STAFF_ROOF_RIDGE_START;r1=g.length-STAFF_ROOF_NORTH_RUN
    e=STAFF_ROOF_EAVE;p=STAFF_ROOF_PEAK
    sections=[(a,d0,e),(b,d0,e),(b,d1,e),(a,d1,e),(0.,r0,p),(0.,r1,p)]
    v=sections+[(x,d,z-STAFF_ROOF_THICKNESS)for x,d,z in sections]
    # Explicit identical diagonals on top and bottom; the skewed footprint
    # can make the long quadrilateral slopes minutely non-planar.
    top=[(0,1,4),(1,2,5),(1,5,4),(2,3,5),(3,0,4),(3,4,5)]
    f=top+[tuple(i+6 for i in reversed(q))for q in top]
    for i in range(4):
        j=(i+1)%4;f.append((i,i+6,j+6,j))
    g.b.surf(g.id+" · 主屋整宽四坡红瓦",g.mat["roof"],
             [tuple(g.at(x,d)+UP*z)for x,d,z in v],f)
    # Low relief tile laps on the two long main slopes. Each line ends
    # at the actual hip boundary rather than bleeding across the roof.
    def world(q):return g.at(q[0],q[1])+UP*q[2]
    for sign in (-1,1):
        for i in range(1,round(w/.23)):
            t=i/round(w/.23);x=sign*(w+STAFF_ROOF_OVERHANG)*t
            z=p+(e-p)*t+.012
            c0=r0+(d0-r0)*t;c1=r1+(d1-r1)*t
            g.b.between(g.id+" · 主屋瓦垄",g.mat["lip"],world((x,c0,z)),world((x,c1,z)),.048,.033)
    # True dark supplied hip/ridge tile laps and folded grey long eaves.
    for i,j in ((0,4),(1,4),(2,5),(3,5),(4,5)):
        x,d,z=sections[i];xx,dd,zz=sections[j]
        g.b.between(g.id+" · 主四坡脊瓦",g.mat["lip"],world((x,d,z+.025)),world((xx,dd,zz+.025)),.145,.086)
    for i,j in ((0,1),(1,2),(2,3),(3,0)):
        x,d,z=sections[i];xx,dd,zz=sections[j]
        g.b.between(g.id+" · 主屋灰檐沿",g.mat["steel"],world((x,d,z-.065)),world((xx,dd,zz-.065)),.10,.13)
    g.root["B022实景四坡屋面"]="2025/2026 独立航影整宽红瓦四坡；校方南门原实照；非测绘"
    g.root["B022主屋名义南端进深 m"]=STAFF_ROOF_START
    g.root["B022主屋红瓦名义全宽 m"]=g.w+2*STAFF_ROOF_OVERHANG

def staff_south(g):
    w=g.w/2; L=g.length; gap=4.10
    g.strip("主厅","terracotta",-gap,gap,2.62,L,0,4.04)
    g.strip("长墙","terracotta",-w,6.69,8.05,25.1,0,3.83)
    g.strip("北端","terracotta",-w,w,25.1,L,0,3.81)
    # The dated nadir captures exclude the old full-width flat north roof.
    for s in (-1,1):
        x0,x1=sorted((gap*s,w*s))
        g.strip("南面翼墙","terracotta",x0,x1,0,8.05,0,3.79)
        # Only the documented front flat fascia remains; the main roof
        # above the back portion is now a continuous red slope.
        parapet(g,"南翼",x0,x1,0,STAFF_ROOF_START,3.86)
        x=(x0+x1)/2
        window(g,"南翼窗",x,0,2.12,2.24,1.88)
        clerestory(g,"南翼窗间",x,.0,3.69)
        for xx in (gap+.24,w-.24):louvres(g,"南翼",s*xx,-.08,3.64)
        clerestory(g,"南门侧墙",s*3.42,2.619,3.89)
        clerestory(g,"南门后柱",s*1.44,2.619,3.89)
    # Recessed south gable and portico in front of the deeper pitched mass.
    gable(g,"南部",-gap,gap,2.62,4.04,5.9,"wood",
          end_override=STAFF_ROOF_RIDGE_START,rear_details=False)
    g.box("南檐底","soffit",0,2.34,3.885,8.30,1.18,.16)
    g.box("南檐银边","steel",0,1.80,3.978,8.34,.138,.218)
    for k in range(-4,5):
        g.box("南檐细缝","carbon",k*.96,1.726,3.98,.008,.012,.213)
    g.box("门厅台基","stone",0,1.393,.157,2*gap+.05,2.48,.314)
    steps(g,"南面出口",0,-.557,8.51,2,.105,.355)
    for s in (-1,1):
        x=s*2.19
        g.beam("两侧短坡","ramp",(x,-1.18,.015),(x,.195,.314),1.22,.038)
        for i in range(11):
            t=(i+.5)/11
            g.box("坡板横纹","stone",x,-1.18+t*1.375,.035+t*.299,1.19,.014,.008)
    vestibule(g,"南出口",.314,2.62,.48,False)
    g.strip("南接道","pave",-w-.56,w+.54,-3.54,.014,-.046,0)
    staff_main_hip_roof(g,w)


def tree(g,x,y,seed):
    """An idealized, seeded pair of courtyard trees. No scan or pasted trees."""
    rng=random.Random(seed); tag="东院乔木"+str(seed%10)
    a=(x,y,.07);b=(x+rng.uniform(-.17,.17),y+.05,1.50)
    g.tube(tag+" · 主干","bark",a,b,.129,.082,n=10)
    for i in range(9):
        theta=i*2.401+rng.uniform(-.2,.2);r=1.29-.074*i
        c=(x+math.cos(theta)*r*.55,y+math.sin(theta)*r*.55,1.88+i*.20)
        g.tube(tag+" · 主枝","bark",b,c,.065,.032,n=7)
        for j in range(5):
            ang=theta+rng.uniform(-.94,.94)
            d=Vector((x+math.cos(ang)*r*1.09,y+math.sin(ang)*r*1.05,c[2]+rng.uniform(.43,1.43)))
            g.tube(tag+" · 副枝","bark",c,d,.034,.012,n=6)
            for twig in range(4):
                twig_tip=d+Vector((rng.uniform(-.44,.44),rng.uniform(-.45,.45),rng.uniform(-.3,.62)))
                g.tube(tag+" · 小枝","bark",d,twig_tip,.012,.004,n=5)
                for _ in range(28):
                    p=twig_tip+Vector((rng.gauss(0,.21),rng.gauss(0,.19),rng.gauss(0,.23)))
                    t=rng.uniform(0,math.tau)
                    v=Vector((math.cos(t),math.sin(t),rng.uniform(-.82,.75)))*rng.uniform(.106,.194)
                    w=Vector((-v.y,v.x,rng.uniform(-.1,.1)))*.46
                    g.surf(tag+" · 折叶","leaf"+str(rng.choice((0,0,1,1,1,2))),
                           [p-v*.64,p+w,p+v,p-w,p+UP*.029],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])


def staff_east(g,road):
    f=g.facade(6.69,8.05,25.1); half=f.w*.5
    f.box("东厅檐下","soffit",0,-.273,3.676,f.w+.29,.735,.119)
    f.box("东厅檐边","steel",0,-.606,3.779,f.w+.31,.116,.233)
    for j in range(-8,9):
        f.box("东厅檐边缝","carbon",j*.98,-.668,3.779,.009,.009,.227)
    for s in (-1,1):
        for i,x in enumerate((2.52,5.21,7.48)):
            window(f,"东面连窗",s*x,0,1.998,2.49 if i!=2 else 1.7,2.04,
                   n=4 if i!=2 else 3,curtain=True)
        for xx in (1.43,3.72,6.58,half-.25):
            clerestory(f,"东面窗间",s*xx,0,3.62)
    window(f,"入口上亮",0,0,3.338,1.46,.49)
    vestibule(f,"东入口",.027,.0,-1.289,True)
    for start,end in ((0,8.05),(25.1,g.length)):
        flank=g.facade(g.w*.5,start,end)
        window(flank,"东端翼窗",-1.1,0,2.04,1.75,1.92)
        for x in (-2.47,.43,2.61):clerestory(flank,"东端翼墙",x,0,3.69)
        louvres(flank,"东端转角",flank.w*.5-.26,-.057,3.65)
    # Intersect the campus road, not an assumed constant width beyond the door.
    d=-crossing(f,road)
    assert -9<d<-5
    f.root["东入口接道距"]=-d
    f.box("入口石道","pave",0,d/2,.001,2.30,-d+.11,.046)
    for s in (-1,1):
        ww=half-1.18
        f.box("双侧草坪","grass",s*(1.18+ww/2),d/2,.024,ww,-d-.19,.112)
        f.box("草坪窄缘","stone",s*1.177,d/2,.05,.081,-d,.109)
        f.box("草坪端缘","stone",s*(1.18+ww/2),d+.084,.048,ww,.094,.103)
        tree(f,s*4.73,d*.53,196 if s<0 else 197)
    for a,b in ((0,8.05),(25.1,g.length)):
        side=g.facade(g.w*.5,a,b)
        dist=crossing(side,road)
        side.box("侧翼接道","pave",0,-dist/2,-.019,side.w-.022,dist+.03,.038)
    shade=g.facade(g.w*.5,25.1,g.length)
    # Freestanding public canopy at the north end; no guessed lettering/use.
    for x in (-1.20,1.20):
        for y in (-1.1,-3.33):
            shade.box("东边木色柱","wood",x,y,1.52,.229,.229,3.04)
            shade.box("柱座","stone",x,y,.086,.259,.259,.172)
    for i in range(-4,5):shade.box("东边廊架搁栅","wood",i*.336,-2.20,3.01,.108,3.03,.14)
    shade.box("东边檐下浅板","soffit",0,-2.20,3.137,3.06,3.01,.089)
    shade.box("东边平篷","wood",0,-2.20,3.24,3.20,3.12,.127)
    shade.box("廊下浅柜","steel",-.09,-1.79,1.15,1.68,.87,2.30)
    shade.box("柜体蓝侧板","stripe",-0.941,-1.79,1.177,.025,.805,2.186)
    shade.box("柜侧暗窗","glass",-.96,-1.79,1.41,.033,.449,.384)


def crossing(f,road):
    hits=[]
    for a,b in zip(road,road[1:]+road[:1]):
        x,y,_=g_local(f,Vector((*a,0))); u,v,_=g_local(f,Vector((*b,0)))
        if (x>0)!=(u>0):
            depth=-(y+(v-y)*x/(x-u))
            if depth>0:hits.append(depth)
    return min(hits)


HALAL_WING_END=6.40
HALAL_ROOF_JOIN=7.85
HALAL_ROOF_EAVE=3.86
HALAL_ROOF_PEAK=6.04

def halal_wide_roof(g,half,split):
    """Long full-width red roof established by independent high-res aerials.

    Photograph-visible eastern gable, front fascia and physical slats
    remain at their original location. Behind the local projecting low
    wing, the former guessed full-length narrow roof expands to the full
    documented archive width, with a straight central east-west ridge.
    """
    start=3.86;end=g.length;eave=HALAL_ROOF_EAVE;peak=HALAL_ROOF_PEAK
    front=start-.42;back=end+.14
    mid=(-half+split)/2
    # Front gable is photograph-verified, keep its exact pixels-to-model
    # construction. Rear gable is a neutral roof end, no invented doors.
    for d,x0,x1,xx,flip in ((start,-half,split,mid,False),(end,-half,half,0.,True)):
        tr=[tuple(g.at(x,d)+UP*z) for x,z in ((x0,eave-.11),(x1,eave-.11),(xx,peak))]
        g.b.surf(g.id+" · 东部山面",g.mat["carbon"],tr,[(2,1,0) if flip else (0,1,2)])
    for i in range(int((peak-eave)/.077)):
        z=eave+i*.077;w=(half+split)*(peak-z)/(peak-eave)
        g.strip("东部 · 山面逐层百叶","louvre",mid-w/2,mid+w/2,start-.126,start-.004,z-.025,z+.036)
    # Three cross-sections, continuous roof surfaces with physically
    # closed thickness. The first section exactly follows old front
    # eaves; western/main sections use the full width seen from above.
    rows=[]
    for d,a,b,m in ((front,-half,split,mid),(HALAL_ROOF_JOIN,-half,half,0.),(back,-half,half,0.)):
        zl=eave-.26*(peak-eave)/abs(a-m);zr=eave-.26*(peak-eave)/abs(b-m)
        rows.append((d,((a-.26,zl),(m,peak),(b+.26,zr))))
    points=[(x,d,z+dz)for dz in (0.,-.085)for d,row in rows for x,z in row]
    count=9;faces=[]
    for i in range(2):
        for j in range(2):
            a=i*3+j;b=a+3
            faces.extend([(a,a+1,b+1,b),(a+count,b+count,b+1+count,a+1+count)])
    edge=[0,1,2,5,8,7,6,3,0]
    # Roof top normals point upward; reverse perimeter side winding where
    # needed so this is a genuine closed manifold solid rather than skins.
    for a,b in zip(edge,edge[1:]):faces.append((a,a+count,b+count,b))
    g.b.surf(g.id+" · 东部坡瓦",g.mat["roof"],
             [tuple(g.at(x,d)+UP*z)for x,d,z in points],faces)
    # Individual longitudinal raised laps follow the transition, not an
    # overlaid photo or a set of false flat northern roof panels.
    def world(d,p):return g.at(p[0],d)+UP*p[1]
    for side in (0,2):
        n=round(half/.23)
        for j in range(1,n):
            t=j/n
            ps=[]
            for d,row in rows:
                a,b=row[1],row[side]
                ps.append(world(d,(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+.012)))
            for a,b in zip(ps,ps[1:]):g.b.between(g.id+" · 东部 · 瓦垄",g.mat["lip"],a,b,.050,.042)
        ps=[world(d,(row[side][0],row[side][1]-.07))for d,row in rows]
        for a,b in zip(ps,ps[1:]):g.b.between(g.id+" · 东部 · 檐底",g.mat["steel"],a,b,.10,.176)
    for d,row in (rows[0],rows[-1]):
        for side in (0,2):
            a=world(d,(row[side][0],row[side][1]-.102));b=world(d,(row[1][0],row[1][1]-.102))
            g.b.between(g.id+" · 东部封檐阴线",g.mat["carbon"],a,b,.08,.08)
            g.beam("东部 · 山墙折边","steel",g_local(g,a),g_local(g,b),.16,.252)
    ps=[world(d,(row[1][0],peak+.019))for d,row in rows]
    for a,b in zip(ps,ps[1:]):g.b.between(g.id+" · 东部 · 脊瓦",g.mat["lip"],a,b,.156,.098)
    g.root["B027实景屋面校对"]="2025/2026 Wayback 整宽红瓦主屋与原95/f 东端；非测绘"
    g.root["B027东端短附翼名义长 m"]=HALAL_WING_END
    g.root["B027整宽红瓦起点 m"]=HALAL_ROOF_JOIN

def halal_east(g,road):
    half=g.w/2; split=2.72; end=g.length
    # Keep the exact east entrance frame/shell. Aerial evidence shows a
    # full-width main house behind the short annex, not a 45m flat wing.
    g.strip("东山墙主体","terracotta",-half,split,3.86,end,0,3.86)
    g.strip("后段整宽续接砖体","terracotta",split,half,HALAL_WING_END,end,0,3.86)
    halal_wide_roof(g,half,split)
    for x in (-4.96,.33):
        clerestory(g,"东面高柱",x,3.86,5.08)
    louvres(g,"东面南端",-half+.28,3.737,3.83)
    window(g,"偏门南侧窗",-6.47,3.86,1.972,1.616,1.83)
    window(g,"偏门北侧窗",1.79,3.86,1.972,1.514,1.83)
    x=-3.321; y=3.86
    g.box("偏门暗口","carbon",x,y-.025,1.31,1.57,.094,2.24)
    for s in (-1,1):
        dx=x+s*.348
        g.box("东门玻璃","glass",dx,y-.082,1.325,.678,.052,2.123)
        for sx in (-1,1):g.box("偏门竖框","sash",dx+sx*.321,y-.128,1.32,.048,.07,2.142)
        for z in (.279,.984,1.64,2.366):g.box("偏门横档","sash",dx,y-.133,z,.693,.075,.052)
        g.tube("偏门拉手","steel",(x+s*.108,y-.241,.823),(x+s*.108,y-.241,1.55),.015)
        for z in (.828,1.545):
            g.tube("偏门拉手","steel",(x+s*.108,y-.24,z),(x+s*.108,y-.14,z),.015)
    g.box("门边石台","stone",x,3.39,.128,2.45,.95,.256)
    steps(g,"偏门",x,2.242,2.73,2,.085,.338)
    g.box("细挑篷","shade",x,3.26,2.765,2.243,1.22,.044)
    for s in (-1,1):
        ox=x+s*.76
        g.box("篷底钢梁","alum",ox,3.24,2.712,.061,1.217,.073)
        g.tube("篷底斜撑","alum",(ox,3.84,2.457),(ox,2.703,2.686),.019)
        for d in (2.83,3.58):g.box("雨篷压扣","steel",ox,d,2.8,.099,.081,.026)
    # Small flat-roof wing. Keep the photographed diamond guard and utility
    # door on its south return, distinct from the recessed east entrance.
    g.strip("砖附翼","terracotta",split,half,0,HALAL_WING_END,0,3.234)
    parapet(g,"砖附翼",split,half,0,HALAL_WING_END,3.247)
    g.strip("附翼勒脚","ramp",split-.035,half+.016,-.036,3.86,0,.219)
    window(g,"附翼东窗",5.30,0,1.714,2.22,1.374,mesh=True)
    wing=copy.copy(g);wing.c=g.at(split,0)
    wing.u=(wing.c-g.at(split,3.86)).normalized();wing.v=UP.cross(wing.u)
    wing.rot=math.atan2(wing.u.y,wing.u.x)
    window(wing,"附翼侧窗",-1.373,0,1.717,1.819,1.378,mesh=True)
    wing.box("附翼侧门框","sash",-3.055,-.042,1.172,1.205,.097,2.336)
    wing.box("附翼侧门","steel",-3.055,-.108,1.15,1.149,.06,2.275)
    wing.box("门中方窗","carbon",-3.067,-.154,1.646,.432,.041,.553)
    for j in range(-4,5):
        wing.box("附翼侧门小格","steel",-3.07+j*.048,-.18,1.64,.008,.026,.55)
        wing.box("附翼侧门小格","steel",-3.07,-.18,1.64+j*.062,.43,.023,.011)
    wing.box("钢门执手","sash",-2.63,-.18,1.029,.17,.11,.032)
    d=crossing(g,road)
    assert 4<d<7
    g.root["东入口接道距"]=d
    g.strip("东门前石板","pave",-half-.27,half+.06,-d-.45,.011,-.04,.001)
    g.strip("两翼间铺地","pave",-half-.31,split+.03,0,3.863,-.04,.002)
    for i in range(12):
        g.box("檐下排水槽","sash",-half+.21,2.32+i*.031,.004,.34,.013,.007)


def apply_canteens(scene,parent,data):
    road,=[r["polygon"][0] for r in data["road_surfaces"] if r["key"]=="w544569993"]
    m=materials()
    staff=Hall(scene,parent,data,m,"B022")
    other=Hall(scene,parent,data,m,"B027")
    assert staff.c.y<other.c.y and other.c.x<36 and staff.c.x<36
    assert staff.v.y>.99 and other.v.x<-.99
    staff_south(staff);staff_east(staff,road)
    halal_east(other,road)
    return {g.id:g.finish() for g in (staff,other)}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene,=[s for s in bpy.data.scenes if s.name.startswith("主场景")]
    bpy.context.window.scene=scene
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    with gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt") as f:
        data=json.load(f)
    print("CANTEENS",apply_canteens(scene,parent,data))
    bpy.context.view_layer.update()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()),compress=True,relative_remap=False)

