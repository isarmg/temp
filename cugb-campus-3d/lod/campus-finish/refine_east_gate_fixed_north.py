"""Fixed pale wire grille behind the north arc: visible in school tour 062/f,r
and the 2025 independent street view. Not a speculative mirror replacement.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches, CFG

SCOPE="东门 · 北弧翼后固定浅灰栅"
MARK="东门北弧翼固定栅"
ATS=tuple(.04+i*(.92/6) for i in range(7))
BASE=.338
TOP=1.83
BOTTOM=.46
ROWS=(.48,.66,.84,1.02,1.20,1.38,1.56,1.74,1.80)
EDGE=1.13
SOURCE="校方062/f,r全景北翼六面字牌后浅灰钢格；N509FZ 2025-03-17正面实拍右翼可辨同一钢格。"

def at(t,z):
    return Vector((CFG["gate_inner_x_local_m"]+(CFG["gate_outer_x_local_m"]-CFG["gate_inner_x_local_m"])*t**1.64-EDGE,
                   CFG["gate_centre_y_local_m"]+CFG["inner_open_halfwidth_m"]+
                   (CFG["outer_end_halfwidth_m"]-CFG["inner_open_halfwidth_m"])*t,z))

def apply_east_gate_fixed_north(scene,parent):
    if bpy.data.collections.get(SCOPE):return check_east_gate_fixed_north(scene)
    c=bpy.data.collections.new(SCOPE);parent.children.link(c)
    c["实景依据"]=SOURCE
    c["估配范围"]="北翼六跨；钢格在原柱/字牌内侧，尺寸为图像估配；中央伸缩门及外围栏不变。"
    # Use the already established gate steel materials, avoiding different paint on opposite wings.
    grey=bpy.data.materials["东门南翼固定栅 · 旧浅灰金属"]
    frame=bpy.data.materials["东门南翼固定栅 · 灰绿边框"]
    feet=bpy.data.materials["东门南翼固定栅 · 浅灰石基面"]
    q=Batches(c)
    for t in ATS:
        x,y,_=at(t,BASE)
        q.box("北弧翼固定栅 · 灰石脚座",feet,x,y,BASE+.029,.16,.15,.07)
        q.box("北弧翼固定栅 · 独立钢柱",frame,x,y,(BASE+TOP)/2,.054,.054,TOP-BASE)
        q.box("北弧翼固定栅 · 薄顶帽",frame,x,y,TOP+.005,.065,.065,.024)
    for i,(t,u) in enumerate(zip(ATS,ATS[1:]),1):
        a,b=at(t,0),at(u,0);n=round((b-a).length/.102)
        key=f"北弧翼固定栅第{i:02d}跨"
        for j,z in enumerate(ROWS):
            p,q0=a.copy(),b.copy();p.z=q0.z=z
            width=.027 if j in (0,len(ROWS)-1) else .014
            q.between(key+" · 水平钢线",frame if j in (0,len(ROWS)-1) else grey,p,q0,width,width)
        for j in range(1,n):
            p=a.lerp(b,j/n);p.z=BOTTOM
            q.tube(key+" · 竖细钢线及露头",grey,p,(p.x,p.y,TOP+.026),.007,.007,6)
    for o in q.flush():o[MARK]=True
    return {"bays":6,"posts":7,"editable_meshes":len(c.objects)}

def _bvh(objects):
    vs=[];fs=[]
    for o in objects:
        i=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(v+i for v in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(vs,fs)

def check_east_gate_fixed_north(scene):
    c=bpy.data.collections[SCOPE]
    assert len(c.objects)==21 and all(o.type=="MESH" and o[MARK] for o in c.objects),len(c.objects)
    platform=scene.objects["东门临街广场 · 主石板平台"]
    support=_bvh([platform]);mesh=_bvh(c.objects)
    old=[o for o in scene.objects if o.type=="MESH" and o.name.startswith(("北翼第","北翼柱脚石","北翼字牌","中轴黑色伸缩栅门")) and o.visible_get()]
    assert old
    prior=_bvh(old)
    for t in ATS:
        p=at(t,BASE+.02);h=support.ray_cast(p,(0,0,-1),.05)[0]
        assert h is not None and abs(h.z-BASE)<.001,(p,h)
        assert prior.ray_cast(at(t,BASE+.05),(0,0,1),TOP-BASE)[0] is None,t
    for t,u in zip(ATS,ATS[1:]):
        a,b=at(t,0),at(u,0);v=(b-a).normalized();normal=Vector((-v.y,v.x,0))
        n=round((b-a).length/.102)
        p=a.lerp(b,3/n);p.z=1.47
        assert mesh.ray_cast(p+.10*normal,-normal,.20)[0] is not None
        p=a.lerp(b,3.5/n);p.z=1.47
        assert mesh.ray_cast(p+.10*normal,-normal,.20)[0] is None
    y=CFG["gate_centre_y_local_m"]
    for dy in (-4.3,0,4.3):
        assert mesh.ray_cast((519,y+dy,1.1),(-1,0,0),20)[0] is None
    return {"bays":6,"posts":7,"editable_meshes":len(c.objects),"feet_on_platform":7,"wire_and_opening_pairs":6,"central_portal_clear":True}
