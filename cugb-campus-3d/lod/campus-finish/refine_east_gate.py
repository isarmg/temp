"""East gate paving, verge and court. Source is the university's public panorama.

All planting positions and the forecourt crossfall are visually interpreted.
The municipal carriageway continues using its mapped footprint, not a large
rectangular fill. Photo pixels are not embedded or redistributed.
"""
from __future__ import annotations

import math
import random

from mathutils import Vector

from build_blender import collection, surface
from build_east_gate import Batches, noise_mat, pavement, rgb

REFS=("6664856","6664857","6664858","6664885","6664887")
REF_URL="https://www.cugb.edu.cn/pano/qjxy/b/"
R=random.Random(6664856)
CY=11.87


def flat(batch,name,mat,ring,z):
    batch.surf(name,mat,[(x,y,z) for x,y in ring],[tuple(range(len(ring)))])


def curved_trim(batch,name,mat,pts,w,z):
    for (x,y),(a,b) in zip(pts,pts[1:]):
        d=math.hypot(a-x,b-y)
        if d<.01:continue
        nx=-(b-y)/d*w/2;ny=(a-x)/d*w/2
        batch.surf(name,mat,[(x+nx,y+ny,z),(x-nx,y-ny,z),
                             (a-nx,b-ny,z),(a+nx,b+ny,z)],[(0,1,2,3)])


def round_band(batch,name,mat,cx,cy,ri,ro,z,start=0.,arc=math.tau,n=84):
    for i in range(n):
        a=start+arc*i/n;b=start+arc*(i+1)/n
        batch.surf(name,mat,[(cx+r*math.cos(t),cy+r*math.sin(t),z)
                             for r,t in [(ri,a),(ro,a),(ro,b),(ri,b)]],[(0,1,2,3)])


def tree(batch,name,xy,h,wide,bark,wash,mark,leaves):
    x,y=xy
    zs=(.015,.98,1.08,1.09,1.17,h*.36,h*.67,h*.91)
    dx=R.uniform(-.45,.55);dy=R.uniform(-.42,.44)
    ps=[Vector((x+dx*(z/h)**1.30,y+dy*(z/h)**1.22,z)) for z in zs]
    radii=[wide*(.23 if i==0 else .16 if i<5 else .12 if i==5 else .073 if i==6 else .024) for i in range(len(ps))]
    for k,(a,b) in enumerate(zip(ps,ps[1:])):
        mat=wash if k<2 else (mark if k in (2,3) else bark)
        batch.tube(name+" · 树干、刷白和色带",mat,a,b,radii[k],radii[k+1],12)
    for k in range(13):
        angle=k*2.399963+R.uniform(-.34,.34)
        crown=h*(.43+.029*k);f=1.-.35*((k-4)/12)**2
        length=wide*f*R.uniform(.64,1.39)
        mid=Vector((x+.55*dx,y+.55*dy,crown))
        tip=mid+Vector((math.cos(angle)*length,math.sin(angle)*length,wide*R.uniform(.21,.59)))
        batch.tube(name+" · 主枝",bark,mid,tip,wide*.033,wide*.007,7)
        for _ in range(58):
            t=R.uniform(.49,1.21)
            pr=mid.lerp(tip,t)
            s=R.uniform(.18,.49)*wide/2.3
            batch.leaf(name+" · 不同大小的叶簇",leaves[R.randrange(len(leaves))],
                pr.x+max(-wide*.68,min(wide*.68,R.gauss(0,.33*wide))),
                pr.y+max(-wide*.56,min(wide*.56,R.gauss(0,.25*wide))),
                pr.z+.22+max(-wide*.63,min(wide*.63,R.gauss(0,.27*wide))),s,s*R.uniform(.62,1.12),s*R.uniform(.42,.81))
    for _ in range(27):
        s=R.uniform(.24,.47)
        batch.leaf(name+" · 不同大小的叶簇",leaves[R.randrange(len(leaves))],
            x+dx+R.gauss(0,wide*.24),y+dy+R.gauss(0,wide*.23),h*.93+R.gauss(0,.60),s,s*.78,s*.63)


def orient_leaf_nodes(objs):
    for ob in objs:
        if not ob:continue
        for mod in ob.modifiers:
            if mod.type!="NODES":continue
            g=mod.node_group
            mat=next((n for n in g.nodes if n.bl_idname=="GeometryNodeSetMaterial"),None)
            inst=next((n for n in g.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"),None)
            if mat is None or inst is None:continue
            smooth=g.nodes.new("GeometryNodeSetShadeSmooth")
            g.links.new(mat.outputs["Geometry"],smooth.inputs["Geometry"])
            g.links.new(smooth.outputs["Geometry"],inst.inputs["Instance"])


def refinate_gate(scene,parent,data):
    """Rebuild only the approach and vicinity; preserve wings, gate and statue."""
    col=collection("08 · 东门明场、内庭和临街精细地面（全景参考）",parent)
    col["参照"]=REF_URL
    col["全景机位"]="、".join(REFS)
    col["精度说明"]="路网/底图原位保留；外场分带、树木与内庭尺度依照片解读并理想化，非测绘。"
    legacy=("轴线绿篱 · 示意","学院路 · 干燥沥青","东门内轴线 · 暖灰步道","门前下层","门前上层",
            "连通内轴灰石地面","褪色人行道标线","门后两侧绿地",
            "绿地混凝土缘石","树干与可编辑分枝","树冠 · 夏季可编辑实例",
            "校门铺地圆形嵌石")
    for ob in scene.objects:
        if ob.name.startswith(legacy):
            ob.hide_render=True
            ob.hide_set(True)
    stone=pavement("东门暖混合花岗岩板（非照片纹理）")
    joints=next(n for n in stone.node_tree.nodes if n.type=="TEX_BRICK")
    joints.inputs["Mortar Size"].default_value=.0038
    joints.inputs["Mortar Smooth"].default_value=.003
    joints.inputs["Mortar"].default_value=rgb("929084")
    edge=noise_mat("蓝灰色过渡石带","4c5657","748a93",.62,3.35,100,.003)
    grey=noise_mat("内庭暖灰沥青","4e5050","666760",.86,5.9,235,.004)
    green=noise_mat("内庭低草色差","38512f","77905c",.86,7,121,.008)
    brick=noise_mat("平侧缘石","79756a","aca99f",.78,6,120,.004)
    yellow=noise_mat("内侧路缘旧黄线","b08b34","dbbb60",.57,11,165,.002)
    offwhite=noise_mat("树干白化与旧道路漆","aeb1a1","eceadd",.78,7,145,.003)
    bark=noise_mat("东门粗沟树皮","3b352c","735f4a",.88,14,155,.018)
    steel=noise_mat("广场灯杆古铜灰","565247","888471",.51,8,105,.005,.27)
    glass=noise_mat("广场球灯暖白玻璃","c5b894","ebe2c0",.43,8,115,.002)
    leaves=[noise_mat("东门阔叶 · 材质"+str(i),a,b,.83,5,154,.003)
            for i,(a,b) in enumerate([("2e482a","587043"),("344e2b","7c9253"),("51673d","8a9957"),("263928","4d6840")])]
    batch=Batches(col)
    levels=[
        ([(502.5,-6.0),(505.5,-9.0),(519.8,-9.6),(521.0,-8.5),
          (521.0,31.6),(519.5,33.2),(506.6,33.0),(502.5,29.6)],.338),
        ([(500.8,-3.6),(502.5,-6.0),(502.5,29.6),(500.8,27.6)],.155)]
    for j,(pts,z) in enumerate(levels):
        surface("东门临街广场 · "+("主石板平台" if j==0 else "内侧收边"),[pts],z,col,stone)
    # Lower the road-side edge while keeping the gate posts on their stone pad.
    yseq=(-8.5,-5.7,2.4,CY,23.1,29.5,31.6)
    xend=(527.2,529.25,530.2,530.55,530.0,529.0,527.5)
    for i in range(len(yseq)-1):
        a,b=yseq[i:i+2];x,xx=xend[i:i+2]
        batch.surf("东门铺装 · 下沉坡口",stone,[(521,a,.338),(x,a,.086),
             (xx,b,.086),(521,b,.338)],[(0,1,2,3)])
        batch.surf("坡口蓝灰边条",edge,[(x-.34,a,.101),(x+.30,a,.071),
             (xx+.30,b,.071),(xx-.34,b,.101)],[(0,1,2,3)])
    # Dark stone circular inlay with rosettes; no claim of measured engraving.
    for ri,ro,w in [(1.12,1.32,edge),(.81,.84,edge),(.33,.355,brick)]:
        round_band(batch,"中心圆形地嵌",w,519.2,CY,ri,ro,.341)
    for k in range(6):
        ang=math.tau*k/6
        x=519.2+1.216*math.cos(ang);y=CY+1.216*math.sin(ang)
        round_band(batch,"地嵌局部装饰环",brick,x,y,.061,.067,.342,n=24)
    for k in range(8):
        ang=math.tau*k/8
        curved_trim(batch,"地嵌放射石缝",edge,[(519.2+.38*math.cos(ang),CY+.38*math.sin(ang)),
                     (519.2+.80*math.cos(ang),CY+.80*math.sin(ang))],.016,.341)
    asphalt=[(468.8,6.1),(473.6,-3.5),(482.0,-6.7),(501.2,-5.0),(502.5,-5.9),
             (502.5,29.4),(495.2,31.6),(485.0,31.8),(478.4,28.8),(471.2,23.3),(468.8,16.4)]
    surface("东门内侧 · 宽灰铺面", [asphalt],.111,col,grey)
    north=[(477.3,29.2),(488.5,31.8),(498.1,31.4),(506.1,28.4),(509.0,28.6),
           (508.6,37.7),(493.8,45.0),(480.7,38.5),(475.3,32.3)]
    south=[(476.8,-5.2),(484.2,-7.1),(492.4,-6.8),(502.6,-5.7),(506.8,-5.6),
           (507.6,-13.5),(503.2,-19.),(488.0,-19.4),(477.3,-11.9)]
    statue=[(470.1,1.3),(475.3,.3),(481.1,1.0),(483.2,4.0),(483.6,19.1),(482.6,22.4),
            (475.1,24.0),(470.5,23.0),(469.1,17.2)]
    for j,p in enumerate([north,south,statue]):
        if j==2:
            # Explicit stone apron breaks the ring on the axis in front of the statue.
            near=[(478.3,8.2),(483.6,8.0),(484.0,15.2),(478.2,15.15)]
            surface("学院路向东门 · 雕像前灰石轴道",[near],.183,col,stone)
        surface("校门内绿岛 · "+str(j+1),[p],.163,col,green)
        z=.159
        for (x,y),(a,b) in zip(p,p[1:]+p[:1]):
            batch.between("绿岛低石缘",brick,(x,y,z),(a,b,z),.16,.08)
    curved_trim(batch,"贴行车侧树带旧黄线",yellow,north[:6],.052,.116)
    curved_trim(batch,"贴行车侧树带旧黄线",yellow,south[:6],.052,.116)
    # White-painted trunks and rounded shrubs are conspicuous in the yard pano.
    trees=[
        ((508.9,33.7),13.5,2.55),((502.7,31.9),12.9,2.25),((495.1,35.7),13.6,2.4),
        ((489.2,38.9),12.7,2.58),((482.1,33.2),11.5,2.5),((507.5,-12.6),12.1,2.5),
        ((500.5,-14.0),13.7,2.42),((492.4,-12.2),13.4,2.36),((486.0,-14.8),12.9,2.7),
        ((479.8,-8.8),11.2,2.18),((475.1,24.3),11.7,2.25),((469.7,-6.8),10.6,2.32),
        ((508.3,39.5),13.1,2.2),((512.0,-15.9),12.3,2.3)]
    for xy,h,wide in trees:
        tree(batch,"东门树带",xy,h,wide,bark,offwhite,yellow,leaves)
    for x,y,s in [(503.2,30.87,.94),(497.4,33.35,.94),(483.1,32.1,.92),
                  (502.8,-12.4,1.0),(490.3,-10.9,.93),(473.3,5.6,.74),(473.1,19.7,.64)]:
        for _ in range(40):
            a=R.random()*math.tau;r=s*math.sqrt(R.random());z=.48+s*(1-.3*(r/s)**2)*R.random()
            batch.leaf("东门修剪灌木",leaves[R.randrange(4)],x+math.cos(a)*r,y+math.sin(a)*r,z,
                        R.uniform(.13,.34),R.uniform(.14,.33),R.uniform(.16,.32))
    for x,y in ((477.3,21.8),(477.15,1.6)):
        batch.tube("多球灯主干",steel,(x,y,.17),(x,y,4.44),.086,.048,10)
        batch.tube("多球灯基座",brick,(x,y,.16),(x,y,.44),.19,.15,10)
        for k in range(6):
            a=k*math.tau/6;dx=.66*math.cos(a);dy=.66*math.sin(a)
            mid=(x+dx*.67,y+dy*.67,4.02)
            p=(x+dx,y+dy,4.43)
            batch.tube("多球灯弯曲分枝",steel,(x,y,3.78),mid,.037,.035,7)
            batch.tube("多球灯弯曲分枝",steel,mid,p,.035,.024,7)
            batch.ellipsoid("多球灯乳白灯罩",glass,*p,.142,.14,.142,12,8)
        batch.ellipsoid("多球灯中央灯罩",glass,x,y,4.63,.147,.146,.154,12,8)
    orient_leaf_nodes(batch.flush())
    scene["东门外场版本"]="全景 062、061、060 和内侧路口；旧超宽路面块已隐藏，保留地图车道。"
    return col
