"""Photo-verified recessed column-and-beam pockets at B012's eastern SOUTH inner corner.

The face belongs to the central wall (i7), perpendicular to the i6 paired
windows. It does not replace anything on i6, through the roof or at grade.
"""
from __future__ import annotations
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of,frame,PANO

SCOPE="23o · 学19楼 · 南庭东内角敞开柱梁格"
TAG="学19东内角 · "
TARGET="B012 · 南庭外观板块 7"
BLADE=TAG+"独立开口裁刀"
EDGE=TAG+"跨格浅线裁刀"
CUT="B012 · 南墙i7东角局部退进"
TRIM="B012 · 东角旧跨格浅线停显"
MASK="B012 · 东角凸窗栏旧模板停显"
LEFT,RIGHT=14.637,18.742
MOUTH=(15.063,18.233)
FRONT=.162
REAR=-1.646
LEVEL=(4.446,7.595,10.666,13.814,16.893,19.973,23.052,26.132,29.221,32.301,35.395,38.476,41.60,44.634)
ALPHAS=(
    (.388,.104),(.468,.119),(.441,.123),(.423,.112),(.408,.105),(.394,.109),
    (.378,.121),(.379,.121),(.407,.110),(.380,.101),(.419,.108),(.392,.112),(.406,.141),
)
# Only these reopened portions show discernible interior elements in the oblique
# public camera; this is not enough evidence for a complete interior floor plan.
DETAILS={0:"暗青矮挡",1:"暗青矮挡和斜件",2:"灰青后栏和斜件",3:"灰青后栏",4:"灰青后栏"}
PHOTOS=tuple(PANO+f"{a}/imgs/mobile_{f}.jpg" for a,f in (
    (63820795,"f"),(63820795,"r"),(63820795,"u"),(63820794,"r"),(63820794,"b"),(63820794,"u")
))
COLORS={
    "wall":("转角暖橙真石漆和柱梁","a56b41",.83,0.,"b47d52"),
    "reveals":("竖返阴影同暖砖色","805d42",.85,0.,"966c50"),
    "ceil":("照片阴影里的厚梁底","755b45",.87,0.,None),
    "back":("无证实内部尽头的中性退进","514237",.94,0.,None),
    "floor":("退进可见水泥层板","706d5d",.83,0.,"7a7664"),
    "muted":("只在低段深处可见的暗青矮挡","506566",.72,.07,None),
    "rail":("低段灰青细杆","788887",.66,.20,None),
    "diagonal":("照片低段亮灰斜件","8a8a80",.76,0.,None),
    "joint":("柱梁赭色压条细缝","895933",.84,0.,None),
}

def rows():
    return tuple((a+s,b-t) for (a,b),(s,t) in zip(zip(LEVEL,LEVEL[1:]),ALPHAS))

def existing(scene,root,f):
    c=bpy.data.collections[TARGET]
    walls=[o for o in c.objects if o.name.startswith("红砖整面")]
    ribbons=[o for o in c.objects if o.name.startswith("层间浅色窄线")]
    assert len(walls)==len(ribbons)==1
    masks={};crossing=set()
    for o in c.objects:
        if not o.name.startswith("凹庭开敞竖带 ·"):continue
        assert o.parent==root and len(o.data.vertices)%8==0 and len(o.data.polygons)==6*len(o.data.vertices)//8
        coords=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        ids=[]
        for n in range(0,len(coords),8):
            x,d,z=zip(*coords[n:n+8])
            # There are TWO old branches sharing these meshes; never hide a
            # full object or touch the western branch. The low mouth starts
            # higher than the old panel’s first fake glass.
            if LEFT<min(x)<max(x)<RIGHT and max(z)>4.375:
                if min(z)>=4.375:ids.extend(range(n,n+8))
                else:crossing.add(o)
        if ids:masks[o]=ids
    assert all(o.parent==root and scene.objects.get(o.name)==o for o in (*walls,*ribbons,*masks))
    assert len(masks)==7
    return walls[0],ribbons[0],masks,crossing

def _cut(obj,name,blade):
    m=obj.modifiers.new(name,"BOOLEAN")
    m.solver="EXACT";m.operation="DIFFERENCE";m.object=blade
    return m

def _scene(g):
    u,w=MOUTH
    g.box(EDGE,None,LEFT+.004,RIGHT+.041,-.13,.891,4.375,44.706)
    # Integral piers between confirmed frame and existing neighboring wall.
    for a,b in ((LEFT-.035,u+.003),(w-.005,RIGHT)):
        g.box(TAG+"贯通赭色外柱","wall",a,b,-.021,FRONT,LEVEL[0]-.027,LEVEL[-1])
        for z in LEVEL:
            if z+0.018<LEVEL[-1]:
                g.box(TAG+"同赭色柱脚浅分缝","joint",a+.017,b-.021,FRONT-.002,FRONT+.004,z-.004,z+.005)
    for i,(lo,hi) in enumerate(rows()):
        floor=LEVEL[i]
        # Independently open cuts through both shallow overlay and actual
        # main shell: viewport sees the depth and side returns, not a card.
        g.box(BLADE,None,u,w,REAR-.021,.501,lo,hi)
        g.box(TAG+"有实进深的赭色下梁","wall",u-.007,w+.006,-.136,FRONT,floor-.091,lo+.004)
        g.box(TAG+"实际返进去的首段厚檐底","ceil",u+.003,w-.003,REAR+.017,.116,hi-.047,hi+.004)
        for a,b in ((u-.024,u+.038),(w-.038,w+.025)):
            g.box(TAG+"洞中真砖短回侧","reveals",a,b,REAR+.017,.103,lo+.004,hi-.049)
        g.box(TAG+"暗中真实近层板","floor",u+.038,w-.038,REAR+.017,.116,lo-.028,lo+.017)
        g.box(TAG+"未证更深处暗中遮挡","back",u+.007,w-.006,REAR-.006,REAR+.020,lo+.010,hi-.010)
        detail=DETAILS.get(i)
        if not detail:continue
        if "矮挡" in detail:
            for j,(a,b) in enumerate(((u+.282,u+1.012),(u+1.226,w-.386))):
                g.box(TAG+"只在较低实见的暗青后矮挡","muted",a,b,-1.087,-1.037,lo+.112,lo+.494+.024*j)
        if "后栏" in detail or i==1:
            almost=-1.034 if i<3 else -1.123
            for z in (lo+.115,lo+.542):
                g.rod(TAG+"仅实见楼层的深处灰青后栏","rail",(u+.307,almost,z),(w-.443,almost,z),.018,8)
            for a in (u+.309,u+1.172,w-.445):
                g.rod(TAG+"仅实见楼层的后栏脚","rail",(a,almost,lo+.105),(a,almost,lo+.549),.019,8)
        if "斜件" in detail:
            a,b=u+1.076,w-.291
            x0,x1=(a,b) if i==1 else (b,a)
            g.rod(TAG+"仅两处实见的后排亮斜件","diagonal",(x0,-1.157,lo+.338),(x1,-1.202,lo+1.052),.042,10)
    g.box(TAG+"最上口收在原高以内的赭楣","wall",LEFT-.027,RIGHT,-.105,FRONT,
          rows()[-1][1]-.002,LEVEL[-1]+.019)

def apply_dorm19_east_corner_cells(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    wall,ribbon,masks,crossing=existing(scene,r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    m={k:mat(a[0],*a[1:]) for k,a in COLORS.items()}
    for k,o in m.items():o.name=TAG+COLORS[k][0]
    g=Parts(f,c,r,m)
    _scene(g);o=g.flush()
    for name in (BLADE,EDGE):
        k=o[name];k.hide_render=True;k.hide_set(True,view_layer=v);k.display_type="WIRE"
    for h in (r,wall):_cut(h,CUT,o[BLADE])
    for h in {ribbon,*crossing}:_cut(h,TRIM,o[EDGE])
    for h,ids in masks.items():
        k=h.vertex_groups.new(name=MASK);k.add(ids,1.,"REPLACE")
        m=h.modifiers.new(MASK,"MASK");m.vertex_group=k.name;m.invert_vertex_group=True
    c["依据"]="\n".join(PHOTOS)
    c["定位"]="076正斜两面和075另一摄位，敞开格正向南庭i7东端；i6现有深灰窗带另属垂直墙。"
    c["精度边界"]="柱梁格数按可见段读图；宽高标高与约1.65m后封深度为估配。不开通另一侧，不加窗、不补室内。低段可见后栏与斜件分层。"
    c["未动"]="东返i6、对面内角、原屋顶、南门及各通道均不改。"
    c["旧立面盒数量"]=sum(len(k)//8 for k in masks.values())
    v.update()
    return c
