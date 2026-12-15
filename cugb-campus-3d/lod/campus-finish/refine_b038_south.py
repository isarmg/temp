"""Interpret only the photograph-visible B038 south residential elevation."""
from math import isclose
import bpy
from mathutils import Vector

CODE="B038"
KEY="w658096480"
SCOPE="B038 · 夏日广场北长楼 · 朝南立面"
MARK="B038南面精化"
ROOF="B038影像估顶 m"
ESTIMATED_TOP=27.8
ORIGINAL_TOP=15.24
SOUTH_W=(-101.092,304.959)
SOUTH_E=(32.889,307.386)
UP=Vector((0,0,1))


def axes():
    a=Vector((*SOUTH_W,0))
    b=Vector((*SOUTH_E,0))
    t=(b-a).normalized()
    return a,t,Vector((t.y,-t.x,0)),(b-a).length


def material(name,c,rough=.7,metallic=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*c,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metallic
    return m


class Strip:
    def __init__(self,col,root):
        self.col=col
        self.root=root
        self.a,self.t,self.n,self.w=axes()
        self.data={}
        self.im=root.matrix_world.inverted()

    def box(self,group,style,x0,x1,z0,z1,d0,d1):
        assert x0<x1 and z0<z1 and d0<d1
        verts,polys,indices,styles=self.data.setdefault(group,([],[],[],[]))
        if style not in styles:styles.append(style)
        k=len(verts)
        for depth in (d0,d1):
            verts.extend(self.im@(self.a+x*self.t+z*UP+depth*self.n)
                         for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1)))
        # axes local x,z,outward: x cross z = outward
        polys.extend(tuple(k+j for j in f) for f in
                     ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
        indices.extend([styles.index(style)]*6)

    def create(self):
        result=[]
        for group,(v,p,idx,styles) in self.data.items():
            mesh=bpy.data.meshes.new("B038 · "+group)
            mesh.from_pydata(v,[],p);mesh.update()
            for m in styles:mesh.materials.append(m)
            for face,k in zip(mesh.polygons,idx):face.material_index=k
            o=bpy.data.objects.new(mesh.name,mesh)
            self.col.objects.link(o)
            o.parent=self.root
            o[MARK]=group
            o["立面归属"]=CODE
            result.append(o)
        return result


def remove_south_template(root):
    """Skip only the existing quad strips on the replaced face."""
    obj,=[o for o in root.children if "示意门窗" in o.name]
    a,t,n,w=axes()
    old=obj.data
    remain=[]
    for p in old.polygons:
        mid=obj.matrix_world@p.center-a
        if -.12<mid.dot(n)<.12 and 0<mid.dot(t)<w:
            continue
        remain.append(p)
    assert 0<len(remain)<len(old.polygons)
    used=sorted({i for p in remain for i in p.vertices})
    remap={i:j for j,i in enumerate(used)}
    new=bpy.data.meshes.new(old.name+" · 原三侧示意")
    new.from_pydata([old.vertices[i].co[:] for i in used],[],[tuple(remap[i] for i in p.vertices) for p in remain])
    new.update()
    for m in old.materials:new.materials.append(m)
    for p,q in zip(new.polygons,remain):p.material_index=q.material_index
    obj.data=new
    obj["范围说明"]="北及两端使用以前未核的示意窗，不代表实际立面。"
    return len(old.polygons)-len(remain)


def apply_b038_south(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    assert root["地图ID"]==KEY and not root["地图名称"] and ROOF not in root
    bpy.context.view_layer.update()
    count=remove_south_template(root)
    local=root.matrix_world.copy()
    inverse=local.inverted()
    bottom=min((local@v.co).z for v in root.data.vertices)
    assert isclose(bottom,-.027,abs_tol=.00015)
    assert isclose(max((local@v.co).z for v in root.data.vertices),ORIGINAL_TOP,abs_tol=.00015)
    for v in root.data.vertices:
        p=local@v.co
        if abs(p.z-ORIGINAL_TOP)<.00015:
            p.z=ESTIMATED_TOP;v.co=inverse@p
    root.data.update()
    root[ROOF]=ESTIMATED_TOP
    root["高度 m"]=ESTIMATED_TOP-.040
    root["高度来源"]="2023校方全景的地物对齐估高，屋顶世界27.8m，非测绘数据；原用途推算15.2m不适合照片。"
    root["底模接地"]="原OSM地表接触与占地不变，B038本轮只提高原估屋顶标高与重做南面。"
    col=bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["范围"]="2023校园全景仅证明南长面可见上部；底层、北侧和精确窗数未验证；不加楼名、门号。"
    col["替换旧南窗示意面"]=count
    s=Strip(col,root)
    band=material("B038 · 暖赭橙砖",(.36,.149,.084),.82)
    brick=material("B038 · 砖色受光差",(.42,.188,.107),.81)
    finish=material("B038 · 窗下浅灰白封板",(.62,.60,.54),.78)
    cream=material("B038 · 银白窗梃",(.67,.68,.63),.53,.28)
    vent=material("B038 · 窗洞及封阳台阴影",(.095,.103,.107),.82)
    glasses=[material("B038 · 阳台玻璃 "+str(i),col,.24,.09) for i,col in enumerate((
        (.082,.141,.176),(.116,.185,.218),(.17,.218,.236),(.07,.106,.129),(.245,.268,.272)))]
    # Wall field stays on the documented edge; projected frame depth is approximate.
    s.box("南墙砖色与屋檐",band,.04,s.w-.04,-.025,ESTIMATED_TOP,-.022,.017)
    s.box("南墙砖色与屋檐",brick,.02,s.w-.02,26.87,27.75,.016,.12)
    s.box("南墙砖色与屋檐",band,.04,s.w-.03,.08,1.00,.018,.041)
    fixture=material("B038 · 米灰外机壳",(.54,.515,.456),.66,.13)
    grille=material("B038 · 外机遮罩",(.22,.23,.22),.85)
    bays=20
    pitch=(s.w-2.25)/bays
    # Eight discernible upper rows; lowest wall intentionally unlettered/unresolved.
    sill_levels=(3.75,6.80,9.85,12.90,15.95,19.00,22.05,25.10)
    for i in range(bays):
        bx=1.125+pitch*i
        pier=bx+pitch*.71
        s.box("南墙砖色与屋檐",brick,pier,pier+.14,3.5,26.89,.017,.096)
        for row,z in enumerate(sill_levels):
            wide=pitch*(.63 if i not in (2,9,16) else .55)
            x=bx+.21
            low=.61+(.10 if (i+row)%8==0 else 0)
            width=wide
            z0=z+low
            top=z0+.98
            projected=.19 if (i,row) in ((6,3),(11,4),(16,5)) else .13
            s.box("浅灰封阳台实体",finish,x,x+width,z-.12,z0,.004,projected+.07)
            s.box("阳台窗洞与分窗",vent,x,x+width,z0,top,.005,projected+.017)
            s.box("阳台窗梃与上下框",cream,x,x+width,z0,z0+.046,projected+.015,projected+.046)
            s.box("阳台窗梃与上下框",cream,x,x+width,top-.055,top+.018,projected+.015,projected+.046)
            panes=5 if (i+row)%11==0 else 4
            for j in range(panes):
                left=x+width*j/panes
                right=x+width*(j+1)/panes
                s.box("阳台窗洞与分窗",glasses[(i*11+row*7+j)%len(glasses)],left+.064,right-.049,z0+.046,top-.055,projected+.009,projected+.026)
                s.box("阳台窗梃与上下框",cream,left,left+.054,z0,top,projected+.012,projected+.050)
            s.box("阳台窗梃与上下框",cream,x+width-.048,x+width,z0,top,projected+.012,projected+.050)
            # Inset narrow stacked private-window field, not copied from any single apartment.
            xx=pier+.32
            ww=pitch*.195
            s.box("砖带窄窗",vent,xx-.043,xx+ww+.043,z+.49,z+1.92,.016,.068)
            s.box("砖带窄窗",cream,xx,xx+ww,z+.61,z+1.77,.064,.081)
            for j in (0,1):
                l=xx+j*ww*.5
                s.box("砖带窄窗",glasses[(i+row+j+1)%len(glasses)],l+.04,l+ww*.5-.022,z+.663,z+1.72,.081,.095)
            if (i*3+row*5)%7 in (1,6):
                acx,acz=xx+.09,z-.07
                s.box("可见类型外机 · 位置示意",fixture,acx,acx+.62,acz,acz+.40,.050,.385)
                for bar in range(4):
                    h=acz+.074+.075*bar
                    s.box("可见类型外机 · 位置示意",grille,acx+.075,acx+.52,h,h+.022,.385,.393)
    parts=s.create()
    col["可见窗带级数"]=len(sill_levels)
    col["宽跨方案"]="20 个重复分跨为近似节奏，不是照片完整门窗计数。"
    return len(parts)
