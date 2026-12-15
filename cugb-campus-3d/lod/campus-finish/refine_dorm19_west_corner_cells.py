"""Recessed west i7 column-and-beam stack of B012, independently fitted to 075/076."""
from __future__ import annotations
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of,frame,PANO

SCOPE="23p · 学19楼 · 南庭西内角柱梁斜件"
TAG="学19西内角 · "
TARGET="B012 · 南庭外观板块 7"
BLADE=TAG+"开口差集刀"
EDGE=TAG+"旧凸件去边刀"
CUT="B012 · 西内角i7局部真退进"
TRIM="B012 · 西内角i7旧跨格饰条停显"
MASK="B012 · 西内角i7旧凸窗局部停显"
LEFT,RIGHT=-18.733,-14.656
MOUTH=(-18.254,-15.142)
FRONT=.093
REAR=-1.692
START=4.378
LEVEL=(4.441,7.572,10.655,13.776,16.860,19.945,23.033,26.116,29.215,32.284,35.374,38.451,41.581,44.622)
RIMS=((.45,.111),(.41,.111),(.388,.109),(.43,.123),(.392,.104),(.416,.109),
      (.384,.118),(.394,.112),(.371,.120),(.409,.107),(.391,.112),(.412,.111),(.409,.143))
# Visible pale short elements vary by bay. Keep the top two and the partly
# obscured lowest bay dark and empty of inspired detail. They are not a glass stack.
BRACES={
    1:((.31,.424,.94),),2:((.27,.377,.99),(.56,.674,.82)),
    3:((.26,.358,.78),(.58,.704,.96)),4:((.24,.348,.88),(.59,.687,.95)),
    5:((.28,.381,.90),(.57,.674,.72)),6:((.30,.395,.83),(.59,.729,.96)),
    7:((.29,.382,.87),(.58,.686,.77)),8:((.24,.335,.82),(.57,.648,.85)),
    9:((.32,.412,.81),(.59,.668,.71)),10:((.34,.445,.75),),
}
PHOTOS=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in (
    (63820795,"l"),(63820795,"f"),(63820795,"u"),(63820794,"r"),(63820794,"u"),
))
COLORS={
    "ochre":("照片暖亮赭色柱梁","a96c3f",.84,0.,"b7814e"),
    "reveal":("西端真实退深的暖石","886140",.87,0.,"956b45"),
    "floor":("中性暖灰可见层板","716a5c",.84,0.,"7a7564"),
    "back":("深处无证细节的哑暗面","554335",.95,0.,None),
    "brace":("西侧阴里浅米灰短斜件","b6aa8b",.72,0.,"c9bd9d"),
    "seam":("赭色开口柱面暗缝","885b39",.88,0.,None),
}

def rows():
    return tuple((a+s,b-t) for (a,b),(s,t) in zip(zip(LEVEL,LEVEL[1:]),RIMS))

def braceline(i,k):
    u,w=MOUTH;lo,_=rows()[i]
    a,b,h=BRACES[i][k]
    return ((u+a*(w-u),-.557,lo+.732),(u+b*(w-u),-1.047,lo+h+.892))

def existing(scene,r,f):
    c=bpy.data.collections[TARGET]
    wall,=[o for o in c.objects if o.name.startswith("红砖整面")]
    ribbon,=[o for o in c.objects if o.name.startswith("层间浅色窄线")]
    m={};cross=[]
    for o in c.objects:
        if not o.name.startswith("凹庭开敞竖带 ·"):continue
        assert o.parent==r and len(o.data.vertices)%8==0
        pp=[f.local(o.matrix_world@v.co) for v in o.data.vertices];ix=[]
        for j in range(0,len(pp),8):
            x,_,z=zip(*pp[j:j+8])
            if LEFT<min(x)<max(x)<RIGHT and max(z)>START:
                if min(z)>=START:ix.extend(range(j,j+8))
                elif o not in cross:cross.append(o)
        if ix:m[o]=ix
    assert len(m)==7 and all(scene.objects.get(o.name)==o for o in (r,wall,ribbon,*m,*cross))
    return wall,ribbon,m,cross

def boolean(o,n,k):
    m=o.modifiers.new(n,"BOOLEAN");m.solver="EXACT";m.operation="DIFFERENCE";m.object=k
    return m

def draw(g):
    u,w=MOUTH
    g.box(EDGE,None,LEFT-.021,RIGHT+.002,-.129,.892,START,44.705)
    for a,b in ((LEFT,u+.005),(w-.004,RIGHT+.028)):
        g.box(TAG+"连续赭色外柱","ochre",a,b,-.024,FRONT,LEVEL[0]-.031,LEVEL[-1])
        for z in LEVEL[1:-1]:
            g.box(TAG+"实见同色柱身横线","seam",a+.031,b-.034,FRONT-.004,FRONT+.005,z-.006,z+.004)
    for i,(lo,hi) in enumerate(rows()):
        floor=LEVEL[i]
        g.box(BLADE,None,u,w,REAR-.031,.568,lo,hi)
        g.box(TAG+"有厚度的赭色下梁","ochre",u-.009,w+.010,-.157,FRONT,floor-.090,lo+.004)
        g.box(TAG+"可见开口向内的厚梁底","reveal",u+.001,w-.001,REAR+.014,FRONT-.013,hi-.048,hi+.006)
        for a,b in ((u-.031,u+.037),(w-.037,w+.029)):
            g.box(TAG+"真实后退的侧返边","reveal",a,b,REAR+.016,FRONT-.015,lo+.004,hi-.046)
        g.box(TAG+"暗中可见短层板","floor",u+.034,w-.035,REAR+.018,FRONT-.015,lo-.029,lo+.019)
        g.box(TAG+"未见处中性暗后界","back",u+.007,w-.009,REAR-.007,REAR+.020,lo+.012,hi-.007)
        for j in range(len(BRACES.get(i,()))):
            a,b=braceline(i,j)
            g.rod(TAG+"有图证的浅斜件","brace",a,b,.052 if i<4 else .045,10)
            # Only the pale middle section is picked out in the photograph.
            # Dark boundary links close the schematic leg to the real
            # editable floor and the underside, rather than floating a stick.
            lofoot=(a[0]-.062,a[1]-.188,lo+.048)
            topfoot=(b[0]+.035,b[1]-.284,hi-.044)
            g.rod(TAG+"阴处脚接","reveal",lofoot,a,.028,10)
            g.rod(TAG+"阴处梁接","reveal",b,topfoot,.028,10)
            x,d,z=lofoot
            g.box(TAG+"浅斜件贴层板短脚","reveal",x-.061,x+.061,d-.052,d+.059,lo+.012,z+.014)
            x,d,z=topfoot
            g.box(TAG+"浅斜件顶部收脚","reveal",x-.052,x+.055,d-.051,d+.054,z-.043,hi-.039)
    g.box(TAG+"原高以下顶部赭楣","ochre",LEFT,RIGHT+.025,-.127,FRONT,rows()[-1][1]-.005,LEVEL[-1]+.012)

def apply_dorm19_west_corner_cells(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    wall,ribbon,masks,cross=existing(scene,r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    mats={k:mat(v[0],*v[1:]) for k,v in COLORS.items()}
    for k,m in mats.items():m.name=TAG+COLORS[k][0]
    g=Parts(f,c,r,mats);draw(g)
    obj=g.flush()
    for k in (BLADE,EDGE):
        a=obj[k];a.hide_render=True;a.hide_set(True,view_layer=v);a.display_type="WIRE"
    for a in (r,wall):boolean(a,CUT,obj[BLADE])
    for a in {ribbon,*cross}:boolean(a,TRIM,obj[EDGE])
    for a,ids in masks.items():
        group=a.vertex_groups.new(name=MASK);group.add(ids,1.,"REPLACE")
        m=a.modifiers.new(MASK,"MASK");m.vertex_group=group.name;m.invert_vertex_group=True
    c["图证"]="\n".join(PHOTOS)
    c["范围"]="独立观察的西内角 i7 窄列；13个开口和可见的浅短斜件。东列、i8西返玻璃、屋顶、南门、B层L梯都不更动。"
    c["精度边界"]="最下被雨棚遮挡，最上两格内部不清：只建中性暗后界。退进和斜件位置为图拟，不是施工测量，不绘地下/室内或蓝玻整面。"
    c["可恢复旧窗块"]=sum(len(k)//8 for k in masks.values())
    v.update();return c
