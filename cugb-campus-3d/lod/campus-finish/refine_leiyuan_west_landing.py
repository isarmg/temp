"""Small independently visible continuation of the Leiyuan yellow-pavilion northern landing."""
import bpy,bmesh,hashlib,struct,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import polygon_solid,mat
from refine_leiyuan_pavilion import FLOOR as OLD
COL='磊园 · 黄廊北端西向石径接续'
FLOOR='磊园黄廊北端 · 西向石砖接续'
CURBS='磊园黄廊北端 · 两侧细浅石收边'
GROUND='冬日广场'
SOURCE='校方116/63820835 l,117/63820836 r,l；Esri Wayback 41468,49999,12718 z19；航片可辨范围内保守拟配，不补隐蔽园径'
Z=.065
# The complete model contains a merged natural tree at (60.409,97.822).
# The old west edge is partly obstructed. Bend south around the tree and
# join the south-facing exposed edge of the original northern landing.
EDGE=((60.30,97.06),(62.85,97.38))
def seam(x):return (x,97.06+(x-60.30)*.32/2.55)
SOUTH=[(55.95,96.75),(56.8,96.50),(57.8,96.10),(58.8,95.85),(59.8,95.60),(61.05,95.58),(62.25,95.62),seam(62.25)]
NORTH=[(55.80,98.55),(56.8,98.40),(57.8,98.00),(58.8,97.65),(59.6,97.22),(60.2,96.95),seam(60.75)]
POLY=SOUTH+NORTH[::-1]
def distance_seg(a,b,p):
    a=Vector(a);b=Vector(b);p=Vector(p);v=b-a;t=max(0,min(1,(p-a).dot(v)/v.length_squared))
    return (p-(a+v*t)).length
def inside_clearance(p):return min(distance_seg(a,b,p) for a,b in zip(POLY,POLY[1:]+POLY[:1]))
def curb_strip(row,sign):
    row=[Vector(p) for p in row]
    row[0]+=(row[1]-row[0]).normalized()*.12
    row[-1]+=(row[-2]-row[-1]).normalized()*.12
    inner=[]
    for i,p in enumerate(row):
        a=(row[min(i+1,len(row)-1)]-row[max(0,i-1)]).normalized()
        n=Vector((-a.y,a.x))*sign
        inner.append(tuple(p+n*.085))
    return [tuple(p) for p in row]+inner[::-1]
def signature(o):
    h=hashlib.sha256()
    for row in o.matrix_world:h.update(struct.pack('4d',*row))
    for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
    for p in o.data.polygons:
        h.update(struct.pack('I',len(p.vertices)));h.update(struct.pack('I'*len(p.vertices),*p.vertices))
    return h.hexdigest()
def bv(o):
    return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def zhit(b,x,y):
    return b.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),.8)[0]
def inside(p,poly):
    x,y=p;flag=False
    for (ax,ay),(bx,by) in zip(poly,poly[1:]+poly[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:flag=not flag
    return flag
def apply(scene):
    assert COL not in bpy.data.collections
    floor=scene.objects[OLD];ground=scene.objects[GROUND]
    oldhash=signature(floor);groundhash=signature(ground)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE
    c['old_floor_sha256']=oldhash;c['underlying_green_sha256']=groundhash
    paving=floor.data.materials[0]
    f=polygon_solid(c,FLOOR,POLY,lambda x,y:Z,-.025,paving)
    curbmat=mat('磊园黄廊北端 · 淡灰石材收边',(.57,.56,.51))
    # Narrow edging on both long sides; stop short of seam and uncertain western
    # continuation. Two separate closed strip meshes, not individual tile fragments.
    for label,row,which in (('南',SOUTH,1),('北',NORTH,-1)):
        polygon_solid(c,CURBS+' · '+label,curb_strip(row,which),lambda x,y:Z+.014,Z,curbmat)
    for o in c.objects:o['依据']=SOURCE
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL]
    assert {o.name for o in c.objects}=={FLOOR,CURBS+' · 南',CURBS+' · 北'}
    old=scene.objects[OLD];ground=scene.objects[GROUND]
    assert signature(old)==c['old_floor_sha256'] and signature(ground)==c['underlying_green_sha256']
    floor=c.objects[FLOOR];assert floor.data.materials[0]==old.data.materials[0]
    for o in c.objects:
        assert o.type=='MESH'
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    nb,ob,gb=bv(floor),bv(old),bv(ground)
    probes=0
    # Shared segment lies exactly on the original southern exposed edge.
    # The old endpoints remain unchanged; new endpoints can be interior to that edge.
    for x,y in EDGE:
        assert min((old.matrix_world@v.co-Vector((x,y,Z))).length for v in old.data.vertices)<1e-5
    for x,y in (SOUTH[-1],NORTH[-1]):
        assert distance_seg(*EDGE,(x,y))<1e-6
        assert min((floor.matrix_world@v.co-Vector((x,y,Z))).length for v in floor.data.vertices)<1e-5
    for i in range(13):
        t=(i+.5)/13;x=60.75+1.50*t;y=seam(x)[1]
        for shift,b in ((-.025,nb),(.025,ob)):
            p=zhit(b,x,y+shift);assert p and abs(p.z-Z)<1e-5;probes+=1
        assert not zhit(nb,x,y+.025) and not zhit(ob,x,y-.025);probes+=2
    d=bpy.context.evaluated_depsgraph_get()
    natural=scene.objects.get('自然分枝树干')
    assert natural is not None,'must include complete natural trunk mesh, not only individual tree objects'
    tb=bv(natural)
    # Check every covered 12 cm grid point against low merged trunk geometry,
    # not just isolated trees. Fully clear passable interior also has scene rays.
    for i in range(56):
        x=55.8+i*.12
        for j in range(26):
            y=95.58+j*.12
            if not inside((x,y),POLY):continue
            n=zhit(nb,x,y)
            if n is None:continue
            assert abs(n.z-Z)<1e-5 and zhit(ob,x,y) is None
            g=zhit(gb,x,y);assert g and -.025<g.z<Z
            hit=tb.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.64)[0]
            assert hit is None,(x,y,hit)
            if inside_clearance((x,y))>.15:
                hit,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,1.7)),Vector((0,0,-1)),distance=1.69)
                assert hit and o.name==FLOOR,(x,y,o.name if hit else None)
            probes+=1
    for o in c.objects:
        if o==floor:continue
        cb=bv(o)
        coords=[v.co for v in o.data.vertices if abs(v.co.z-(Z+.014))<1e-5]
        for p,q in zip(coords[:5],coords[1:6]):
            point=(p+q)/2
            if zhit(cb,point.x,point.y) is None:continue
            assert zhit(nb,point.x,point.y) is not None;probes+=1
    clearance=99
    for o in scene.objects:
        if o.name.startswith('树干') and 52<o.location.x<64 and 93<o.location.y<103:
            x,y=o.location.x,o.location.y
            assert not inside((x,y),POLY)
            for a,b in zip(POLY,POLY[1:]+POLY[:1]):
                a=Vector(a);b=Vector(b);v=Vector((x,y));t=max(0,min(1,(v-a).dot(b-a)/(b-a).length_squared))
                dist=(v-(a+(b-a)*t)).length
                clearance=min(clearance,dist)
            assert clearance>.35
    for x,y in ((54.9,98),(57.8,95.9),(58.9,99.9),(61,99.7),(57,92),(60.409,97.822)):
        assert not zhit(nb,x,y);probes+=1
    return {'editable_meshes':3,'physical_probes':probes,'length_m':6.45,'nominal_narrow_clear_width_m':1.19,'tree_center_clearance_m':round(clearance,3)}
