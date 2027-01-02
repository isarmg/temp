"""Verified north continuation of existing east basketball stepped seating."""
import bpy,bmesh
from mathutils import Vector
from refine_east_basket_east_seats_2027 import edge,ray,sig,SECTION,OFFSET,BASE,NAME as PRIOR

COL='东场北篮球 · 实见北排连续灰座阶 2027'
NAME='东场北篮球 · 东边座阶向北实证连续段'
Y0,Y1=75.,94.
PTS=((.10,.23),(.22,.23),(.43,.50),(.68,.50),(.91,.72),(1.04,.72))

def samples():
    for i in range(1,39):
        y=Y0+(Y1-Y0)*i/39
        for d,z in PTS:yield y,d,z
def build(scene,layers):
    old=scene.objects[PRIOR];base=scene.objects[BASE];assert not bpy.data.collections.get(COL);dg=bpy.context.evaluated_depsgraph_get();n=0
    for y,d,z in samples():
        o,h=ray(scene,dg,layers,y,d);assert o and o.name=='OSM 校园地表' and abs(h+.02)<.001,(y,d,o.name if o else None,h);n+=1
    for y in (76,80,84,88,92):
        o,z=ray(scene,dg,layers,y,-.35);assert o==base and abs(z-.15)<.001
    # Existing north cap remains intact; all its eight geometric section vertices coincide with the new south cap.
    original=[old.matrix_world@v.co for v in old.data.vertices]
    for d,z in SECTION:
        p=Vector((edge(layers,Y0)+OFFSET+d,Y0,z))
        assert any((p-q).length<.00012 for q in original),(d,z)
    v=[(edge(layers,y)+OFFSET+d,y,z) for y in (Y0,Y1) for d,z in SECTION];k=len(SECTION)
    f=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k)),*((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))]
    me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    for m in old.data.materials:me.materials.append(m)
    for p in me.polygons:
        if p.center.z<.12:p.material_index=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o);c['原状态签名']=str((sig(old),sig(base)));c['原地表探针']=n
    c['证据范围']='2023校方篮球场10221976/l完整东缘灰阶；2025旧南段同物、当前与49999航片边缘，保守只续75—94；北端小屋及围栏不做。'
    bpy.context.view_layer.update();return c
def check(scene,layers):
    c=bpy.data.collections[COL];o=c.objects[NAME];old=scene.objects[PRIOR];base=scene.objects[BASE];assert len(c.objects)==1 and c['原状态签名']==str((sig(old),sig(base)));bm=bmesh.new();bm.from_mesh(o.data);v=bm.calc_volume(signed=True);assert all(e.is_manifold for e in bm.edges) and v>0;bm.free()
    dg=bpy.context.evaluated_depsgraph_get();n=outside=seam=0
    for y,d,z in samples():
        h,p=ray(scene,dg,layers,y,d);assert h==o and abs(p-z)<.0002,(y,d,h.name if h else None,p);n+=1
    for y in (76,79,82,85,88,91,93):
        for d in (-.35,-.65):
            h,p=ray(scene,dg,layers,y,d);assert h==base and abs(p-.15)<.001;outside+=1
        h,p=ray(scene,dg,layers,y,1.36);assert h not in (o,old);outside+=1
    for d,z in PTS:
        a,za=ray(scene,dg,layers,Y0-.012,d);b,zb=ray(scene,dg,layers,Y0+.012,d);assert a==old and b==o and abs(za-z)<.0002 and abs(zb-z)<.0002;seam+=1
    for d,z in PTS:
        h,p=ray(scene,dg,layers,Y1+.30,d);assert h not in (o,old);outside+=1
    return {'new_closed_meshes':1,'observed_continuation_m':19.,'total_with_original_m':37.,'width_m':1.12,'actual_step_surface_probes':n,'seam_height_controls':seam,'court_and_outside_controls':outside,'volume_m3':round(v,3),'original_court_and_south_seat_unchanged':True,'fence_added':False}
apply_east_basket_north_seats_2027=build
check_east_basket_north_seats_2027=check
