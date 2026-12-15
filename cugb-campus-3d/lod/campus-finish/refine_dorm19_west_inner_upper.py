"""B012 i8 west return: nine real grey paired bays and the observed braced glass column."""
from __future__ import annotations

from math import cos,pi,sin
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of,PANO
from refine_dorm19_south_west_return import BAYS,frame

SCOPE="23r · 学19楼 · 南庭西返高段与窄玻璃格带"
TAG="学19西内返高段 · "
TARGET="B012 · 南庭外观板块 8"
MASK="B012 · 西返高段旧白盒和无证凸栏停显"
TRIM="B012 · 西返高段原横饰条裁切"
BLADE=TAG+"上段局部旧饰线裁刀"
OUTER_BLADE=TAG+"外端三层底稿旧勒脚局部裁刀"
OUTER_MOD="B012 · 西返外端旧灰脚与假阳台停显"
START=12.220
ROOF=44.79
LEVELS=(START,15.808,19.386,23.010,26.636,30.227,33.868,37.498,41.075,44.697)
EDGE=(.082,19.324)
GROUPS=((4.908,8.553),(9.573,13.513),(14.447,18.312))
GLAZED_COLUMN=(2.523,3.898)
OUTER=(.082,4.825)
TOWER_ROWS=(.834,2.55,4.275,6.001,7.735,9.484,11.268,13.169)
GLAZED_LEVELS=(13.144,16.528,20.098,23.611,27.111,30.598,34.106,37.626,41.183,44.887)
RANGES=((.94,.96),(.94,.97),(.95,.96),(.93,.94),(.95,.96),(.96,.97))
EVIDENCE=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in (
    (63820794,"r"),(63820794,"u"),(63820795,"l"),(63820795,"u"),
    (63820796,"u"),(63820797,"r"),
))
OLD=("凹庭白框封窗 ·","白框封窗浅框","外挑封窗窗台","凹庭开敞竖带 ·")
MOUTH_OLD=("底部公开视线内玻璃 ·","暗石立墩")
MAT={
    "wall":("暖赭实见高墙分跨","a16a40",.88,0.,"bd7b4a"),
    "split":("落在暗窗带间的赭凸柱","a4693d",.87,0.,"bd8454"),
    "suture":("窗带间贴墙淡色立筋","b5a789",.76,.03,None),
    "dark":("带蓝烟色外灰窗盒柱","404848",.77,.07,None),
    "inner":("灰窗下实际暗凹底","343936",.87,0.,None),
    "edge":("灰幕带有厚度的短窗沿","555b58",.75,.07,None),
    "rail":("窗下真实横细栏片","646966",.71,.16,None),
    "window":("远景约米灰白色铝框","c2c5b1",.55,.12,None),
    "blue":("日照青绿反光窗叶","4e6c63",.30,.08,None),
    "blue2":("帘后稍亮冷窗叶","718b80",.32,.07,None),
    "blue3":("深色少光暗窗叶","344c49",.39,.05,None),
    "back":("完整浅窗背面无室内","535b53",.91,0.,None),
    "vent":("能见的窗下浅灰矩形外机","aaa99a",.79,0.,None),
    "fan":("外机方板上的暗风口","5f665e",.84,.05,None),
    "shaft":("外端高窄蓝灰玻璃","748a88",.33,.07,"96aaaa"),
    "shaft2":("略有变化的高窄反光青蓝","687f80",.34,.08,"93a5a8"),
    "metal":("端部照片可见斜撑和竖边","485b5b",.73,.14,None),
    "shaftbase":("玻璃后不添加室内的暗衬","626d65",.86,0.,None),
}


def window(idx,row):
    mid,width=BAYS[idx];ratio=RANGES[idx]
    offset=(.046,-.018,.036,.011,-.023,.019)[idx]
    # Three unequal paired modules follow the actual i8 lower window axes.
    # The dark volumes of this facade are not an x-mirror of i6.
    return mid+offset-width*.5*ratio[0],mid+offset+width*.5*ratio[1],LEVELS[row]+1.255,LEVELS[row]+2.724


def _previous(scene,r,f):
    col=bpy.data.collections[TARGET]
    ribbon,=[a for a in col.objects if a.name.startswith("层间浅色窄线")]
    base,=[a for a in col.objects if a.name.startswith("底座深灰横段")]
    mask={};boundary=set();outer_counts=0
    for o in col.objects:
        if not o.name.startswith((*OLD,*MOUTH_OLD)):continue
        assert o.type=="MESH" and o.parent==r
        coords=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        assert len(coords)%8==0 and len(o.data.polygons)==len(coords)//8*6
        selected=[]
        for i in range(0,len(coords),8):
            x,d,z=zip(*coords[i:i+8])
            outer=OUTER[0]<min(x)<max(x)<OUTER[1]
            if outer:
                selected.extend(range(i,i+8));outer_counts+=int(min(z)<START);continue
            if max(z)<START+.030 or o.name.startswith(MOUTH_OLD):continue
            if min(x)>EDGE[0] and max(x)<EDGE[1] and min(z)>11.905:
                selected.extend(range(i,i+8))
            elif max(x)>EDGE[0] and min(x)<EDGE[1]:
                boundary.add(o)
        if selected:mask[o]=tuple(selected)
    assert len(mask)>7 and outer_counts>10 and all(scene.objects.get(o.name)==o for o in (ribbon,base,*mask,*boundary))
    return ribbon,base,mask,boundary,outer_counts


def _frame(g,idx,row):
    a,b,l,h=window(idx,row)
    q=(a+.026,a+(b-a)*(.471 if (idx+row)%4 in (0,1) else .539),b-.026)
    z=(l+.029,h-.031)
    g.box(TAG+"窗龛暗背真实深面","back",a-.006,b+.008,.155,.330,l-.008,h+.009)
    for j,(x,u) in enumerate(zip(q,q[1:])):
        m=("blue" if (idx+2*row+j)%7 in (0,4,5) else
           "blue2" if (3*idx+row+j)%9 not in (2,6) else "blue3")
        g.box(TAG+"后退安装的独立窗叶",m,x+.016,u-.015,.468,.497,l+.047,h-.046)
    for x in q:
        g.box(TAG+"实见短灰白纵梃","window",x-.019,x+.020,.493,.542,l+.009,h-.008)
    for zz in z:
        g.box(TAG+"每扇实见短灰白横档","window",q[0]-.019,q[-1]+.021,.492,.542,zz-.018,zz+.020)
    g.box(TAG+"可见窗扇下灰蓝薄外沿","edge",a-.019,b+.023,.157,.640,l-.142,l-.011)


def _units(g,i,row,j,a,b):
    l=LEVELS[row]
    # For the lower four upper tiers enough sun-side photographs show
    # machinery in particular cells behind, not additional windows.
    if row>3 or (i+j+row*2)%8==4:return
    x=a+(b-a)*(.41 if j==0 else .61);d=.409;z=l+.489
    g.box(TAG+"窗下实见浅方外机","vent",x-.222,x+.224,.151,d+.053,z-.190,z+.176)
    for m in (-.148,.146):
        g.box(TAG+"后退外机原位置短托","edge",x+m-.023,x+m+.023,.138,d+.014,z-.249,z-.185)
    points=[(x+.106*cos(k*pi/6),d+.057,z+.101*sin(k*pi/6)) for k in range(12)]
    for a0,b0 in zip(points,points[1:]+points[:1]):
        g.rod(TAG+"浅外机圆风罩","fan",a0,b0,.007,6)
    for h in (-.058,0.,.058):
        g.rod(TAG+"浅外机圆风罩","fan",(x-.079,d+.059,z+h),(x+.079,d+.059,z+h),.003,5)


def _high(g):
    g.box(TAG+"原主体上暖赭基皮","wall",EDGE[0],EDGE[1],.036,.137,START-.014,44.745)
    for i,(a,b) in enumerate(GROUPS):
        m=(a+b)*.5
        g.box(TAG+"照片外缘连续深灰薄边","dark",a,a+.122,.106,.649,START,44.783)
        g.box(TAG+"照片外缘连续深灰薄边","dark",b-.124,b,.106,.661,START,44.803)
        g.box(TAG+"每对窗中连续烟灰高立筋","dark",m-.114,m+.111,.108,.765,START-.056,44.866)
        for j,u in enumerate((a,b)):
            # Reddish narrow wall between adjacent columns; the visible light
            # narrow line is shallow and does not form an unsupported window.
            k=(-1 if j==0 else 1)
            g.box(TAG+"炭灰之外的暖赭立柱","split",u+k*.103-.071,u+k*.103+.071,.098,.206,START,44.748)
            g.rod(TAG+"柱旁实见贴墙亮浅线","suture",(u+k*.157,.179,START+.038),
                  (u+k*.157,.179,44.584),.016,7)
        for row,(l,h) in enumerate(zip(LEVELS,LEVELS[1:])):
            p,q,lo,hi=window(2*i,row)
            v,w,l1,h1=window(2*i+1,row)
            assert (lo,hi)==(l1,h1) and a+.08<p<q<m<v<w<b-.08
            g.box(TAG+"厚灰窗底线连续层座","dark",a+.066,b-.065,.130,.694,l,l+.303)
            g.box(TAG+"内凹腰带深色实背","inner",a+.103,b-.104,.137,.299,l+.298,lo-.056)
            for q0,q1 in ((a+.098,p),(q,v),(w,b-.099)):
                g.box(TAG+"两窗实际深灰实隔","dark",q0,q1,.125,.596,lo-.057,hi+.011)
            g.box(TAG+"深灰窗上实体暗套头","dark",a+.103,b-.105,.133,.589,hi-.003,h-.009)
            for k,(c,d) in enumerate(((p,q),(v,w))):
                for zz in (l+.396,l+.565,l+.726):
                    g.box(TAG+"腰带空调前短横栏","rail",c-.005,d+.005,.587,.614,zz-.014,zz+.014)
                for xx in (c+.012,d-.013):
                    g.box(TAG+"窗下短栏竖端扣件","edge",xx-.021,xx+.020,.562,.643,l+.288,l+.797)
                _frame(g,2*i+k,row);_units(g,i,row,k,c,d)


def _glazed_side(g):
    a,b=GLAZED_COLUMN
    h0,h1=GLAZED_LEVELS[0],GLAZED_LEVELS[-1]
    g.box(TAG+"外端窄玻璃带贴楼榫面","shaftbase",a-.059,b+.074,.105,.209,h0,h1-.015)
    for x in (a,b):
        g.box(TAG+"外端窄玻璃带暗立边","metal",x-.047,x+.046,.176,.365,h0,h1)
    for j,(lo,hi) in enumerate(zip(GLAZED_LEVELS,GLAZED_LEVELS[1:])):
        g.box(TAG+"外端逐格青蓝玻璃","shaft" if j%4 in (0,1,3) else "shaft2",
              a+.036,b-.037,.256,.279,lo+.023,hi-.031)
        g.box(TAG+"外端青玻高格下金属梁","metal",a-.018,b+.017,.205,.383,lo-.034,lo+.063)
        for offset in (0.,-.139):
            g.rod(TAG+"照片外端每格两道可见斜撑","metal",(a+.081,.351,hi-.137+offset),
                  (b-.063,.351,lo+.452+offset),.030 if offset==0 else .025,8)
            for l,w,z in ((a+.011,a+.115,hi-.137+offset),(b-.094,b+.011,lo+.452+offset)):
                g.box(TAG+"斜撑贴立边短接","metal",l,w,.311,.371,z-.028,z+.029)
    g.box(TAG+"外端青玻末格上帽","metal",a-.026,b+.027,.176,.328,h1-.061,h1+.014)


def _lower_tower(g):
    # 075/r shows this as a steel-sided braced support on a low ochre
    # pad beside the building, not a stack of white projecting balconies.
    a,b=GLAZED_COLUMN
    d0,d1=.282,.588
    g.box(OUTER_BLADE,None,OUTER[0],OUTER[1],-.034,.979,-.023,START+.022)
    g.box(TAG+"竖塔后可见的赭色实墙","wall",OUTER[0],OUTER[1],.039,.146,-.025,START+.024)
    g.box(TAG+"可见竖塔赭色落地基座","split",a-.113,b+.118,.147,.677,-.030,.858)
    for x in (a,b):
        for d in (d0,d1):
            g.box(TAG+"接地的钢竖塔角柱","metal",x-.055,x+.055,d-.056,d+.057,.829,TOWER_ROWS[-1]+.041)
            g.box(TAG+"角柱嵌在实体赭基座","edge",x-.079,x+.075,d-.080,d+.080,.827,.900)
    for j,(z,h) in enumerate(zip(TOWER_ROWS,TOWER_ROWS[1:])):
        # Each tier's photographed outer diagonals have open backs. The
        # actual bridge connection beyond this wall is deliberately absent.
        for d in (d0,d1):
            g.box(TAG+"露钢塔每格水平承梁","metal",a-.011,b+.012,d-.055,d+.057,z-.051,z+.057)
        g.rod(TAG+"可见露钢塔前交叉斜件","metal",(a+.035,d1,z+.041),(b-.039,d1,h-.044),.041,8)
        g.rod(TAG+"可见露钢塔前交叉斜件","metal",(b-.041,d1-.029,z+.054),(a+.036,d1-.029,h-.059),.033,8)
        for x,q in ((a+.012,1),(b-.012,-1)):
            g.rod(TAG+"露钢塔短侧向固定件","metal",(x,d0,z+.063),(x+q*.012,d1,h-.064),.022,8)
    g.box(TAG+"实景钢塔上接高青玻根","metal",a-.033,b+.036,d0-.028,d1+.041,13.066,13.216)
    for x in (a,b):
        g.box(TAG+"钢塔接回原墙的固定端","metal",x-.076,x+.074,.126,d0+.042,13.073,13.188)


def apply_dorm19_west_inner_upper(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r)
    band,base,masks,partial,outer_counts=_previous(scene,r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    mats={k:mat(*args) for k,args in MAT.items()}
    for k,m in mats.items():m.name=TAG+MAT[k][0]
    g=Parts(f,c,r,mats)
    g.box(BLADE,None,EDGE[0],EDGE[1],-.034,1.091,START-.026,46.127)
    _high(g);_glazed_side(g);_lower_tower(g)
    obj=g.flush();blade=obj[BLADE];outer=obj[OUTER_BLADE]
    for o in (blade,outer):
        o.hide_render=True;o.display_type="WIRE";o.hide_set(True,view_layer=v)
    for o in {band,*partial}:
        m=o.modifiers.new(TRIM,"BOOLEAN");m.object=blade;m.operation="DIFFERENCE";m.solver="EXACT"
    for o in (band,base):
        m=o.modifiers.new(OUTER_MOD,"BOOLEAN");m.object=outer;m.operation="DIFFERENCE";m.solver="EXACT"
    for o,ids in masks.items():
        vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
    c["来源"]="\n".join(EVIDENCE)
    c["范围"]="i8西返高段三带九排，各带两窗，遮蔽本墙旧白盒及旧仿栏；保留下三排、东西架空、i7西柱梁格、低中央屋面和已证室外入口。"
    c["旁端"]="贴墙的九格窄青玻斜撑带接外露钢支塔和落地赭座；只撤外端三个层位的旧假凸台和出图无窗处的旧窗块。横跨到邻楼的连廊另核两端及净空，本模块不生成悬空横桥，不推断内部用途。"
    c["尺寸为图拟"]="高程从既有三排低窗与44.79m主檐视觉拟合，非现场测量。"
    c["外端低段可恢复的旧件"]=outer_counts
    c["可恢复原模板数"]=sum(len(ids)//8 for ids in masks.values())
    v.update()
    return c

