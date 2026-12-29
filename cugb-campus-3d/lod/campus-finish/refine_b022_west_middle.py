"""B022 west central long wall overlooking Xinshedai Plaza, from 098 and 099."""
import bpy,bmesh,math
from mathutils import Vector
COL="B022西面 · 中部连续窗墙"
SRC="校方098/6664820 r近照与独立099/6664819 f对向广场；四可辨窗组与成对浅石柱，估配非测绘"
A=Vector((14.223,245.732,0))
B=Vector((12.410,278.811,0))
U=(B-A).normalized();N=Vector((-U.y,U.x,0))
START,END=8.22,24.87
WINDOWS=((10.55,2.02),(14.25,2.20),(17.90,2.22),(21.55,2.10))
PIERS=(8.78,12.45,16.08,19.73,23.40)
MATS={
 "成组暗玻璃":("双餐厅 · 冷灰玻璃",(.087,.15,.15),.26),
 "暗色退口":("双餐厅 · 底槽",(.047,.054,.053),.72),
 "纵横深色窗挺":("双餐厅 · 深色窗框",(.19,.20,.20),.53),
 "成对浅石柱挂面":("双餐厅 · 浅色分缝板",(.55,.55,.49),.75),
 "浅石柱分缝":("双餐厅 · 防滑坡板",(.42,.44,.40),.85),
 "连续浅灰檐边窗台":("双餐厅 · 檐板",(.46,.48,.46),.62),
 "暖砖下裙":("双餐厅 · 红砖",(.39,.18,.13),.82),
}
def material(key):
    name,rgb,rough=MATS[key]
    m=bpy.data.materials.get(name)
    if m:return m
    # Original roof/body stays unchanged; use matching visual palette only
    # if an older established material name is absent.
    if key=="暖砖下裙":
        mates=[m for m in bpy.data.materials if m.name.startswith("双餐厅") and ("砖" in m.name or "暖红" in m.name)]
        if mates:return mates[0]
    m=bpy.data.materials.new("B022西中 · "+key);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=rough
    return m
def original(scene):
    r,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B022","w299166891")]
    p=[r.matrix_world@v.co for v in r.data.vertices]
    assert all(min(math.hypot(v.x-a.x,v.y-a.y) for v in p)<.065 for a in (A,B)),r.name
    return r
def pt(x,d,z):return A+U*x+N*d+Vector((0,0,z))
class Meshes:
    def __init__(self):self.parts={}
    def box(self,key,a,b,d0,d1,z0,z1):
        assert a<b and d0<d1 and z0<z1
        v,f=self.parts.setdefault(key,([],[]));k=len(v)
        v.extend(pt(x,d,z) for z in (z0,z1) for x,d in ((a,d0),(b,d0),(b,d1),(a,d1)))
        f.extend(tuple(k+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def window(self,x,w):
        a,b=x-w/2,x+w/2;lo,hi=1.10,3.18
        self.box("暗色退口",a-.044,b+.044,.012,.092,lo-.044,hi+.044)
        for i in range(3):
            l=a+w*i/3;r=a+w*(i+1)/3
            for z0,z1 in ((lo+.02,2.62-.03),(2.62+.03,hi-.02)):
                self.box("成组暗玻璃",l+.022,r-.022,.094,.122,z0,z1)
        for xx in (a,a+w/3,a+2*w/3,b):
            self.box("纵横深色窗挺",xx-.028,xx+.028,.117,.172,lo-.027,hi+.027)
        for z in (lo,2.62,hi):
            self.box("纵横深色窗挺",a-.027,b+.027,.117,.177,z-.025,z+.025)
        self.box("连续浅灰檐边窗台",a-.075,b+.075,.080,.236,lo-.085,lo-.017)
        self.box("暖砖下裙",a-.044,b+.044,.009,.082,.067,lo-.085)
    def emit(self,c,root):
        for key,(v,f) in self.parts.items():
            name="B022西中 · "+key
            me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
            me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(material(key));o["依据"]=SRC
            o["档案关联"]="B022/w299166891"
            # Mesh vertices are authored in world coordinates; inverse parent
            # cancels the existing archive transform without changing their
            # geometry, and keeps the whole facade attached when B022 moves.
            o.parent=root
            o.matrix_parent_inverse=root.matrix_world.inverted()
def apply(scene):
    root=original(scene)
    if scene.collection.children.get(COL):raise ValueError("Duplicate B022 west central wall")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SRC;c["范围"]="西墙由南向北8.22–24.87m；四组确见窗，旧南翼8.05m与远北树遮段不改"
    c["正式范围"]="B022完整保留，scope_cut_fraction=1.0；未改原屋盖、南出口、东入口、草坪"
    m=Meshes()
    for x,w in WINDOWS:m.window(x,w)
    for x in PIERS:
        for side in (-1,1):
            mid=x+side*.18;m.box("成对浅石柱挂面",mid-.175,mid+.175,.010,.229,.067,3.75)
        for z in (1.22,2.45):
            m.box("浅石柱分缝",x-.357,x+.357,.227,.239,z-.005,z+.005)
    # The narrow fascia under the existing pitched roof is visible in both
    # views; do not replace the already modelled tiled roof or add equipment.
    m.box("连续浅灰檐边窗台",START,END,.035,.247,3.68,3.86)
    m.emit(c,root);bpy.context.view_layer.update();return c
def check(scene):
    root=original(scene)
    bpy.context.view_layer.update()
    c=scene.collection.children.get(COL);assert c and len(c.objects)==len(MATS)
    for o in c.objects:
        assert o.parent==root,o.name
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            q=(o.matrix_world@v.co)-A
            assert START-.001<=q.dot(U)<=END+.001 and q.dot(N)>.0,o.name
    return {"editable_meshes":len(c.objects),"visible_window_groups":len(WINDOWS),"paired_stone_pilasters":len(PIERS),"nominal_face_extent_m":round(END-START,2),"prior_south_return_preserved":True}
