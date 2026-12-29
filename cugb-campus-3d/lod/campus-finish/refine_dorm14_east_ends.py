"""B014 east face: the two photo-visible end segments, not the screened middle."""
import bpy,bmesh
from mathutils import Vector
COL="学14东面 · 南北可见窗段"
SRC="校方096/6664822 l东北角与114/6664804 r东南角；只分别补可见窗段，估配非测绘"
A=Vector((33.088,168.005,0.))
B=Vector((31.291,227.424,0.))
U=(B-A).normalized();N=U.cross(Vector((0,0,1)));L=(B-A).length
# Four upper storeys visible at the north end; camera crops the upper part
# of the southern return, so only its lower three window bands are built.
UPPER=(4.86,7.77,10.68,13.59)
END_SPANS=((.24,6.16,UPPER[:2],8.64),(L-6.22,L-.24,UPPER,15.12))
NAMES={
 "红砖分段薄壳":("学14庭红砖",(.48,.26,.20),.8),
 "暖红窗裙":("学14红砖窗下连续带",(.53,.30,.23),.82),
 "窗洞暗底":("门窗阴影凹槽",(.11,.15,.15),.76),
 "青灰连续玻璃":("暗绿灰窗玻璃",(.20,.30,.32),.30),
 "铝框竖横分格":("浅灰乳白铝分格",(.65,.65,.60),.48),
 "首层钢护栏":("钢制旧护栏网格",(.23,.25,.23),.64),
}
def material(key):
    ref,rgb,rough=NAMES[key]
    m=bpy.data.materials.get(ref)
    if m:return m
    m=bpy.data.materials.new("学14东 · "+key);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=rough
    return m

def original(scene):
    r,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B014","w244249225")]
    pts=[r.matrix_world@v.co for v in r.data.vertices]
    assert all(min((Vector((p.x,p.y,0))-a).length for p in pts)<.065 for a in (A,B))
    return r

def pt(x,d,z):return A+U*x+N*d+Vector((0,0,z))
class Model:
    def __init__(self):self.parts={}
    def box(self,key,a,b,c,d,z0,z1):
        assert b>a and d>c and z1>z0
        v,f=self.parts.setdefault(key,([],[]));i=len(v)
        v.extend(pt(x,y,z) for z in (z0,z1) for x,y in ((a,c),(b,c),(b,d),(a,d)))
        f.extend(tuple(i+k for k in q) for q in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
    def window(self,a,b,lo,hi,guard):
        self.box("窗洞暗底",a-.025,b+.025,.015,.033,lo-.025,hi+.025)
        count=max(3,round((b-a)/.79))
        for i in range(count):
            x0=a+(b-a)*i/count;x1=a+(b-a)*(i+1)/count
            self.box("青灰连续玻璃",x0+.026,x1-.026,.034,.057,lo+.023,hi-.023)
        for i in range(count+1):
            x=a+(b-a)*i/count
            self.box("铝框竖横分格",x-.024,x+.024,.053,.133,lo-.024,hi+.024)
        for z in (lo,lo+.67*(hi-lo),hi):
            self.box("铝框竖横分格",a-.024,b+.024,.053,.133,z-.022,z+.022)
        if guard:
            # Obvious external metal railing on both photographed first-floor
            # glazing runs, in front of the window rather than opaque screen.
            n=round((b-a)/.136)
            for i in range(n+1):
                x=a+(b-a)*i/n
                self.box("首层钢护栏",x-.008,x+.008,.187,.213,lo-.009,hi+.009)
            for z in (lo+.025,lo+.55*(hi-lo),hi-.025):
                self.box("首层钢护栏",a-.025,b+.025,.183,.217,z-.012,z+.012)
    def emit(self,c):
        for key,(v,f) in self.parts.items():
            name="学14东 · "+key
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
            o=bpy.data.objects.new(name,mesh);c.objects.link(o);mesh.materials.append(material(key))
            o["依据"]=SRC;o["档案关联"]="B014/w244249225"
def apply(scene):
    original(scene)
    if scene.collection.children.get(COL):raise ValueError("Duplicate B014 east-end patch")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["范围"]="东长墙东南可见6m左右，仅低三排；东北约6m可见五排；中段树遮及画外高层原样"
    c["正式范围核对"]="scope-layers B014 scope_cut_fraction=1.0；x约31–33m，保留区"
    m=Model()
    for start,end,rows,top in END_SPANS:
        # Segmented skin leaves actual exterior recesses in front of the
        # unchanged original building body. Do not open or show interiors.
        a=start+.09;b=end-.09
        bands=[(1.124,2.742,True)]+[(z-.80,z+.80,False) for z in rows]
        for lo,hi,guard in bands:
            m.window(a,b,lo,hi,guard)
        m.box("红砖分段薄壳",start,a-.025,.002,.095,.035,top)
        m.box("红砖分段薄壳",b+.025,end,.002,.095,.035,top)
        z0=.035
        for lo,hi,guard in bands:
            m.box("红砖分段薄壳",a-.025,b+.025,.002,.095,z0,lo-.025)
            z0=hi+.025
            # Raised red skirt below glazing matches the wrapped balcony bands.
            if guard:
                low=.04;high=lo-.025
            else:
                low=lo-.57;high=lo-.025
            m.box("暖红窗裙",a-.02,b+.02,.095,.176,low,high)
        if z0<top:m.box("红砖分段薄壳",a-.025,b+.025,.002,.095,z0,top)
    m.emit(c)
    return c

def check(scene):
    original(scene)
    c=scene.collection.children.get(COL);assert c and len(c.objects)==len(NAMES)
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            q=v.co-A;x=q.dot(U);d=q.dot(N)
            assert d>=.001 and (END_SPANS[0][0]-.001<=x<=END_SPANS[0][1]+.001 or END_SPANS[1][0]-.001<=x<=END_SPANS[1][1]+.001),o.name
    return {"editable_meshes":len(c.objects),"north_visible_bands":5,"south_visible_bands":3,"north_extent_m":round(END_SPANS[1][1]-END_SPANS[1][0],2),"south_extent_m":round(END_SPANS[0][1]-END_SPANS[0][0],2),"screened_middle_untouched":True}
