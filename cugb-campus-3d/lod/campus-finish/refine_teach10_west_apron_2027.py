"""Continuous evidence-backed approach to the west entrance of B033."""
import bpy,bmesh,hashlib
from mathutils import Vector
from refine_teach10 import face
COL='B033 · 教10西门 · 连续砖铺通道 2027'
NAME='教10西门 · 门前至道路浅灰砖铺通道'
OLD='教10西 · 门前短铺地'
ROAD='residential · w437731458'
RING=((9.4,2.02),(14.1,2.02),(14.1,24.10),(9.4,21.35))
TOP=.0365;BOTTOM=-.028

def sig(o):
    return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def ray(scene,dg,f,u,d):
    ok,p,_,_,o,_=scene.ray_cast(dg,f.p(u,d,.35),Vector((0,0,-1)),distance=.7)
    return o,p.z if ok else None

def end(u):return 21.35+(24.10-21.35)*(u-9.4)/4.7

def samples():
    for i in range(1,10):
        u=9.4+i*.47
        for j in range(1,44):yield u,2.10+j*(end(u)-2.35)/44

def apply_teach10_west_apron_2027(scene,layers):
    f=face(layers);old=scene.objects[OLD];road=scene.objects[ROAD];assert not bpy.data.collections.get(COL)
    dg=bpy.context.evaluated_depsgraph_get();n=0
    for u,d in samples():
        o,z=ray(scene,dg,f,u,d);assert o and o.name=='OSM 校园地表' and abs(z+.02)<.001,(u,d,o.name if o else None,z);n+=1
    for u in (9.55,10,11,12,13,14):
        o,z=ray(scene,dg,f,u,end(u)+.1);assert o==road and abs(z-.05124)<.001,(u,o.name if o else None,z)
    verts=[tuple(f.p(u,d,z)) for z in (BOTTOM,TOP) for u,d in RING];faces=[(3,2,1,0),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))]
    me=bpy.data.meshes.new(NAME);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    me.materials.append(old.data.materials[0]);c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o)
    c['原短铺地签名']=sig(old);c['原道路签名']=sig(road);c['施工前裸地采样']=n;c['公开全景']='035/6664883 b；036/6664882 r；038 f';c['真实范围']='仅恢复门与现有道路之间连续通道的保守内带4.7m宽，照片可见，不声称完整前坪测绘。保留花池、树、旧门槛和道路。'
    return c

def check_teach10_west_apron_2027(scene,layers):
    f=face(layers);c=bpy.data.collections[COL];old=scene.objects[OLD];road=scene.objects[ROAD];o=c.objects[NAME];assert len(c.objects)==1 and sig(old)==c['原短铺地签名'] and sig(road)==c['原道路签名'] and o.data.materials[0]==old.data.materials[0]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free();dg=bpy.context.evaluated_depsgraph_get();n=0;seam=0;outside=0
    for u,d in samples():
        h,z=ray(scene,dg,f,u,d);assert h==o and abs(z-TOP)<.0002,(u,d,h.name if h else None,z);n+=1
    for u in (9.55,10,11,12,13,14):
        for d in (1.90,2.04,2.15,end(u)-.15,end(u)+.10):
            h,z=ray(scene,dg,f,u,d);assert h in (old,road,o),(u,d,h.name if h else None,z);seam+=1
        for d in (5,10,15,20):
            for v in (8.95,14.55):
                h,z=ray(scene,dg,f,v,d);assert h!=o;outside+=1
    return {'closed_meshes':1,'continuous_path_width_m':4.7,'new_footprint_m2':round(4.7*((21.35+24.1)/2-2.02),2),'actual_ground_points':n,'old_new_seam_probes':seam,'outside_controls':outside,'old_portal_and_road_unchanged':True}
