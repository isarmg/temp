"""B014 south wing upper glazing visible in 114/r and 105/r (not lower floor)."""
import bpy,bmesh,math
from mathutils import Vector
COL="B014 · 学14楼南面114 · 上层封窗"
SOURCE="校方114/6664804 r及105/6664813 r反向：南外墙连排玻璃、暖红裙墙及窄竖框；估配，不测绘。"
A=Vector((1.731,167.072,0));B=Vector((33.088,168.005,0));U=(B-A).normalized();N=U.cross(Vector((0,0,1)));L=(B-A).length
START=L-18.28;END=L-.28
ROWS=(4.86,7.77,10.68,13.59)
def pt(x,d,z):return A+U*x+N*d+Vector((0,0,z))
def material(name,old,col,rough=.78):
    m=bpy.data.materials.get(old)
    if m:return m
    m=bpy.data.materials.new(COL+" · "+name);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
class Shape:
    def __init__(self):self.v=[];self.f=[]
    def box(self,x0,x1,d0,d1,z0,z1):
        k=len(self.v)
        self.v.extend(pt(x,d,z) for z in (z0,z1) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1)))
        self.f.extend(tuple(k+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def disc(self,x,z,r,a,b):
        k=len(self.v);n=28
        self.v.extend(pt(x+r*math.cos(i*2*math.pi/n),d,z+r*math.sin(i*2*math.pi/n)) for d in (a,b) for i in range(n))
        self.f.extend(tuple(k+i for i in q) for q in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]])
    def install(self,c,n,m):
        me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(COL+" · "+n,me);c.objects.link(o);me.materials.append(m);o["依据"]=SOURCE;return o
def original(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B014"]
    assert root.get("地图ID")=="w244249225"
    vs=[root.matrix_world@v.co for v in root.data.vertices]
    assert all(min((Vector((v.x,v.y,0))-p).length for v in vs)<.01 for p in (A,B))
    return root
def apply(scene):
    original(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SOURCE
    wall=material("暖红墙","学14庭红砖",(.46,.24,.18))
    skirt=material("红窗裙","学14红砖窗下连续带",(.52,.29,.23))
    frame=material("灰白窗框","浅灰乳白铝分格",(.63,.64,.59),.55)
    glass=material("青灰玻璃","暗绿灰窗玻璃",(.18,.29,.30),.30)
    dark=material("窄窗槽","门窗阴影凹槽",(.15,.20,.20))
    ac=material("外机暖白罩","窗边米白风机",(.67,.67,.59))
    w,s,f,g,d,h,fan=Shape(),Shape(),Shape(),Shape(),Shape(),Shape(),Shape()
    # Only the 18-meter evidenced eastward section and rows 2–5.
    # Preserve the original floor-one 6m glazed strip exactly.
    w.box(START,END,.005,.065,3.37,15.12)
    spans=[(L-6.28,END,6)]
    for i in range(3):
        e=L-6.85-i*4.0;spans.append((e-3.40,e,4))
    for z in ROWS:
        for lo,hi,count in spans:
            s.box(lo,hi,.069,.255,z-1.44,z-.84)
            d.box(lo,hi,.068,.146,z-.78,z+.78)
            for j in range(count):
                a=lo+(hi-lo)*j/count;b=lo+(hi-lo)*(j+1)/count
                g.box(a+.028,b-.028,.147,.184,z-.745,z+.28)
                g.box(a+.028,b-.028,.147,.184,z+.325,z+.745)
            for j in range(count+1):
                p=lo+(hi-lo)*j/count
                f.box(p-.024,p+.024,.169,.224,z-.79,z+.79)
            for zz in (z-.77,z+.30,z+.77):
                f.box(lo,hi,.169,.224,zz-.024,zz+.024)
    # A handful of discernible condenser positions beside rather than over glass.
    for x,z in [(L-6.58,ROWS[0]),(L-6.58,ROWS[1]),(L-10.58,ROWS[0]),(L-10.58,ROWS[1]),(L-14.58,ROWS[2])]:
        h.box(x-.23,x+.23,.23,.58,z-.78,z-.32)
        fan.disc(x,z-.55,.166,.578,.598)
        for dx in (-.16,.16):
            fan.box(x+dx-.018,x+dx+.018,.12,.55,z-.82,z-.78)
    for part,n,m in ((w,"上层暖红墙",wall),(s,"连续窗裙",skirt),(d,"窄窗暗槽",dark),(g,"玻璃分扇",glass),(f,"铝窗竖横框",frame),(h,"局部浅色外机形态",ac),(fan,"外机圆格与托架",dark)):
        part.install(c,n,m)
    bpy.context.view_layer.update()
def check(scene):
    original(scene);c=scene.collection.children[COL];assert len(c.objects)==7
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co-A
            assert START-.001<p.dot(U)<END+.025 and 3.35<v.co.z<15.13 and p.dot(N)>.0
    return {"added_meshes":7,"upper_window_rows":4,"nominal_face_extent_m":END-START,"old_first_floor_untouched":True}
