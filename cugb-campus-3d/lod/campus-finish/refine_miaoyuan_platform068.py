"""Miaoyuan 068: measured-appearance stone patio, seat and visible rill only."""
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_miaoyuan_platform067 import mat, solid_batch, ccw

COL = '淼园 · 068异形石坪与石座'
PAVE = '淼园068 · 连续浅灰石坪'
BENCH = '淼园068 · 弧折灰石座基'
CAP = '淼园068 · 弧折暖棕座面'
BED = '淼园068 · 可见深色水槽底'
CURBS = '淼园068 · 两侧深灰水槽边沿'
STATION = (401.12788294,228.13365822)
# Marker affine residual up to ~6 m. Minimum practical clearance from the
# already-synthetic row of park trees; no old tree transform is changed.
SHIFT = (3.0,4.5)
SCALE = .88  # 1.45 m eye height relative to 1.65 m projection trial
A = math.radians(-34.49)
Z = .082
# Ground contact outline traced in cardinal cube face orthorectification,
# with the visible open path entrance retained at the front-left indentation.
OUTLINE = [(-7.3,-2.4),(-7.4,0),(-6.8,1.4),(-4,2.0),(-3.1,3.1),(-2.3,4.4),
           (0,4.7),(2.3,4.6),(4.2,5.2),(5.7,4.2),(6.6,1.8),(7,0),(6.2,-2.2),
           (4.2,-3.4),(2,-4.4),(-.3,-5.5),(-3,-5.8),(-4.9,-5.1),(-6.4,-3.5)]
# Clockwise perimeter edge sequence: outward is left. Visible dark trough
# curves along the rear-right side; the bench occupies the next arc.
CHANNEL = OUTLINE[8:15]
SEAT = OUTLINE[14:]+[OUTLINE[0]]

def world(p):
    x,y = p
    c,s = math.cos(A),math.sin(A)
    return (STATION[0]+SHIFT[0]+SCALE*(c*x-s*y),STATION[1]+SHIFT[1]+SCALE*(s*x+c*y))

def offset(points,distance):
    """Mitered left offset, in world units; acute corners are clipped."""
    pts=[Vector(v) for v in points]
    normals=[]
    for a,b in zip(pts,pts[1:]):
        v=(b-a).normalized(); normals.append(Vector((-v.y,v.x)))
    out=[]
    for i,p in enumerate(pts):
        if i==0:n=normals[0];f=1
        elif i==len(pts)-1:n=normals[-1];f=1
        else:
            n=(normals[i-1]+normals[i]).normalized()
            f=min(1.5,1/max(.25,n.dot(normals[i])))
        out.append(tuple(p+n*distance*f))
    return out

def band(points,lo,hi):
    p=[world(v) for v in points]
    return ccw(offset(p,lo)+offset(p,hi)[::-1])

def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                               [tuple(p.vertices) for p in o.data.polygons])

def apply_miaoyuan_platform068(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get('花园 · 原边界草皮') and scene.objects.get('淼园067 · 连续石板平台')
    c=bpy.data.collections.new(COL); scene.collection.children.link(c)
    c['定位']='校方068四面，编号6664850，七锚仿射至模型XY；名义眼高1.45m，实物非测绘。'
    c['估位平移']=SHIFT
    c['边界']='可见独立台面、一段弧折座、深色水槽局部；不指定水深、流向、园中连续系统。原树和道路不移动。'
    solid_batch(c,PAVE,[ccw([world(p) for p in OUTLINE])],.012,Z,mat('淼园068 · 石纹浅灰板',(.51,.50,.46),True))
    solid_batch(c,BENCH,[band(SEAT,.005,.43)],.02,Z+.34,mat('淼园068 · 灰石凳墙',(.34,.34,.325)))
    solid_batch(c,CAP,[band(SEAT,-.014,.448)],Z+.34,Z+.384,mat('淼园068 · 褐木座板',(.40,.17,.072)))
    # Bed at lawn grade, side stone coping raised above it. No invented water surface.
    solid_batch(c,BED,[band(CHANNEL,.0,.57)],.021,.041,mat('淼园068 · 水槽黑石内衬',(.035,.038,.042)))
    solid_batch(c,CURBS,[band(CHANNEL,0,.075),band(CHANNEL,.49,.57)],.041,.12,mat('淼园068 · 深灰石压边',(.13,.135,.14)))
    return c

def _mesh_check(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges),(o.name,'unclosed edge')
    assert bm.calc_volume(signed=True)>0,(o.name,'nonpositive volume')
    bm.free()

def check_miaoyuan_platform068(scene,layers=None):
    c=bpy.data.collections[COL]; assert len(c.objects)==5
    bpy.context.view_layer.update()
    for o in c.objects:_mesh_check(o)
    p=bvh(c.objects[PAVE]); w=bvh(c.objects[CAP]); b=bvh(c.objects[BED]); cur=bvh(c.objects[CURBS]);g=bvh(scene.objects['花园 · 原边界草皮'])
    def probe(tree,x,y,h=.95):return tree.ray_cast(Vector((x,y,h)),Vector((0,0,-1)),h+.1)[0]
    count=0
    for x in range(-4,5):
        for y in range(-2,3):
            q=world((x,y)); h=probe(p,*q)
            if h is not None:
                assert abs(h.z-Z)<1e-5 and probe(g,*q) is not None
                count+=1
    assert count>=35,count
    for points,tree,dist,top in [(SEAT,w,.21,Z+.384),(CHANNEL,b,.29,.041),(CHANNEL,cur,.53,.12)]:
        center=offset([world(v) for v in points],dist)
        for a,d in zip(center,center[1:]):
            xy=tuple((x+y)/2 for x,y in zip(a,d));h=probe(tree,*xy)
            assert h is not None and abs(h.z-top)<1e-5,(points,xy,h)
    near=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('树干 ') or o.hide_render:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
        if max(x)<390 or min(x)>415 or max(y)<224 or min(y)>242:continue
        near.append(o.name)
        t=bvh(o)
        # Mesh intersection plus a downward test within each existing trunk footprint.
        for q in (p,w,b,cur):assert not q.overlap(t),('tree conflict',o.name)
        for q in (p,w,b,cur):assert probe(q,(min(x)+max(x))/2,(min(y)+max(y))/2) is None,('tree footprint',o.name)
    assert near
    poly=[world(v) for v in OUTLINE]
    area=abs(sum(x*v-u*y for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))/2
    return {'editable_meshes':5,'stone_patios':1,'seat_spans':1,'partial_rill':1,'area_m2_approx':round(area,1),'support_probes':count,'existing_trunks_checked':len(near)}
