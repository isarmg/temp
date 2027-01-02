"""Evidence-bounded B036 northwest corner wraparound external louver screen."""
import bpy,bmesh
from mathutils import Vector
from build_east_gate import Batches
from refine_dining_b036 import Facade
COL="B036 · 西北角实景转折百叶"
P="B036西北角 · "
SLATS=P+"连续转角水平百叶"
SUPPORT=P+"浅暗灰贴墙承托"
SRC="校方102/f近处见两面连续绕角深灰横格；独立101/b远处确认同一角位和上端在原低檐处结束。"
COUNT=65;PITCH=.115;LOW=.735;TH=.047;OUT=.635;IN=.440;NORTH=.78;WEST=1.34
RING=((-OUT,-OUT),(NORTH,-OUT),(NORTH,-IN),(-IN,-IN),(-IN,WEST),(-OUT,WEST))
def frame(data):
    row=next(r for r in data["buildings"]if r["archive_code"]=="B036");assert row["key"]=="w627109330"
    pts=row["polygon"][0];e=Facade(pts[0],pts[7]);return e.point(e.length,0,0),-e.v,-e.n
def pt(f,u,v,z):return f[0]+u*f[1]+v*f[2]+Vector((0,0,z))
def solid(g,f,name,mat,ring,z0,z1):
    n=len(ring);vs=[tuple(pt(f,u,v,z))for z in(z0,z1)for u,v in reversed(ring)]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))
    g.surf(name,mat,vs,faces)
def block(g,f,name,m,a,b,c,d,z0,z1):
    solid(g,f,name,m,((a,c),(b,c),(b,d),(a,d)),z0,z1)
def mat(s,prefix):
    return next(o.data.materials[0]for o in s.objects if o.name.startswith(prefix))
def bounds(o):
    vs=[o.matrix_world@v.co for v in o.data.vertices]
    return tuple((min(v[i]for v in vs),max(v[i]for v in vs))for i in range(3))
def vol(o):
    b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges);v=b.calc_volume(signed=True);b.free();return v
def ray(s,f,u,v,z,side):
    src=pt(f,u,v,z);d=f[2]if side=="N"else f[1]
    return s.ray_cast(bpy.context.evaluated_depsgraph_get(),src,d,distance=1.15)
def apply(s,data):
    assert COL not in bpy.data.collections;f=frame(data)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["实景"]=SRC
    metal=mat(s,"北门顶上 · 深灰连续滴水挑沿")
    dark=mat(s,"北面侧段 · 青灰组合窗 · 深凹窗洞")
    g=Batches(c)
    for i in range(COUNT):
        z=LOW+i*PITCH
        solid(g,f,SLATS,metal,RING,z-TH/2,z+TH/2)
    z0=LOW-TH/2;z1=LOW+(COUNT-1)*PITCH+TH/2
    # Four narrow continuous profiles just behind the visible horizontal
    # metal; no guess about equipment or structure behind the exterior.
    for u in (.22,.63):
        block(g,f,SUPPORT,dark,u-.035,u+.035,-IN,-.315,z0,z1)
    for v in (.33,1.08):
        block(g,f,SUPPORT,dark,-IN,0.,v-.035,v+.035,z0,z1)
    for o in g.flush():o["实景"]=SRC
    bpy.context.view_layer.update();return check(s,data)
def check(s,data):
    f=frame(data);c=bpy.data.collections[COL]
    assert len(c.objects)==2;sl=c.objects[SLATS];su=c.objects[SUPPORT]
    assert len(sl.data.vertices)==COUNT*12 and len(sl.data.polygons)==COUNT*8
    assert vol(sl)>0 and vol(su)>0
    probes=0;gaps=0;old=0
    for i in range(COUNT):
        z=LOW+i*PITCH
        for u in (.12,.58):
            ok,q,_,_,o,_=ray(s,f,u,-.92,z,"N");assert ok and o==sl,(i,u,o.name if o else None)
            assert abs((q-pt(f,u,-OUT,z)).dot(f[2]))<.003;probes+=1
        for v in (.25,.89):
            ok,q,_,_,o,_=ray(s,f,-.92,v,z,"W");assert ok and o==sl,(i,v,o.name if o else None)
            assert abs((q-pt(f,-OUT,v,z)).dot(f[1]))<.003;probes+=1
        if i<COUNT-1:
            for uu,vv,side in ((.22,-.92,"N"),(-.92,.33,"W")):
                ok,q,_,_,o,_=ray(s,f,uu,vv,z+PITCH/2,side)
                assert ok and o==su,(i,side,o.name if o else None);gaps+=1
    for z in (1.2,2.5,4.5,6.2,8.6,10.4):
        for u,v,side in ((1.65,-.92,"N"),(-.92,1.78,"W")):
            ok,q,_,_,o,_=ray(s,f,u,v,z,side)
            assert ok and o not in c.objects[:],(u,v,z,o.name if o else None)
            old+=1
    # New projection is within existing north eave; stays out of the west
    # north-road plaza's start y=222.14 and never changes the seven bollards.
    mi=bounds(sl);assert mi[1][1]<222.14 and mi[0][0]>-101.30
    return {"closed_meshes":2,"horizontal_wrap_louvers":COUNT,"new_slat_rays":probes,"gap_support_rays":gaps,"retained_outer_wall_rays":old,"actual_bounds":mi,"min_gap_height_model":PITCH-TH}
