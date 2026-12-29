"""B036 south straight front: documented high four-character sign and upper bays."""
import bpy,bmesh,math
from mathutils import Vector,Matrix
COL="B036 餐饮中心 · 南侧西端高牌与上层立面"
SRC="校方108/6664810 l南向反看高位四字及红砖横窗体；107/6664811 l近照确认牌面与立面关系；未见低层仍保持"
A=(-100.054,166.227)
B=(-77.094,166.445)
U=(Vector(B)-Vector(A)).normalized()
OUT=Vector((U.y,-U.x))
L=(Vector(B)-Vector(A)).length
TEXT="餐饮中心"
KEYS={
 "浅暖石框":("餐厅暖灰浅石",(.66,.63,.54),0.,.82),
 "高位深灰格栅安装面":("深灰幕墙金属",(.16,.18,.18),.35,.61),
 "高牌水平百叶":("亚光灰铝百叶",(.28,.31,.31),.45,.53),
 "暖红横窗盒":("餐厅温红砖板",(.49,.23,.17),0.,.82),
 "退后暗窗底":("门洞与内退暗影",(.035,.047,.046),0.,.74),
 "上层横带玻璃":("餐厅青灰蓝反射玻璃",(.075,.14,.17),.15,.26),
 "浅灰分格外框":("浅色窗扇外框",(.61,.62,.56),.24,.52),
 "实见平台护栏":("亚光灰铝百叶",(.34,.36,.35),.38,.53),
 "牌字银白":("北门银白立体字（非校方字体）",(.85,.84,.76),.56,.30),
}
def root(scene):
    o,=[x for x in scene.objects if (x.get("档案编号"),x.get("地图ID"))==("B036","w627109330")]
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    for a in (A,B):
        assert min(math.hypot(p.x-a[0],p.y-a[1]) for p in pts)<.065,("B036 south source edge",a)
    return o
def getmat(key):
    ref,col,metal,rough=KEYS[key]
    m=bpy.data.materials.get(ref)
    if m is None:
        candidates=[m for m in bpy.data.materials if m.name.startswith(ref)]
        if candidates:m=candidates[0]
    if m is not None:return m
    m=bpy.data.materials.new(COL+" · "+key);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*col,1)
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return m
def pp(s,d,z):
    return Vector((A[0]+U.x*s+OUT.x*d,A[1]+U.y*s+OUT.y*d,z))
class Builder:
    def __init__(self):self.parts={}
    def box(self,key,x0,x1,d0,d1,z0,z1):
        assert x1>x0 and d1>d0 and z1>z0
        v,f=self.parts.setdefault(key,([],[]));at=len(v)
        v.extend(pp(x,d,z) for z in (z0,z1) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1)))
        f.extend(tuple(at+i for i in face) for face in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
    def emit(self,c):
        for key,(v,f) in self.parts.items():
            name=COL+" · "+key
            m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
            o=bpy.data.objects.new(name,m);c.objects.link(o);m.materials.append(getmat(key));o["依据"]=SRC
            o["建筑档案关联"]="B036/w627109330"
    def window(self,x0,x1,z0,z1,d,panes):
        self.box("退后暗窗底",x0-.035,x1+.035,d-.04,d+.005,z0-.035,z1+.035)
        self.box("上层横带玻璃",x0+.018,x1-.018,d+.012,d+.045,z0+.018,z1-.018)
        for i in range(panes+1):
            x=x0+(x1-x0)*i/panes
            self.box("浅灰分格外框",x-.035,x+.035,d+.041,d+.11,z0-.034,z1+.034)
        for z in (z0,z0+.67*(z1-z0),z1):
            self.box("浅灰分格外框",x0-.034,x1+.034,d+.041,d+.11,z-.034,z+.034)
def apply(scene):
    r=root(scene)
    if scene.collection.children.get(COL):raise ValueError("Duplicate B036 south high face")
    # Reuse the packed open-license B036 font already loaded by the north sign.
    refs=[o for o in scene.objects if o.type=="FONT" and o.name.startswith("地大餐饮中心 · 独立活字")]
    assert refs and refs[0].data.font is not None, "B036 north sign font prerequisite"
    font=refs[0].data.font
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SRC;c["范围"]="仅23m南直墙可见中上部；不延伸弧区/西侧，不塑造未证地面入口"
    b=Builder()
    # Warm stone border and visible top plaque. Recess and backing retained as
    # assembled surface pieces rather than cutting a building interior.
    for x0,x1 in ((.40,2.34),(20.80,L-.40)):
        b.box("浅暖石框",x0,x1,.015,.21,4.85,15.53)
    for lo,hi in ((12.35,12.75),(15.20,15.54),(10.32,10.55)):
        b.box("浅暖石框",2.34,20.80,.02,.24,lo,hi)
    b.box("高位深灰格栅安装面",2.34,20.80,.05,.29,12.75,15.20)
    for k in range(25):
        z=12.81+k*.093
        b.box("高牌水平百叶",2.39,20.75,.289,.377,z,z+.038)
    # Upper shallow setback window band directly below the plaque.
    b.window(3.18,19.97,10.56,12.18,.115,9)
    for x0,x1 in ((2.34,3.18),(19.97,20.80)):
        b.box("浅暖石框",x0,x1,.020,.226,10.55,12.35)
    # Visible projecting low red volume, split to leave an actual recessed
    # horizontal window ribbon; lowest story is obscured and unchanged.
    lo,hi=4.84,10.32;wx0,wx1=4.20,19.05
    for z0,z1 in ((lo,7.19),(8.53,hi)):
        b.box("暖红横窗盒",3.65,19.58,.045,.72,z0,z1)
    for x0,x1 in ((3.65,wx0),(wx1,19.58)):
        b.box("暖红横窗盒",x0,x1,.045,.72,7.19,8.53)
    b.window(wx0,wx1,7.24,8.48,.56,8)
    b.box("浅暖石框",3.56,19.67,.035,.78,10.25,10.39)
    # Thin railing that is visible on the forward terrace in the two images.
    for i in range(27):
        x=3.80+i*(19.42-3.80)/26
        b.box("实见平台护栏",x-.019,x+.019,.684,.725,10.39,11.15)
    for z in (10.74,11.14):
        b.box("实见平台护栏",3.78,19.45,.679,.731,z-.022,z+.022)
    b.emit(c)
    # Font local X follows the facade and local Y points up; its face normal
    # points outward south. Separate four editable text curves use the already
    # packed B036 substitute typography from the official north sign.
    orient=Matrix((Vector((U.x,U.y,0)),Vector((0,0,1)),Vector((OUT.x,OUT.y,0)))).transposed().to_4x4()
    for i,ch in enumerate(TEXT):
        data=bpy.data.curves.new(COL+" · 活字 "+ch,"FONT")
        data.body=ch;data.font=font;data.align_x="CENTER";data.align_y="CENTER"
        data.size=1.58;data.extrude=.038;data.bevel_depth=.008;data.materials.append(getmat("牌字银白"))
        ob=bpy.data.objects.new(data.name,data);c.objects.link(ob)
        m=orient.copy();m.translation=pp(4.15+(i+.5)*3.65,.397,13.99);ob.matrix_world=m
        ob["依据"]=SRC
    return c
def check(scene):
    c=scene.collection.children.get(COL)
    assert c
    meshes=[o for o in c.objects if o.type=="MESH"];letters=[o for o in c.objects if o.type=="FONT"]
    assert len(meshes)==8 and len(letters)==4
    assert "".join(o.data.body for o in sorted(letters,key=lambda o:o.location.x))==TEXT
    assert all(o.data.font==letters[0].data.font for o in letters)
    for o in meshes:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    return {"editable_meshes":len(meshes),"editable_letters":len(letters),"observed_window_bands":2,"south_edge_m":round(L,2)}
