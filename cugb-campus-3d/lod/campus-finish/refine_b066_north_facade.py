"""B066 north short wall, matched to official 077/f+l and 078/r."""
from mathutils import Vector
import bpy

import refine_b066_east_facade as east

SCOPE="B066 · 北短墙 · 实墙瓷砖及西角玻璃返折"
MARK="B066北面实景"
A=east.B.copy()
B=Vector((141.953,260.583,0))
T=(B-A).normalized()
N=Vector((T.y,-T.x,0))
L=(B-A).length
FLOOR,ROOF=east.FLOOR,east.ROOF
BELTS=east.BELTS
DSKIN=.169
# Record references use a western datum; mesh coordinates run east-to-west.
def u(west_distance):
    return L-west_distance

def point(west_distance,z,d=0):
    return A+u(west_distance)*T+d*N+Vector((0,0,z))

def local(x,z,d=0):
    return A+x*T+d*N+Vector((0,0,z))

DOOR=(3.641,5.018,.078,2.213)
GLASS_SPAN=(.028,2.032,.136,3.115)
RAIN_TUBE_X=14.64
AC_X=18.56
AC_Z=4.38
UTILITY_X=20.36
SKIN="无窗贴砖与洞口完整侧壁"
BASE="北墙青灰墙脚"
BELT="浅瓷楼层压带"
RETURN_GLASS="西角短返折玻璃"
RETURN_RIB="西角深色竖框与墙脚"
RETURN_EAVE="西角门头黑檐及木条"
AC="北面外机及墙架"
PIPE="高位折口雨管和中央近地短管"
SIGN="原门侧两块浅蓝牌面"
VIS=frozenset((SKIN,BASE,BELT,RETURN_GLASS,RETURN_RIB,RETURN_EAVE,AC,PIPE,SIGN))


def template(old,dg):
    obj=old.evaluated_get(dg)
    data=obj.to_mesh()
    try:
        result=[]
        for item in data.polygons:
            q=obj.matrix_world@item.center-A
            x,d=q.dot(T),q.dot(N)
            if .1<x<L-.1 and .038<d<.046:
                result.append((L-x,q.z,d))
        return result
    finally:
        obj.to_mesh_clear()


class NorthMeshes(east.EastMeshes):
    def part(self,tag,mat,verts,faces):
        v,f,mats,ids=self.groups[tag]
        k=len(v)
        v.extend(self.inverse@local(x,z,d) for x,z,d in verts)
        f.extend(tuple(k+i for i in p) for p in faces)
        if mat not in mats:
            mats.append(mat)
        ids.extend([mats.index(mat)]*len(faces))

    def install(self):
        assert set(self.groups)==VIS
        for tag,(v,f,mats,ids) in self.groups.items():
            name="B066 北 · "+tag
            assert name not in bpy.data.objects
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(v,[],f)
            mesh.update()
            for mat in mats:
                mesh.materials.append(mat)
            for p,index in zip(mesh.polygons,ids):
                p.material_index=index
            obj=bpy.data.objects.new(name,mesh)
            self.col.objects.link(obj)
            obj.parent=self.root
            obj[MARK]=tag


def apply_b066_north_facade(scene,parent=None):
    root,old=east.target(scene)
    assert SCOPE not in bpy.data.collections
    assert "B066 · 北回墙 | 西端单门" in bpy.data.collections
    if parent is None:
        prev=bpy.data.collections[east.SCOPE]
        parent,=[c for c in (scene.collection,*bpy.data.collections) if c.children.get(prev.name)]
    bpy.context.view_layer.update()
    existing=template(old,bpy.context.evaluated_depsgraph_get())
    assert len(existing)==30
    col=bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["校方实景"]="077/6664841 f、l; 078/6664840 r"
    col["范围"]="仅北短墙，保留原北门位置、屋面和其余三墙；不猜测连廊内部。"
    col["遮住的旧示意窗平面"]=len(existing)
    m=NorthMeshes(root,col)
    tile=east.tile_material()
    tile.name="B066 北 · 冷灰小方砖"
    dot,=[n for n in tile.node_tree.nodes if n.type=="VECT_MATH" and n.operation=="DOT_PRODUCT"]
    dot.inputs[1].default_value=T
    def mat(name,c,rough=.65,metal=0):
        t=east.material(name,c,rough,metal)
        t.name="B066 北 · "+name
        return t
    pale=mat("窗间浅瓷条",(.556,.593,.578))
    dark=mat("竖框与檐口深灰",(.067,.077,.077),.51,.20)
    glass1=mat("灰绿返折玻璃",(.085,.150,.157),.29,.16)
    glass2=mat("青灰返折玻璃",(.106,.181,.188),.30,.16)
    wood=mat("深麦芽色窄木条",(.359,.204,.092),.74)
    base=mat("裙边浅灰磨石",(.38,.411,.397),.8)
    paint=mat("浅色外机金属",(.489,.506,.469))
    pipe=mat("旧雨管",(.285,.293,.239),.73,.20)
    hose=mat("外机线套和短管",(.211,.229,.207),.67,.20)
    enamel1=mat("哑光浅蓝牌",(.373,.541,.567),.38,.15)
    enamel2=mat("哑光蓝灰牌",(.159,.327,.356),.38,.16)
    
    def box(tag,material,w0,w1,z0,z1,d0,d1):
        m.box(tag,material,u(w1),u(w0),z0,z1,d0,d1)
    def tube(tag,material,a,b,r,n=10):
        m.tube(tag,material,(u(a[0]),a[1],a[2]),(u(b[0]),b[1],b[2]),r,n)
    def disc(tag,material,w,z,r,d0,d1,n=20):
        m.disc(tag,material,u(w),z,r,d0,d1,n)

    holes=[(u(b),u(a),z0,z1) for a,b,z0,z1 in (DOOR,GLASS_SPAN)]
    m.panel(SKIN,tile,(.006,L-.004,FLOOR,ROOF-.011),.036,DSKIN,holes)
    # Wall base has a real discontinuity at the photographed door and glazed corner.
    for a,b in ((2.032,DOOR[0]),(DOOR[1],L-.006)):
        box(BASE,base,a,b,FLOOR,.094,.162,.193)
    # Close the west reveal carefully while leaving the already-built east trim intact.
    box(SKIN,tile,L-.024,L+.003,FLOOR,ROOF-.011,.004,DSKIN)
    for z in BELTS:
        box(BELT,pale,.001,L-.008,z,z+.102,.162,.246)
        box(BELT,base,.026,L-.034,z-.023,z-.002,.168,.203)

    for j,(a,b) in enumerate(((.107,1.044),(1.096,1.963))):
        box(RETURN_GLASS,(glass1,glass2)[j],a,b,.225,1.657,.073,.111)
        box(RETURN_GLASS,(glass2,glass1)[j],a,b,1.710,3.039,.074,.112)
    for a,b in ((-.037,.107),(1.044,1.096),(1.963,2.032)):
        box(RETURN_RIB,dark,a,b,.137,3.107,-.046,.188)
    box(RETURN_RIB,dark,-.098,.045,.105,3.103,-.128,.213)
    box(RETURN_RIB,dark,.043,1.963,.126,.227,.066,.190)
    box(RETURN_RIB,dark,.106,1.965,1.657,1.710,.082,.184)
    box(RETURN_RIB,dark,.043,1.963,3.029,3.115,.063,.192)
    box(RETURN_EAVE,dark,-.103,2.100,3.097,3.240,-.126,.350)
    box(RETURN_EAVE,dark,-.091,2.100,3.558,3.806,-.122,.285)
    box(RETURN_EAVE,dark,-.086,2.056,3.233,3.572,-.097,.223)
    for j in range(24):
        a=-.049+.087*j
        box(RETURN_EAVE,wood,a,a+.034,3.260,3.558,.216,.255)

    # Two stacked real plaques, only their reliable forms/colors, not invented inscriptions.
    for a,b,lo,hi,c in ((2.966,3.422,1.709,1.997,enamel1),(3.010,3.416,1.374,1.640,enamel2)):
        box(SIGN,dark,a-.026,b+.026,lo-.021,hi+.022,.166,.193)
        box(SIGN,c,a,b,lo,hi,.188,.200)

    x,z=AC_X,AC_Z
    box(AC,paint,x-.349,x+.349,z,z+.460,.169,.460)
    box(AC,pale,x-.388,x+.413,z-.063,z-.022,.161,.511)
    for a in (x-.281,x+.225):
        tube(AC,pipe,(a,z-.254,.174),(a,z-.052,.407),.018,8)
    disc(AC,dark,x-.062,z+.232,.155,.458,.472,n=22)
    disc(AC,paint,x-.062,z+.232,.040,.474,.488,n=16)
    for j in range(-4,5):
        off=j*.030
        h=(.145*.145-off*off)**.5
        box(AC,paint,x-.062+off-.004,x-.062+off+.004,z+.232-h,z+.232+h,.471,.479)
    for a,b in (((x-.267,z+.20,.468),(x-.458,z+.29,.279)),
                ((x-.458,z+.29,.279),(x-.540,z+.53,.185)),
                ((x-.540,z+.53,.185),(x-.550,z+1.11,.188)),
                ((x-.550,z+1.11,.188),(x-.626,z+1.34,.182))):
        tube(PIPE,hose,a,b,.020)
    x=RAIN_TUBE_X
    for a,b in (((x,8.22,.236),(x,14.91,.236)),
                ((x,14.91,.236),(x-.135,15.014,.174)),
                ((x,8.23,.236),(x-.115,8.103,.195))):
        tube(PIPE,pipe,a,b,.043,12)
    for z in (8.76,10.64,12.81,14.30):
        tube(PIPE,paint,(x,z-.033,.236),(x,z+.033,.236),.054,14)
        box(PIPE,pale,x-.083,x+.084,z-.021,z+.021,.168,.239)
    for j,(dx,h) in enumerate(((-.189,.575),(.041,.608),(.284,.562))):
        a=UTILITY_X+dx
        tube(PIPE,(hose,pipe,pale)[j],(a,.048,.252),(a,h,.252),.046,10)
        tube(PIPE,(hose,pipe,pale)[j],(a,h,.252),(a,h+.044,.178),.046,10)
    m.install()
    bpy.context.view_layer.update()
    return {"editable_meshes":len(col.objects),"legacy_north_template_planes_kept":len(existing)}
