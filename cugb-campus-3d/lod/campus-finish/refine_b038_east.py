"""Retained B038 east end, only photo-visible upper wall and two window axes."""
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refine_b038_south import Strip,material,ROOF,ESTIMATED_TOP
GROUP="B038 · 高三楼 · 东山墙实景"
TAG="B038东山墙"
KEY="w658096480"
SOUTH=(32.889,307.386)
NORTH=(33.689,321.976)
ZMIN=2.90
ROWS=tuple(3.10+3.05*i for i in range(8))

def axes():
    a=Vector((*SOUTH,0)); b=Vector((*NORTH,0)); t=(b-a).normalized()
    return a,t,Vector((t.y,-t.x,0)),(b-a).length

class EastStrip(Strip):
    def __init__(self,col,root):
        super().__init__(col,root)
        self.a,self.t,self.n,self.w=axes()
    def create(self):
        objs=super().create()
        for o in objs:
            # South Strip.create uses inherited mark and name; use distinct prefix.
            if "B038南面精化" in o: del o["B038南面精化"]
            o.name="B038东山墙 · "+o.name.split(" · ",1)[1]
            o[TAG]=True
        return objs

def mask_east(root):
    old,=[o for o in root.children if "示意门窗" in o.name]
    a,t,n,w=axes(); chosen=[]
    for face in old.data.polygons:
        p=old.matrix_world@face.center-a
        if -.12<p.dot(n)<.12 and .06<p.dot(t)<w-.06 and p.z>=ZMIN:
            chosen+=list(face.vertices)
    assert chosen
    vg=old.vertex_groups.new(name=TAG+" · 原示意窗可恢复")
    vg.add(sorted(set(chosen)),1.,"REPLACE")
    mod=old.modifiers.new(TAG+" · 仅隐藏东面上部示意窗","MASK")
    mod.vertex_group=vg.name;mod.invert_vertex_group=True
    return len(set(chosen))

def window(s,frames,glass,shadow,x,z,w,h):
    s.box("凹窗深色底",shadow,x-w/2-.025,x+w/2+.025,z-.035,z+h+.035,.045,.072)
    s.box("银白窗框及窗台",frames,x-w/2,x+w/2,z,z+h,.076,.109)
    for i in range(2):
        xx=x-w/2+i*(w/2)
        s.box("玻璃双扇",glass,xx+.042,xx+w/2-.042,z+.046,z+h-.046,.108,.116)
    s.box("银白窗框及窗台",frames,x-w/2-.078,x+w/2+.078,z-.075,z-.005,.077,.174)

def apply_b038_east(scene,parent,layers):
    assert not bpy.data.collections.get(GROUP)
    root,=[o for o in scene.objects if o.get("档案编号")=="B038" and o.get("地图ID")==KEY]
    row,=[b for b in layers["buildings"] if b["archive_code"]=="B038" and b["key"]==KEY]
    assert SOUTH in [tuple(p) for p in row["polygon"][0]] and NORTH in [tuple(p) for p in row["polygon"][0]]
    assert root[ROOF]==ESTIMATED_TOP
    bpy.context.view_layer.update()
    col=bpy.data.collections.new(GROUP);parent.children.link(col)
    col["实景依据"]="091/f、091/r、091/u；可见29号牌、砖色山墙、水平浅色层带、两种窗轴。"
    col["范围"]="仅东山墙2.90m以上；当前27.8m估屋高不变，窗宽、分层非测量；遮挡首层、北墙及真实室内不猜测。"
    col["旧东面遮罩顶点"]=mask_east(root)
    s=EastStrip(col,root)
    wall=material("B038东 · 暖赭浅红墙",(.43,.20,.144),.83)
    line=material("B038东 · 水平浅灰层带",(.64,.61,.54),.78)
    frames=material("B038东 · 银白旧窗框",(.64,.65,.61),.52,.20)
    glass=material("B038东 · 灰蓝玻璃",(.125,.195,.213),.32,.08)
    shadow=material("B038东 · 窗口暗衬",(.086,.093,.087),.84)
    metal=material("B038东 · 可见外机米灰壳",(.56,.53,.47),.76)
    # Keep wall veneer just in front of the original prism and not past the
    # two adjacent façades. No change to archive footprint, roof or south strip.
    s.box("暖赭整墙",wall,.025,s.w-.025,ZMIN,27.785,-.015,.045)
    for z in ROWS:
        s.box("逐层浅灰水平带",line,.035,s.w-.035,z,z+.135,.045,.085)
        window(s,frames,glass,shadow,2.62,z+.60,1.76,1.52)
        window(s,frames,glass,shadow,s.w-2.45,z+.64,1.00,1.45)
    # Uppermost thin cap and one narrow visible vertical pale conduit.
    s.box("逐层浅灰水平带",line,.04,s.w-.04,27.39,27.54,.045,.086)
    s.box("局部浅色竖管",line,s.w-5.14,s.w-5.05,ZMIN,27.39,.055,.13)
    # Photograph-visible conventional AC groups only; exact installations not surveyed.
    for j in (0,1,2,3,4,6):
        z=ROWS[j]+.20
        s.box("可见类型分体外机",metal,2.20,2.88,z,z+.38,.12,.38)
        s.box("外机深色格栅",shadow,2.285,2.79,z+.065,z+.31,.38,.39)
    # The readable 29 plate exists adjacent to the narrow north axis.
    p=s.w-1.25; z=4.48
    s.box("楼号牌白底",frames,p-.28,p+.28,z-.18,z+.18,.08,.126)
    blue=material("B038东 · 楼号蓝牌",(.045,.13,.22),.68)
    s.box("楼号牌邻接蓝底",blue,p-.80,p-.28,z-.18,z+.18,.085,.124)
    s.create()
    # Embedded editable type, never external font. 29 only, illegible small text omitted.
    a,t,n,w=axes();up=Vector((0,0,1))
    curve=bpy.data.curves.new(TAG+" · 29","FONT");curve.body="29";curve.size=.235
    curve.align_x="CENTER";curve.align_y="CENTER";curve.extrude=.001
    curve.materials.append(shadow)
    ob=bpy.data.objects.new(TAG+" · 29号牌字",curve);col.objects.link(ob)
    world=Matrix((t,up,n)).transposed().to_4x4()
    world.translation=a+p*t+z*up+.131*n
    ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted();ob.matrix_world=world
    ob[TAG]=True
    return col

def check_b038_east(scene,layers):
    c=bpy.data.collections[GROUP]
    root,=[o for o in scene.objects if o.get("档案编号")=="B038" and o.get("地图ID")==KEY]
    obs=[o for o in c.objects if o.type=="MESH"]
    assert c["旧东面遮罩顶点"]>0 and len(obs)==10 and all(o.parent==root and o.get(TAG) for o in obs),len(obs)
    old,=[o for o in root.children if "示意门窗" in o.name]
    assert any(m.type=="MASK" and m.name.startswith(TAG) for m in old.modifiers)
    a,t,n,w=axes();up=Vector((0,0,1))
    wall=next(o for o in obs if "暖赭整墙" in o.name)
    glass=next(o for o in obs if "玻璃双扇" in o.name)
    def bvh(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
    b=bvh(glass);p=bvh(wall)
    hits=0
    for z in ROWS:
        for x,wd in ((2.62,1.76),(w-2.45,1.00)):
            org=a+(x-wd/4)*t+(z+1.05)*up+.5*n
            q=b.ray_cast(org,-n,1)[0]
            assert q is not None,(x,z)
            hits+=1
    for x,z in ((w/2,5.7),(w/2,15.0),(w/2,26.3)):
        org=a+x*t+z*up+.5*n
        assert p.ray_cast(org,-n,1)[0] is not None
        hits+=1
    assert c.objects.get(TAG+" · 29号牌字").data.body=="29"
    return {"editable_meshes":len(obs),"window_axes":2,"upper_rows":8,"surface_probes":hits,"preserved_roof_m":root[ROOF]}
