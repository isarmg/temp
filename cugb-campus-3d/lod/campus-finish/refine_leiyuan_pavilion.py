"""Central Leiyuan photographed yellow shade pavilion and paved walk, bounded to evidence."""
import math
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches
from leiyuan_north_walk import polygon_solid,mat,paving
COL='磊园 · 中部黄色休憩廊及局部石步道'
FLOOR='磊园中部 · 连续可编辑石铺步道及廊基'
POST='磊园中部 · 银灰圆柱和柱脚'
FRAME='磊园中部 · 四跨独立弧形梁'
ROOF='磊园中部 · 四跨黄色遮阳片'
SEAT='磊园中部 · 廊下暖黄色座条'
SUPPORT='磊园中部 · 座椅银灰底架'
BANK='磊园中部 · 步道外浅石坐凳'
SOURCE='校方116/6664802 l；117/6664801 r,b；118/6664800 b；四版Esri z19航影；视觉估配，非测量'
Y0=85.5;SPAN=2.65;X0=63.25;X1=65.72;Z=.065
# Footage reveals a curving walkway beyond the lawn and a paved pad under the canopies.
# Do not invent a connection to the northern path; end the separately supported patch.
POLY=[(64.55,74.0),(66.65,74.0),(67.31,78.0),(67.50,83.3),(67.37,89.4),(67.03,94.0),(66.43,97.35),(65.30,98.90),(63.15,99.30),(60.5,98.92),(60.30,97.06),(62.85,97.38),(62.65,96.45),(62.65,85.10),(65.30,85.10),(65.32,82.5),(65.21,78.3),(64.58,77.45),(63.55,77.35),(63.55,75.50),(64.72,75.45)]

def shade(n,c):
    return mat('磊园中部 · '+n,c)
def roofz(t): return 3.13-.47*t**1.65

def box(batch,n,m,x0,x1,y0,y1,z0,z1):
    batch.surf(n,m,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def plate(batch,n,m,a,b,xlo,xhi,zlo,zhi):
    # Cross-section is physically curved by a series of independent slats.
    batch.surf(n,m,[(x,y,z) for x,y,z in ((xlo,a,zlo-.025),(xhi,a,zlo-.025),(xhi,b,zhi-.025),(xlo,b,zhi-.025),(xlo,a,zlo),(xhi,a,zlo),(xhi,b,zhi),(xlo,b,zhi))],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE
    # One closed floor, not an image rectangle; stone shader uses world position.
    floor=paving();floor.name='磊园中部 · 实景浅灰错缝花岗石'
    polygon_solid(c,FLOOR,POLY,lambda x,y:Z,-.025,floor)
    b=Batches(c);silver=shade('银灰色钢管',(.63,.65,.64));yellow=shade('暖黄色遮阳片',(.91,.64,.055));wood=shade('暖黄色长椅',(.68,.45,.13));stone=shade('浅灰石凳',(.64,.61,.53))
    # Each bay has a high edge curving downward to a lower gutter; posts at bay
    # interfaces share the frame. Roof slats are separated by openings.
    for k in range(5):
        y=Y0+k*SPAN
        for x in (X0,X1):
            top=3.19 if k<4 else 2.66
            b.tube(POST,silver,(x,y,Z),(x,y,top),.052,.052,12)
            box(b,POST,silver,x-.095,x+.095,y-.095,y+.095,Z,Z+.025)
    for k in range(4):
        y=Y0+k*SPAN
        # Curved metal side beams, two end cross rails and fourteen actual panels.
        for x in (X0,X1):
            for j in range(12):
                t0,t1=j/12,(j+1)/12
                b.tube(FRAME,silver,(x,y+t0*SPAN,roofz(t0)),(x,y+t1*SPAN,roofz(t1)),.037,.037,8)
        for t in (0.,1.):
            b.tube(FRAME,silver,(X0,y+SPAN*t,roofz(t)),(X1,y+SPAN*t,roofz(t)),.044,.044,10)
        for j in range(14):
            t0=(j+.13)/14;t1=(j+.87)/14
            plate(b,ROOF,yellow,y+t0*SPAN,y+t1*SPAN,X0-.09,X1+.09,roofz(t0)-.056,roofz(t1)-.056)
        # Two photographed low continuous seat rows at the sides; central path
        # remains foot-accessible between opposing benches.
        for x in (X0+.25,X1-.25):
            for j in range(3):
                a=x-.21+j*.145
                box(b,SEAT,wood,a,a+.125,y+.14,y+SPAN-.14,.47,.51)
            for yy in (y+.27,y+SPAN-.27):
                for xx in (x-.15,x+.15):
                    b.tube(SUPPORT,silver,(xx,yy,Z),(xx,yy,.47),.025,.025,8)
                b.tube(SUPPORT,silver,(x-.20,yy,.455),(x+.20,yy,.455),.025,.025,8)
    # 117/r shows a pale solid stone seat beside the walk, not in the clear lane.
    box(b,BANK,stone,63.78,64.32,75.7,77.1,.47,.59)
    for y in (75.78,76.84):box(b,BANK,stone,63.83,64.27,y,y+.16,Z,.47)
    b.flush()
    for o in c.objects:o['依据']=SOURCE
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    c=bpy.data.collections[COL]; assert {o.name for o in c.objects}=={FLOOR,POST,FRAME,ROOF,SEAT,SUPPORT,BANK}
    for o in c.objects:
        assert o.type=='MESH' and len(o.data.vertices)>0
        bm=bmesh.new();bm.from_mesh(o.data); assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    d=bpy.context.evaluated_depsgraph_get(); floor=c.objects[FLOOR];f_bvh=BVHTree.FromObject(floor,d)
    def floorhit(x,y):
        hit=f_bvh.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.4)
        return hit[0] is not None and abs(hit[0].z-Z)<1e-5
    n=0
    for y in (74.2,75.3,77.2,79.5,81.4,83.0,84.6,85.6,88.,91.,94.8,96.5,97.6):
        for x in ((65.6,66.0,66.5) if y>77.3 and y<97.0 else (65.45,65.7)):
            assert floorhit(x,y),(x,y);n+=1
    # All ten post feet supported by floor; no intrusion into old trunks.
    for k in range(5):
        y=Y0+k*SPAN
        for x in (X0,X1):
            assert floorhit(x,y)
            hit,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,.29)),Vector((0,0,-1)),distance=.30)
            assert hit and o.name==POST,(x,y,o);n+=1
            for ob in scene.objects:
                if ob.name.startswith('树干') and 38<ob.location.x<85 and 50<ob.location.y<110:
                    assert math.hypot(ob.location.x-x,ob.location.y-y)>.6
    for x in (63.91,64.13):
        for y in (75.86,76.92):
            assert floorhit(x,y),(x,y);n+=1
    # Four roof bays with real gaps, central seat passage open at chest height.
    roof=BVHTree.FromObject(c.objects[ROOF],d)
    for k in range(4):
        y=Y0+k*SPAN
        for j in range(14):
            yy=y+(j+.5)/14*SPAN; hit=roof.ray_cast(Vector(((X0+X1)/2,yy,4)),Vector((0,0,-1)),3)
            assert hit[0] is not None;assert abs(hit[0].z-(roofz((j+.5)/14)-.056))<.03;n+=1
            yy=y+(j+.98)/14*SPAN;assert roof.ray_cast(Vector(((X0+X1)/2,yy,4)),Vector((0,0,-1)),3)[0] is None;n+=1
        for xx in (X0+.55,(X0+X1)/2,X1-.55):
            yy=y+SPAN*.5
            hit,p,_,_,o,_=scene.ray_cast(d,Vector((xx,yy,1.7)),Vector((0,0,-1)),distance=1.68)
            assert hit and o.name==FLOOR,(xx,yy,o);n+=1
    for x,y in ((57,92),(68.5,90),(70,95),(62,74),(64,102),(40,110),(37,80)):
        assert not floorhit(x,y);n+=1
    return {'editable_meshes':len(c.objects),'roof_bays':4,'physical_probes':n,'span_m':SPAN,'clear_internal_width_m':round(X1-X0-.95,2)}
