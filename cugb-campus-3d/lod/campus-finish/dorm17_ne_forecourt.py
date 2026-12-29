"""学17东北入口外连续石铺前庭；原院已建地面、石阶、门廊不动。"""
import bpy,bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from dorm17_north_apron import PAVING, ROAD, y_at

GROUP="学17楼东北前庭 · 090／088实景石面"
NAME="学17东北前庭 · 连续灰矩形石坪"
X0,X1=99.06,123.5
Z=.055
BOTTOM=-.022

def boundary(data):
    old=[tuple(v) for v in next(r for r in data['road_surfaces'] if r['key']=='w544569993')['polygon'][0]]
    lo,hi=y_at(old,X0)
    return [(X0,lo),(101.5,323.10),(106.,321.85),(114.,321.20),
            (120.,321.55),(X1,322.85),(X1,331.65),(116.,331.65),
            (105.,331.15),(101.5,330.88),(X0,hi)]

def apply_dorm17_ne_forecourt(scene,data):
    assert scene.objects.get(NAME) is None and bpy.data.collections.get(GROUP) is None
    assert scene.objects.get(PAVING) and scene.objects.get(ROAD)
    assert any(b['archive_code']=='B021' and b['key']=='w299166889' for b in data['buildings'])
    poly=boundary(data); n=len(poly)
    assert min(p[0] for p in poly)>99 and max(p[0] for p in poly)<125.74
    old=scene.objects[PAVING]
    assert old.data.materials and old.data.materials[0]
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    p=[Vector((x,y,Z)) for x,y in poly]
    verts=[(x,y,z) for z in (BOTTOM,Z) for x,y in poly];faces=[]
    for tri in tessellate_polygon([p]):
        ids=tuple(v if isinstance(v,int) else p.index(v) for v in tri)
        a,b,d=(p[i] for i in ids)
        if (b-a).cross(d-a).z<0:ids=ids[::-1]
        faces.extend([tuple(i+n for i in ids),ids[::-1]])
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    mesh=bpy.data.meshes.new(NAME);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(NAME,mesh);c.objects.link(o)
    mesh.materials.append(old.data.materials[0])
    c['图证']='090/b及f与088/l，双站独立全景：学17东北入口外石坪、相邻中北路西侧。'
    c['取舍']='仅X99.06–123.5保守连续灰石板，边缘按既有楼体与道路估配；不替换旧路、门阶、车位、围栏或柜体，不声称实测范围。'
    o['面层高程']='沿既有北院约0.0522m，铺面顶0.055m作为视觉区分；保留原沥青底面。'
    return c

def check_dorm17_ne_forecourt(scene,data):
    o=scene.objects[NAME];old=scene.objects[PAVING]
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free()
    def bvh(obj):
        return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(f.vertices) for f in obj.data.polygons])
    b=bvh(o);a=bvh(old)
    def probe(b,x,y):return b.ray_cast(Vector((x,y,.50)),Vector((0,0,-1)),1)[0]
    inside=outside=0
    for x in (101.8,105.,108.,111.,115.,119.,123.):
        for y in (324.,326.,328.,330.):
            q=probe(b,x,y);assert q is not None and abs(q.z-Z)<1e-5,(x,y,q)
            assert probe(a,x,y) is None
            inside+=1
    for x,y in ((99.03,327),(98.,327),(124.,327),(126.,327),(110.,333),(110.,318),(120.,319)):
        assert probe(b,x,y) is None,(x,y)
        outside+=1
    poly=boundary(data)
    area=abs(sum(x*v-u*y for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))/2
    return {'continuous_meshes':1,'paved_area_nominal_m2':round(area,1),'inside':inside,'outside':outside}
