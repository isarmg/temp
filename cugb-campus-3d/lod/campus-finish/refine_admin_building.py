"""B018: Academy Road administration building. Blender 4.3+, no external assets.

Run once on the integrated campus after the teaching and history buildings.
Only B018 is changed: its archived boundaries and old mass are retained.
Distances are scene metres; aperture proportions are visual estimates.
"""
import argparse
import gzip
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
LOD = HERE.parent if (HERE.parent/"build_east_gate.py").is_file() else HERE.parent/"cugb-campus-3d/lod"
sys.path[:0] = [str(LOD/"campus-finish"), str(LOD), str(LOD.parent)]
from build_blender import collection, prism, material
from build_east_gate import Batches, noise_mat, rgb
from refine_zhongbei_walk import camera, preview_filter

TITLE = "B018 · 综合办公楼 | 校史馆与图书馆之间"
PHOTOGRAPH = "https://www.cugb.edu.cn/u/cms/www/202008/18092125prng.png"
OFFICIAL = "https://www.cugb.edu.cn/xyfg2/39109.jhtml"
HISTORY = "https://www.cugb.edu.cn/xynews/43252.jhtml"
TOUR = "https://www.cugb.edu.cn/pano/qjxy/b/"
PLAN = TOUR+"assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg"
SOURCES = ("003/6664915 b,l；004/6664914 r,b,u；005/6664913 b；"
           "056/6664862 f,r；057/6664861 f,r；6664863、6664864 b")
VIEW_NAMES = {"admin":"图书馆侧东向入口","admin-door":"雨篷与三对门扇",
              "admin-wing":"南翼转角","admin-sign":"蓝牌与栏格",
              "admin-west":"西翼玻璃门","admin-court":"内院返面"}
UP = Vector((0,0,1))
BASE, BELT, CAP = .04, 4.024, 22.74
PITCH = (CAP-BELT-.54)/6
PAVE, LANDING = .067, .822
# 004 r/b/u, flattened on a common vertical plane, with columns counted
# south to north. Design units are relative, not measured widths.
EAST = (1258, (61,128,194,254,317,393,470,550,616,694,770,848,924,1000,1078,1152,1217),
         (36,36,30,30,30,37,37,37,37,37,37,37,37,37,37,30,30))
SOUTH = (1091,(82,226,359,484,606,706,844,986),(67,67,53,53,53,53,70,80))
COURT = (1090,(45,124,219,313,409,503,598,689,777,854,946,1043),
         (38,38,49,49,49,49,49,49,39,39,46,44))
SIDES = {"东":(5,4,EAST),"南":(0,5,SOUTH),"西翼":(1,0,None),"内折":(2,1,None),
         "内院":(3,2,COURT),"北":(4,3,None)}


def palette():
    m={}
    for key,name,a,b,r,s,grain,bump,metal in [
        ("panel","雾白铝板","c9c9c8","e7e6e0",.45,1.9,96,.0004,.13),
        ("side","内折暖灰","acafaf","d0d0c8",.69,3,104,.001,.02),
        ("edge","氟碳压边","a4a9a7","cecec6",.38,3,126,.0006,.31),
        ("joint","凹缝","585e61","8a8c8d",.63,2,86,.001,0),
        ("base","灰黑花岗石","414646","747574",.47,2.6,139,.0021,.04),
        ("dark","阴角","141919","2b3034",.69,7,103,.001,0),
        ("steel","拉丝不锈钢","aaa9a0","d2d2ca",.26,6,215,.0003,.87),
        ("riser","门前浅灰石","9f9f98","cbc9bb",.69,6,118,.0016,.03),
        ("paver","暖灰石铺装","98998e","b6b6ae",.77,5,130,.0014,.02),
        ("grass","窄草坪","345122","879a43",.91,1.9,56,.017,0),
        ("bronze","门侧竖牌","776745","b9ab80",.24,4,156,.0005,.79)]:
        m[key]=noise_mat("行政 · "+name,a,b,r,s,grain,bump,metal)
    for key,name,c,r,metal,coat in [
        ("frame","米白烤漆","e4e4d7",.35,.19,.24),
        ("white","标牌白字","f3f5f1",.36,.06,.22),
        ("blue","校名牌蓝底","135082",.38,.10,.25),
        ("ring","圆记靛青","3b4780",.42,.18,.22),
        ("inox","门框镜钢","cbd3d2",.104,.93,.44),
        ("chrome","亮银钢管","ece8de",.16,.86,.26),
        ("trim","雨篷钢骨","8c8774",.26,.73,.23),
        ("shade","格栅后衬","151d22",.65,.01,.01),
        ("lobby","深色门玻璃","364445",.071,.82,.82),
        ("blueglass","西翼蓝绿玻璃","347492",.088,.74,.89),
        ("seal","黑色压胶","21282b",.76,0,.02),
        ("mist","斑驳玻璃","86a3a7",.15,.30,.56),
        ("glow","灯罩","fff9db",.38,.04,.12),
        ("case","设备漆白","cbccbc",.52,.19,.14),
        ("motor","格栅底","414744",.62,.09,.03),
        ("soil","花池内土","4f392b",.96,0,0),
        ("box","花箱深木","47362d",.63,.04,.04),
        ("leaf","低花叶","456338",.8,0,.02),
        ("red","橙红花","d14028",.78,0,.02),
        ("yellow","金黄花","feb437",.76,0,.02)]:
        mat=m[key]=material("行政 · "+name,c,r)
        p=mat.node_tree.nodes.get("Principled BSDF")
        p.inputs["Metallic"].default_value=metal
        p.inputs["Coat Weight"].default_value=coat
    for i,c in enumerate(("495c60","52717a","537c82","354c55","779497","426977","697b7b")):
        mat=m[i]=material("行政 · 窗玻璃%02d"%i,c,.127)
        p=mat.node_tree.nodes.get("Principled BSDF")
        p.inputs["Metallic"].default_value=.52
        p.inputs["Coat Weight"].default_value=.72
    p=m["glow"].node_tree.nodes.get("Principled BSDF")
    p.inputs["Emission Color"].default_value=rgb("faf5df")
    p.inputs["Emission Strength"].default_value=.32
    mat=m["clear"]=material("行政 · 夹胶玻璃","aab69a",.175)
    nt=mat.node_tree
    mix=nt.nodes.new("ShaderNodeMixShader")
    tr=nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value=rgb("e5e3c4")
    mix.inputs[0].default_value=.74
    nt.links.new(nt.nodes.get("Principled BSDF").outputs[0],mix.inputs[1])
    nt.links.new(tr.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
    return m


class Wall:
    """Use each footprint edge in its own frame. +u is right when facing the wall.
    +d is outward; batches store (u, -d, z) to avoid left-handed object transforms.
    """
    def __init__(self,root,lot,side,m):
        self.root=root
        self.side=side
        self.m=m
        i,j,sample=SIDES[side]
        self.a=Vector((*lot["polygon"][0][i],0))
        self.end=Vector((*lot["polygon"][0][j],0))
        self.length=(self.end-self.a).length
        self.t=(self.end-self.a).normalized()
        self.n=self.t.cross(UP)
        self.pose=Matrix((self.t,-self.n,UP)).transposed().to_4x4()
        self.pose.translation=self.a
        self.bays=[]
        if sample:
            ref,axis,widths=sample
            self.bays=[(self.length*u/ref,self.length*w/ref) for u,w in zip(axis,widths)]
        if side=="东":
            self.door=(self.bays[5][0]+self.bays[6][0])*.5

    def name(self,key):
        return "政楼 · "+self.side+" · "+key

    def point(self,u,d,z):
        return self.a+self.t*u+self.n*d+UP*z

    def attach(self,o,pose):
        o.parent=self.root
        o.matrix_basis=self.root.matrix_world.inverted()@pose
        o["关联楼栋"]="B018"
        o["所在面"]=self.side
        return o

    def start(self,group):
        self.q=Batches(group)

    def finish(self):
        for o in self.q.flush():
            self.attach(o,self.pose)
            if any(label in o.name for label in ("倒角","镜钢","踏面","玻璃包边")):
                b=o.modifiers.new("细边高光","BEVEL")
                b.width=.0027
                b.segments=2
                b.limit_method="ANGLE"
                b.harden_normals=True
        self.q=None

    def box(self,key,k,u,d,z,w,t,h):
        assert min(w,t,h)>0,(self.side,key,u,d,z,w,t,h)
        self.q.box(self.name(key),self.m[k],u,-d,z,w,t,h)

    def block(self,key,k,l,r,back,front,lo,hi):
        self.box(key,k,(l+r)*.5,(back+front)*.5,(lo+hi)*.5,r-l,front-back,hi-lo)

    def tube(self,key,k,a,b,r,n=10):
        self.q.tube(self.name(key),self.m[k],(a[0],-a[1],a[2]),(b[0],-b[1],b[2]),r,r,n)

    def slab(self,key,k,l,r,back,front,lo,left,right):
        # Sloped top plane plus horizontal base and two vertical sides.
        vs=[(u,-d,h if upper else lo) for upper in (False,True) for u,d,h in (
            (l,front,left),(r,front,right),(r,back,right),(l,back,left))]
        self.q.surf(self.name(key),self.m[k],vs,
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def facing(self,label,k,l,r,z0,z1,nx=1,nz=1,d=0,gap=.015,coat=.052):
        """Slightly open joints, backed by a continuous dark recessed layer."""
        g=gap/2
        self.block(label+"底","dark" if k=="base" else "joint",l,r,d-coat-.079,d-coat,z0,z1)
        for i in range(nx):
            a=l+(r-l)*i/nx
            b=l+(r-l)*(i+1)/nx
            for j in range(nz):
                low=z0+(z1-z0)*j/nz
                hi=z0+(z1-z0)*(j+1)/nz
                self.block(label,k,a+g,b-g,d-coat,d,low+g,hi-g)

    def return_wall(self,key,l,r,z0,z1,back,k="side"):
        for side in (-1,1):
            self.box(key+"侧壁",k,l-.045 if side<0 else r+.045,(back-.018)/2,
                    (z0+z1)/2,.09,-back-.018,z1-z0)
        self.block(key+"顶",k,l,r,back,-.016,z1,z1+.078)
        self.block(key+"底","edge",l,r,back,-.014,z0-.06,z0)


def section(f,c):
    """Repeated but grouped by side/material so panels, guards and sashes
    are independently editable and do not collapse into the campus terrain.
    """
    f.start(c)
    L=f.length
    if f.side=="西翼":
        f.bays=[(L*.552,1.95)]
    elif f.side=="内折":
        f.bays=[(L*.16,L*.29)]
    blocked=f.side=="北"
    for level in range(6):
        y=BELT+PITCH*level
        top=y+PITCH
        belt=.196
        sill=y+(.648 if f.side!="西翼" else 1.588)
        head=top-belt
        # Thin grey inter-floor shadow band, continuous across each side.
        f.block("横向压缝","edge",0,L,-.177,-.018,head,top)
        f.block("上层滴水线","joint",0,L,-.046,-.003,top-.026,top)
        if blocked:
            f.facing("北端低细节估设","side",0,L,y,head,round(L/1.22),2)
            continue
        left=0.
        for i,(u,w) in enumerate(f.bays):
            a,b=u-w/2,u+w/2
            cols=max(1,round((a-left)/.98))
            f.facing("竖向浅板","panel",left,a,y,head,cols,2)
            f.facing("窗下浅板","panel",a,b,y,sill,max(2,round(w/.98)))
            left=b
            short=f.side=="西翼"
            back=-.92 if not short else -.38
            f.return_wall("深窗",a,b,sill,head,back-.055)
            f.block("窗后衬","shade",a,b,back-.135,back-.064,sill,head)
            pad=.072
            lo=sill+.121
            hi=head-.132
            f.block("铝窗外框","frame",a,b,back-.062,back-.019,sill,head)
            k=3 if (i+level*13)%21==0 else (level*3+i*4+i//2+2)%7
            count=3 if w>1.97 else 2
            for col in range(count):
                x0=a+pad+col*(w-2*pad)/count
                x1=a+pad+(col+1)*(w-2*pad)/count
                f.block("玻璃分扇",k,x0+.017,x1-.017,back-.012,back+.017,lo,hi)
                if col:
                    f.box("窗扇搭接","frame",x0,back+.025,(lo+hi)/2,.053,.057,hi-lo+.05)
            if (level*7+i*3)%16==3 and f.side!="内折":
                f.box("内卷帘下沿","case",u,back+.026,hi-.108,w-.22,.016,.216)
            if short:
                continue
            f.block("石灰挑边","edge",a-.028,b+.028,-.18,.139,sill-.039,sill+.164)
            f.block("下缘折缝","joint",a-.029,b+.029,.077,.141,sill-.038,sill-.013)
            for s in (-1,0,1):
                f.box("栏格竖梃","frame",u+s*(w/2-.043),.018,sill+.481,.041,.064,.674)
            for j in range(5):
                f.box("栏格横杆","frame",u,.027,sill+.25+j*.14,w-.034,.049,.024 if j!=4 else .045)
    if not blocked and f.bays:
        assert left<L
        for level in range(6):
            y=BELT+PITCH*level
            f.facing("竖向浅板","panel",left,L,y,y+PITCH-.196,max(1,round((L-left)/.98)),2)
    f.facing("女儿墙压顶饰面","panel",0,L,CAP-.54,CAP,max(1,round(L/1.06)))
    f.box("檐口压顶","edge",L*.5,-.123,CAP+.015,L,.292,.034)
    n=math.ceil((L-.68)/1.52)
    for i in range(n+1):
        u=.34+(L-.68)*i/n
        f.tube("屋面细栏","edge",(u,-.32,CAP),(u,-.32,CAP+.54),.017)
    for h in (.235,.399,.54):
        f.tube("屋面细栏","edge",(.34,-.32,CAP+h),(L-.34,-.32,CAP+h),.016)
    f.finish()


def condensers(f,positions):
    for u,d,stack in positions:
        for j in range(stack):
            z=PAVE+.435+j*.74
            f.box("低位外机","case",u,d,z,.88,.328,.65)
            f.box("换热翅片","motor",u-.07,d+.172,z,.64,.018,.53)
            for r in range(18):
                f.box("机罩水平格","case",u-.07,d+.187,z-.253+.0298*r,.652,.018,.008)
            for s in (-1,0,1):
                f.box("机罩竖梗","case",u-.07+s*.197,d+.19,z,.012,.02,.534)
            for sign in (-1,1):
                f.box("角钢架脚","steel",u+sign*.35,d,z-.366,.047,.43,.09)
            f.box("底部折边","steel",u,d,z-.336,.94,.385,.018)


def grille(f,a,b,lo,hi,back,k):
    f.block("首层窗后衬","shade",a,b,back-.128,back-.084,lo,hi)
    f.block("首层米色内框","frame",a,b,back-.086,back-.054,lo,hi)
    split=lo+(hi-lo)*.605
    n=3 if b-a>1.89 else 2
    for i in range(n):
        u0=a+.063+(b-a-.126)*i/n
        u1=a+.063+(b-a-.126)*(i+1)/n
        for z0,z1 in ((lo+.063,split-.062),(split+.055,hi-.056)):
            f.block("首层上下亮",k,u0+.019,u1-.019,back-.041,back+.018,z0,z1)
            for side in (-1,1):
                x=(u0+u1)/2+.221*(u1-u0)*side
                f.box("回折细栏","frame",x,back+.048,(z0+z1)/2,.018,.022,z1-z0)
                for t in (.24,.74):
                    f.box("回折细栏","frame",x+side*.14*(u1-u0),back+.047,z0+t*(z1-z0),
                         (u1-u0)*.28,.023,.019)
            f.box("回折细栏","frame",(u0+u1)/2,back+.048,(z0+z1)/2,(u1-u0)*.46,.023,.018)
        if i:
            f.box("首层窗中竖梃","frame",u0,back+.053,(hi+lo)*.5,.071,.067,hi-lo-.073)
    f.box("首层横亮框","frame",(a+b)/2,back+.042,split,b-a-.03,.063,.112)
    f.box("首层石窗槛","edge",(a+b)*.5,back+.098,lo-.025,b-a,.241,.055)


def base_panels(f,c):
    f.start(c)
    L=f.length
    def plinth(l,r,bottom=BASE,top=BELT,d=0,nz=4):
        if r>l+.022:
            f.facing("深灰勒脚","base",l,r,bottom,top,max(1,round((r-l)/1.1)),nz,d,.012)
    if f.side in ("东","南","内院"):
        if f.side=="东":
            groups=[(0,1),(2,),(3,4),(5,6),(7,8),(9,10),(11,12),(13,14),(15,16)]
        elif f.side=="南":
            groups=[(0,1),(2,3),(4,5),(6,7)]
        else:
            groups=[(i,i+1) for i in range(0,12,2)]
        prev=0
        for i,group in enumerate(groups):
            x,w=f.bays[group[0]]
            xx,ww=f.bays[group[-1]]
            a,b=x-w*.5,xx+ww*.5
            if f.side=="东" and i==3:
                a,b=f.door-3.64,f.door+3.64
                plinth(prev,a)
                prev=b
                continue
            if f.side=="东" and i==1:
                b-=.305
                plinth(prev,a)
                f.return_wall("次门",a,b,BASE,BELT,-1.035,"base")
                f.block("次门底","base",a,b,-1.118,-1.03,BASE,BELT)
                f.block("次门","case",a+.085,b-.085,-1.02,-.978,LANDING,2.999)
                f.box("次门拉手","chrome",a+.22,-.908,1.77,.028,.049,.283)
                for j in range(5):
                    f.block("次门踏面","riser",a,b,-1.045,.618-j*.29,.04,PAVE+(j+1)*(LANDING-PAVE)/5)
                prev=b
                continue
            if f.side=="内院" and i==5:
                a=max(a,L-5.48)
                plinth(prev,a)
                l,r=a+.155,a+1.934
                f.return_wall("院门",l,r,BASE,BELT,-.73,"base")
                plinth(a,l)
                plinth(r,L)
                f.block("院门暗玻","lobby",l,r,-.75,-.722,.06,BELT)
                for u in (l,(l+r)/2,r):
                    f.box("院门框","steel",u,-.70,2.00,.057,.069,3.9)
                for z in (.26,2.67,3.93):
                    f.box("院门框","steel",(l+r)/2,-.70,z,r-l,.067,.07)
                f.block("院门短檐","clear",l-.45,r+.35,-.55,1.9,4.004,4.041)
                for u in (l-.4,(l+r)/2,r+.30):
                    f.box("院门短檐框","steel",u,.671,3.951,.055,2.458,.11)
                    f.tube("院门短檐拉杆","steel",(u,-.01,4.63),(u,1.69,4.002),.018)
                f.block("院门槛","riser",l,r,-.75,.15,.013,.21)
                prev=L
                continue
            plinth(prev,a)
            prev=b
            # At ground level, one continuous setback encloses a pair of
            # windows and a dark intermediate pier, unlike the 6 upper rows.
            front=-.586
            f.return_wall("下层石口",a,b,BASE,BELT,front-.165,"base")
            low=1.479
            top=BELT-.114
            f.block("首层退台背板","base",a,b,front-.236,front-.151,BASE,BELT)
            plinth(a,b,BASE,low,front+.093,2)
            middle_a=x+w*.5
            middle_b=xx-ww*.5
            plinth(middle_a,middle_b,low,top-.37,front+.109,2)
            for idx in group:
                u,dw=f.bays[idx]
                grille(f,u-dw*.5,u+dw*.5,low,top,front,(idx+3)%7)
        plinth(prev,L)
        if f.side=="东":
            condensers(f,[(14.02,.43,1),(35.45,.462,1),(58.025,.32,1),(59.05,.36,2)])
        if f.side=="南":
            condensers(f,[(10.68,.387,1),(27.22,.335,2),(28.142,.335,2)])
    elif f.side=="西翼":
        # 056/f and the view from across the road show the blue return
        # at the south wing; glass line breaks and dimensions are estimates.
        e=L*.544
        plinth(e,L)
        f.block("西翼幽暗衬底","shade",0,e,-.365,-.266,BASE,BELT)
        for j in range(9):
            for k in range(2):
                f.block("西翼玻璃拼片","blueglass",e*j/9+.009,e*(j+1)/9-.009,
                        .811,.884,.43+k*1.792,.43+(k+1)*1.792-.012)
        for j in range(10):
            f.box("西翼玻璃竖缝","seal",e*j/9,.832,2.203,.024,.093,3.548)
        for u in (.012,e-.011):
            f.box("西翼幕墙转面","blueglass",u,.352,2.204,.024,1.024,3.56)
        f.block("西翼石基","riser",0,e,-.43,.892,BASE,.437)
        f.block("西翼通长折檐","trim",0,e+.41,-.08,1.038,3.938,4.02)
        f.block("转角檐板","trim",e-.5,e+4.56,-.08,2.334,3.974,4.069)
        a=e+.011
        b=a+3.58
        f.block("西翼折门玻璃","blueglass",a,b,.06,.113,.51,3.971)
        for i in range(5):
            f.box("西翼折门梃","steel",a+(b-a)*i/4,.145,2.259,.071,.069,3.411)
        for z in (.616,2.991,3.942):
            f.box("西翼折门梃","steel",(a+b)/2,.145,z,b-a,.071,.074)
        for j in range(4):
            f.block("西翼门踏面","riser",a-.023,b+.2,.02,1.946-j*.32,.018,PAVE+.134*(j+1))
        for sign in (0,1):
            u=a+sign*(b-a)
            f.tube("雨搭方柱","steel",(u,.94,.587),(u,.94,4.0),.044)
            f.tube("短扶手","chrome",(u,.75,1.439),(u,1.928,1.043),.028)
            for k in range(6):
                f.tube("短扶手栏杆","chrome",(u,.75+k*.236,.58-.093*k),
                       (u,.75+k*.236,1.439-.079*k),.016)
    else:
        plinth(0,L)
    f.finish()


def facade_core(scene,root,lot,walls,m,col):
    # Keep the source object intact behind a reversible mask, and set the
    # visible roof outline *exactly* on the six original L vertices. This
    # allows true inward recesses instead of extruding a facade onto the road.
    legacy=[o for o in root.children if o.name.startswith(root.name+" · ") and
            o.name.split(" · ")[-1] in ("charcoal","trim","示意门窗")]
    if len(legacy)!=3: raise ValueError("Unexpected administration placeholder count")
    for o in legacy:
        o.hide_render=o.hide_viewport=True
    group=root.vertex_groups.new(name="原底图实心体块（关闭遮罩可见）")
    group.add(list(range(len(root.data.vertices))),1.0,"REPLACE")
    mask=root.modifiers.new(name="保留原六角点 · 让出内凹窗洞",type="MASK")
    mask.vertex_group=group.name
    mask.invert_vertex_group=True
    for name,z,h in (("原界屋面",CAP-.069,.069),("原界筏底",.009,.029)):
        o=prism("政楼 · "+name,lot["polygon"],z,h,col,m["side"],m["edge"])
        walls["东"].attach(o,Matrix.Identity(4))
    for side,f in walls.items():
        c=collection("B018 · "+side+" | 窗轴和石基",col)
        section(f,c)
        base_panels(f,c)


def doors(f,c):
    f.start(c)
    x=f.door
    a,b=x-3.64,x+3.64
    # Low portal: large granite returns flank the doors, with the bronze
    # relief on the LEFT as seen from the library, not on a fictitious south door.
    f.return_wall("主门洞",a,b,BASE,BELT,-1.41,"base")
    f.block("门内衬","shade",a,b,-1.561,-1.512,LANDING-.043,BELT+.21)
    for sign in (-1,1):
        u=x+sign*3.168
        f.facing("折角石门垛","base",u-.474,u+.474,LANDING,BELT,1,3,-.854)
        f.box("门垛竖折面","base",x+sign*2.687,-1.128,(BELT+LANDING)/2,
              .139,.617,BELT-LANDING)
        f.box("壁灯底托","trim",x+sign*3.901,.032,3.564,.147,.09,.37)
        f.tube("壁灯罩","glow",(x+sign*3.901,.146,3.394),(x+sign*3.901,.146,3.737),.061,20)
        f.tube("壁灯端盖","steel",(x+sign*3.901,.146,3.375),(x+sign*3.901,.146,3.411),.064,20)
        f.box("门廊倒角收边","base",x+sign*3.974,.041,4.407,.668,.184,.772)
    f.facing("台眉横板","base",a,b,BELT-.011,4.482,8,1,.068)
    # No legible text on the tall reflective tablet at 004. Only its shape,
    # backing and unlettered coloured disk are retained.
    u=x-3.936
    f.box("竖牌背板","dark",u,.07,2.318,.472,.071,1.642)
    f.box("竖牌倒角","bronze",u,.122,2.318,.452,.034,1.615)
    f.tube("竖牌蓝影","ring",(u,.14,2.839),(u,.147,2.839),.149,36)
    # Three transoms above three double-leaf doors; each leaf has an
    # independent handle at the meeting stile, not two handles per leaf.
    w=5.30
    left=x-w/2
    pitch=w/6
    d=-1.229
    meet=2.963
    for i in range(6):
        u=left+(i+.5)*pitch
        f.box("主入口镜面门扇","lobby",u,d,(LANDING+meet)/2,pitch-.038,.086,meet-LANDING-.088)
        for side in (-1,1):
            f.box("主门镜钢立梃","inox",u+side*(pitch*.5-.036),d+.039,
                  (LANDING+meet)/2,.068,.115,meet-LANDING-.017)
        for z,h in ((LANDING+.074,.134),(meet-.067,.129)):
            f.box("门边镜钢","inox",u,d+.036,z,pitch-.013,.139,h)
        s=1 if i%2==0 else -1
        p=u+s*(pitch/2-.076)
        f.tube("主门长拉手","chrome",(p,d+.226,1.51),(p,d+.226,2.209),.019,16)
        for z in (1.555,2.164):
            f.tube("拉手短臂","chrome",(p,d+.078,z),(p,d+.241,z),.014,12)
        f.box("方形小贴","white",u+s*(pitch/2-.151),d+.046,2.135,.083,.005,.093)
    for i in range(3):
        f.box("三联上亮","lobby",left+(i+.5)*pitch*2,d,(meet+BELT)/2,
              pitch*2-.024,.076,BELT-meet)
    for i in range(4):
        f.box("联门竖包边","inox",left+i*pitch*2,d+.021,(meet+BELT)/2,.074,.122,BELT-meet)
    for h in (meet+.011,BELT-.012):
        f.box("联门横包边","inox",x,d+.038,h,w+.051,.143,.088)
    f.block("玄关石底板","base",a,b,-1.561,-.124,BELT-.093,BELT+.066)
    for i in range(3):
        f.tube("暗装筒灯","glow",(x+(i-1)*1.78,-.524,BELT-.105),
               (x+(i-1)*1.78,-.524,BELT-.088),.093,18)
    f.finish()


def canopy(f,c):
    f.start(c)
    x=f.door
    a=x-3.904
    w=7.808
    near,tip,roof=.095,2.914,4.552
    # 004/b: six glazed lanes, seven visible leading beam tips and
    # five inclined ties. Three converge on the central anchorage.
    for j in range(7):
        u=a+w*j/6
        for dz in (-.076,.076):
            f.box("挑篷翼缘","trim",u,(near+tip)*.5,roof+dz,.097,tip-near+.09,.029)
        f.box("挑篷腹板","steel",u,(near+tip)*.5,roof,.037,tip-near,.155)
        f.box("挑篷倒角端帽","steel",u,tip+.044,roof,.099,.038,.219)
        for j2 in (0,1):
            f.tube("雨篷端帽铆点","chrome",(u,tip+.047,roof-.058+j2*.116),
                   (u,tip+.081,roof-.058+j2*.116),.013,12)
    for k in range(4):
        s=near+k*(tip-near)/3
        f.box("挑篷横撑","trim",x,s,roof-.023,w,.052,.085)
    for j in range(6):
        for k in range(3):
            f.box("夹胶顶片","clear",a+w*(j+.5)/6,near+(k+.5)*(tip-near)/3,
                 roof+.113,w/6-.011,(tip-near)/3-.013,.023)
    for j in range(1,6):
        start=x+(-3.63 if j==1 else 3.63 if j==5 else 0)
        end=a+w*j/6
        if j in (1,3,5):
            f.box("拉索墙锚","steel",start,.079,6.958,.174,.16,.171)
        f.tube("斜撑拉索","steel",(start,.137,6.958),(end,tip-.043,roof+.13),.021,14)
        f.tube("下撑加粗套管","steel",(start*.068+end*.932,.137*.068+(tip-.043)*.932,
              6.958*.068+(roof+.13)*.932),(end,tip-.043,roof+.13),.034,14)
        f.box("挑篷销座","trim",end,tip-.048,roof+.13,.078,.094,.124)
    f.finish()


def approach(f,c):
    f.start(c)
    x=f.door
    a,b=x-3.64,x+3.64
    # Keep the landing recessed, and the final tread inside the innermost
    # 2 metres. The OSM court route remains clear of steps, ramp and rails.
    front=.467
    f.block("入口平台","riser",a,b,-1.541,front,.023,LANDING)
    run=.287
    rise=(LANDING-PAVE)/5
    for i in range(5):
        z=LANDING-i*rise
        left=a-i*.131
        right=b-.029
        start=front+i*run
        f.block("石阶立板","riser",left,right,start,start+run,.021,z-.029)
        f.block("石阶踏面","riser",left-.011,right+.011,start-.01,start+run+.023,z-.03,z)
        f.box("踏面压痕","edge",(left+right)/2,start+run-.029,z+.0004,right-left-.062,.012,.0018)
    # Ramp points north, at the right side of the portal when seen from 004.
    # This is a visual fit, not an estimate of statutory step or ramp gradients.
    d0,d1=.111,1.815
    start=b+.50
    end=start+8.18
    f.block("坡道上端","riser",b-.029,start,d0,d1,.02,LANDING-.002)
    f.slab("向北短坡","riser",start,end,d0,d1,.020,LANDING-.002,PAVE+.002)
    def high(u):return LANDING-.002-(u-start)/(end-start)*(LANDING-PAVE-.004)
    for d in (d0+.043,d1-.043):
        for i in range(10):
            u=start+(end-start)*i/9
            z=high(u)
            f.tube("坡道栏柱","steel",(u,d,z-.024),(u,d,z+.889),.023,14)
            f.tube("栏柱脚","chrome",(u,d,z-.012),(u,d,z+.022),.052,18)
        for h in (.621,.89):
            f.tube("坡道双层扶手","chrome",(start,d,high(start)+h),(end,d,high(end)+h),.021,16)
        for s,x0 in ((-1,start),(1,end)):
            for i in range(16):
                def arc(k):
                    theta=k*math.pi/16
                    return (x0+s*.119*math.sin(theta),d,high(x0)+.7555+.1345*math.cos(theta))
                f.tube("坡道栏端圆返","chrome",arc(i),arc(i+1),.021,12)
    f.finish()


def forecourt(f,c):
    # 004: pale pavers run along the library-facing wall, with narrow grass
    # islands and a gap on axis with the steps. Original map road is unedited.
    f.start(c)
    length=f.length
    width={"东":13.651,"南":6.842,"西翼":4.075,"内院":6.684}[f.side]
    z=PAVE if f.side=="东" else PAVE-.002 if f.side=="南" else PAVE-.004
    l,r=0,length
    if f.side=="南":
        l,r=-4.11,length+13.82
    f.block("院坪灰缝","joint",l,r,-.033,width,-.022,z-.015)
    n=round((r-l)/1.15)
    rows=round(width/.79)
    for j in range(rows):
        for i in range(n):
            u1=l+(r-l)*i/n
            u2=l+(r-l)*(i+1)/n
            f.block("花岗岩拼地","paver",u1+.004,u2-.004,j*width/rows+.004,
                    (j+1)*width/rows-.004,z-.016,z)
    if f.side=="东":
        strips=[(.08,8.64,1.481),(10.3,f.door-4.3,1.481),(f.door+12.85,length-.12,1.481)]
    elif f.side=="南":
        strips=[(.1,19.26,2.69),(19.93,f.length-.04,2.69)]
    else:
        strips=[]
    for i,(a,b,w) in enumerate(strips):
        f.block("草带","grass",a,b,.01,w,z,z+.058)
        for u in (a,b):
            f.box("草带短边","riser",u,w*.5,z+.031,.091,w,.065)
        tiles=math.ceil((b-a)/.871)
        for j in range(tiles):
            f.box("草带路沿","riser",a+(b-a)*(j+.5)/tiles,w,z+.031,(b-a)/tiles-.008,.115,.069)
    f.finish()


def flowerboxes(f,c):
    import random
    rng=random.Random(299166714)
    f.start(c)
    for u in (f.length*.55-.51,f.length*.55+3.87):
        d=2.79
        f.box("西门木箱","box",u,d,.376,1.34,.71,.621)
        f.box("覆土","soil",u,d,.695,1.31,.67,.025)
        for j in range(8):
            f.box("西门木箱竖条","soil",u+(j-3.5)*.158,d+.352,.383,.017,.015,.562)
        for j in range(74):
            x=u+rng.uniform(-.587,.587)
            y=d+rng.uniform(-.279,.279)
            h=rng.uniform(.712,.847)
            for name,k,z,r in (("箱植叶","leaf",h-.064,.096),("花团","red" if j%3 else "yellow",h,.051)):
                f.q.ellipsoid(f.name(name),f.m[k],x,-y,z,r,r*.82,r*.68,7,4)
    f.finish()


# Original geometric sans. Coordinates in a 1000-unit, y-down grid.
# Outlines are merged at stroke crossings before filling, so coincident
# brush strokes do not cancel each other under Blender's even/odd rule.
WORDS="综合办公楼"
OUTLINES={
    "综": (
        ((908,872),(972,828),(842,638),(778,682)),
        ((469,249),(871,249),(871,330),(949,330),(949,171),(674,171),(723,138),(663,48),(597,92),(650,171),(391,171),(391,330),(469,330)),
        ((641,609),(641,860),(627,871),(550,871),(550,949),(653,949),(719,900),(719,609),(940,609),(940,531),(420,531),(420,609)),
        ((850,449),(850,371),(490,371),(490,449)),
        ((348,837),(412,883),(552,683),(488,637)),
        ((37,416),(43,425),(206,408),(55,675),(72,696),(352,607),(328,533),(203,572),(374,269),(306,231),(253,324),(168,333),(285,108),(215,72)),
        ((364,807),(336,733),(76,833),(104,907)),
    ),
    "合": (
        ((367,156),(234,261),(57,359),(103,441),(286,339),(433,224),(502,141),(599,246),(756,350),(908,431),(952,349),(804,270),(661,174),(534,38),(500,70),(464,40)),
        ((277,907),(723,907),(723,920),(817,920),(817,533),(183,533),(183,920),(277,920)),
        ((277,627),(723,627),(723,813),(277,813)),
        ((720,457),(720,363),(280,363),(280,457)),
    ),
    "办": (
        ((887,729),(973,691),(843,401),(757,439)),
        ((393,403),(346,593),(262,751),(128,876),(192,944),(338,809),(434,627),(487,417),(491,347),(661,347),(643,763),(619,852),(604,863),(450,863),(450,957),(636,957),(701,908),(737,777),(759,253),(497,253),(507,83),(413,77),(402,253),(190,253),(190,347),(397,347)),
        ((106,603),(38,739),(122,781),(194,637),(245,453),(155,427)),
    ),
    "公": (
        ((702,319),(886,504),(954,436),(778,261),(682,87),(598,133)),
        ((339,576),(138,864),(150,885),(777,819),(839,924),(921,876),(819,703),(687,540),(613,600),(719,730),(318,772),(421,624),(523,400),(437,360)),
        ((220,273),(55,458),(125,522),(300,327),(393,130),(307,90)),
    ),
    "楼": (
        ((486,401),(371,468),(409,532),(534,459),(623,361),(623,510),(697,510),(697,369),(779,451),(914,514),(946,446),(821,389),(789,357),(930,357),(930,283),(697,283),(697,70),(623,70),(623,283),(400,283),(400,357),(526,357)),
        ((440,730),(612,797),(600,808),(406,886),(434,954),(640,872),(688,827),(703,833),(881,942),(919,878),(747,773),(780,743),(832,647),(940,647),(940,573),(596,573),(623,516),(557,484),(514,573),(390,573),(390,647),(479,647)),
        ((561,647),(748,647),(720,697),(672,742),(540,690)),
        ((750,218),(810,262),(900,142),(840,98)),
        ((504,266),(556,214),(456,114),(404,166)),
        ((107,514),(37,642),(103,678),(173,546),(193,499),(193,920),(267,920),(267,499),(331,582),(389,538),(267,377),(267,337),(380,337),(380,263),(267,263),(267,80),(193,80),(193,263),(70,263),(70,337),(181,337)),
    ),
}


def character(ch,m):
    curve=bpy.data.curves.new("行政楼楼牌 · 手拟粗黑 · "+ch,"CURVE")
    curve.dimensions="2D"
    curve.resolution_u=4
    curve.extrude=.0014
    curve.bevel_depth=.00009
    curve.bevel_resolution=2
    curve.fill_mode="BOTH"
    curve.materials.append(m["white"])
    for outline in OUTLINES[ch]:
        s=curve.splines.new("BEZIER")
        s.bezier_points.add(len(outline)-1)
        for bp,(x,y) in zip(s.bezier_points,outline):
            bp.co=((x-500)*.000172,(500-y)*.000167,0.)
            bp.handle_left_type=bp.handle_right_type="VECTOR"
        s.use_cyclic_u=True
    return curve


def courtyard_trees(walls,col):
    """Observed clusters at 004 and 057, not individually surveyed trees.

    Reuse only the local twig generator already in the master. All new points,
    forks, trunk and well meshes belong to B018, not to the road collection.
    """
    import random
    from refine_zhongbei_walk import leaves
    rng=random.Random(6664914)
    palette={"lime":bpy.data.materials["中北 · 树干石灰水"],
             "bark":bpy.data.materials["中北 · 灰褐色粗树皮"]}
    for number,(side,along,d,h,r) in enumerate((
        ("东",37.50,9.97,10.64,3.68),("东",48.18,9.64,11.62,3.48),
        ("内院",12.94,5.06,12.65,3.68),("内院",26.03,5.35,12.11,3.51))):
        f=walls[side]
        z=(PAVE if side=="东" else PAVE-.004)
        f.start(col)
        f.box("树池压条","riser",along,d,z+.007,1.31,1.26,.026)
        f.box("树池土面","soil",along,d,z+.021,1.16,1.12,.012)
        start=Vector((along,-d,z))
        sway=Vector((rng.uniform(-.43,.51),rng.uniform(-.61,.71),0))
        axis=[start+sway*t+Vector((.133*math.sin(5*t)*t,.197*math.sin(7*t+number)*t,h*t))
              for t in (0,.043,1.17/h,.28,.43,.63,.76,.94)]
        widths=[.228,.191,.175,.162,.135,.101,.068,.023]
        for j,(a,b) in enumerate(zip(axis,axis[1:])):
            f.q.tube(f.name("树干白裙" if j<2 else "树皮"),palette["lime" if j<2 else "bark"],
                     a,b,widths[j],widths[j+1],14)
        sprouts=[]
        for j in range(24):
            a=math.tau*j*.381966+rng.uniform(-.35,.43)
            t=j/23
            k=int(3.92*t)
            low=axis[3+k].lerp(axis[4+k],3.92*t-k)
            arm=r*(.61+.32*math.sin(t*math.pi))*(1-t*.17)*rng.uniform(.8,1.14)
            high=low+Vector((arm*math.cos(a),arm*math.sin(a),h*rng.uniform(.08,.17)))
            mid=low.lerp(high,.543)+Vector((-.15*math.sin(a),.15*math.cos(a),.323))
            radius=.078-.051*t
            f.q.tube(f.name("行道树骨干"),palette["bark"],low,mid,radius,radius*.62,9)
            f.q.tube(f.name("行道树骨干"),palette["bark"],mid,high,radius*.62,.013,7)
            for i in range(6):
                fork=mid.lerp(high,(i+.2)/6)
                az=a+(-1 if i%2 else 1)*rng.uniform(.36,1.27)
                tip=fork+Vector((math.cos(az),math.sin(az),rng.uniform(-.22,1.15)))*rng.uniform(.42,.87)
                f.q.tube(f.name("行道树细叉"),palette["bark"],fork,tip,.022,.009,6)
                for _ in range(3):
                    p=fork.lerp(tip,rng.uniform(.19,1.15))
                    p+=Vector((rng.uniform(-.16,.16),rng.uniform(-.16,.16),rng.uniform(-.23,.23)))
                    sprouts.append((p,rng.uniform(.72,1.34)))
        f.finish()
        graph=bpy.data.objects["中北路 · 林冠 %02d"%(1+number)].modifiers[0].node_group
        name=f.name("行道树冠%02d"%(1+number))
        leaves(col,graph,sprouts,name,rng)
        f.attach(col.objects[name],f.pose)


def signs(walls,col):
    # Mounting inferred relative to the nearest opening in 003/b, 005/b,
    # 056/f and 057/r. The white backing is offset down and to the right.
    m=walls["东"].m
    letters={ch:character(ch,m) for ch in WORDS}
    def plaque(f,u,h,width):
        f.start(col)
        scale=width/1.20
        f.box("磨砂白背牌","white",u+.081*scale,.048,h-.058*scale,
              width*.92,.084,.363*scale)
        # Asymmetrical rounded upper-right corner on a rectangular blue body.
        outline=[(-.60,-.18),(.60,-.18)]
        for j in range(15):
            theta=math.pi*j/28
            outline.append((.415+.185*math.cos(theta),-.005+.185*math.sin(theta)))
        outline.append((-.6,.18))
        count=len(outline)
        vs=[(u+x*scale,-d,h+z*scale) for d in (.092,.142) for x,z in outline]
        faces=[tuple(reversed(range(count))),tuple(range(count,2*count))]
        faces.extend((j,(j+1)%count,count+(j+1)%count,count+j) for j in range(count))
        f.q.surf(f.name("磨圆蓝面"),m["blue"],vs,faces)
        # Indicate a circular print zone only. English small print withheld;
        # no faux subtitle or made-up emblem. All components can be edited.
        for j in range(36):
            def arc(i):
                a=i*math.tau/36
                return (u+(.430+.066*math.cos(a))*scale,.146,h+(.038+.066*math.sin(a))*scale)
            f.tube("圆记外框","white",arc(j),arc(j+1),.012*scale,8)
        f.finish()
        for i,ch in enumerate(WORDS):
            ob=bpy.data.objects.new(f.name("楼牌 · "+ch),letters[ch])
            col.objects.link(ob)
            pose=Matrix((f.t,UP,f.n)).transposed().to_4x4()
            pose.translation=f.point(u+(-.462+.177*i)*scale,.146,h+.028*scale)
            f.attach(ob,pose)
            ob.scale=(scale,scale,1)
            ob["楼名原字"]=ch
            ob["字序"]=i+1
            ob["字形说明"]="可编辑手拟黑体；仅录可辨大字，不补英文小字和徽章内纹。"
    e=walls["东"]
    plaque(e,(e.bays[14][0]+e.bays[15][0])*.5,BELT+2.477,1.292)
    s=walls["南"]
    plaque(s,s.length-.91,BELT+2.208,1.277)
    w=walls["西翼"]
    plaque(w,w.length-1.878,BELT+2.023,1.424)
    w=walls["内院"]
    plaque(w,(w.bays[0][0]+w.bays[1][0])*.5,BELT+2.449,1.282)


def refine_admin_building(scene,parent,data):
    lot,=[r for r in data["buildings"] if r["archive_code"]=="B018"]
    root,=[o for o in scene.objects if o.get("档案编号")=="B018"]
    if root.get("地图ID")!="w299166714" or root.get("行政楼全景") or lot["key"]!=root["地图ID"]:
        raise ValueError("Use a pre-administration model containing the original B018 exactly once")
    assert len(lot["polygon"][0])==6 and abs(root["高度 m"]-22.7)<.01
    m=palette()
    walls={side:Wall(root,lot,side,m) for side in SIDES}
    e=walls["东"]
    assert 61.72<e.length<61.75 and e.t.y>.999 and e.n.x>.999
    col=collection(TITLE,parent)
    for k,v in (("校方图集",OFFICIAL),("校方照片",PHOTOGRAPH),("相邻校史馆",HISTORY),
                ("全景",TOUR),("站点",SOURCES),("底图",PLAN)):
        col[k]=v
    root["行政楼全景"]=SOURCES
    root["实景名称"]="综合办公楼（行政楼）"
    root["主门朝向"]="面向图书馆，东；东面从南起第六、七列下。"
    root["立面与楼层说明"]="沿用原六角点与七层估高；以东面 17 轴、南面 8 轴、内院 12 轴拟合。北端低细节。"
    root["精度说明"]="蓝牌只录可辨大字；石材、窗深、设备、坡道和屋顶细栏是视图拟合，非实测。"
    facade_core(scene,root,lot,walls,m,col)
    portal=collection("B018 · 主入口 | 东侧门厅及挑篷",col)
    doors(e,portal)
    canopy(e,portal)
    approach(e,portal)
    ground=collection("B018 · 台阶衔接 | 草带、铺地及西门花箱",col)
    for side in ("东","南","西翼","内院"):
        forecourt(walls[side],ground)
    flowerboxes(walls["西翼"],ground)
    courtyard_trees(walls,collection("B018 · 院内乔木 | 可编辑枝杈与叶簇",col))
    signs(walls,collection("B018 · 四面楼牌 | 可编辑轮廓",col))
    cams=collection("B018 · 静态观察",col)
    def view(key,f,p,q,lens):
        return camera(cams,"行政楼 · "+VIEW_NAMES[key],f.point(*p),f.point(*q),lens)
    views={
        "admin":view("admin",e,(-3.36,21.52,2.62),(17.34,-.028,11.41),18.75),
        "admin-door":view("admin-door",e,(e.door-1.06,11.72,1.757),(e.door+.234,-.32,3.361),32),
        "admin-wing":view("admin-wing",walls["南"],(49.3,10.95,2.29),(26,-6.2,10.3),19.5),
        "admin-sign":view("admin-sign",walls["南"],(33.584,4.244,5.43),(31.655,-.16,6.218),65),
        "admin-west":view("admin-west",walls["西翼"],(21.81,8.93,2.23),(13.97,-.386,3.78),25),
        "admin-court":view("admin-court",walls["内院"],(12.11,15.4,2.68),(25.12,-.3,8.68),19.2),
    }
    scene["行政楼全景细化"]="B018"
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
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    with gzip.open(args.layers,"rt") as stream:
        data=json.load(stream)
    bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()))
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    args.out.mkdir(parents=True,exist_ok=True)
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    if args.inspect:
        views={key:scene.objects["行政楼 · "+name] for key,name in VIEW_NAMES.items()}
    else:
        views=refine_admin_building(scene,parent,data)
        target=args.out.resolve()/"admin-study.blend"
        if target==args.base.resolve(): raise ValueError("Do not overwrite the source.")
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    if args.views:
        preview_filter(scene)
        scene.render.film_transparent=False
        scene.render.resolution_x=args.width
        scene.render.resolution_y=round(args.width/1.5)
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format="JPEG"
        scene.render.image_settings.quality=96
        scene.cycles.samples=args.samples
        scene.cycles.use_denoising=False
        for key in args.views:
            scene.camera=views[key]
            scene.render.filepath=str(args.out.resolve()/(key+".jpg"))
            bpy.ops.render.render(write_still=True,scene=scene.name)


if __name__=="__main__":
    main()
