"""Teaching Building 2 actual parking north inner strip; preserve seven adjacent buildings."""
import bpy,bmesh,math
from mathutils import Vector
from refine_teach2_parking import NAME as OLD,TOP as OLD_TOP
from refine_teach2_parking_edge_2027 import COL as EAST_COL
COL="教2东停车 · 实见北侧内带"
MARK="教2东停车北侧连续硬面"
NAME="教2东停车 · 北边连续浅灰面"
RING=((460.20,226.695),(504.90,226.695),(504.90,231.60),(460.20,231.60))
BASE=-.038
TOP=-.0145
def inside(x,y,p):
    return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(p,p[1:]+p[:1]))%2)
def area(p):return abs(sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))*.5)
def samples():
    for i in range(1,90):
        x=460.2+.50*i
        if x>=504.9:continue
        for j in range(1,10):
            y=226.7+.49*j
            if y<231.6:yield x,y
def ray(scene,g,x,y):
    h,p,n,i,o,m=scene.ray_cast(g,Vector((x,y,.5)),Vector((0,0,-1)),distance=1.)
    assert h,(x,y);return o,p.z
def build(scene,layers):
    assert not bpy.data.collections.get(COL) and bpy.data.collections.get(EAST_COL)
    old=scene.objects[OLD];assert old and old.data.materials
    ids={o.get("档案编号") for o in scene.objects};assert set(f'B{i:03}' for i in range(96,104))<=ids
    blockers=[p for r in layers['buildings']+layers['road_surfaces'] for p in r['polygon']]
    g=bpy.context.evaluated_depsgraph_get();n=0
    for x,y in samples():
        assert any(inside(x,y,p) for p in layers['campus']) and not any(inside(x,y,p) for p in blockers),(x,y)
        o,z=ray(scene,g,x,y);assert o.name=='OSM 校园地表' and abs(z+.02)<.001,(x,y,o.name,z)
        n+=1
    assert n>700
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]="2026-09-30教二楼东停车现场：https://www.cugb.edu.cn/xynews/52393.jhtml；当前与49999原生19多瓦片北带硬地，保留北屋。"
    c["范围"]="原停车面正北内带，x460.2–504.9/y226.695–231.60；距北屋至少约4.4m，不改屋/道路及东南铺面；非停车线、车辆或围界。"
    c["原裸地探针"]=n
    vs=[(x,y,z) for z in (BASE,TOP) for x,y in RING];fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    d=bpy.data.meshes.new(NAME);d.from_pydata(vs,[],fs);d.update();d.materials.append(old.data.materials[0])
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(NAME,d);c.objects.link(o);o[MARK]=True
    bpy.context.view_layer.update();return c
apply_teach2_parking_north_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==1
    o=c.objects[NAME];old=scene.objects[OLD];assert o.get(MARK) and o.data.materials[0]==old.data.materials[0]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume();bm.free()
    g=bpy.context.evaluated_depsgraph_get();n=0
    for x,y in samples():
        q,z=ray(scene,g,x,y);assert q==o and abs(z-TOP)<.0002,(x,y,q.name,z);n+=1
    assert n==c['原裸地探针']
    seams=0;clear=0
    for x in (462,470,480,490,500,504):
        for y,exp in ((226.66,old),(226.706,o),(226.76,o)):
            q,z=ray(scene,g,x,y);assert q==exp,(x,y,q.name,z);seams+=1
        for y in (231.66,232.2,233.0):
            q,z=ray(scene,g,x,y);assert q!=o,(x,y,q.name,z);clear+=1
    for x,y in ((459.9,228.0),(505.2,228.0),(504.0,235.0),(461,235.0)):
        q,z=ray(scene,g,x,y);assert q!=o;clear+=1
    ids={v.get('档案编号') for v in scene.objects};assert set(f'B{i:03}' for i in range(96,104))<=ids
    return {'new_closed_meshes':1,'area_m2':round(area(RING),2),'volume_m3':round(vol,3),'native_paving_probes':n,'old_new_seams':seams,'original_clear_controls':clear,'seven_low_building_records_preserved':7,'fence_added':False}
check_teach2_parking_north_2027=check
