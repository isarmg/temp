"""B015 south facade, west end: only upper windows identifiable in 108/l."""
import bpy,bmesh
from mathutils import Vector

COL="B015 学10楼 · 西南角南墙可辨实景"
SRC="校方108/6664810 l；107/6664811 f反向仅核西短面建筑身份；南墙遮挡处保留原体量"
A=(-93.388,129.149,.04)
B=(-58.102,130.153,.04)
START=.19
END=10.66
# The first bay beside the corner is brick, not a row of invented windows.
# The second bay has a visible pair of windows on three upper levels.
# Only the two upper windows to the east of its next column are resolved.
ROWS=(6.98,9.87,12.76)
WINDOWS=tuple((x,z,.88,1.38) for x in (4.35,6.42) for z in ROWS)+tuple((9.35,z,.88,1.38) for z in ROWS[1:])
MAT_REFS={
 "暖红砖薄壳":("北面暖砖墙薄壳",(.46,.24,.17),0.,.85),
 "浅灰框梁":("浅灰腰线 · 层梁",(.49,.51,.50),0.,.83),
 "蓝灰石基":("北面深蓝灰板石勒脚",(.14,.21,.25),0.,.87),
 "暗窗退面":("红砖框格内灰窗 · 暗口",(.034,.041,.046),0.,.72),
 "青灰窗玻璃":("红砖框格内灰窗 · 玻璃",(.075,.14,.17),.14,.25),
 "银灰窗框窗台":("红砖框格内灰窗 · 竖扇",(.55,.56,.52),.18,.48),
 "实见低窗护栏":("红砖框格内灰窗 · 旧窗护栏",(.20,.23,.23),.28,.53),
 "可见外机乳灰壳":("北面窗侧可见外机 · 布点估设 · 象牙白壳体",(.69,.68,.60),.05,.69),
 "外机正面风栅支架":("北面窗侧可见外机 · 布点估设 · 锚固斜架",(.24,.25,.23),.2,.58),
}
def target(scene):
    found=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B015","w244249226")]
    assert len(found)==1
    root=found[0]
    foot=[root.matrix_world@v.co for v in root.data.vertices if abs((root.matrix_world@v.co).z-.04)<.025]
    for p in (A,B):
        assert any((v-Vector(p)).length<.05 for v in foot),(root.name,p)
    return root

def mat(root,key):
    ref,rgb,metal,rough=MAT_REFS[key]
    matches=[o for o in root.children_recursive if o.type=="MESH" and o.data.materials and (o.name==ref or o.name.startswith(ref+"."))]
    if matches:return min(matches,key=lambda o:o.name).data.materials[0]
    m=bpy.data.materials.new(COL+" · "+key);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return m

class Builder:
    def __init__(self):
        self.a=Vector(A);self.a.z=0
        u=Vector(B)-Vector(A);u.z=0;self.u=u.normalized();self.out=Vector((self.u.y,-self.u.x,0))
        assert self.out.y<-.99
        self.parts={}
    def p(self,x,d,z):return self.a+self.u*x+self.out*d+Vector((0,0,z))
    def box(self,key,x0,x1,d0,d1,z0,z1):
        assert x1>x0 and d1>d0 and z1>z0
        v,f=self.parts.setdefault(key,([],[]));off=len(v)
        v.extend(self.p(x,d,z) for z in (z0,z1) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1)))
        f.extend(tuple(off+i for i in q) for q in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
    def emit(self,group,root):
        for key,(v,f) in self.parts.items():
            name=COL+" · "+key
            m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
            ob=bpy.data.objects.new(name,m);group.objects.link(ob);m.materials.append(mat(root,key))
            ob["依据"]=SRC;ob["建筑档案关联"]="B015/w244249226"
            # Do not reparent: legacy root child/exposure contract is untouched.

def apply(scene):
    if scene.collection.children.get(COL):raise ValueError("Duplicate B015 visible south patch")
    root=target(scene);c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SRC;c["范围"]="南墙西端10.47m，不延展到遮树区；只8个确见上窗，未证首层窗、室内不画"
    b=Builder();holes=[(x-w/2-.037,x+w/2+.037,z-h/2-.037,z+h/2+.037) for x,z,w,h in WINDOWS]
    # A real segmented outward skin with openings, not glass painted over brick.
    # Original building wall stays solid and is the non-accessible backing.
    xs=sorted({START,END,*[x for a,v,lo,hi in holes for x in (a,v)]})
    zs=sorted({.035,14.80,*[z for a,v,lo,hi in holes for z in (lo,hi)]})
    for a,v in zip(xs,xs[1:]):
        for lo,hi in zip(zs,zs[1:]):
            x,z=(a+v)/2,(lo+hi)/2
            if not any(l<x<r and d<z<t for l,r,d,t in holes):
                b.box("暖红砖薄壳",a,v,.005,.125,lo,hi)
    b.box("蓝灰石基",START,END,.117,.182,.035,1.36)
    for z in (3.08,5.97,8.86,11.75,14.62):
        width=.26 if z<14. else .34
        b.box("浅灰框梁",START,END,.125,.30,z-width/2,z+width/2)
    # Corner return matches the photographed wide pillar; end of extent is
    # not a new guessed bay/facade corner, so there is no invented end pier.
    for x,w in ((.42,.38),(2.96,.31),(7.92,.30)):
        b.box("浅灰框梁",x-w/2,x+w/2,.126,.305,.035,14.70)
    for x,z,w,h in WINDOWS:
        a,v=x-w/2,x+w/2;lo,hi=z-h/2,z+h/2
        b.box("暗窗退面",a-.035,v+.035,.013,.035,lo-.035,hi+.035)
        b.box("青灰窗玻璃",a+.018,v-.018,.038,.055,lo+.018,hi-.018)
        for xx in (a,x,v):
            b.box("银灰窗框窗台",xx-.026,xx+.026,.048,.133,lo-.026,hi+.026)
        for zz in (lo,z+.25*h,hi):
            b.box("银灰窗框窗台",a-.026,v+.026,.048,.133,zz-.024,zz+.024)
        b.box("银灰窗框窗台",a-.075,v+.075,.120,.217,lo-.068,lo-.008)
        if z==ROWS[0]:
            # Visible bars on the two closest lower elevated windows only.
            for j in range(8):
                xx=a+w*j/7
                b.box("实见低窗护栏",xx-.008,xx+.008,.195,.213,lo-.008,hi+.008)
            for zz in (lo+.05,hi-.05):
                b.box("实见低窗护栏",a,v,.195,.213,zz-.010,zz+.010)
    # Two clearly visible external units beneath the pair of middle windows.
    for x in (4.35,6.42):
        z=9.87-.91
        b.box("可见外机乳灰壳",x-.33,x+.33,.13,.47,z-.20,z+.20)
        b.box("外机正面风栅支架",x-.24,x+.24,.47,.489,z-.145,z+.145)
        for xx in (x-.23,x+.23):
            b.box("外机正面风栅支架",xx-.022,xx+.022,.14,.48,z-.25,z-.20)
    b.emit(c,root);return c

def check(scene):
    c=scene.collection.children.get(COL)
    assert c and len(c.objects)==len(MAT_REFS)
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    return {"editable_meshes":len(c.objects),"visible_windows":len(WINDOWS),"upper_window_rows":3,"visible_ac_units":2,"span_m":round(END-START,2)}
