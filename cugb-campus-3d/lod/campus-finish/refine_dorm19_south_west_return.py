"""B012 south court, west return: three pairs of windows per observed tier."""
from __future__ import annotations
from math import sin, cos, pi

import bpy
from mathutils import Vector

from refine_dorm19_south_entry import Parts,mat,root_of
from refine_dorm19_south_east_return import Return,retain_lintel_face

SCOPE="23i · 学19楼 · 南庭西返三组成对白窗"
TARGET="B012 · 南庭外观板块 8"
TAG="学19南庭西返 · "
CAVITY="B012 · 西返十八扇浅凹刀"
CUT="B012 · 西返低窗浅凹"
MASK="B012 · 西返原扁窗停显"
TRIM_BLADE="B012 · 西返旧件上段裁刀"
TRIM="B012 · 西返跨界旧窗裁上段"
LINTEL_FACE=TAG+"原浅色檐线可编辑前接"
LINTEL_DEPTH=.181
# x runs from the south end toward the inside corner. These are six
# separate openings, in three groups; they are not an east-side mirror.
BAYS=((5.754,1.49),(7.635,1.55),(10.569,1.60),(12.533,1.56),(15.403,1.43),(17.266,1.36))
ROWS=((5.428,6.698),(7.216,8.812),(10.057,11.711))
X0,X1,Z0,Z1=4.920,18.612,5.103,11.903
AIR=((0,0,.133),(0,2,-.27),(0,3,.157),(2,0,.254),(2,1,-.138),(2,2,.167),(2,3,.194))
PIPES=(4.971,8.769,13.933)
COLORS={
    "jamb":("窗龛暖暗石灰","795e49",.76,0.,None),
    "shadow":("窗后暗青灰深层","4a4c47",.82,0.,None),
    "offwhite":("白灰实见窗枢","cdd0c7",.49,.14,None),
    "pane":("阴影下青绿窗","52615a",.26,.07,None),
    "lightpane":("浅帘反光窗","739085",.35,.06,None),
    "lip":("极浅窗台与老室外机","adb0a4",.75,0.,None),
    "pipe":("照片奶白横竖管","c5c4ae",.62,.02,None),
    "vent":("外机灰青风罩","565c55",.68,.14,None),
}
EVIDENCE=(
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg",
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_f.jpg",
    "https://www.cugb.edu.cn/xyfg2/39118.jhtml",
)


def frame(r):
    ps=[r.matrix_world@r.data.vertices[i].co for i in (2,3)]
    f=Return(*ps)
    assert 19.35<f.w<19.36 and f.n.x>.999
    assert (ps[0]-Vector((169.362,280.705,.04))).length<.00008
    return f


def existing(r,f):
    c=bpy.data.collections[TARGET]
    old,=[o for o in c.objects if o.name.startswith("红砖整面")]
    assert old.parent==r
    groups,slices={},set()
    allowed=("凹庭白框封窗 · 玻璃","凹庭白框封窗 · 竖框","凹庭白框封窗 · 横框","白框封窗浅框","外挑封窗窗台")
    for o in c.objects:
        if not o.name.startswith(allowed):continue
        pts=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        assert len(pts)%8==0 and len(o.data.polygons)==6*(len(pts)//8) and o.parent==r
        ids=[]
        for i in range(0,len(pts),8):
            x,y,z=zip(*pts[i:i+8])
            if min(x)>X0 and max(x)<X1 and min(y)>-.021 and min(z)>3.92 and max(z)<11.91:
                if min(z)>=Z0:
                    ids.extend(range(i,i+8))
                elif z and max(z)>Z0:
                    slices.add(o)
        if ids:groups[o]=ids
    assert len(set(groups)|slices)==6 and slices
    return old,groups,slices


def _windows(p,panel):
    p.box(panel,"brick",X0,X1,-.045,.146,Z0,Z1)
    p.box(TRIM_BLADE,None,X0-.018,X1+.018,-.037,.762,Z0,6.50)
    for i,(z0,z1) in enumerate(ROWS):
        for j,(x,w) in enumerate(BAYS):
            a,b=x-w*.5,x+w*.5
            p.box(CAVITY,None,a,b,-.304,.247,z0,z1)
            p.box(TAG+"每窗浅凹实墙后截","shadow",a-.010,b+.012,-.325,-.295,z0-.009,z1+.006)
            for u,v in ((a,a+.032),(b-.031,b)):
                p.box(TAG+"红褐浅窗龛独立侧返","jamb",u,v,-.295,.128,z0+.008,z1-.010)
            p.box(TAG+"浅灰窗台薄缘","lip",a-.030,b+.036,-.289,.173,z0-.039,z0+.019)
            p.box(TAG+"黑石色细窗楣","jamb",a-.014,b+.016,-.039,.151,z1-.031,z1+.017)
            # Source 076/l shows blocks in pairs separated by a masonry
            # pier. Individual windows have an asymmetric central vertical
            # strip plus a separate upper light and short low small lights.
            ca=.47 if j in (0,2,5) else .57
            us=(a+.044,a+w*(ca-.143),a+w*(ca+.132),b-.043)
            h=z1-z0
            zs=(z0+.048,z0+h*(.244 if j%2==0 else .266),z0+h*.743,z1-.046)
            for t,(u,v) in enumerate(zip(us,us[1:])):
                for k,(l,h) in enumerate(zip(zs,zs[1:])):
                    paint="lightpane" if ((j+t+i*3+k)%5==2 and k in (1,2)) else "pane"
                    p.box(TAG+("偏浅帘色面" if paint=="lightpane" else "窗叶内置青灰玻璃"),paint,
                          u+.019,v-.018,-.143,-.110,l+.018,h-.016)
            for j2,u in enumerate(us):
                if j2 in (1,2):
                    p.box(TAG+"窗间分体纵梃低段","offwhite",u-.024,u+.024,-.128,-.066,zs[0]-.010,zs[2]+.011)
                    # The top sash uses its own less dense two-part divider;
                    # don't make nine perfectly interchangeable blocks.
                    if j2==1:
                        p.box(TAG+"窗间分体纵梃上亮条","offwhite",u-.016,u+.020,-.130,-.069,zs[2]-.015,zs[-1]+.013)
                else:
                    p.box(TAG+"窗侧整条银白边框","offwhite",u-.028,u+.026,-.133,-.059,z0+.019,z1-.023)
            for zz in zs:
                p.box(TAG+"可见全通窗横档","offwhite",us[0]-.024,us[-1]+.024,-.137,-.060,zz-.023,zz+.025)


def _pipes(p):
    h=5.151
    p.rod(TAG+"跨两跨度的实见奶白横管","pipe",(PIPES[0],.213,h),(PIPES[-1]+1.04,.213,h),.032)
    for u in PIPES:
        p.rod(TAG+"实见横管升向墙面的弯头","pipe",(u-.11,.213,h),(u,.213,h+.105),.030)
        p.rod(TAG+"横管上接奶白细竖管","pipe",(u,.213,h+.102),(u,.213,11.91),.026)
        for z in (5.229,6.633,7.971,9.936,11.605):
            p.box(TAG+"明管贴赭墙的固定配件","pipe",u-.047,u+.048,.141,.222,z-.028,z+.027)


def _ac(p):
    for k,j,dx in AIR:
        x=BAYS[j][0]+dx
        z=max(Z0+.141,ROWS[k][0]-.459)
        p.box(TAG+"实见的旧室外机壳体","lip",x-.306,x+.306,.139,.481,z,z+.384)
        y=.488
        u=x-.067;h=z+.196
        for i in range(14):
            a,b=2*pi*i/14,2*pi*(i+1)/14
            p.rod(TAG+"实见暗灰圆风口外圈","vent",(u+.132*cos(a),y,h+.132*sin(a)),
                  (u+.132*cos(b),y,h+.132*sin(b)),.008,6)
        for i in range(-3,4):
            q=.032*i
            half=(.121**2-q*q)**.5
            p.rod(TAG+"风口浅灰稀栅","vent",(u-half,y+.003,h+q),(u+half,y+.003,h+q),.006,5)
        for u0 in (x-.213,x+.214):
            p.rod(TAG+"两根挂墙的支托","offwhite",(u0,.141,z-.103),(u0,.465,z+.014),.018,6)


def apply_dorm19_south_west_return(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    r=root_of(scene)
    scene.view_layers[0].update()
    f=frame(r);old,groups,slices=existing(r,f)
    c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    mates={k:mat(*v) for k,v in COLORS.items()}
    for k,v in mates.items():v.name=TAG+COLORS[k][0]
    mates["brick"]=old.data.materials[0]
    part=Parts(f,c,r,mates)
    panel=TAG+"保留赭色墙的局部实景覆层"
    _windows(part,panel);_pipes(part);_ac(part)
    retain_lintel_face(part,"西",LINTEL_FACE,LINTEL_DEPTH)
    obs=part.flush()
    for name in (CAVITY,TRIM_BLADE):
        o=obs[name]
        o.display_type="WIRE";o.hide_render=True
        o.hide_set(True,view_layer=scene.view_layers[0])
    for o in (r,old,obs[panel]):
        n=o.modifiers.new(CUT,"BOOLEAN");n.operation="DIFFERENCE";n.solver="EXACT";n.object=obs[CAVITY]
    for o in slices:
        n=o.modifiers.new(TRIM,"BOOLEAN");n.operation="DIFFERENCE";n.solver="EXACT";n.object=obs[TRIM_BLADE]
    for o,ids in groups.items():
        g=o.vertex_groups.new(name=MASK);g.add(ids,1.,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True
    c["影像"]="\n".join(EVIDENCE)
    c["真实段"]="076/l 白框成对六窗、三排、奶白横管和它的上接细明管；上部模板、正门与侧道、跨楼廊桥未改。"
    c["估配边界"]="近照看得到的三排，下界5.103m（必须高于西架空5.05m），窗轴小尺度/管距/外机尺寸均估配。"
    c["旧模板整块遮罩"]=sum(len(ids)//8 for ids in groups.values())
    c["跨边界旧件"]=len(slices)
    scene.view_layers[0].update()
    return c
