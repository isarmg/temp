"""B014 north forecourt: continuity between building face and existing 098/B022 paving."""
import bpy,bmesh,math
from mathutils import Vector
COL="学14北面 · 临楼连续石铺"
FLOOR="学14北面 · 灰石前庭"
SRC="校方098/6664820 b、独立097/6664821 r、096/6664822 l；连续石铺与真实既有前庭界，尺寸估配非测绘"
X0,X1=2.0,24.4
NORTH=235.5
A=(.710,226.507);B=(31.291,227.424)
SOUTH_OFFSET=.27
ZTOP=.063
SOURCE_FLOOR="北马路098 · 连续石铺面"
def south(x):
    return A[1]+(B[1]-A[1])*(x-A[0])/(B[0]-A[0])+SOUTH_OFFSET
def scope_x(y):return -105.427784-.039920623*y

def apply(scene):
    r,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B014","w244249225")]
    pts=[r.matrix_world@v.co for v in r.data.vertices]
    for a in (A,B):
        assert min(math.hypot(p.x-a[0],p.y-a[1]) for p in pts)<.065,("B014 source footprint",a)
    if scene.collection.children.get(COL):raise ValueError("Duplicate B014 north paving")
    old=scene.objects[SOURCE_FLOOR]
    assert old.data.materials and old.data.materials[0].name.startswith("北马路098 · 原三灰石板")
    material=old.data.materials[0]
    # Match the original two paving boundaries at y=235.50 exactly.
    # A single planar solid has no overlapping tiles, no cracks and no
    # new elevation discontinuity at this seam. The reused material uses
    # absolute XY mesh coordinates, preserving the original stone pattern.
    outline=[(X0,south(X0)),(X1,south(X1)),(X1,NORTH),(X0,NORTH)]
    assert all(x>=scope_x(y)+.1 for x,y in outline)
    v=[(x,y,z) for z in (-.025,ZTOP) for x,y in outline]
    f=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    mesh=bpy.data.meshes.new(FLOOR);mesh.from_pydata(v,[],f);mesh.materials.append(material);mesh.update()
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["范围"]="B014北长墙西中段x=2.0–24.4，楼脚外0.27m至旧石铺南边y235.5；不伸至圆角、东段草地或树位"
    o=bpy.data.objects.new(FLOOR,mesh);c.objects.link(o);o["依据"]=SRC;o["范围关联"]="学14楼/B014，旧098及B022平接"
    return c

def check(scene):
    c=scene.collection.children.get(COL);assert c and {o.name for o in c.objects}=={FLOOR}
    o=scene.objects[FLOOR];bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.0
    finally:bm.free()
    assert o.data.materials[0]==scene.objects[SOURCE_FLOOR].data.materials[0]
    assert all(v.co.y<=NORTH+.0001 and v.co.x>=scope_x(v.co.y)+.1 for v in o.data.vertices)
    assert abs(max(v.co.z for v in o.data.vertices)-ZTOP)<1e-6
    area=(X1-X0)*(NORTH-(south(X0)+south(X1))/2)
    return {"editable_meshes":1,"nominal_area_m2":round(area,1),"same_paving_material_as_098":True,"north_join_y":NORTH,"top_z_m":ZTOP}
