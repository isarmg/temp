"""Two later imagery phases confirm more of the east parking hardscape, not the fence."""
import bpy,bmesh,hashlib
from mathutils import Vector
from refine_teach2_parking import NAME as OLD, RING as OLD_RING, parking_ring_contains
COL='教2东停车 · 东南可辨连续铺面 2027'
NAME='教2东停车 · 东缘及南接灰铺带'
RING=((503.70,194.76),(504.0,184.50),(510.0,184.50),(509.65,224.40),(507.05,224.40),(507.79,197.57))
TOP=-.0145;BOTTOM=-.038


def inside(x,y,r=RING):
    c=False
    for a,b in zip(r,r[1:]+r[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c


def area(r):return .5*abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(r,r[1:]+r[:1])))


def sig(o):
    return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()


def samples():
    for i in range(29):
        x=503.8+i*.22
        for j in range(181):
            y=184.7+j*.22
            if inside(x,y) and not parking_ring_contains(x,y):yield x,y


def ray(scene,dg,x,y):
    ok,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.60)),Vector((0,0,-1)),distance=.90)
    return o,p.z if ok else None


def apply_teach2_parking_edge_2027(scene,layers):
    old=scene.objects[OLD];assert not bpy.data.collections.get(COL);dg=bpy.context.evaluated_depsgraph_get();n=0
    for x,y in samples():
        assert inside(x,y,tuple(map(tuple,layers['campus'][0])))
        o,z=ray(scene,dg,x,y);assert o and o.name=='OSM 校园地表' and abs(z+.02)<.001,(x,y,o.name if o else None,z);n+=1
    assert n>2000
    verts=[(x,y,z) for z in (BOTTOM,TOP) for x,y in RING];nring=len(RING);faces=[tuple(range(nring-1,-1,-1)),tuple(range(nring,2*nring)),*((i,(i+1)%nring,(i+1)%nring+nring,i+nring) for i in range(nring))]
    me=bpy.data.meshes.new(NAME);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();me.materials.append(old.data.materials[0])
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o);c['原铺面签名']=sig(old);c['施工前原地表点']=n;c['来源']='校方2026-09-30教二东停车现场；Esri z19/198502/431585 current与49999；41468旧屋面仅作历史对照。';c['范围']='证据保守东南内带，不新增栏/车/标线、未证停车西侧或北屋区；旧底图及七旧低屋保留。';return c


def check_teach2_parking_edge_2027(scene,layers):
    c=bpy.data.collections[COL];o=c.objects[NAME];old=scene.objects[OLD];assert len(c.objects)==1 and sig(old)==c['原铺面签名'] and o.data.materials[0]==old.data.materials[0]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free();dg=bpy.context.evaluated_depsgraph_get();n=0;outer=0;seam=0
    for x,y in samples():
        h,z=ray(scene,dg,x,y);assert h==o and abs(z-TOP)<.0002,(x,y,h.name if h else None,z);n+=1
    for y in (198,202,206,210,214,218,222,224):
        x=507.9+(507.2-507.9)*(y-197.5)/(224.6-197.5)
        for dx in (-.15,-.03,.04,.15):
            h,z=ray(scene,dg,x+dx,y);assert h in (old,o),(x,y,dx,h.name if h else None);seam+=1
        h,z=ray(scene,dg,510.35,y);assert h!=o;outer+=1
    for x in (504.2,506,508,509.5):
        h,z=ray(scene,dg,x,184.15);assert h!=o;outer+=1
    ids={v.get('档案编号') for v in scene.objects};assert set(f'B{i:03}' for i in range(96,104))<=ids
    return {'new_closed_meshes':1,'added_footprint_with_seam_m2':round(area(RING),2),'actual_new_surface_probes':n,'old_new_seam_probes':seam,'outside_controls':outer,'seven_retained_low_records':7,'original_parking_unchanged':True,'fence_added':False}
