"""Small soccer pitch w992619539: replace generic rectangular markings with observed arcs.
Current and two distinct Wayback releases show the real small-field layout.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_courts import source_perimeter
BASE="pitch · w992619539"
OLD=BASE+" · 运动划线示意"
COL="东操场西侧 · 小足球场弧线与白框"
CENTER=(290.35,22.70)
A=.026
W=24.10
L=41.60
Z=.15
MARK=.115
GOAL=3.
FBOX=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def pos(x,y,z=Z):
    c,s=math.cos(A),math.sin(A)
    return Vector((CENTER[0]+c*x-s*y,CENTER[1]+s*x+c*y,z))

def within(x,y,r):
    result=False
    for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:result=not result
    return result

def site(data):
    q,=[o for o in data["area_surfaces"] if o["key"]=="w992619539"];assert q.get("sport")=="soccer"
    ring=q["polygon"][0];n=0
    for i in range(25):
        for j in range(43):
            p=pos(-W/2+.001+W*i/24,-L/2+.001+L*j/42)
            assert within(p.x,p.y,ring),(p.x,p.y)
            n+=1
    for side in (-1,1):
        for x in (-GOAL/2,0,GOAL/2):
            for d in (0.,.85):
                p=pos(x,side*(L/2+d))
                assert within(p.x,p.y,ring),(p.x,p.y)
                n+=1
    return n

def material(name,color,rough=.81,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    return m

def apply_east_small_field(scene,parent,data):
    assert site(data)==1087
    src=scene.objects[BASE];old=scene.objects.get(OLD)
    assert src and not src.hide_render and not bpy.data.collections.get(COL)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["来源"]="Esri current / Wayback 34007、41468、12718，19/198505/431582；校方教师手册2024五人制场地与体育场航视18091715umdw.png仅旁证。"
    c["范围"]="沿原w992619539地块内的实际小足球场线形；白线及两端白框依影像拟合，非测绘与赛事规格，不推断围网、网片或器材安全。"
    white=material("小足球场 · 磨白真实弧线",(.77,.79,.73))
    goal=material("小足球场 · 浅灰白框",(.72,.75,.73),.51,.32)
    def mesh(name,v,f,m):
        o=bpy.data.objects.new("小足球场 · "+name,bpy.data.meshes.new(name));c.objects.link(o)
        o.data.from_pydata(v,[],f);o.data.update();o.data.materials.append(m)
        return o
    def curve(name,points):
        v=[];f=[]
        for a,b in zip(points,points[1:]):
            a,b=Vector(a),Vector(b);t=b-a
            n=Vector((-t.y,t.x)).normalized()*MARK/2;off=len(v)
            v.extend(tuple(pos(q.x,q.y,Z+.004)) for q in (a-n,b-n,b+n,a+n))
            f.append((off,off+1,off+2,off+3))
        return mesh(name,v,f,white)
    a,b=W/2,L/2
    curve("四边细白线",[(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)])
    curve("完整中线",[(-a,0),(a,0)])
    c0=[(3.1*math.cos(i*math.tau/96),3.1*math.sin(i*math.tau/96)) for i in range(97)]
    curve("圆形中圈",c0)
    r=6.25
    for side in (-1,1):
        name="北" if side==1 else "南"
        # Native aerial image reveals rounded penalty curves and a short
        # flat inner segment, not the former rectangular standard-field box.
        q0=[(-GOAL/2-r*math.cos(i*math.pi/96),side*(b-r*math.sin(i*math.pi/96))) for i in range(49)]
        q1=[(GOAL/2+r*math.cos(i*math.pi/96),side*(b-r*math.sin(i*math.pi/96))) for i in range(48,-1,-1)]
        curve(name+"端近半圆禁区弧",q0+q1)
        # Only the visible white exterior frame, no invented mesh/net.
        p=side*b;back=side*(b+.84);h=Z+2.03
        def tube(label,a,b,r=.043):
            a,b=Vector(pos(*a)),Vector(pos(*b));t=(b-a).normalized();u=t.cross(Vector((0,0,1)))
            if u.length<1e-6:u=t.cross(Vector((0,1,0)))
            u.normalize();w=t.cross(u);n=12
            pts=[tuple(q+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w)) for q in (a,b) for i in range(n)]
            f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
            return mesh(name+"端白框 "+label,pts,f,goal)
        for s in (-1,1):
            x=s*GOAL/2
            tube("立柱",(x,p,Z),(x,p,h))
            tube("浅后脚轮廓",(x,p,Z+.045),(x,back,Z+.045))
        tube("横梁",(-GOAL/2,p,h),(GOAL/2,p,h))
        tube("后低横边",(-GOAL/2,back,Z+.045),(GOAL/2,back,Z+.045))
    if old:
        old.hide_render=old.hide_viewport=True
    c["旧矩形模板线处理"]="保留原数据，关闭渲染及编辑视口" if old else "底板此前无可见模板线"
    return c

def check_east_small_field(scene,data):
    c=bpy.data.collections.get(COL);assert c and site(data)==1087 and len(c.objects)==17
    src=scene.objects[BASE];assert not src.hide_render
    old=scene.objects.get(OLD)
    if old:assert old.hide_render and old.hide_viewport
    assert len([o for o in c.objects if "禁区弧" in o.name])==2
    assert len([o for o in c.objects if "白框" in o.name])==12
    assert all(o.type=="MESH" for o in c.objects)
    root=source_perimeter(src)
    for o in c.objects:
        for p in o.data.vertices:
            q=o.matrix_world@p.co
            assert within(q.x,q.y,root),(o.name,tuple(q))
    # Use actual area mesh for representative surface probes.
    vs=[src.matrix_world@v.co for v in src.data.vertices]
    tree=BVHTree.FromPolygons(vs,[tuple(f.vertices) for f in src.data.polygons])
    probes=0
    for x,y in ((0,0),(-10,-18),(-10,18),(10,-18),(10,18),(0,20),(0,-20)):
        p,_,_,_=tree.ray_cast(pos(x,y,1.),Vector((0,0,-1)),2.)
        assert p is not None and abs(p.z-Z)<.001
        probes+=1
    if bpy.data.collections.get("东操场西侧 · 小场线门影像再配准"):
        from refine_east_small_field_registration import check_east_small_field_registration
        assert all(o.hide_render and o.hide_viewport for o in c.objects)
        return {"historical_archived_meshes":len(c.objects),"historical_extent_probes":site(data),"existing_surface_probes":probes,**check_east_small_field_registration(scene,data)}
    return {"marked_field_m2":round(W*L,2),"actual_curved_penalty_lines":2,"white_goal_frames":2,
            "editable_meshes":len(c.objects),"clear_samples":site(data),"existing_surface_probes":probes}
