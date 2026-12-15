"""B016 library: east return, ground entrance and glass joint (not the whole east or north).
Blender 4.3+, run after facade_landmarks.apply_facades; no images, downloads or external add-ons.
Geometry is in the existing library's reference frame. Measurements are estimates, in metres.
"""
from math import ceil, cos, pi, sin
from pathlib import Path
import sys
import bpy
from mathutils import Vector

COL = "B016 · 图书馆 | 东南翼与侧门"
PREFIX = "B016东 · "
MASK = "东南翼 · 保留原窗其余各组"
SOURCE = "校方全景 010/b 6664908；011/f 6664907；012/r 6664906"
OLD = ("侧墙窗洞", "侧墙蓝灰窗", "侧墙蓝灰窗.001", "侧墙蓝灰窗.002", "侧墙铝梃", "侧墙窗台")
MATS = dict(ivory="象牙白砂石", brown="褐色花岗岩", basalt="深褐花岗岩", shadow="门厅暗部",
            sill="防滑条石", steel="拉丝钢", frame="深灰窗框", trim="铝镁檐口", light="亮铝板收边")
MATS.update({"g"+str(i):"镀膜反射玻璃 "+str(i) for i in range(6)})
# Course heights are visual registrations to the existing mass, not surveyed storeys.
APERTURES = ((-24.91,.88), (-18.44,.84), (-16.78,.84), (-10.32,1.06))
DOOR = APERTURES[-1][0]
ROWS = ((3.67,5.38), (6.56,8.15), (9.36,10.95), (12.16,13.75))
JOINT = -3.68
DECK = .42
FOOT = -.067                 # 7 mm below OSM grade (relative to the B016 anchor)
WALL = .32
FACES = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


def frame(scene):
    root = next(o for o in scene.objects if o.get("档案编号") == "B016")
    assert root.get("地图ID") == "w244249227" and len(root.data.vertices) == 8
    p = [v.co.copy() for v in root.data.vertices[:4]]
    u = (p[1]-p[0]).normalized()
    v = Vector((-u.y,u.x,0))
    x = max(q.dot(u) for q in p)
    y = -min(q.dot(v) for q in p)
    assert 31.74 < x < 31.78 and 26.34 < y < 26.39 and u.x>.99
    assert abs(max(q.co.z for q in root.data.vertices)-15.2)<.002
    return root,u,v,x,y


def suppress_placeholders(scene,root,u,v):
    """Mask seven complete old columns on E only; source meshes and bevels survive intact.
    Groups keep whole boxes, not cut triangles. Place the mask first, ahead of sill bevels.
    """
    counts = []
    for label in OLD:
        ob = scene.objects["B016 · "+label]
        assert ob.parent == root and len(ob.data.vertices)%8 == 0
        assert not ob.modifiers.get(MASK) and not ob.vertex_groups.get(MASK)
        keep = []
        for k in range(0,len(ob.data.vertices),8):
            p = sum((ob.matrix_local @ ob.data.vertices[j].co for j in range(k,k+8)),Vector()) / 8
            if p.dot(u)<0 or p.dot(v)>0:
                keep.extend(range(k,k+8))
        n = (len(ob.data.vertices)-len(keep))//8
        counts.append(n)
        group = ob.vertex_groups.new(name=MASK)
        group.add(keep,1.0,'REPLACE')
        mod = ob.modifiers.new(MASK,'MASK')
        mod.vertex_group = group.name
        mod.threshold = .5
        if len(ob.modifiers)>1:
            ob.modifiers.move(len(ob.modifiers)-1,0)
    assert counts[0] == sum(counts[1:4]) == counts[4] == counts[5] == 28
    return counts


class Wing:
    """All coordinates are (outward distance from E, library local north, z)."""
    def __init__(self,scene,col):
        self.root,self.u,self.v,self.x,self.y = frame(scene)
        self.col,self.batches = col,{}
        self.materials = {key:bpy.data.materials["立面 · "+n] for key,n in MATS.items()}

    def emit(self,label,mat,points,faces):
        verts,polys = self.batches.setdefault((label,mat),([],[]))
        idx = len(verts)
        verts.extend(tuple(self.u*(self.x+d) + self.v*y + Vector((0,0,z))) for d,y,z in points)
        polys.extend(tuple(idx+k for k in f) for f in faces)

    def prism(self,label,mat,ring,lo,hi):
        # Counterclockwise in local x,y; n-gons capped on both ends.
        assert hi>lo
        n = len(ring)
        assert sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))>0
        f = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.emit(label,mat,[(x,y,z) for z in (lo,hi) for x,y in ring],f)

    def box(self,label,mat,a,b,c,d,lo,hi):
        assert a<b and c<d and lo<hi, (label,a,b,c,d,lo,hi)
        self.emit(label,mat,[(x,y,z) for z in (lo,hi) for x,y in ((a,c),(b,c),(b,d),(a,d))],FACES)

    def finish(self):
        for (label,mat),(verts,polys) in self.batches.items():
            stem = PREFIX+label
            if mat.startswith("g"): stem += " "+mat[1:]
            mesh = bpy.data.meshes.new(stem)
            mesh.from_pydata(verts,[],polys)
            assert not mesh.validate()
            mesh.update()
            mesh.materials.append(self.materials[mat])
            ob = bpy.data.objects.new(stem,mesh)
            self.col.objects.link(ob)
            ob.parent = self.root
            ob["立面归属"] = "B016"
            ob["判断依据"] = SOURCE
            ob["估测"] = True
            if label in {"门槛平台","三级踏步","石栏压顶","窗台滴水","基座腰线","门拉手","东翼压顶"}:
                mod = ob.modifiers.new("磨边","BEVEL")
                mod.width = .004 if label=="门拉手" else .008
                mod.segments = 2
                mod.limit_method = "ANGLE"
                mod.angle_limit = .72
        return {"objects":len(self.batches),"vertices":sum(len(a) for a,b in self.batches.values()),
                "faces":sum(len(b) for a,b in self.batches.values())}


def skin(g):
    # Cut the stone modules around every opening. The original mass supplies the back wall.
    B=g.box
    south=-g.y
    B("基座腰线","basalt",-.02,.455,south,JOINT,3.46,3.61)
    B("腰线下压边","brown",.31,.389,south,JOINT,3.406,3.485)
    B("东翼压顶","ivory",-.02,.39,south,JOINT,15.08,15.235)
    B("檐口暗缝","sill",.29,.337,south,JOINT,15.046,15.087)
    for floor,(z0,z1) in enumerate(((FOOT,3.46),(3.61,6.06),(6.06,8.86),(8.86,11.66),(11.66,15.08))):
        # A darker backing visible through narrow stone joints, with the glazing still in front.
        key = "ivory" if floor else "brown"
        label = "象牙白石分板" if floor else "褐石基座分板"
        B("凹缝底衬" if floor else "基座暗衬","sill" if floor else "basalt",
          -.016,.021,south,JOINT,z0,z1)

        def tile(a,b,lo,hi):
            if b-a<.01 or hi-lo<.01: return
            ny=max(1,round((b-a)/(.88 if floor else 1.18)))
            nz=max(1,round((hi-lo)/(.91 if floor else .98)))
            for i in range(ny):
                for j in range(nz):
                    B(label,key,.016,WALL, a+(b-a)*i/ny+.002, a+(b-a)*(i+1)/ny-.002,
                      lo+(hi-lo)*j/nz+.002,lo+(hi-lo)*(j+1)/nz-.002)

        edge=south
        for j,(mid,width) in enumerate(APERTURES):
            door=not floor and j==3
            if door: width=1.68
            lo,hi = ROWS[floor-1] if floor else ((DECK,2.69) if door else (.80,2.46))
            a,b = mid-width/2,mid+width/2
            tile(edge,a,z0,z1)
            tile(a,b,z0,lo); tile(a,b,hi,z1)
            edge=b
            if door: continue
            # Deep jambs, darker top light and bone-thin reveal. Single lights on narrow rows.
            B("内口阴缝","shadow",.019,.047,a,b,lo,hi)
            k="g"+str((j+2*floor)%4)
            for p in (a+.025,b-.025):
                B("断桥竖材","frame",.044,.126,p-.025,p+.025,lo,hi)
            split = hi-.44
            for p in (lo+.03,split,hi-.03):
                B("上下压线与亮子","frame",.044,.126,a+.05,b-.05,p-.03,p+.03)
            B("内退窗扇",k,.044,.080,a+.05,b-.05,lo+.06,split-.03)
            B("上亮玻璃","g4",.044,.078,a+.05,b-.05,split+.03,hi-.06)
            if j==3:
                B("双扇中梃","frame",.075,.112,mid-.018,mid+.018,lo+.06,split-.03)
            B("窗台滴水","sill" if floor else "basalt",.042,.35,a,b,lo-.034,lo+.008)
        tile(edge,JOINT,z0,z1)


def arc(center,start,depth,half,n=32):
    return [(start+depth*cos(-pi/2+pi*i/n), center+half*sin(-pi/2+pi*i/n))
            for i in range(n+1)]


def hoods(g):
    # Semicircular projecting caps, straight along the wall. Narrow lower lip and inset soffit.
    for idx,(_,z) in enumerate(ROWS,1):
        tag = str(idx)
        g.prism("弧形窗罩 "+tag,"ivory",arc(DOOR,.304,.76,.93),z-.004,z+.519)
        g.prism("弧罩下沿","sill",arc(DOOR,.303,.772,.942),z-.043,z+.003)
        g.prism("弧罩浅色底板","light",arc(DOOR,.314,.706,.877),z-.052,z-.042)
    # Two vertical expansion joints flank the narrow paired openings.
    for y in (-19.96,-13.93):
        g.box("石材竖缝","sill",.316,.325,y-.018,y+.018,3.61,15.05)


def entrance(g):
    B=g.box
    m=DOOR
    B("侧门暗部","shadow",.02,.043,m-.84,m+.84,DECK,2.69)
    for p in (m-.805,m,m+.805):
        B("双扇门框","frame",.041,.151,p-.035,p+.035,DECK,2.69)
    for z in (DECK+.04,2.17,2.65):
        B("门框横料","frame",.044,.142,m-.77,m+.77,z-.04,z+.04)
    for s in (-1,1):
        c=m+s*.404
        B("侧门玻璃","g3",.043,.086,c-.366,c+.366,DECK+.08,2.13)
        B("门上亮","g1",.043,.086,c-.366,c+.366,2.21,2.61)
        B("门下踢板","basalt",.083,.11,c-.366,c+.366,DECK+.08,DECK+.24)
        for z in (1.196,1.245):
            B("玻璃水平细线","trim",.084,.09,c-.366,c+.366,z,z+.01)
        a=m+s*.108
        B("门拉手","steel",.187,.217,a-.016,a+.016,1.01,1.66)
        for z in (1.077,1.593):
            B("拉手脚","steel",.082,.20,a-.012,a+.012,z-.011,z+.011)
        p=m+s*1.23
        B("侧门石栏","brown",.28,2.06,p-.16,p+.16,FOOT,.603)
        B("石栏压顶","basalt",.27,2.075,p-.166,p+.166,.593,.648)
    g.prism("褐石弧雨棚","brown",arc(m,.304,.956,1.066),2.68,3.22)
    g.prism("雨棚下收边","basalt",arc(m,.30,.964,1.073),2.647,2.687)
    g.prism("雨棚浅色底板","sill",arc(m,.30,.915,1.025),2.634,2.652)
    B("门槛平台","sill",.024,1.077,m-1.07,m+1.07,FOOT,DECK)
    # Four risers from grade -0.06 to the platform at 0.42 (library-local z).
    for j in range(3):
        l=1.074+.32*j
        z=DECK-.12*(j+1)
        B("三级踏步","sill",l,l+.321,m-1.07,m+1.07,FOOT,z)
        for i in range(2):
            B("踏步凹条","basalt",l+.251+i*.022,l+.258+i*.022,m-1.03,m+1.03,z-.005,z+.002)


def glass_joint(g):
    # Only the exposed blue-green upright between the southeast wing and the inset yard.
    # Its return angle and pane subdivision are interpolated, not a complete staircase model.
    centre = JOINT*.5
    def xy(t,k):
        return (.012+k*cos(t),centre+(-centre)*sin(t))
    angles=[-.5*pi+i*pi/10 for i in range(11)]
    for j,(a,b) in enumerate(zip(angles,angles[1:])):
        for i,(z0,z1) in enumerate(zip((.49,2.27,3.61,5.72,7.05,8.86,10.15,11.66,13.00),
                                       (2.27,3.61,5.72,7.05,8.86,10.15,11.66,13.00,15.07))):
            q=[xy(a,.98),xy(b,.98),xy(b,.92),xy(a,.92)]
            if j==0: q.pop(0)
            if j==9: q.pop(2)
            g.prism("蓝绿玻璃转角","g"+str((1,2,1,4)[(i+j//4)%4]),q,z0,z1)
        if 0<j<10:
            g.prism("玻璃转角竖梃","frame",
                    [xy(a-.012,.998),xy(a+.012,.998),xy(a+.012,.899),xy(a-.012,.899)],.47,15.07)
    # Close against the existing mass at the two tangencies; no open surface/loose frames.
    for p in (JOINT,-.003):
        g.box("玻璃端柱","frame",-.02,.128,p-.032,p+.032,.46,15.08)
    for z in (2.27,3.61,5.72,7.05,8.86,10.15,11.66,13.,15.065):
        g.prism("玻璃横腰","frame",arc(centre,-.012,1.013,-centre,10),z-.027,z+.027)
    g.prism("转角石脚","basalt",arc(centre,-.012,1.027,-centre,10),FOOT,.51)
    g.prism("转角压顶","trim",arc(centre,-.012,1.05,-centre,10),15.049,15.209)


def apply_library_east(scene,data=None):
    if COL in bpy.data.collections:
        col=bpy.data.collections[COL]
        if col.get("完工批次") != "B016-SE-1" or not all(o.name in scene.objects for o in col.objects):
            raise RuntimeError("Unexpected pre-existing B016 east group")
        return {"objects":len(col.objects),"existing":True}
    root,u,v,_,_=frame(scene)
    parent=scene.objects["B016 · 侧墙窗洞"].users_collection[0]
    col=bpy.data.collections.new(COL)
    parent.children.link(col)
    col["校方全景"]="https://www.cugb.edu.cn/pano/qjxy/b/"
    col["证据"]=SOURCE
    col["边界"]="东南翼至玻璃转角，非东侧内院、北翼或屋面。保留南门、旧窗可逆。"
    col["拟合"]="高度承接原体量，进深、开间、窗格、踏步及石材分缝按景观估计。四道窗罩不等于楼层测绘。"
    out=Wing(scene,col)
    skin(out); hoods(out); entrance(out); glass_joint(out)
    counts=suppress_placeholders(scene,root,u,v)
    stats=out.finish()
    col["替换原东窗"]=counts[0]
    col["完工批次"]="B016-SE-1"
    root["东南翼校对"]=SOURCE+"；仅东南段与侧门，其他面详见分面说明。"
    return dict(stats,masked=counts[0])


if __name__=="__main__":
    dst=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert dst!=Path(bpy.data.filepath).resolve(), "Save into a new file"
    print("B016-SE",apply_library_east(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
