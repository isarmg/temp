"""Three east-field east-margin six-head floodlight poles visible in Dec 2026 school photography.
Only static detached exterior meshes, no estimated lighting parameters or new field/fence.
"""
import math
import bpy
from mathutils import Vector
COL="东操场东缘 · 六灯头高杆三组"
SOURCE="https://www.cugb.edu.cn/u/cms/www/202612/071723283eyc.jpg"
STATIONS=((372.9,42.5),(374.2,-9.0),(375.6,-60.5))
GROUND=-.02
HEIGHT=15.55
LEVELS=(12.35,13.70,15.05)
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def in_ring(x,y,r):
    hit=False
    for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:hit=not hit
    return hit

def clear_locations(data):
    f,=[a for a in data["area_surfaces"] if a["key"]=="w992619538"]
    assert f["name"]=="东操场"
    obstacles=[a["polygon"][0] for k in ("road_surfaces","buildings","area_surfaces") for a in data[k]]
    for x,y in STATIONS:
        for a,b in ((0,0),(-.35,-.35),(.35,.35),(-.35,.35),(.35,-.35)):
            p,q=x+a,y+b
            assert in_ring(p,q,data["campus"][0]) and not any(in_ring(p,q,r) for r in obstacles),(x,y,a,b)
    return 15

def material(name,rgb,metal,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return m

def apply_east_field_floodlights(scene,parent,data):
    assert clear_locations(data)==15 and not bpy.data.collections.get(COL)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["实景"]=SOURCE
    c["范围"]="校方2026雪景原片三座三排每排两矩形灯头高杆。2025校工会263715、263724、263729旁证场边立杆，未据此恢复其他杆。杆位、尺寸、俯仰均估配；不调用灯光发射、不改场地和围网。"
    steel=material("东操场高杆 · 喷涂灰金属",(.27,.30,.31),.55,.43)
    rim=material("东操场高杆 · 深灰灯具边框",(.09,.11,.12),.28,.46)
    glass=material("东操场高杆 · 深银灰无发光面板",(.30,.33,.35),.26,.39)
    foot=material("东操场高杆 · 灰石底座",(.28,.29,.28),0,.86)
    def mesh(group,name,v,f,m,bevel=0):
        ob=bpy.data.objects.new(name,bpy.data.meshes.new(name));group.objects.link(ob);ob.data.from_pydata(v,[],f)
        ob.data.update();ob.data.materials.append(m)
        if bevel:
            mod=ob.modifiers.new("外缘微倒角","BEVEL");mod.width=bevel;mod.segments=2
        return ob
    def box(group,name,center,size,m,angle=0.,bevel=0):
        x,y,z=center;a,b,h=[v/2 for v in size]
        v=[]
        for dz in (-h,h):
            for dx,dy in ((-a,-b),(a,-b),(a,b),(-a,b)):
                v.append((x+dx*math.cos(angle)+dz*math.sin(angle),y+dy,z-dx*math.sin(angle)+dz*math.cos(angle)))
        return mesh(group,name,v,FACES,m,bevel)
    def tube(group,name,a,b,r0,r1,m,n=16):
        a=Vector(a);b=Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)))
        if u.length<1e-6:u=axis.cross(Vector((0,1,0)))
        u.normalize();v=axis.cross(u)
        pts=[tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for p,r in ((a,r0),(b,r1)) for i in range(n)]
        f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        ob=mesh(group,name,pts,f,m)
        for p in ob.data.polygons:
            if len(p.vertices)==4:p.use_smooth=True
        return ob
    for j,(x,y) in enumerate(STATIONS):
        g=bpy.data.collections.new(f"东场边灯杆 {j+1}");c.children.link(g)
        g["位置与高度"]="沿东界外缘估配，杆高约15.55m；非测绘和照明工程参数"
        box(g,f"第{j+1}杆 · 灰底台",(x,y,GROUND+.07),(.60,.60,.14),foot,bevel=.018)
        tube(g,f"第{j+1}杆 · 底沿",(x,y,GROUND+.14),(x,y,GROUND+.19),.20,.20,steel,24)
        tube(g,f"第{j+1}杆 · 连续锥形主杆",(x,y,GROUND+.14),(x,y,HEIGHT),.145,.070,steel,24)
        # A short lateral bar and two separate housings per rank, in actual
        # three-tier symmetry. Housings look west over the pitch; tilt inferred.
        for k,z in enumerate(LEVELS):
            tube(g,f"第{j+1}杆 · 第{k+1}层横梁",(x,y-.48,z),(x,y+.48,z),.034,.034,steel,12)
            for sign in (-1,1):
                a=(x,y+sign*.42,z);b=(x-.09,y+sign*.69,z+.12)
                tube(g,f"第{j+1}杆 · 灯具短臂",a,b,.034,.029,steel,12)
                angle=-math.radians(13 if k==2 else 23)
                cx,cy,cz=x-.17,y+sign*.80,z+.28
                box(g,f"第{j+1}杆 · 独立灯头外壳",(cx,cy,cz),(.18,.62,.40),rim,angle,.018)
                # Flat face remains separate, is dark grey/non-emissive.
                px=cx-math.cos(angle)*.102;pz=cz+math.sin(angle)*.102
                box(g,f"第{j+1}杆 · 独立非发光灯面",(px,cy,pz),(.023,.55,.32),glass,angle,.008)
    return c

def check_east_field_floodlights(scene,data):
    col=bpy.data.collections.get(COL);assert col and len(col.children)==3 and clear_locations(data)==15
    heads=faces=0
    for g in col.children:
        hs=[o for o in g.objects if "独立灯头外壳" in o.name];fs=[o for o in g.objects if "独立非发光灯面" in o.name]
        assert len(hs)==len(fs)==6
        assert len([o for o in g.objects if "主杆" in o.name])==1
        assert all(o.type=="MESH" for o in g.objects)
        poles=[o for o in g.objects if "主杆" in o.name]
        assert abs(max(v.co.z for v in poles[0].data.vertices)-HEIGHT)<.001
        heads+=len(hs);faces+=len(fs)
    return {"poles":len(col.children),"six_head_housings":heads,"separate_nonemissive_faces":faces,"site_samples":15}
