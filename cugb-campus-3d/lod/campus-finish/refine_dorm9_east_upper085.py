"""B024 east return: only the two photographed upper rows and clear roof edge."""
import bpy,bmesh,math
from mathutils import Vector
COL="B024 · 学9东短面085 · 可见上层"
SRC="校方085/6664833 f与086/6664832 f：学9东短面上两排三列窗、灰柱与平挑檐。低层树遮不复建。"
A=Vector((111.681,131.362,0));B=Vector((111.239,146.705,0));U=(B-A).normalized();N=U.cross(Vector((0,0,1)));L=(B-A).length
ROWS=(7.884,10.783);AXES=(5.85,8.02,10.19)
def pt(s,d,z):return A+U*s+N*d+Vector((0,0,z))
def original(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B024"]
    assert root.get("地图ID")=="w312370921"
    v=[root.matrix_world@p.co for p in root.data.vertices]
    assert abs(max(p.z for p in v)-13.12)<.0002
    assert all(min((Vector((q.x,q.y,0))-p).length for q in v)<.01 for p in (A,B))
    return root
def mat(name,old,col,rough=.8):
    m=bpy.data.materials.get(old)
    if m:return m
    m=bpy.data.materials.new(COL+" · "+name);m.use_nodes=True;m.diffuse_color=(*col,1)
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
class Batch:
    def __init__(self):self.v=[];self.f=[]
    def box(self,a,b,c,d,e,f):
        k=len(self.v);self.v.extend(pt(s,y,z) for z in(e,f)for s,y in((a,c),(b,c),(b,d),(a,d)))
        self.f.extend(tuple(k+i for i in q)for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def disc(self,s,z,r,d0,d1):
        n=24;k=len(self.v)
        self.v.extend(pt(s+r*math.cos(2*math.pi*i/n),d,z+r*math.sin(2*math.pi*i/n))for d in(d0,d1)for i in range(n))
        self.f.extend(tuple(k+i for i in f)for f in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]])
    def install(self,c,name,m):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(COL+" · "+name,me);c.objects.link(o);me.materials.append(m);o["依据"]=SRC;return o
def apply(scene):
    original(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SRC
    beam=mat("浅灰柱檐","学9 · 浅灰框架梁柱",(.54,.55,.52));frame=mat("米灰铝框","学9 · 米灰铝框",(.61,.63,.59),.55)
    dark=mat("退面阴槽","学9 · 退后窗阴槽",(.14,.19,.20))
    glass=mat("青灰玻璃","学9 · 浅深不一蓝灰窗",(.17,.28,.34),.30)
    ac=mat("浅色外机","学9 · 米白空调罩",(.67,.65,.59))
    cols,shades,panes,frames,guard,unit=Batch(),Batch(),Batch(),Batch(),Batch(),Batch()
    # Real northward short face: the photograph clearly shows the broad
    # shallow gray eave and only upper portions of the four vertical strips.
    cols.box(.03,L-.025,.025,.69,12.78,13.08)
    cols.box(.03,L-.025,.53,.76,13.045,13.115)
    for at in (.24,6.93,9.10,L-.25):
        cols.box(at-.18,at+.18,.035,.235,6.72,12.80)
    for z in ROWS:
        for s in AXES:
            a,b=s-.69,s+.69
            shades.box(a-.05,b+.05,.025,.115,z-.75,z+.75)
            panes.box(a+.035,s-.035,.116,.146,z-.68,z+.69)
            panes.box(s+.035,b-.035,.116,.146,z-.68,z+.69)
            for x in (a,s,b):frames.box(x-.026,x+.026,.145,.197,z-.75,z+.75)
            for zz in (z-.72,z+.19,z+.72):frames.box(a,b,.145,.197,zz-.026,zz+.026)
            frames.box(a-.07,b+.07,.13,.30,z-.81,z-.73)
            if z==ROWS[-1]:
                # Visible narrow metallic fixed bars below the upper windows.
                guard.box(a-.02,b+.02,.38,.405,z-.49,z-.462)
                for x in (a+.03,b-.03):
                    guard.box(x-.015,x+.015,.21,.40,z-.51,z-.48)
                    guard.box(x-.015,x+.015,.38,.406,z-.72,z-.48)
    # One unobscured upper condenser at the first window's left margin.
    s=AXES[0]-1.04;z=ROWS[-1]-.12
    unit.box(s-.30,s+.30,.20,.57,z-.25,z+.25)
    guard.disc(s,z,.185,.57,.594)
    for q in (-.22,.22):guard.box(s+q-.025,s+q+.025,.09,.56,z-.31,z-.25)
    for p,n,m in ((cols,"上层灰柱与东檐",beam),(shades,"窗槽阴影",dark),(panes,"上部两排玻璃",glass),(frames,"三列铝框",frame),(guard,"可辨固定栏与风口",dark),(unit,"上部外机外形",ac)):
        p.install(c,n,m)
    bpy.context.view_layer.update()
def check(scene):
    original(scene);c=scene.collection.children[COL];assert len(c.objects)==6
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co-A
            assert 0<p.dot(U)<L+.01 and 0<p.dot(N)<.80 and 6.70<v.co.z<13.12
    return {"new_meshes":6,"visible_upper_rows":2,"window_axes":3,"old_roof_unchanged_m":13.12,"obscured_lower_untouched":True}
