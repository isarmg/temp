"""B012's photographed south middle, with the real low central crossbar roof."""
from __future__ import annotations

from math import pi,sin,cos
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of,frame,PANO

SCOPE="23q · 学19楼 · 南庭中墙实景及较低横屋面"
TAG="学19南中墙 · "
SOUTH="B012 · 南庭外观板块 7"
NORTH="B012 · 成府路 · 中央退进北墙"
ROOF_TOOL=TAG+"中央横屋面差集刀"
EDGE_TOOL=TAG+"南中墙旧跨格局部裁刀"
ROOF_MOD="B012 · 中央横屋面可逆降低"
EDGE_MOD="B012 · 南中墙范围内旧墙饰停显"
MASK="B012 · 南中墙及原北中越顶旧窗停显"
LEFT,RIGHT=-14.631,14.638
LOW=4.392
CUT_Z=33.610
ROOF_Z=33.683
PARAPET=34.007
NORTH_D=-17.980
AXES=(LEFT,-8.934,-3.019,3.013,8.933,RIGHT)
LOW_ROWS=((5.048,6.918),(7.940,9.912),(10.961,12.937))
HIGH_ROWS=(13.749,17.067,20.429,23.793,27.128,30.435,33.764)
RIB_TOP=34.326
OUTER_PAIRS=(
    ((.068,.448),(.550,.929)),((.069,.451),(.553,.931)),((.069,.452),(.546,.930)),
    ((.068,.450),(.551,.929)),((.075,.452),(.548,.917)),
)
# Topological inset from 075/076 and north street/photo: two high outer
# blocks plus a continuous, lower connecting middle. Subsidiary jog lengths
# are visual fits, not a surveyed roof or a satellite altitude estimate.
PERIMETER=((LEFT,.527),(LEFT,-7.554),(-17.899,-7.554),(-17.899,-12.274),
           (-19.298,-12.274),(-19.298,-18.225),(16.455,-18.225),
           (16.455,-11.906),(RIGHT,-11.906),(RIGHT,.527))
ROOF_RING=((LEFT+.016,.005),(LEFT+.016,-7.568),(-17.883,-7.568),(-17.883,-12.288),
           (-19.254,-12.288),(-19.254,NORTH_D+.029),(16.399,NORTH_D+.029),
           (16.399,-11.921),(RIGHT-.016,-11.921),(RIGHT-.016,.005))
PANO_SOURCES=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in (
    (63820795,"l"),(63820795,"f"),(63820795,"u"),(63820794,"r"),(63820794,"u"),
    (63820808,"l"),(63820808,"u"),
))
HISTORIC="https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html"
MATERIALS={
    "wall":("暖赭细砂石表层","a36537",.86,0.,"c68348"),
    "rib":("立面砖分轴浅赭凸条","a96a3e",.84,0.,"c28755"),
    "reveal":("暖赭砖窗龛侧壁","875a3b",.86,0.,None),
    "rust":("赭砖竖缝和地脚暗线","825437",.88,0.,None),
    "charcoal":("烟灰蓝连续厚边","444b4c",.71,.04,None),
    "highlight":("开口边压板柔灰","555b58",.73,.05,None),
    "skirt":("窗下哑暗金属裙带","323535",.78,.05,None),
    "rail":("暗窗裙水平细条","72736c",.72,.14,None),
    "topframe":("上段浅米灰铝框","bec2ae",.60,.11,None),
    "lowframe":("下段浅灰白铝框","c1c2ad",.60,.08,None),
    "glass":("较暗绿蓝窗片","3d5756",.30,.08,None),
    "glass2":("浅青灰反光窗片","617b75",.30,.08,None),
    "glass3":("深绿暗帘低反光片","303e3c",.49,0.,None),
    "back":("窗后非室内的模糊暗界","596057",.90,0.,None),
    "sill":("薄灰窗底收边","96978b",.72,.10,None),
    "ac":("浅米灰有固定脚外机","b3b0a1",.81,0.,None),
    "fan":("外机扇网及通风细缝","696c62",.87,.07,None),
    "pipe":("真实浅管线","b9b7a5",.76,.07,None),
    "roof":("可辨中央灰色平顶面","76776e",.92,0.,"898980"),
    "rim":("屋面短压边近灰顶","8d8c7a",.86,0.,"9f9f8e"),
    "north":("原北中简化暖砖同色收头","a26148",.88,0.,"b97d64"),
}
SOUTH_OLD=("凹庭白框封窗 ·","白框封窗浅框","外挑封窗窗台")
NORTH_OLD=("学19北中 · 深色凸窗带","学19北中 · 灰色薄凸窗台",
           "学19北中 · 上区青灰封窗","学19北中 · 赭色竖间墙","学19北 · 藏入上沿")


def row_pair(i,lower=False):
    l,r=AXES[i:i+2];w=r-l
    if lower:
        return ((l+w*.105,l+w*.423),(l+w*.568,l+w*.893))
    return tuple((l+w*a,l+w*b) for a,b in OUTER_PAIRS[i])


def low_unit(i,j,which):
    l,h=LOW_ROWS[j];a,b=row_pair(i,True)[which]
    # Subtle real-photo variation without moving the five continuous axes.
    nudge=(.0,-.035,.021,.035,-.013)[i]
    return a+nudge,b+nudge,l+(i%2)*.025,h+(i%2)*.019


def high_unit(i,j,which):
    l,h=HIGH_ROWS[j:j+2];a,b=row_pair(i)[which]
    return a,b,l+1.247,l+2.607


def _prism(g,name,k,points,lo,hi):
    if sum(x*v-u*y for (x,y),(u,v) in zip(points,points[1:]+points[:1]))>0:
        points=tuple(reversed(points))
    n=len(points)
    verts=[g.f.p(x,y,z) for z in (lo,hi) for x,y in points]
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    g.mesh(name,k,verts,faces)


def _legacy(scene,r,f):
    south=bpy.data.collections[SOUTH];north=bpy.data.collections[NORTH]
    sw,=[o for o in south.objects if o.name.startswith("红砖整面")]
    line,=[o for o in south.objects if o.name.startswith("层间浅色窄线")]
    nw,=[o for o in north.objects if o.name.startswith("学19北 · 暖橙墙身")]
    masks={};candidates=[]
    for o in (*south.objects,*north.objects):
        issouth=any(o.name.startswith(k) for k in SOUTH_OLD) and o in south.objects[:]
        isnorth=any(o.name.startswith(k) for k in NORTH_OLD) and o in north.objects[:]
        if not(issouth or isnorth):
            continue
        assert o.type=="MESH" and o.parent==r
        pp=[f.local(o.matrix_world@p.co) for p in o.data.vertices]
        assert len(pp)%8==0 and len(o.data.polygons)==len(pp)//8*6,o.name
        ids=[]
        for i in range(0,len(pp),8):
            xx,dd,zz=zip(*pp[i:i+8])
            if issouth:
                wanted=min(xx)>LEFT and max(xx)<RIGHT and max(zz)>LOW
                if not wanted and min(xx)<RIGHT and max(xx)>LEFT and max(zz)>LOW:
                    candidates.append((o.name,min(xx),max(xx),min(zz),max(zz)))
            else:
                wanted=max(zz)>CUT_Z and min(zz)>32.30
            if wanted:ids.extend(range(i,i+8))
        if ids:masks[o]=tuple(ids)
    assert not candidates,candidates
    assert all(scene.objects.get(o.name)==o for o in (sw,line,nw,*masks))
    assert sum(o in north.objects[:] for o in masks)>=4 and sum(o in south.objects[:] for o in masks)>=5
    return sw,line,nw,masks


def _modifier(o,name,cutter):
    m=o.modifiers.new(name,"BOOLEAN")
    m.solver="EXACT";m.object=cutter;m.operation="DIFFERENCE"
    return m


def _shelf(g,name,k,a,b,z0,z1,wall_d=.155):
    if b-a>1.e-6 and z1-z0>1.e-6:
        g.box(TAG+name,k,a,b,-.018,wall_d,z0,z1)


def _glazing(g,a,b,l,h,top,i,j,side):
    s=.040 if top else .044
    depth=.442 if top else .052
    front=.485 if top else .115
    tag="凹收上段" if top else "砖龛低段"
    # It is a real recessed solid surround, not a painted array on the wall.
    _shelf(g,"窗龛深处实体背衬","back",a-.007,b+.007,l-.007,h+.009,depth-.045)
    cuts=(a+.031,a+(b-a)*(.513 if (i+j+side)%3==0 else .484),b-.031)
    zcuts=(l+.033,l+(h-l)*(.633 if j%2==0 else .606),h-.033) if not top else (l+.032,h-.032)
    for k,x in enumerate(cuts):
        if top and (i+side+3*j)%11==0 and k==1:x+=.031
        g.box(TAG+tag+"竖梃","topframe" if top else "lowframe",x-s*.47,x+s*.53,depth-.011,front,l+.011,h-.010)
    for z in zcuts:
        g.box(TAG+tag+"横梃","topframe" if top else "lowframe",cuts[0]-.024,cuts[-1]+.025,depth-.009,front,z-s*.50,z+s*.50)
    for k,(a0,b0) in enumerate(zip(cuts,cuts[1:])):
        for m,(z0,z1) in enumerate(zip(zcuts,zcuts[1:])):
            material=("glass" if (5*i+9*j+3*k+side+m)%7<3 else "glass2"
                      if (3*i+5*j+k+2*side+m)%11>2 else "glass3")
            g.box(TAG+("上段独立内缩玻璃" if top else "低段独立内缩玻璃"),material,
                  a0+s*.40,b0-s*.40,depth-.020,depth+.002,z0+s*.40,z1-s*.40)


def _low(g):
    _shelf(g,"窗下连续赭砖裙墙","wall",LEFT,RIGHT,LOW,LOW_ROWS[0][0])
    for k in range(5):
        a,b=AXES[k:k+2]
        for j in range(3):
            l0,h0=LOW_ROWS[j]
            (x1,x2,l,h),(y1,y2,ll,hh)=tuple(low_unit(k,j,i) for i in range(2))
            assert l==ll and h==hh
            _shelf(g,"实砌暖砖垂面","wall",a,b,l0-.008,l)
            for u,v in ((a,x1),(x2,y1),(y2,b)):
                _shelf(g,"实砌暖砖垂面","wall",u,v,l,h)
            stop=LOW_ROWS[j+1][0] if j<2 else HIGH_ROWS[0]+.044
            _shelf(g,"实砌暖砖横带","wall",a,b,h,stop)
            for i,(u,w) in enumerate(((x1,x2),(y1,y2))):
                for p,q in ((u-.023,u+.011),(w-.011,w+.023)):
                    _shelf(g,"实凹窗龛砖返口","reveal",p,q,l+.004,h-.005,.161)
                g.box(TAG+"低窗浅灰实体窗底","sill",u-.039,w+.040,.044,.224,l-.078,l+.004)
                _glazing(g,u,w,l,h,False,k,j,i)
            # The highest pale row has the ten clearly visible AC boxes.
            if j!=2:continue
            for i,(u,w) in enumerate(((x1,x2),(y1,y2))):
                x=(u+w)*.5+(-.092 if i else .066)
                z=l-.374
                g.box(TAG+"十块实见独立空调外机","ac",x-.354,x+.354,.186,.483,z-.239,z+.191)
                for t in (-.242,.204):
                    g.box(TAG+"外机灰脚连接砖墙","fan",x+t-.034,x+t+.034,.118,.474,z-.285,z-.224)
                ring=[(x-.081+.130*cos(t*2*pi/14),z-.013+.130*sin(t*2*pi/14)) for t in range(14)]
                for p,q in zip(ring,ring[1:]+ring[:1]):
                    g.rod(TAG+"外机风口浅网","fan",(p[0],.491,p[1]),(q[0],.491,q[1]),.011,6)
                for t in (-.093,-.047,0.,.047,.093):
                    dx=(.118**2-t*t)**.5
                    g.rod(TAG+"外机风口浅网","fan",(x-.081-dx,.493,z-.013+t),(x-.081+dx,.493,z-.013+t),.004,5)
    for k,x in enumerate(AXES):
        if k in (0,5):continue
        for off in (-.074,.054):
            g.rod(TAG+"下段铝灰贴墙立管","pipe",(x+off,.205,LOW+.079),(x+off,.205,13.931),.019,7)
            for z in (5.23,8.31,11.21):
                g.box(TAG+"立管贴墙短卡","pipe",x+off-.037,x+off+.034,.145,.213,z-.023,z+.021)


def _top(g):
    for i in range(5):
        a,b=AXES[i:i+2]
        v,w=a+.273,b-.276
        r=(v+w)*.5
        _shelf(g,"深灰样式两边的连续赭柱","rib",a,v+.026,HIGH_ROWS[0],PARAPET-.010,.253)
        _shelf(g,"深灰样式两边的连续赭柱","rib",w-.023,b,HIGH_ROWS[0],PARAPET-.010,.252)
        for x in (v+.055,w-.052,r):
            wd=.169 if x==r else .088
            g.box(TAG+"连续蓝铅灰分窗竖肋","highlight" if x==r else "charcoal",
                  x-wd,x+wd,.114,.741 if x==r else .673,HIGH_ROWS[0]-.075,RIB_TOP-(.092 if x!=r else 0))
        for j,(l,h) in enumerate(zip(HIGH_ROWS,HIGH_ROWS[1:])):
            aa,bb,lo,hi=high_unit(i,j,0)
            cc,dd,l2,h2=high_unit(i,j,1)
            assert abs(lo-l2)+abs(hi-h2)<1.e-8
            for x0,x1 in ((v,aa),(bb,cc),(dd,w)):
                _shelf(g,"厚灰实际两窗间与边缘嵌柱","charcoal",x0,x1,lo,hi,.623)
            _shelf(g,"照片暗灰楼层腰板","charcoal",v,w,l,l+.295,.663)
            _shelf(g,"窗下非玻璃的凹进裙板","skirt",v,w,l+.297,lo+.016,.411)
            _shelf(g,"窗上深灰压口","charcoal",v,w,hi-.010,h,.607)
            for x0,x1 in ((aa,bb),(cc,dd)):
                for z in (l+.455,l+.646,l+.784):
                    g.box(TAG+"窗下灰色水平细线","rail",x0+.022,x1-.023,.418,.449,z-.010,z+.012)
                g.box(TAG+"上段实收口灰窗台","highlight",x0-.024,x1+.022,.177,.609,lo-.106,lo-.008)
                _glazing(g,x0,x1,lo,hi,True,i,j,x0==cc)


def _roof(g):
    _prism(g,ROOF_TOOL,None,PERIMETER,CUT_Z,46.04)
    g.box(EDGE_TOOL,None,LEFT+.001,RIGHT-.001,-.041,.867,LOW,46.041)
    _prism(g,TAG+"中央连续灰色平屋面","roof",ROOF_RING,CUT_Z-.016,ROOF_Z)
    # Parapets follow the front and back of this lower roof, not the wings.
    g.box(TAG+"南侧赭色短女儿墙","wall",LEFT,RIGHT,-.205,.165,33.657,PARAPET-.064)
    g.box(TAG+"南中檐浅灰压顶","rim",LEFT-.022,RIGHT+.016,-.219,.186,PARAPET-.067,PARAPET)
    g.box(TAG+"北中旧墙裁接收头","north",-19.270,16.428,-18.090,-17.786,33.574,PARAPET-.074)
    g.box(TAG+"北中低屋面窄压顶","rim",-19.291,16.449,-18.116,-17.755,PARAPET-.077,PARAPET-.008)
    # Weather joints and air-water channels are not added without roof detail.
    for (a,d0,b,d1) in (
        (LEFT-.060,-7.55,LEFT+.020,-.028),
        (RIGHT-.020,-11.902,RIGHT+.055,-.028),
        (-17.936,-12.279,-17.870,-7.550),
        (-19.302,-17.943,-19.240,-12.272),
        (16.384,-17.947,16.440,-11.905),
    ):
        g.box(TAG+"可见高翼与低屋之间暖赭内返","rib",a,b,d0,d1,ROOF_Z-.010,44.522)


def apply_dorm19_south_middle(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    sw,line,nw,masks=_legacy(scene,r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    mats={k:mat(*args) for k,args in MATERIALS.items()}
    for k,m in mats.items():m.name=TAG+MATERIALS[k][0]
    g=Parts(f,c,r,mats);_roof(g);_low(g);_top(g);obj=g.flush()
    for name in (ROOF_TOOL,EDGE_TOOL):
        o=obj[name];o.hide_render=True;o.display_type="WIRE";o.hide_set(True,view_layer=v)
    for o in (r,nw):_modifier(o,ROOF_MOD,obj[ROOF_TOOL])
    for o in (sw,line):_modifier(o,EDGE_MOD,obj[EDGE_TOOL])
    for o,ids in masks.items():
        a=o.vertex_groups.new(name=MASK);a.add(ids,1.,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK");mod.vertex_group=a.name;mod.invert_vertex_group=True
    c["南北互证"]= "\n".join((*PANO_SOURCES,HISTORIC))
    c["范围"]="南庭 i7 两侧原敞开竖格之间：低三排和高六排成对窗；中央独立的低连接屋面跨至北侧退进。北中只退掉越顶的原推测窗排，不视作重建北面。"
    c["估配"]="中央面约33.68 m（压沿约34.0 m），以原两翼顶约44.79 m为相对参照。两站照片和北街旧照证高低，航片只证屋面平面；节点细尺寸不是测量。"
    c["北中不补猜测"]="仅停显与低屋面冲突的旧高窗、按旧色补一条顶部收口；保留低五层、北侧两翼和地下原状。"
    c["旧件可恢复数"]=sum(len(ids)//8 for ids in masks.values())
    v.update()
    return c
