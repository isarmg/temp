"""B015 central recessed south facade; independently located historic and later panoramas."""
import bpy,bmesh
from mathutils import Vector

COL="B015 学10楼 · 南凹庭中段四层实景"
SRC="2013-09百度摇篮路街景01002200001309101533412845L；2023校方全景63820830 b同地互证（SHA256 2ef600f10849a807f9168f8346312f98c6fef69c6def68cb145bd5030be5e500）"
A=(-58.333,138.102,.04)
B=(1.563,139.801,.04)
START,END=12.,42.
ROWS=(4.09,6.98,9.87,12.76)
BANDS=(3.08,5.97,8.86,11.75,14.62)
# Image-estimated group positions, not surveyed; endpoints do not represent facade corners.
PIERS=(12.3,18.1,24.0,29.9,35.8,41.7)
WINDOWS=tuple((p+o,z,.88,1.38) for p in PIERS[:-1] for o in (1.83,3.90) for z in ROWS)
MAT_REFS={
 "暖红砖薄壳":("北面暖砖墙薄壳",(.46,.24,.17),0.,.85),
 "浅灰框梁":("浅灰腰线 · 层梁",(.49,.51,.50),0.,.83),
 "暗窗退面":("红砖框格内灰窗 · 暗口",(.034,.041,.046),0.,.72),
 "青灰窗玻璃":("红砖框格内灰窗 · 玻璃",(.075,.14,.17),.14,.25),
 "银灰窗框窗台":("红砖框格内灰窗 · 竖扇",(.55,.56,.52),.18,.48),
}

def target(scene):
    roots=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B015","w244249226")]
    assert len(roots)==1
    root=roots[0]
    foot=[root.matrix_world@v.co for v in root.data.vertices if abs((root.matrix_world@v.co).z-.04)<.025]
    for p in (A,B): assert any((v-Vector(p)).length<.05 for v in foot),(root.name,p)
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
    def emit(self,c,root):
        for key,(v,f) in self.parts.items():
            name=COL+" · "+key
            m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
            ob=bpy.data.objects.new(name,m);c.objects.link(ob);m.materials.append(mat(root,key))
            ob["依据"]=SRC;ob["建筑档案关联"]="B015/w244249226"

def apply(scene):
    if scene.collection.children.get(COL):raise ValueError("Duplicate B015 south recess patch")
    root=target(scene);c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SRC
    c["范围"]="南内凹长墙中部30m、四层上窗；不画被树遮挡首层、未知边段与临时外机；尺度图像估测"
    b=Builder()
    holes=[(x-w/2-.037,x+w/2+.037,z-h/2-.037,z+h/2+.037) for x,z,w,h in WINDOWS]
    # Segmented solid brick skin with actual window recesses; keep old backing unchanged.
    xs=sorted({START,END,*[x for a,v,lo,hi in holes for x in (a,v)]})
    zs=sorted({3.08,14.80,*[z for a,v,lo,hi in holes for z in (lo,hi)]})
    for a,v in zip(xs,xs[1:]):
        for lo,hi in zip(zs,zs[1:]):
            x,z=(a+v)/2,(lo+hi)/2
            if not any(l<x<r and d<z<t for l,r,d,t in holes):
                b.box("暖红砖薄壳",a,v,.005,.125,lo,hi)
    for z in BANDS:
        width=.26 if z<14 else .34
        b.box("浅灰框梁",START,END,.125,.30,max(3.08,z-width/2),z+width/2)
    for x in PIERS:
        b.box("浅灰框梁",x-.15,x+.15,.126,.305,3.08,14.70)
    for x,z,w,h in WINDOWS:
        a,v=x-w/2,x+w/2;lo,hi=z-h/2,z+h/2
        b.box("暗窗退面",a-.035,v+.035,.013,.035,lo-.035,hi+.035)
        b.box("青灰窗玻璃",a+.018,v-.018,.038,.055,lo+.018,hi-.018)
        for xx in (a,x,v):
            b.box("银灰窗框窗台",xx-.026,xx+.026,.048,.133,lo-.026,hi+.026)
        for zz in (lo,z+.25*h,hi):
            b.box("银灰窗框窗台",a-.026,v+.026,.048,.133,zz-.024,zz+.024)
        b.box("银灰窗框窗台",a-.075,v+.075,.120,.217,lo-.068,lo-.008)
    b.emit(c,root);return c

def check(scene):
    root=target(scene)
    c=scene.collection.children.get(COL)
    assert c and len(c.objects)==len(MAT_REFS)
    assert len(WINDOWS)==40 and len(PIERS)==6
    b=Builder()
    for o in c.objects:
        assert o.type=="MESH" and o.parent is None and o.get("建筑档案关联")=="B015/w244249226"
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            t=v.co-b.a
            assert START-.001<=t.dot(b.u)<=END+.001 and .004<=t.dot(b.out)<=.307 and 3.079<=v.co.z<=14.801
    return {"meshes":len(c.objects),"windows":len(WINDOWS),"vertices":sum(len(o.data.vertices) for o in c.objects),"faces":sum(len(o.data.polygons) for o in c.objects)}
