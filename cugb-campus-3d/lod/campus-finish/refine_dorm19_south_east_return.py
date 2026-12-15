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
TRIM="B012 · 东返旧窗跨界仅裁上段"
LINTEL_FACE=TAG+"原浅色檐线可编辑前接"
LINTEL_DEPTH=.240
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
PHOTOS=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in ((63820795,"f"),(63820795,"l"),(63820794,"b")))
# Photo anchor: southward from the east inside elbow, keeping the
# adjacent narrow open strip and outer end. Axes are fitted on the OSM wall.
AXES=(7.293,11.944,16.604)
WIDTH=(2.47,2.59,2.69)
LEVELS=((5.039,6.395),(7.168,8.786),(10.041,11.684))
X0,X1,Z0,Z1=5.348,18.645,4.852,11.903
# Only distinctly visible units; neither side has uniform AC occupation.
AIR=((1,0,-.25),(1,2,.33),(2,1,.42))
PIPES=(9.362,13.938)
MAT={
    "brick":("原砖暖赭靠光","a5663c",.82,0.,"bb7950"),
    "dark":("浅窗龛旧灰褐内层","726e63",.78,0.,None),
    "trim":("白灰有厚度铝窗框","c0c4bb",.53,.17,None),
    "strip":("窗底厚灰收口及外机箱","acaea4",.65,.03,None),
    "pane":("清灰青双层玻璃外观","4b615e",.25,.08,None),
    "pane2":("照片淡青灰窗帘反光","738f86",.37,.04,None),
    "pipe":("贴砖老白管细件","bdbdae",.61,.02,None),
    "fan":("旧外机深灰风口","575b55",.69,.10,None),
}
OLD=("凹庭白框封窗 · 玻璃","凹庭白框封窗 · 竖框","凹庭白框封窗 · 横框","白框封窗浅框","外挑封窗窗台")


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
    masks={}
    slices=set()
    for o in c.objects:
        if not o.name.startswith(OLD):continue
        assert o.parent==root and o.type=="MESH"
        world=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        assert len(world)%8==0 and len(o.data.polygons)==6*(len(world)//8)
        ids=[]
        for i in range(0,len(world),8):
            x,y,z=zip(*world[i:i+8])
            # Includes the three early photographed tiers, even where old
            # row 0 was already masked for its overlap with the arcade.
            if min(x)>X0 and max(x)<X1 and min(y)>-.021 and min(z)>3.92 and max(z)<11.91:
                if min(z)>=Z0:
                    ids.extend(range(i,i+8))
                elif max(z)>Z0:
                    slices.add(o)
        if ids:masks[o]=ids
    assert len(set(masks)|slices)==6 and slices
    return wall,masks,slices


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
    # Fine seams in the rendered orange wall, not white belt courses.
    for h in (6.618,9.176,11.837):
        g.box(TAG+"淡赭分层浅灰缝","dark",X0+.004,X1-.004,.142,.148,h-.007,h+.007)
    # A pair of surface pipes between window columns; carries neither
    # guessed services behind the facade nor new ground obstructions.
    for x in PIPES:
        g.rod(TAG+"照片白色明管","pipe",(x,.192,5.010),(x,.192,11.881),.028)
        for z in (5.194,6.291,7.574,8.872,10.126,11.477):
            g.box(TAG+"明管贴墙小扣","pipe",x-.055,x+.055,.141,.194,z-.029,z+.029)
    for row,(z0,z1) in enumerate(LEVELS):
        for j,x in enumerate(AXES):
            width=WIDTH[j] + (.028 if row==2 and j==1 else 0.)
            a,b=x-width*.5,x+width*.5
            g.box(BLADE,None,a,b,-.312,.277,z0,z1)
            g.box(TAG+"浅龛成像哑灰后封","dark",a-.012,b+.012,-.331,-.299,z0-.011,z1+.011)
            # Dark inner jamb and shelter, transparent inner panes sit
            # behind the outer brick plane instead of hanging from it.
            for x0,x1 in ((a,a+.045),(b-.045,b)):
                g.box(TAG+"窗口实际浅进深内侧","dark",x0,x1,-.291,.119,z0+.006,z1-.006)
            g.box(TAG+"浅雾灰窗台","strip",a-.053,b+.053,-.299,.223,z0-.055,z0+.024)
            g.box(TAG+"浅雾灰窗上薄压边","strip",a-.019,b+.018,-.036,.162,z1-.032,z1+.018)
            us=(a+.052,a+width*.305,b-width*(.267 if j==0 else .296),b-.052)
            lev=(z0+.047,z0+(z1-z0)*.299,z1-(z1-z0)*.224,z1-.052)
            for ii,(u,v) in enumerate(zip(us,us[1:])):
                for k,(h,p) in enumerate(zip(lev,lev[1:])):
                    knd="pane2" if ((row*3+j+ii*2+k)%6==2 and k==1) else "pane"
                    g.box(TAG+"窗格明暗玻璃"+(" · 淡帘" if knd=="pane2" else ""),knd,
                          u+.018,v-.019,-.159,-.128,h+.020,p-.014)
            for u in us:
                g.box(TAG+"实见浅银白竖梃","trim",u-.024,u+.023,-.150,-.071,z0+.039,z1-.039)
            for z in lev:
                g.box(TAG+"上亮与低横框","trim",us[0]-.026,us[-1]+.023,-.151,-.069,z-.024,z+.024)
    for row,j,offset in AIR:
        x=AXES[j]+offset
        z=LEVELS[row][0]-.51
        z=max(z,Z0+.061)
        g.box(TAG+"有据的凸出空调外机","strip",x-.337,x+.337,.141,.485,z,z+.413)
        c=x-.105
        for i in range(12):
            a=2*pi*i/12
            b=2*pi*(i+1)/12
            g.rod(TAG+"外机风口圆圈","fan",(c+.135*cos(a),.493,z+.212+.135*sin(a)),
                  (c+.135*cos(b),.493,z+.212+.135*sin(b)),.010,5)
        for i in range(-3,4):
            h=.037*i
            w=(.129**2-h**2)**.5
            g.rod(TAG+"旧外机细风网","fan",(c-w,.494,z+.214+h),(c+w,.494,z+.214+h),.0065,5)
        for u in (-.21,.21):
            g.rod(TAG+"撑回砖面的外机座","trim",(x+u,.148,z-.053),(x+u,.467,z-.006),.017,6)
            g.rod(TAG+"沿窗底回墙的支角","trim",(x+u,.150,z-.148),(x+u,.427,z-.009),.016,6)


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
    g.box(TRIM_BLADE,None,X0-.016,X1+.014,-.04,.758,Z0,6.447)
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
    for o in slices:
        p=o.modifiers.new(TRIM,"BOOLEAN")
        p.operation="DIFFERENCE";p.solver="EXACT";p.object=trim
    for o,ids in masks.items():
        group=o.vertex_groups.new(name=MASK)
        group.add(ids,1.,"REPLACE")
        p=o.modifiers.new(MASK,"MASK")
        p.vertex_group=group.name;p.invert_vertex_group=True
    c["影像"]="\n".join(PHOTOS)
    c["确证范围"]="076/f可辨南庭内东墙三轴低排白框、外机及白色明管。保留原贴角窄竖带、外端和所有高层。"
    c["精度说明"]="外机单台、窗框分格配比按照片估配。遮挡与未知处照旧；首层柱廊底无门窗新件。"
    c["旧件数"]=sum(len(ids)//8 for ids in masks.values())
    c["保留舱底原样的越界旧件"]=len(slices)
    scene.view_layers[0].update()
    return c
