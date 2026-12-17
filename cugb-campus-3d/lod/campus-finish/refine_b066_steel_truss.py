"""Visible overhead steel assembly between B066 and the 学19 west wing (077/u, 078/r, 059/l)."""
from collections import defaultdict

import bpy
from mathutils import Vector

import refine_b066_north_facade as north
from refine_b066_east_facade import target

SCOPE="B066 · 跨巷架空钢桁架"
MARK="B066钢桁架实景"
CHORDS="两侧四条连续钢弦"
WEBS="交替斜腹杆及竖杆"
CROSS="底下横梁与交错斜撑"
SKIN="腹内金属侧片及底下板缝"
ENDS="两端可见座板和窄返边"
SUPPORT="学19端可见上段斜撑"
JOINTS="钢弦腹杆节点连接片"
VISIBLE=frozenset((CHORDS,WEBS,CROSS,SKIN,ENDS,SUPPORT,JOINTS))

SOUTH_X,NORTH_X=165.86,167.63
BOTTOM,TOP=9.89,11.78
H=1.19
N_PANELS=8
Z_AXIS=Vector((0,0,1))
FACE_A=north.N
FACE_B=Vector((-.450,21.731,0)).normalized()
DOORS_AND_STAIR_MARK="B层"


def is_descendant(o,parent):
    while o:
        if o==parent:
            return True
        o=o.parent
    return False


def xue19(scene):
    r,=[o for o in scene.objects if o.get("档案编号")=="B012"]
    assert r.type=="MESH" and r.get("地图ID")=="w244249222"
    return r


class Layout:
    def __init__(self,a,b):
        self.a=Vector((*a,0))
        self.b=Vector((*b,0))
        self.L=(self.b-self.a).length
        self.t=(self.b-self.a).normalized()
        self.n=Vector((self.t.y,-self.t.x,0))
        self.da=-(self.n@FACE_A)/(self.t@FACE_A)
        self.db=-(self.n@FACE_B)/(self.t@FACE_B)

    def at(self,x,u,z):
        # Let the end cross sections follow each wall's true exterior plane.
        f=x/self.L
        return self.a+self.t*(x+u*((1-f)*self.da+f*self.db))+self.n*u+z*Z_AXIS


def layout_from(col):
    return Layout(tuple(col["南端中心"])[0:2],tuple(col["北端中心"])[0:2])


def _layout(scene,dg,root,other):
    def face(x,sign,r):
        hit,co,_,_,o,_=scene.ray_cast(dg,Vector((x,271,10.64)),Vector((0,sign,0)),distance=12)
        assert hit and is_descendant(o,r),(x,sign,o.name if o else None)
        if sign<0:
            assert o.get(north.MARK)==north.SKIN,o.name
        return co
    a=face(SOUTH_X,-1,root)
    b=face(NORTH_X,1,other)
    # Visible seat plates approach the wall but do not embed modeled truss members in it.
    result=Layout((a.x,a.y+.012),(b.x,b.y-.012))
    assert 261.02<a.y<261.40 and 280.30<b.y<281.02
    assert 19.04<result.L<20.25
    return result


def _material(name,c,rough=.64,metal=.23):
    m=bpy.data.materials.new("B066 桁架 · "+name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    pin=m.node_tree.nodes["Principled BSDF"].inputs
    pin["Base Color"].default_value=(*c,1)
    pin["Roughness"].default_value=rough
    pin["Metallic"].default_value=metal
    return m


class NativeMeshes:
    def __init__(self,roo,col,layout):
        self.root=roo
        self.col=col
        self.inv=roo.matrix_world.inverted()
        self.g=defaultdict(lambda:([],[],[],[]))
        self.l=layout

    def part(self,tag,mat,vertices,faces):
        vs,fs,ms,ids=self.g[tag]
        k=len(vs)
        vs.extend(self.inv@x for x in vertices)
        fs.extend(tuple(k+i for i in f) for f in faces)
        if mat not in ms:
            ms.append(mat)
        ids.extend([ms.index(mat)]*len(faces))

    def beam(self,tag,mat,a,b,w,h,ref=None):
        a,b=self.l.at(*a),self.l.at(*b)
        d=(b-a).normalized()
        r=self.l.n if ref is None else ref
        r=r-d*(r@d)
        if r.length<1e-4:
            r=Z_AXIS-d*(Z_AXIS@d)
        r.normalize()
        s=d.cross(r)
        q=[end+.5*i*w*r+.5*j*h*s for end in (a,b)
           for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.part(tag,mat,q,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def block(self,tag,mat,x0,x1,u0,u1,z0,z1):
        assert x0<x1 and u0<u1 and z0<z1
        # Across, length, up is right-handed for the north-running axis.
        q=[self.l.at(x,u,z) for z in (z0,z1) for x,u in
           ((x0,u0),(x0,u1),(x1,u1),(x1,u0))]
        self.part(tag,mat,q,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def install(self):
        assert set(self.g)==VISIBLE
        for tag,(vs,fs,ms,ids) in self.g.items():
            name="B066 钢桁架 · "+tag
            assert name not in bpy.data.objects,name
            me=bpy.data.meshes.new(name)
            me.from_pydata(vs,[],fs)
            me.update()
            for m in ms:
                me.materials.append(m)
            for p,i in zip(me.polygons,ids):
                p.material_index=i
            o=bpy.data.objects.new(name,me)
            self.col.objects.link(o)
            o.parent=self.root
            o[MARK]=tag


def apply_b066_steel_truss(scene,parent=None):
    root,_=target(scene)
    other=xue19(scene)
    assert SCOPE not in bpy.data.collections
    ncol=bpy.data.collections[north.SCOPE]
    bpy.context.view_layer.update()
    l=_layout(scene,bpy.context.evaluated_depsgraph_get(),root,other)
    if parent is None:
        parent,=[c for c in (scene.collection,*bpy.data.collections) if c.children.get(ncol.name)]
    col=bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["原照"]="校方 077/6664841 u、b、l；078/6664840 r；059/6664859 l"
    col["范围"]="两侧钢弦、腹杆、可见金属围片与学19端上段；不推断遮挡的下部、屋内或通行功能"
    col["南端中心"]=(l.a.x,l.a.y)
    col["北端中心"]=(l.b.x,l.b.y)
    col["几何读数"]="按既有建筑外表面和照片层带定位，模型尺寸不是现场测绘"
    m=NativeMeshes(root,col,l)
    dark=_material("风化深灰钢",(.098,.107,.101),.66,.35)
    oxide=_material("略氧化的腹杆",(.137,.123,.099),.71,.28)
    edge=_material("旧灰节点钢片",(.181,.178,.151),.63,.42)
    silver=[
        _material("底下灰白折板 "+str(j),c,.70,.29)
        for j,c in enumerate(((.388,.435,.435),(.420,.468,.451),(.334,.389,.387)))]
    liner=[
        _material("内退侧面旧银皮 "+str(j),c,.71,.25)
        for j,c in enumerate(((.412,.434,.408),(.355,.408,.403),(.378,.411,.398)))]
    L=l.L
    xvals=[.092+(L-.184)*i/N_PANELS for i in range(N_PANELS+1)]

    for j,side in enumerate((-H,H)):
        for z in (BOTTOM,TOP):
            m.beam(CHORDS,dark,(.024,side,z),(L-.024,side,z),.144,.146)
        for k,x in enumerate(xvals):
            m.beam(WEBS,oxide if k in (2,6) else dark,(x,side,BOTTOM+.025),(x,side,TOP-.025),.096,.109)
            for z in (BOTTOM+.035,TOP-.035):
                m.block(JOINTS,edge,x-.055,x+.055,side-.079,side+.079,z-.049,z+.049)
        for k,(a,b) in enumerate(zip(xvals,xvals[1:])):
            z0,z1=(TOP-.049,BOTTOM+.046) if k%2==0 else (BOTTOM+.046,TOP-.049)
            m.beam(WEBS,dark if k%3 else oxide,(a,side,z0),(b,side,z1),.098,.140)
            # The light metal viewed behind the open steel perimeter is set back from both trusses.
            q=side*.88
            m.block(SKIN,liner[(k+j)%len(liner)],a+.037,b-.037,q-.024,q+.024,
                    BOTTOM+.213,TOP-.193)

    for k,x in enumerate(xvals):
        m.beam(CROSS,dark,(x,-H,BOTTOM-.017),(x,H,BOTTOM-.017),.120,.125,ref=l.t)
    for k,(a,b) in enumerate(zip(xvals,xvals[1:])):
        p=-1 if k%2==0 else 1
        m.beam(CROSS,oxide,(a+.043,-p*(H-.089),BOTTOM-.009),
               (b-.043,p*(H-.089),BOTTOM-.009),.068,.096,ref=Z_AXIS)
        m.block(SKIN,silver[k%len(silver)],a+.011,b-.013,-.974,.974,BOTTOM+.100,BOTTOM+.145)

    for a,b in ((.008,.108),(L-.108,L-.008)):
        for u in (-H,H):
            for z in (BOTTOM,TOP):
                m.block(ENDS,edge,a,b,u-.174,u+.174,z-.122,z+.122)
        m.block(ENDS,dark,a+.006,b-.006,-H+.165,H-.165,BOTTOM-.066,BOTTOM+.034)

    # Only the two visible high bays at the 学19 end. Below them the photo is blocked by the enclosure.
    a,b=H-.118,-H+.156
    zvals=(6.71,8.25,BOTTOM-.07)
    x=L-.285
    for u in (a,b):
        m.beam(SUPPORT,dark,(x,u,zvals[0]),(x,u,zvals[-1]),.127,.135,ref=l.n)
    for j,z in enumerate(zvals):
        m.beam(SUPPORT,edge,(x,a,z),(x,b,z),.096,.111,ref=l.t)
        for u in (a,b):
            m.beam(SUPPORT,dark,(x,u,z),(L-.038,u,z),.105,.105,ref=l.n)
    for j,(z0,z1) in enumerate(zip(zvals,zvals[1:])):
        u,v=(a,b) if j%2==0 else (b,a)
        m.beam(SUPPORT,oxide,(x,u,z0),(x,v,z1),.091,.114,ref=l.t)
    m.install()
    bpy.context.view_layer.update()
    return {"editable_meshes":len(col.objects),"open_steel_panels_per_side":N_PANELS,
            "model_span_m":round(l.L,4)}
