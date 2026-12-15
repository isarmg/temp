"""B066 west frontage only. Existing use/name and original envelope remain untouched."""
from collections import defaultdict
import bpy
from mathutils import Vector

CODE="B066"
KEY="w980542747"
SCOPE="B066 · 中北路已见西面 · 格栅与上部横窗"
MARK="B066西面精化"
S=(142.998,204.311)
N=(141.953,260.583)
ROWS=(4.18,6.37,8.56,10.75,12.94)
THRESHOLD_D=.76
# y along west face increasing to the north; the door widths are approximate.
ENTRIES=((9.85,3.42),(28.65,3.30))
NORTH_BAYS=tuple(31.3+2.64*i for i in range(10))
SOUTH_SPANS=((1.28,3.05,2),(5.28,7.45,2),(8.26,11.38,3),(12.21,29.82,15))


def basis():
    a=Vector((*S,0)); vec=Vector((N[0]-S[0],N[1]-S[1],0))
    t=vec.normalized()
    return a,t,Vector((-t.y,t.x,0)),vec.length


def xyz(u,z,d):
    a,t,n,_=basis()
    return a+u*t+Vector((0,0,z))+d*n


def material(name,c,rough=.62,metal=0):
    m=bpy.data.materials.new("B066 · "+name)
    m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*c,1)
    p["Metallic"].default_value=metal
    p["Roughness"].default_value=rough
    return m


def small_tile():
    m=material("浅冷灰小方砖",(.58,.619,.633),.73)
    tr=m.node_tree; n=tr.nodes; l=tr.links
    pos=n.new("ShaderNodeNewGeometry"); parts=n.new("ShaderNodeSeparateXYZ")
    pack=n.new("ShaderNodeCombineXYZ"); grid=n.new("ShaderNodeTexBrick")
    grid.offset=0;grid.squash=1
    for k,v in {"Scale":1,"Brick Width":.122,"Row Height":.122,"Mortar Size":.0032,
                "Mortar Smooth":.0014,"Color1":(.611,.658,.677,1),
                "Color2":(.551,.599,.615,1),"Mortar":(.402,.439,.441,1)}.items():
        grid.inputs[k].default_value=v
    l.new(pos.outputs["Position"],parts.inputs[0])
    l.new(parts.outputs["Y"],pack.inputs["X"])
    l.new(parts.outputs["Z"],pack.inputs["Y"])
    l.new(pack.outputs[0],grid.inputs["Vector"])
    l.new(grid.outputs["Color"],n["Principled BSDF"].inputs["Base Color"])
    return m


class Meshes:
    def __init__(self,col,root):
        self.col,self.root=col,root
        self.inv=root.matrix_world.inverted()
        self.groups=defaultdict(lambda:([],[],[],[]))

    def box(self,group,mat,u0,u1,z0,z1,d0,d1):
        assert u0<u1 and z0<z1 and d0<d1,(group,u0,u1,z0,z1,d0,d1)
        coords,faces,mats,indices=self.groups[group]
        line=((u0,z0),(u1,z0),(u1,z1),(u0,z1))
        k=len(coords)
        for d in (d0,d1):
            coords.extend(self.inv@xyz(u,z,d) for u,z in line)
        # u points north, up cross? U x up points east, opposite visible west.
        faces.extend(tuple(k+j for j in f) for f in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
        if mat not in mats:mats.append(mat)
        indices.extend([mats.index(mat)]*6)

    def install(self):
        for name,(verts,polys,mats,idx) in self.groups.items():
            data=bpy.data.meshes.new("B066 · "+name)
            data.from_pydata(verts,[],polys);data.update()
            for m in mats:data.materials.append(m)
            for p,i in zip(data.polygons,idx):p.material_index=i
            obj=bpy.data.objects.new(data.name,data)
            self.col.objects.link(obj);obj.parent=self.root
            obj[MARK]=name;obj["立面归属"]=CODE
        return len(self.groups)


def strip_old_west(root):
    obj,=[o for o in root.children if "示意门窗" in o.name]
    a,t,n,w=basis(); mesh=obj.data
    keep=[]
    for p in mesh.polygons:
        c=obj.matrix_world@p.center-a
        if -.135<c.dot(n)<.135 and .001<c.dot(t)<w-.001:continue
        keep.append(p)
    assert 0<len(keep)<len(mesh.polygons)
    used=sorted({i for p in keep for i in p.vertices});remap={i:j for j,i in enumerate(used)}
    new=bpy.data.meshes.new(mesh.name+" · 三侧原示意")
    new.from_pydata([mesh.vertices[i].co[:] for i in used],[],[tuple(remap[i] for i in p.vertices) for p in keep]);new.update()
    for m in mesh.materials:new.materials.append(m)
    for p,q in zip(new.polygons,keep):p.material_index=q.material_index
    obj.data=new
    return len(mesh.polygons),len(mesh.polygons)-len(keep)


def apply_b066_west(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    assert root["地图ID"]==KEY and not root.get(MARK)
    bpy.context.view_layer.update()
    total,removed=strip_old_west(root)
    root[MARK]="2023校方全景分段核立面；底图功能旧注不变，不视为现名。"
    col=bpy.data.collections.new(SCOPE);parent.children.link(col)
    col["资料边界"]="仅西向面；不复原其他侧、连廊和2023功能牌。"
    col["现采信窗带"]=len(ROWS);col["原示意窗面"]=total;col["被取代西面窗片"]=removed
    p=Meshes(col,root)
    _,_,_,w=basis()
    tile=small_tile()
    lining=material("冷白窗楣与瓷挑板",(.67,.689,.678),.62)
    silver=material("浅灰铝窗与栏杆",(.58,.616,.633),.51,.27)
    grey=material("上部窗凹槽",(.09,.118,.129),.74)
    glass=[material("日间上窗反射"+str(i),c,.29,.08) for i,c in enumerate(
        ((.105,.162,.194),(.15,.222,.252),(.114,.179,.193),(.190,.231,.244),(.074,.114,.132)))]
    dark=material("深石墨雨檐",(.061,.071,.076),.58,.18)
    light=material("浅灰门槛",(.37,.394,.405),.72)
    moss=[material("首层冷绿玻璃"+str(i),c,.23,.12) for i,c in enumerate(
        ((.058,.110,.109),(.086,.132,.133),(.077,.118,.105),(.055,.078,.081)))]
    wood=[material("格栅暖木"+str(i),c,.57) for i,c in enumerate(
        ((.46,.269,.111),(.51,.313,.151),(.42,.239,.091),(.49,.289,.131)))]
    SHELL="浅灰贴砖与楼层压缝"
    FIN="黑檐下通长木条"
    RAIL="北段挑篮栏杆"
    BASKET="北段独立挑板"
    GW="首层深绿玻璃"
    GS="首层黑框及底脚"
    ENT="双入口阈石与黑框"
    GRID="入口木格栅"
    UW="上部玻璃"
    UF="上窗框与窗洞"
    p.box(SHELL,tile,.021,w-.021,3.24,15.239,-.013,.019)
    p.box(SHELL,lining,.036,w-.036,15.06,15.229,.010,.103)
    p.box(GS,dark,.02,w-.02,-.024,3.48,-.013,.031)
    p.box(GS,dark,.02,w-.02,3.03,3.66,.026,.345)
    p.box(GS,dark,.021,w-.021,3.62,3.88,.017,.196)
    for j in range(int((w-.28)/.105)):
        u=.14+j*.105
        p.box(FIN,wood[(j*7+j//9)%len(wood)],u,u+.045,3.235,3.605,.344,.389)
    for z in ROWS:
        p.box(SHELL,lining,.04,w-.04,z-.13,z-.089,.016,.090)

    def window(u0,u1,z,v,panes=2):
        p.box(UF,grey,u0-.034,u1+.034,z-.022,v+.022,.017,.082)
        for j in range(panes):
            a=u0+(u1-u0)*j/panes;b=u0+(u1-u0)*(j+1)/panes
            p.box(UW,glass[(int(u0*7)+int(z*5)+j)%len(glass)],a+.034,b-.029,z+.045,v-.045,.08,.111)
            p.box(UF,silver,a,a+.029,z,v,.079,.137)
        p.box(UF,silver,u1-.031,u1,z,v,.078,.137)
        p.box(UF,silver,u0,u1,z,z+.037,.080,.141)
        p.box(UF,silver,u0,u1,v-.037,v,.080,.141)

    for i,z in enumerate(ROWS):
        for x0,x1,np in SOUTH_SPANS:
            window(x0,x1,z,z+.98,np)
        for j,u in enumerate(NORTH_BAYS):
            window(u-.685,u+.685,z,z+1.14,2)
            p.box(BASKET,lining,u-.77,u+.77,z-.17,z-.032,.015,.435)
            for h in (.14,.29,.43):
                p.box(RAIL,silver,u-.74,u+.74,z+h,z+h+.019,.427,.454)
                for q in (u-.75,u+.72):
                    p.box(RAIL,silver,q,q+.022,z+h,z+h+.020,.059,.430)
            for q in (u-.75,u-.24,u+.23,u+.73):
                p.box(RAIL,silver,q,q+.019,z-.045,z+.475,.438,.462)

    # Ground floor street glazing, independent of the upper raster-sized tile material.
    for step in range(34):
        u=.092+step*(w-.184)/34
        v=.092+(step+1)*(w-.184)/34
        # Keep transom above the two known doorways; don't run a mullion through an entry.
        p.box(GW,moss[(step+2)%len(moss)],u+.025,v-.025,2.53,2.92,.025,.104)
        p.box(GS,dark,u,u+.028,2.44,3.00,.026,.142)
        if any(u<c+size*.5+.32 and v>c-size*.5-.32 for c,size in ENTRIES):continue
        for j in range(2):
            left=u+(v-u)*j/2;right=u+(v-u)*(j+1)/2
            p.box(GW,moss[(step+j)%len(moss)],left+.027,right-.027,.18,2.52,.025,.106)
            p.box(GS,dark,left,left+.029,.11,2.60,.031,.143)
    p.box(GS,dark,.04,w-.04,.069,.177,.031,.161)
    for c,size in ENTRIES:
        u,v=c-size*.5,c+size*.5
        p.box(ENT,light,u-.33,v+.33,-.027,.066,.011,THRESHOLD_D)
        p.box(ENT,light,u-.25,v+.25,.051,.134,.011,.48)
        p.box(GW,moss[3],u-.02,v+.02,.134,2.55,.025,.126)
        for j in range(4):
            x=u+size*j/4
            p.box(ENT,dark,x,x+.05,.135,2.56,.12,.217)
        p.box(ENT,dark,v-.05,v,.130,2.56,.12,.219)
        p.box(ENT,dark,u-.29,u+.054,.14,2.65,.053,.525)
        p.box(ENT,dark,v-.052,v+.28,.14,2.65,.052,.525)
        p.box(ENT,dark,u-.29,v+.28,2.54,2.685,.049,.524)
        p.box(GS,dark,u-1.61,u-.29,.115,2.68,.022,.294)
        p.box(GS,dark,v+.28,v+1.54,.115,2.68,.022,.294)
        for start,end in ((u-1.57,u-.31),(v+.31,v+1.50)):
            for j in range(int((end-start)/.108)):
                x=start+.108*j
                p.box(GRID,wood[j%len(wood)],x,x+.058,.155,2.626,.291,.385)
    return p.install()
