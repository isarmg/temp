"""Exterior visual reconstruction only; 2026 public BoQ + dated photos.

No climbing route, structural/safety model, or claimed surveyed sunroom plan.
Apply directly after refine_outdoor_climbing_wall.
"""
import math
import bpy
from mathutils import Vector
from refine_outdoor_climbing_wall import COL as OLD_COL, ORIGIN, GRADE, front_y, topz, site_check, inside

COL = "西操场西南 · 2026攀岩场改建"
TENDER="https://www.ccgp.gov.cn/cggg/zygg/cjgg/202607/t20260731_27047554.htm"
PDF="https://download.ccgp.gov.cn/oss/download?uuid=856A7D2E336CCAA354DBB198D70CF4"
SHA256="609db9516f91efda23edcb87f2a2c6354d529551f20c4c63afe2d417c4b1226a"
HIST="https://www.cugb.edu.cn/xyfg2/41242.jhtml"
BUILT="https://k.sina.com.cn/article_1893892941_70e2834d020024mre.html"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202612/07172330rntb.jpg"
# North facade roof photo. Old module's plate is almost at wall top although
# the real photograph shows a clearance for the walkway. Shift the existing
# two plates upward; preserve their exact XY shape and original collection.
CANOPY_LIFT=1.70
# Bill of quantities: retained high climbing area steel walkway 27.2 m².
# x breakpoints from existing visible main wall. Model depth estimated from
# projected area not a surveyed structural dimension.
XS=(-9.,-1.6,0.,9.)
WALK_DEPTH=27.2/(XS[-1]-XS[0])
# Hill-side (south of front wall), historical boulder area. It is sheltered by
# the retained wall structure; the 2026 replacement floor equals the old
# removed 196.73m² floor. The sunroom shape is estimated, not as-built.
FW=18.0
FD=196.73/FW
CX=213.0
FY=-106.72
FX0=CX-FW/2; FX1=CX+FW/2
FY0=FY-FD/2; FY1=FY+FD/2
RW=20.0
ROOF_RISE=.45
RD=math.sqrt((236.88/RW)**2-ROOF_RISE**2)
RY0=FY-RD/2; RY1=FY+RD/2
RX0=CX-RW/2; RX1=CX+RW/2
WALL_MEAN_H=(308.22+7.2+5.04)/(2*(FW+FD))
BASE=.30
def rz(y):
    # Light single-plane resin roof; pitch an explicitly provisional visual
    # approximation since no plan/section was attached to the public BoQ.
    return BASE+WALL_MEAN_H+ROOF_RISE*(y-FY)/RD

def inside_samples(data):
    ring=data["campus"][0]
    obstacles=[a["polygon"][0] for k in ("buildings","road_surfaces","area_surfaces") for a in data[k]]
    n=0
    # Dense footprint sampling, including all four roof edges/corners.
    for i in range(41):
        for j in range(25):
            x=RX0+(RX1-RX0)*i/40
            y=RY0+(RY1-RY0)*j/24
            assert inside(x,y,ring),("campus",x,y)
            assert not any(inside(x,y,p) for p in obstacles),("existing geometry",x,y)
            n+=1
    assert FY1 < -100.68-.20 # behind current lower main wall, not inside wall
    return n

def mat(name,color,rough=.72,metal=0):
    m=bpy.data.materials.new("攀岩改建 · "+name)
    m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    return m

BOX_FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def create_prism(c,name,ring,depth,material):
    n=len(ring)
    vertices=[(x,y,z+GRADE+dz) for dz in (0,depth) for x,y,z in ring]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return create_mesh(c,name,vertices,faces,material)

def create_mesh(c,name,v,f,m):
    mesh=bpy.data.meshes.new("2026攀岩 · "+name);mesh.from_pydata(v,[],f);mesh.update()
    ob=bpy.data.objects.new("2026攀岩 · "+name,mesh);c.objects.link(ob);mesh.materials.append(m)
    return ob

def beam(c,name,a,b,width,height,m):
    a,b=Vector(a),Vector(b);v=b-a
    assert v.length>.005
    direction=v.normalized()
    ref=Vector((0,0,1)) if abs(direction.z)<.90 else Vector((0,1,0))
    side=direction.cross(ref).normalized()*width/2
    other=direction.cross(side).normalized()*height/2
    verts=[tuple(p+s*side+t*other+Vector((0,0,GRADE))) for p in (a,b) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return create_mesh(c,name,verts,BOX_FACES,m)

def panel(c,name,a,b,m):
    # 8 mm translucent boards from BoQ. No guessed door/window positions.
    x0,y0=a;x1,y1=b
    va=Vector((x0,y0));vb=Vector((x1,y1))
    normal=(vb-va).normalized();normal=Vector((-normal.y,normal.x))*.004
    v=[(x0,y0,BASE),(x1,y1,BASE),(x1,y1,rz(y1)),(x0,y0,rz(y0))]
    verts=[(x+d*normal.x,y+d*normal.y,z+GRADE) for d in (-1,1) for x,y,z in v]
    return create_mesh(c,name,verts,BOX_FACES,m)

def walkway_line(x,side=0):
    z=topz(x)
    # top rail in photograph aligns with front wall; decking entirely behind
    # wall top, using old model front_y. Avoid visual rail/roof coincident.
    return (ORIGIN[0]+x,ORIGIN[1]+front_y(x,z)-.14-side,z)

def apply_climbing_refurbishment(scene,parent,data):
    assert site_check(data)>0 and inside_samples(data)>0
    assert not bpy.data.collections.get(COL)
    old=bpy.data.collections.get(OLD_COL);assert old is not None
    plates=[o for o in old.objects if "折檐" in o.name];assert len(plates)==2
    assert all(abs(o.location.z)<.001 for o in plates)
    for ob in plates:
        ob.location.z=CANOPY_LIFT
        ob["2026雪景校准"]="顶棚离开高岩壁顶部后显露照片已有走道和栏杆；沿用现有XY估配轮廓。"
    c=bpy.data.collections.new(COL);parent.children.link(c)
    for key,val in {"采购公告":TENDER,"正式附件":PDF,"PDF_SHA256":SHA256,"旧攀石区位置":HIST,"2026完工报道":BUILT,"2026雪景照片":PHOTO,
                   "精度说明":"顶部钢走道与栏杆实景可见，几何及支架数量估配；后侧阳光房以旧攀石区与相同196.73㎡地台工程量定位为低LOD外包络。无竣工平面、无猜测门窗、无可用攀爬路线。新增速度道暂未定位。",
                   "阳光房地台清单面积㎡":196.73,"阳光房屋面清单面积㎡":236.88,"阳光板墙面清单面积㎡":308.22}.items():c[key]=val
    steel=mat("镀锌银灰",(.46,.49,.48),.47,.57)
    deck=mat("花纹钢板走道",(.36,.40,.40),.75,.35)
    wood=mat("防腐木低地台",(.35,.26,.18),.84)
    wall=mat("阳光板墙 · 8mm外包络",(.62,.71,.73),.42)
    wall.node_tree.nodes.get("Principled BSDF").inputs["Transmission Weight"].default_value=.35
    roof=mat("树脂瓦浅灰 · 色泽估配",(.45,.43,.39),.82)
    # Three contiguous sections: low, short sloping transition, high.
    for i,(x0,x1) in enumerate(zip(XS,XS[1:]),1):
        p0,p1=walkway_line(x0),walkway_line(x1)
        q0,q1=walkway_line(x0,WALK_DEPTH),walkway_line(x1,WALK_DEPTH)
        ring=[(p0[0],p0[1],p0[2]-.025),(p1[0],p1[1],p1[2]-.025),(q1[0],q1[1],q1[2]-.025),(q0[0],q0[1],q0[2]-.025)]
        ob=create_prism(c,f"真实可见顶部钢走道{i}",ring,.045,deck)
        ob["投影面积㎡"]=(x1-x0)*WALK_DEPTH
        for level,h in enumerate((.48,.93),1):
            # Only front railing is clearly observed; rear railing omitted.
            beam(c,f"前栏杆{i}-{level}",(p0[0],p0[1],p0[2]+h),(p1[0],p1[1],p1[2]+h),.055,.055,steel)
    for i,x in enumerate(sorted(set([-9.,-7.2,-5.4,-3.6,-1.6,0.,1.8,3.6,5.4,7.2,9.])),1):
        px,py,z=walkway_line(x)
        beam(c,f"前栏杆立柱{i}",(px,py,z),(px,py,z+.95),.055,.055,steel)
    # The snow photograph also shows roof ribs and slender posts in the
    # exposed gap. Use their visible rhythm without claiming exact anchorage.
    for i,x in enumerate((-8.8,-6.6,-4.4,-2.2,0.1,2.3,4.5,6.7,8.8),1):
        px,py,z=walkway_line(x,.56)
        ztop= z + 1.57
        beam(c,f"檐下细立柱{i}",(px,py,z+.045),(px,py,ztop),.085,.085,steel)
        beam(c,f"檐下前后短梁{i}",(px,py-2.25,ztop),(px,py+1.75,ztop-.10),.085,.13,steel)
    # Approximate post-retrofit low sunroom envelope; no guessed internal or
    # operational details. Locate at the historical rear bouldering zone.
    floor=create_prism(c,"阳光房低地台 · 后攀石区",( (FX0,FY0,0),(FX1,FY0,0),(FX1,FY1,0),(FX0,FY1,0) ),BASE,wood)
    floor["清单投影面积㎡"]=196.73
    ring=[(RX0,RY0,rz(RY0)),(RX1,RY0,rz(RY0)),(RX1,RY1,rz(RY1)),(RX0,RY1,rz(RY1))]
    ro=create_prism(c,"阳光房树脂瓦屋面 · 估配",ring,.09,roof)
    ro["清单坡屋面面积㎡"]=236.88
    corners=[(FX0,FY0),(FX1,FY0),(FX1,FY1),(FX0,FY1)]
    for j,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1]),1):
        ob=panel(c,f"阳光板外墙{j} · 低LOD无门窗",a,b,wall)
        ob["名义板厚mm"]=8
        count=6 if abs(a[0]-b[0])>abs(a[1]-b[1]) else 4
        for i in range(count):
            k=i/count;x=a[0]+k*(b[0]-a[0]);y=a[1]+k*(b[1]-a[1])
            beam(c,f"阳光板外框{j}-{i+1}",(x,y,BASE),(x,y,rz(y)+.02),.09,.09,steel)
        beam(c,f"阳光房顶部边框{j}",(a[0],a[1],rz(a[1])),(b[0],b[1],rz(b[1])),.085,.11,steel)
    return c

def check_climbing_refurbishment(scene,data):
    n=inside_samples(data)
    c=bpy.data.collections.get(COL);assert c is not None
    old=bpy.data.collections.get(OLD_COL);assert old is not None
    assert all(any(o.name==s.name for s in scene.objects) for o in c.objects)
    plates=[o for o in old.objects if "折檐" in o.name]
    assert len(plates)==2 and all(abs(o.location.z-CANOPY_LIFT)<1e-4 for o in plates)
    objects=list(c.objects)
    assert all(o.type=="MESH" and len(o.data.polygons)>0 for o in objects)
    walkway=[o for o in objects if "真实可见顶部钢走道" in o.name]
    assert len(walkway)==3 and abs(sum(o["投影面积㎡"] for o in walkway)-27.2)<1e-6
    assert len([o for o in objects if "前栏杆立柱" in o.name])==11
    assert len([o for o in objects if "檐下细立柱" in o.name])==9
    assert len([o for o in objects if "阳光板外墙" in o.name])==4
    floor,=[o for o in objects if "阳光房低地台" in o.name]
    roof,=[o for o in objects if "阳光房树脂瓦屋面" in o.name]
    def bbox(o):
        return [[min((o.matrix_world@v.co)[i] for v in o.data.vertices),max((o.matrix_world@v.co)[i] for v in o.data.vertices)] for i in range(3)]
    bb=bbox(floor);rr=bbox(roof)
    assert abs((bb[0][1]-bb[0][0])*(bb[1][1]-bb[1][0])-196.73)<.002
    assert abs(rr[0][1]-rr[0][0]-20.)<2e-5
    assert abs((rr[0][1]-rr[0][0])*math.hypot(rr[1][1]-rr[1][0],ROOF_RISE)-236.88)<.002
    assert abs(bb[2][1]-bb[2][0]-.3)<.0001
    assert rr[1][1] < -100.68 # roof stays behind main wall projection
    return {"new_native_meshes":len(objects),"walkway_projection_m2":27.2,"rail_posts_visual":11,
            "roof_supports_visual":9,"sunroom_floor_m2":196.73,"sunroom_sloped_roof_m2":236.88,
            "sunroom_width_depth_estimate_m":[FW,round(FD,3)],"sunroom_scope_samples":n,
            "sunroom_geometry_quality":"low LOD based on old rear bouldering footprint + 2026 BoQ",
            "speed_lanes_unlocated":4}
