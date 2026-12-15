"""B012 south-court east return, low photographed windows above the verified arcade."""
from __future__ import annotations

from math import cos, pi, sin

import bpy
from mathutils import Vector

from refine_dorm19_south_entry import Parts, mat, root_of

SCOPE="23h · 学19楼 · 南庭东返三排实景窗"
ARCADES="23b · 学19楼 · 东西侧有柱架空"
TARGET="B012 · 南庭外观板块 6"
TAG="学19南庭东返 · "
MASK="B012 · 东返低三排旧模板停显"
CUT="B012 · 东返低三排浅凹"
BLADE="B012 · 东返九窗局部刀"
TRIM_BLADE="B012 · 东返旧越界窗上段裁刀"
TRIM="B012 · 东返旧窄角示意件只截已证段"
BASE_RECESS="B012 · 东返外端旧灰基座局部裁刀"
BASE_CUT="B012 · 东返外端灰底停显"
END_X=12.141
END_Z=-.033
END_FACE=TAG+"实景外端通地赭色墙"
DARK_BAND=TAG+"外端可辨暗竖带 · 非玻璃"
LINTEL_FACE=TAG+"原浅色檐线可编辑前接"
LINTEL_DEPTH=.240
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
PHOTOS=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in ((63820795,"f"),(63820795,"r"),(63820796,"b"),(63820794,"b")))
# The full column sequence is only clear in 076/f+r together and in
# oblique 077/b. These are SIX distinct windows per tier, not three bays
# of uninterrupted glazing. Small spacing and depths are visual estimates.
AXES=(2.75,4.52,6.70,8.73,11.24,13.44)
WIDTH=(1.24,1.31,1.29,1.39,1.47,1.53)
LEVELS=((5.067,6.395),(7.168,8.786),(10.041,11.684))
X0,X1,Z0,Z1=1.69,19.255,4.852,11.903
AIR=((0,2,-.21),(0,3,-.12),(0,5,.147),(2,1,-.16),(2,2,.13),(2,3,-.15),(2,4,.13),(2,5,.07))
PIPES=(5.674,10.004,14.772)
MAT={
    "brick":("原砖暖赭靠光","a5663c",.82,0.,"bb7950"),
    "dark":("浅窗龛旧灰褐内层","726e63",.78,0.,None),
    "trim":("白灰有厚度铝窗框","c0c4bb",.53,.17,None),
    "strip":("窗底厚灰收口及外机箱","acaea4",.65,.03,None),
    "pane":("清灰青双层玻璃外观","4b615e",.25,.08,None),
    "pane2":("照片淡青灰窗帘反光","738f86",.37,.04,None),
    "pipe":("贴砖老白管细件","bdbdae",.61,.02,None),
    "fan":("旧外机深灰风口","575b55",.69,.10,None),
    "end_joint":("端墙同色暗细缝","825339",.86,0.,None),
    "band":("深褐窄竖带","4b4031",.84,0.,None),
}
OLD=("凹庭白框封窗 · 玻璃","凹庭白框封窗 · 竖框","凹庭白框封窗 · 横框","白框封窗浅框","外挑封窗窗台")
OPEN_OLD=("凹庭开敞竖带 ·",)
END_OLD=("底部公开视线内玻璃 ·","暗石立墩")



class Return:
    def __init__(self,a,b):
        self.a=a.copy();self.a.z=0
        self.t=(b-a).normalized()
        self.n=Vector((self.t.y,-self.t.x,0))
        self.w=(b-a).length
    def p(self,x,y,z): return self.a+self.t*x+self.n*y+Vector((0,0,z))
    def local(self,p):
        v=p-self.a
        return v.dot(self.t),v.dot(self.n),p.z


def frame(root):
    ps=[root.matrix_world@root.data.vertices[i].co for i in (4,5)]
    assert (ps[0]-Vector((206.445,300.833,.04))).length<.00008
    f=Return(*ps)
    assert 19.26<f.w<19.27 and f.n.x<-.999
    return f


def old_geometry(root,f):
    c=bpy.data.collections[TARGET]
    wall,=[o for o in c.objects if o.name.startswith("红砖整面")]
    assert wall.parent==root and wall.type=="MESH"
    masks={};slices=set()
    for o in c.objects:
        typ="window" if o.name.startswith(OLD) else "open" if o.name.startswith(OPEN_OLD) else "base" if o.name.startswith(END_OLD) else ""
        if not typ:continue
        assert o.parent==root and o.type=="MESH"
        world=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        assert len(world)%8==0 and len(o.data.polygons)==6*(len(world)//8)
        ids=[]
        for i in range(0,len(world),8):
            a,d,h=zip(*world[i:i+8])
            lo,hi=min(a),max(a);zz,zz1=min(h),max(h)
            direct=typ=="window" and lo>X0 and hi<X1 and zz>3.92 and zz1<Z1
            # No more bisecting the old first band at 4.852 m: the
            # apparent blue half-window was the leftover bottom of it.
            at_end=typ=="base" and hi>END_X and lo>5.25 and zz1<3.91
            if direct or at_end:ids.extend(range(i,i+8))
            if typ=="open" and hi>X0 and lo<5.06 and zz<Z1 and zz1>Z0:
                if zz>=3.812 and zz1<=Z1 and (lo>=X0 or "红砖暗背" not in o.name):
                    # Thin old balcony faces/cross rails are removed whole;
                    # leaving the lower edge at Z0 would make another false half-window.
                    ids.extend(range(i,i+8))
                else:
                    slices.add(o)
        if ids:masks[o]=ids
    assert masks and slices
    return wall,masks,slices


def end_plinth(root):
    ob,=[o for o in bpy.data.collections[TARGET].objects if o.name.startswith("底座深灰横段")]
    assert ob.parent==root
    return ob


def retain_lintel_face(g,side,name,depth):
    """Bring the verified face profile through the new skin without moving its root."""
    legacy=bpy.data.objects[f"B012 · 架空 {side} · 连续浅色檐线"]
    assert legacy.parent==g.r and len(legacy.data.vertices)==8
    us,ds,hs=zip(*(g.f.local(legacy.matrix_world@q.co) for q in legacy.data.vertices))
    assert .109<max(ds)<.118 and min(ds)<.078 and .046<max(hs)-min(hs)<.050
    g.m["lintel"]=legacy.data.materials[0]
    # The back of this short editable return penetrates the original metal
    # strip by 8mm; the trim behind it keeps every original vertex and ray.
    g.box(name,"lintel",min(us)+.002,max(us)-.002,.105,depth,min(hs)+.003,max(hs)-.003)


def glass_walls(g,brick_name):
    g.box(brick_name,"brick",X0,X1,-.040,.145,Z0,Z1)
    # The outside tail, unlike the central entrance's dark panels, is a
    # solid, warm wall down to grade. The short recess band stops above it.
    g.box(END_FACE,"brick",END_X,X1,-.024,.145,END_Z,Z0)
    g.box(BASE_RECESS,None,END_X-.027,X1+.044,-.044,.488,END_Z-.050,3.890)
    g.box(DARK_BAND,"band",15.94,16.348,.141,.150,4.474,11.886)
    for h in (.961,2.196,3.498,4.299):
        g.box(TAG+"端墙同色细分缝","end_joint",END_X+.061,X1-.024,.143,.149,h-.005,h+.005)
    for h in (6.618,9.176,11.837):
        g.box(TAG+"淡赭分层浅灰缝","dark",X0+.004,X1-.004,.142,.148,h-.007,h+.007)
    g.rod(TAG+"梁前奶白横管","pipe",(2.555,.222,4.973),(14.772,.222,4.973),.025)
    for x in PIPES:
        g.rod(TAG+"照片白色明管","pipe",(x,.215,4.987),(x,.215,11.881),.026)
        for z in (5.194,6.291,7.574,8.872,10.126,11.477):
            g.box(TAG+"明管贴墙小扣","pipe",x-.052,x+.052,.141,.216,z-.029,z+.029)
    for row,(z0,z1) in enumerate(LEVELS):
        for j,x in enumerate(AXES):
            width=WIDTH[j]
            a,b=x-width*.5,x+width*.5
            g.box(BLADE,None,a,b,-.312,.277,z0,z1)
            g.box(TAG+"浅龛成像哑灰后封","dark",a-.012,b+.012,-.331,-.299,z0-.011,z1+.011)
            for x0,x1 in ((a,a+.040),(b-.041,b)):
                g.box(TAG+"窗口实际浅进深内侧","dark",x0,x1,-.291,.119,z0+.006,z1-.006)
            g.box(TAG+"浅雾灰窗台","strip",a-.034,b+.034,-.299,.223,z0-.055,z0+.024)
            g.box(TAG+"浅雾灰窗上薄压边","strip",a-.019,b+.018,-.036,.162,z1-.032,z1+.018)
            us=(a+.051,a+width*(.324 if j%2==0 else .282),b-width*.295,b-.052)
            lev=(z0+.047,z0+(z1-z0)*.281,z0+(z1-z0)*.737,z1-.052)
            for ii,(u,v) in enumerate(zip(us,us[1:])):
                for k,(h,p) in enumerate(zip(lev,lev[1:])):
                    knd="pane2" if ((row*3+j+ii*2+k)%6==2 and k==1) else "pane"
                    g.box(TAG+"窗格明暗玻璃"+(" · 淡帘" if knd=="pane2" else ""),knd,
                          u+.017,v-.017,-.159,-.128,h+.020,p-.014)
            for u in us:
                g.box(TAG+"实见浅银白竖梃","trim",u-.022,u+.022,-.150,-.071,z0+.038,z1-.038)
            for z in lev:
                g.box(TAG+"上亮与低横框","trim",us[0]-.026,us[-1]+.023,-.151,-.069,z-.022,z+.022)
    for row,j,offset in AIR:
        x=AXES[j]+offset
        z=max(LEVELS[row][0]-.48,Z0+.177)
        g.box(TAG+"有据的凸出空调外机","strip",x-.309,x+.310,.141,.465,z,z+.367)
        c=x-.105
        for i in range(12):
            a=2*pi*i/12;b=2*pi*(i+1)/12
            g.rod(TAG+"外机风口圆圈","fan",(c+.120*cos(a),.472,z+.187+.120*sin(a)),
                  (c+.120*cos(b),.472,z+.187+.120*sin(b)),.009,5)
        for i in range(-3,4):
            h=.034*i
            w=(.115**2-h**2)**.5
            g.rod(TAG+"旧外机细风网","fan",(c-w,.473,z+.187+h),(c+w,.473,z+.187+h),.006,5)
        for u in (-.21,.21):
            g.rod(TAG+"撑回砖面的外机座","trim",(x+u,.138,z-.061),(x+u,.446,z-.007),.016,6)


def apply_dorm19_south_east_return(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    r=root_of(scene)
    scene.view_layers[0].update()
    f=frame(r)
    old,masks,slices=old_geometry(r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    brick=TAG+"同一暖赭墙的浅覆层"
    mates={k:mat(n,rgb,rough,metal,light) for k,(n,rgb,rough,metal,light) in MAT.items() if k!="brick"}
    mates["brick"]=old.data.materials[0]
    g=Parts(f,c,r,mates)
    glass_walls(g,brick)
    retain_lintel_face(g,"东",LINTEL_FACE,LINTEL_DEPTH)
    # Early blocks protrude through the photogrammetric lower boundary.
    # Keep their exact lower remnants; only their upper portions are obsolete.
    g.box(TRIM_BLADE,None,X0,5.04,-.043,.860,Z0,Z1)
    native=g.flush()
    cut=native[BLADE]
    cut.display_type="WIRE";cut.hide_render=True
    cut.hide_set(True,view_layer=scene.view_layers[0])
    cut["约束"]="低窗真浅凹、无室内；上部与两侧不延展"
    for o in (r,old,native[brick]):
        p=o.modifiers.new(CUT,"BOOLEAN")
        p.operation="DIFFERENCE";p.solver="EXACT";p.object=cut
    trim=native[TRIM_BLADE]
    trim.display_type="WIRE";trim.hide_render=True
    trim.hide_set(True,view_layer=scene.view_layers[0])
    outer=native[BASE_RECESS]
    outer.display_type="WIRE";outer.hide_render=True
    outer.hide_set(True,view_layer=scene.view_layers[0])
    p=end_plinth(r).modifiers.new(BASE_CUT,"BOOLEAN")
    p.operation="DIFFERENCE";p.solver="EXACT";p.object=outer
    for o in slices:
        p=o.modifiers.new(TRIM,"BOOLEAN")
        p.operation="DIFFERENCE";p.solver="EXACT";p.object=trim
    for o,ids in masks.items():
        group=o.vertex_groups.new(name=MASK)
        group.add(ids,1.,"REPLACE")
        p=o.modifiers.new(MASK,"MASK")
        p.vertex_group=group.name;p.invert_vertex_group=True
    c["影像"]="\n".join(PHOTOS)
    c["确证范围"]="076/f+r及077/b证实南庭东墙三对独立低窗，末端原状赭色通地。清除旧大窗与误灰底，仅保留有据的窄暗竖带，不改架空与上段。"
    c["精度说明"]="轴宽、分格、标高和管线估配；外端只改实墙不加门窗，不改变原架空净洞。"
    c["旧件数"]=sum(len(ids)//8 for ids in masks.values())
    c["保留舱底原样的越界旧件"]=len(slices)
    scene.view_layers[0].update()
    return c
