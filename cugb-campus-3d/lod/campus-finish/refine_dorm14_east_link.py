"""Close the real grey stone corridor gap between two previously built links."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='学14东侧 · 连续灰石通道中段'
SLAB='学14东侧 · 23.2m连续石板'
TURF='学14东侧 · 旧沥青东缘实景窄草带'
SOUTH='学9／学15西侧 · 连续灰石步道与两个支口'
NORTH='096转角 · 灰板短接道基层'
VERGE='096转角 · 短道东侧有证据窄草带'
ROAD='residential · w544569993'
SOURCE='校方096/6664822 l 与114/6664804 b独立机位；Esri Wayback 49999 z19，x431577–431578、y198501–198503；模型原道边与航影视觉拟合，非测绘。'
Y0,Y1=198.3,221.5
# Match the existing measured-in-model construction edges, not a new path axis.
# North x40.155 is the rose module western_arc_edge(221.5).
C0=40.4885-.019147*(Y0-158.449)
SECTIONS=((Y0,C0-2.8,C0+2.8,.056),(201.,36.60,41.90,.061),
          (205.,36.00,41.20,.061),(210.,35.65,40.65,.061),
          (217.,35.50,40.155,.061),(220.,35.50,40.155,.061),
          (Y1,35.50,40.155,.0524))
def edges(y):
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return tuple(a[i]+t*(b[i]-a[i]) for i in (1,2,3))
    raise ValueError(y)

def solid(c,name,sections,m):
    # One welded closed native mesh: top and side quads share vertices;
    # texture is inherited from established path, no invented cut stone pieces.
    v=[];f=[]
    for y,l,r,z in sections:
        v.extend(((l,y,z),(r,y,z),(l,y,-.024),(r,y,-.024)))
    for i in range(len(sections)-1):
        a,b=4*i,4*i+4
        f.extend(((a,a+1,b+1,b),(a+2,b+2,b+3,a+3),
                  (a,a+2,b+2,b),(a+1,b+1,b+3,a+3)))
    f.extend(((0,2,3,1),(len(v)-4,len(v)-3,len(v)-1,len(v)-2)))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.data.materials.append(m)
    o['依据']=SOURCE;return o

# East greenery in both ground views and aerial, only where old asphalt edge
# extends past the newer evidence-bounded hard band. No new plants or curb
# claimed under tree cover. Start after existing east branch.
VERGE_SECTIONS=tuple((y,edges(y)[1],r,z) for y,r,z in (
    (201.,42.05,.081),(205.,42.15,.081),(210.,42.15,.081),
    (217.,42.15,.081),(220.,42.15,.081),(Y1,42.15,.081)))
def apply(scene):
    assert COL not in bpy.data.collections
    for key in (SOUTH,NORTH,VERGE,ROAD):assert scene.objects.get(key),key
    south=scene.objects[SOUTH];verge=scene.objects[VERGE]
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['依据']=SOURCE;c['限定说明']='仅填旧石道与096短道间中段；保持原路、支口、树和两端现有实体，绿带覆盖原通用沥青的局部多余边。'
    solid(c,SLAB,SECTIONS,south.data.materials[0])
    solid(c,TURF,VERGE_SECTIONS,verge.data.materials[0])
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL]
    assert {o.name for o in c.objects}=={SLAB,TURF}
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
    assert all(scene.objects.get(k) for k in (SOUTH,NORTH,VERGE,ROAD))
    d=bpy.context.evaluated_depsgraph_get();bv=BVHTree.FromObject(c.objects[SLAB],d)
    for y in (198.32,200.,204.,208.,211.,214.,219.,221.48):
        l,r,z=edges(y)
        for t in (.1,.5,.9):
            p,*_=bv.ray_cast(Vector((l+(r-l)*t,y,.45)),Vector((0,0,-1)),.6)
            assert p is not None and abs(p.z-z)<.0001
    return {'collection':COL,'editable_meshes':2,'continuity_gap_closed_m':round(Y1-Y0,1),'nominal_width_m':(round(min(r-l for y,l,r,z in SECTIONS),2),5.6),'existing_ends_and_road_preserved':True}
