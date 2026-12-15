"""B012 southwest end wall and documented west-facing blue doorplate."""
from __future__ import annotations
from math import cos,pi,sin
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from refine_dorm19_south_entry import Parts,mat,root_of,PANO
from refine_dorm19_south_east_return import Return

SCOPE="23j · 学19楼 · 西南折角低墙与蓝白楼号牌"
TARGET="B012 · 南庭外观板块 9"
WEST="23e · 学19楼 · 中北路西立面"
TAG="学19西南折角 · "
PANEL=TAG+"实见通地暖赭墙"
BLADE="B012 · 西南窄窗可逆切窗刀"
CUT="B012 · 西南折墙实见浅窗"
MASK="B012 · 西南折墙旧贴窗与灰座停显"
TRIM="B012 · 西南模板过界之低段裁切"
TRIM_BLADE="B012 · 西墙低段模板边界裁刀"
X0,Z0,Z1=.001,-.028,14.445
XC,W=16.55,1.46
ROWS=((2.15,3.54),(5.37,6.76),(8.59,9.98),(11.81,13.20))
VENT=(15.78,16.022,.684,.842)
PLATE=(44.969,46.321,5.917,6.269)
EVIDENCE=tuple(PANO+f"{p}/imgs/mobile_{f}.jpg" for p,f in ((63820796,"b"),(63820797,"r"),(63820797,"f")))+(
    "https://www.cugb.edu.cn/xyfg2/39118.jhtml",
)
COLORS={
    "caramel":("实景暖赭涂面","b27445",.87,0.,None),
    "joint":("光下窄墙分缝","805738",.93,0.,None),
    "reveals":("开窗浅返赭暗面","8d5a37",.82,0.,None),
    "white":("米白窗边与横档","cfd2c9",.55,.11,None),
    "glass":("略青灰的窗面","62817e",.32,.05,None),
    "glass2":("开窗低反光色","486764",.41,.03,None),
    "dark":("局部凹后哑暗面","514d3c",.84,0.,None),
    "navy":("原楼号牌蓝底","254972",.58,.04,None),
    "light_blue":("号牌蓝白字色","c2d5e4",.61,.04,None),
    "right":("右侧数字浅铝板","d6dce1",.57,.05,None),
    "digit":("大数字炭灰","253039",.61,.03,None),
}
def frames(r):
    v=[r.matrix_world@z.co for z in r.data.vertices[:12]]
    s=Return(v[1],v[2]);w=Return(v[0],v[1])
    assert 21.73<s.w<21.74 and 46.54<w.w<46.55
    assert s.n.y<-.999 and w.n.x<-.999
    assert (v[1]-Vector((147.631,280.255,.04))).length<.0001
    return s,w

def existing(r,s):
    c=bpy.data.collections[TARGET]
    old,=[o for o in c.objects if o.name.startswith("红砖整面")]
    select,sliced={},set()
    allowed=("底座深灰横段","层间浅色窄线","凹庭白框封窗","底部公开视线内玻璃","暗石立墩")
    for o in c.objects:
        if not o.name.startswith(allowed):continue
        assert o.parent==r and len(o.data.vertices)%8==0 and len(o.data.polygons)==len(o.data.vertices)//8*6
        x1=s.w
        pts=[s.local(o.matrix_world@q.co) for q in o.data.vertices]
        ids=[]
        for i in range(0,len(pts),8):
            x,y,z=zip(*pts[i:i+8])
            if min(x)<x1+.0001 and max(x)>-.0001 and min(z)<Z1:
                if max(z)<=Z1+.00002:ids.extend(range(i,i+8))
                else:sliced.add(o)
        if ids:select[o]=ids
    assert len(select)>=7 and old.parent==r
    west=bpy.data.collections[WEST].objects[TAG.replace("西南折角","外西")+"暖赭上部基墙"]
    assert west.parent==r
    return old,select,sliced,west

def textures(m):
    # Matte, subtly sandy mineral render rather than an oversized brick pattern.
    n=m.node_tree.nodes;nsc=n.new("ShaderNodeTexNoise");nsc.inputs["Scale"].default_value=135.
    bump=n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.0021
    l=m.node_tree.links
    l.new(nsc.outputs["Fac"],bump.inputs["Height"])
    l.new(bump.outputs["Normal"],n.get("Principled BSDF").inputs["Normal"])

def walls(g):
    f=g.f
    g.box(PANEL,"caramel",X0,f.w-.006,-.016,.222,Z0,Z1)
    g.box(TAG+"西南转角暖赭接缝","caramel",-.128,.027,-.006,.222,Z0,Z1)
    if g.has_trim:
        g.box(TRIM_BLADE,None,-.041,f.w+.041,-.027,.681,Z0-.015,Z1)
    for low,high in ROWS:
        lo,hi=XC-W*.5,XC+W*.5
        g.box(BLADE,None,lo,hi,-.279,.367,low,high)
        g.box(TAG+"窗内浅暗止面","dark",lo-.008,hi+.009,-.294,-.267,low-.010,high+.010)
        for p,q in ((lo,lo+.043),(hi-.043,hi)):
            g.box(TAG+"实见窄窗深色两侧返","reveals",p,q,-.259,.217,low+.015,high-.015)
        for z in (low+.041,high-.037):
            g.box(TAG+"低墙窄白框","white",lo+.036,hi-.036,-.174,-.088,z-.023,z+.025)
        slab=low+(high-low)*.694
        g.box(TAG+"低墙窄白框","white",lo+.039,hi-.041,-.179,-.085,slab-.028,slab+.029)
        mid=XC+.017
        for x in (lo+.049,mid,hi-.053):
            g.box(TAG+"低墙白色竖料","white",x-.026,x+.025,-.177,-.088,low+.039,high-.036)
        for a,b in ((lo+.071,mid-.028),(mid+.028,hi-.076)):
            for z,z2 in ((low+.064,slab-.031),(slab+.032,high-.059)):
                g.box(TAG+("青灰下窗" if a<XC else "略暗反光下窗"),"glass" if a<XC else "glass2",
                      a,b,-.198,-.157,z,z2)
        g.box(TAG+"照片近乎齐墙的窄窗下缘","reveals",lo-.013,hi+.013,-.241,.224,low-.029,low+.022)
    for z in (2.142,5.360,8.579,11.801,14.307):
        intervals=((.038,f.w-.035),) if z>14 else ((.038,XC-W*.5-.025),(XC+W*.5+.023,f.w-.035))
        for x,x1 in intervals:
            g.box(TAG+"近看才见的暗色墙带分缝","joint",x,x1,.219,.223,z-.004,z+.004)
    a,b,h,h1=VENT
    g.box(BLADE,None,a,b,.087,.244,h,h1)
    g.box(TAG+"墙跟照片单处小暗孔","dark",a-.012,b+.013,.019,.093,h-.013,h1+.011)

def _west_sign(g):
    a,b,h,h1=PLATE
    g.box(TAG+"西面楼牌基板","right",a+.100,b,.123,.158,h,h1)
    g.box(TAG+"蓝底左牌","navy",a,a+.872,.150,.177,h+.046,h1+.011)
    g.box(TAG+"照片蓝牌下缘细亮线","light_blue",a+.065,a+.785,.176,.180,h+.073,h+.088)
    # The 2023 pixels only resolve an enclosing light ring. Don't declare
    # its interior to be the later crest or fill in the blurred small print.
    xx=a+.762;zz=h+.221
    for j in range(20):
        q,t=j*2*pi/20,(j+1)*2*pi/20
        def pt(rad,ang): return g.f.p(xx+rad*cos(ang),.181,zz+rad*sin(ang))
        g.mesh(TAG+"左牌可辨环线 · 不判小徽图样","light_blue",
               [pt(.050,q),pt(.050,t),pt(.039,t),pt(.039,q)],[(0,1,2,3)])

def _labels(c,r,w,materials):
    path=Path(__file__).resolve().with_name("B012WestAddress.otf")
    font=bpy.data.fonts.load(str(path),check_existing=True)
    if not font.packed_file:font.pack()
    font.filepath="//B012WestAddress.otf"
    a,b,h,h1=PLATE
    out=[]
    for data,x,z,d,kw,key in (
        ("学19楼",a+.083,h+.161,.181,.181,"light_blue"),
        ("19",a+.964,h+.082,.164,.258,"digit"),
    ):
        n=TAG+data+" · 可编辑实见楼牌文字"
        cv=bpy.data.curves.new(n,"FONT")
        cv.body=data;cv.font=font;cv.size=kw;cv.extrude=.0007
        cv.materials.append(materials[key])
        o=bpy.data.objects.new(n,cv)
        c.objects.link(o);o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted()
        o.location=w.p(x,d,z)
        o.rotation_euler=Matrix((w.t,Vector((0,0,1)),w.n)).transposed().to_euler()
        out.append(o)
    return out

def apply_dorm19_southwest_lowwall(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    r=root_of(scene);view=scene.view_layers[0];view.update()
    f,w=frames(r)
    old,masks,slices,west=existing(r,f)
    co=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(co)
    mats={k:mat(*v) for k,v in COLORS.items()}
    for k,v in mats.items():v.name=TAG+COLORS[k][0]
    textures(mats["caramel"])
    g=Parts(f,co,r,mats);g.has_trim=bool(slices)
    walls(g);parts=g.flush()
    h=Parts(w,co,r,mats);_west_sign(h);h.flush()
    _labels(co,r,w,mats)
    for token in (BLADE,TRIM_BLADE):
        if token not in parts:continue
        o=parts[token];o.hide_render=True;o.display_type="WIRE";o.hide_set(True,view_layer=view)
    for o in (r,old,parts[PANEL]):
        m=o.modifiers.new(CUT,"BOOLEAN")
        m.operation="DIFFERENCE";m.solver="EXACT";m.object=parts[BLADE]
    for o in slices:
        m=o.modifiers.new(TRIM,"BOOLEAN")
        m.operation="DIFFERENCE";m.solver="EXACT";m.object=parts[TRIM_BLADE]
    for o,ids in masks.items():
        vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
    co["依据"]="\n".join(EVIDENCE)
    co["核实"]="077/b、078/r 是同一西南向折墙的两机位。照片可见暖赭落地，无旧灰通腰；靠庭一竖轴白窗。078/f 的学19楼/19牌在同一折角的西向面。"
    co["估配"]="仅 14.445m 以下四段；窗高、轴距、板缝和牌尺寸按影像估配。上段、道路、廊桥、两段架空和校门不改。"
    co["旧模板停显数"]=sum(len(i)//8 for i in masks.values())
    co["旧模板过界组件"]=len(slices)
    view.update()
    return co
