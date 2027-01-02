"""North row N2 visible red wall continuation and limited dark facade divisions."""
import bpy,bmesh,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_ne_gate_low_rows import COL as ROWS,NORTH
from refine_ne_gate_parcel_strip import COL as PARCEL,OLD_WALK,cut
COL="东北门北排东段 · 实见红墙"
MARK="NE_N2北墙实景2027"
SOURCE="2019成府路站4/5/6/8，2021/2023校方快递小路照片；仅N2北面已证红墙区、四独立西端灰竖分隔，不推门窗、屋顶或未见轴。"
X0,X1=368.4,418.5
# Seam locations preserve native 32m parcel overlay exactly.
A,B=373.6,405.6
RIBS=(370.55,373.90,377.30,380.60);RW=.27
def low(x):return 341.2+.8*(x-368.3)/(435.45-368.3)
# Native OSM campus boundary is a flat cartographic color mark, not a
# physical wall/road. Source build_blender.flat_lines at z=.116, width1.6;
# scope crop retained by official15 and same immutable source/base.
REFERENCE="校区参考边界"
REFERENCE_HASH="f448413be248d11a42374e1e64efaec9404ab992a42a7c67bf61455f95374e82"
def reference_fingerprint(o):
    h=hashlib.sha256()
    for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
    for p in o.data.polygons:
        h.update(struct.pack('<II',len(p.vertices),p.material_index))
        h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
    return h.hexdigest()
def native_reference(o):
    return (o.name==REFERENCE and o.type=="MESH" and o.data.name=="校区参考边界 · 校界裁切"
            and tuple(c.name for c in o.users_collection)==("01 · 地台与校园边界",)
            and o.parent is None and not o.library and not o.data.library and not o.modifiers
            and o.display_type=="TEXTURED" and not o.hide_render and not o.hide_viewport and not o.hide_get() and o.visible_get()
            and tuple(tuple(r)for r in o.matrix_world)==((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))
            and len(o.data.materials)==1 and o.data.materials[0].name=="北向标识"
            and tuple(o.data.materials[0].diffuse_color)==(0.05448027700185776,0.11953842639923096,0.1441284716129303,1.0)
            and not o.keys() and not o.data.keys()
            and (len(o.data.vertices),len(o.data.edges),len(o.data.polygons))==(100,100,32)
            and all(abs(v.co.z-.116)<1e-7 for v in o.data.vertices)
            and reference_fingerprint(o)==REFERENCE_HASH)

def specs():
    out=[]
    for label,a,b in (("西续",X0,A-.001),("东续",B+.001,X1)):
        out.append((label+"灰脚",a,b,-.027,.71,-.019,.016,"foot"))
        out.append((label+"红墙",a,b,.711,3.620,-.019,.016,"red"))
    out.append(("连续上红带",X0,X1,3.621,3.94,-.019,.016,"red"))
    out.append(("实见深灰上边",X0,X1,3.941,4.060,-.019,.044,"rib"))
    for i,x in enumerate(RIBS):
        out.append((f"西端灰竖分隔{i+1}",x-RW/2,x+RW/2,.715,3.939,.0155,.044,"rib"))
    return out

def geom(spec):
    n,a,b,z0,z1,d0,d1,mat=spec
    p=[(a,low(a)+d0),(b,low(b)+d0),(b,low(b)+d1),(a,low(a)+d1)]
    return [(x,y,z)for z in (z0,z1)for x,y in p],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

def tree(o,dg):
    e=o.evaluated_get(dg)
    return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])

def actual_ray(scene,dg,x,z,start=.22):
    ok,p,_,_,o,_=scene.ray_cast(dg,Vector((x,low(x)+start,z)),Vector((0,-1,0)),distance=.5)
    assert ok,(x,z)
    return o,p

def mat_rib():
    name="东北门北2 · 实见深灰分隔"
    m=bpy.data.materials.get(name)
    if m is None:
        m=bpy.data.materials.new(name);m.diffuse_color=(.10,.122,.135,1);m.use_nodes=True
        p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=m.diffuse_color;p.inputs["Roughness"].default_value=.82
    return m

def apply(scene,layers):
    assert not bpy.data.collections.get(COL)
    base=bpy.data.collections[ROWS];station=bpy.data.collections[PARCEL]
    assert len(base.objects)==17 and len(station.objects)==84
    n2=base.objects["东北门内 · 北排 2 · 低墙"]
    foot=base.objects["东北门内 · 北排 2 · 基部"]
    assert tuple(NORTH[1][2])==(435.45,342.0) and tuple(NORTH[1][3])==(368.3,341.2)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["证据"]=SOURCE
    c["范围"]="保守红灰表现层，原N2墙/原快递墙片同位接续，红色非现场精确色样；四西端分隔为照片估配，不推材质结构功能。"
    mats={"red":bpy.data.materials["北侧驿站 · 报告中暗砖红抹灰"],"foot":bpy.data.materials["北侧驿站 · 暗蓝灰墙脚"],"rib":mat_rib()}
    for spec in specs():
        v,f=geom(spec);name="北二实景 · "+spec[0]
        m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();m.materials.append(mats[spec[-1]])
        o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=True;o["证据"]=SOURCE
    bpy.context.view_layer.update()
    return check(scene,layers)

def check(scene,layers):
    c=bpy.data.collections[COL];base=bpy.data.collections[ROWS]
    reference=scene.objects.get(REFERENCE)
    if reference is not None:assert native_reference(reference),('invalid native campus reference',reference.name)
    assert len(c.objects)==len(specs())
    n2=base.objects["东北门内 · 北排 2 · 低墙"];foot=base.objects["东北门内 · 北排 2 · 基部"]
    dg=bpy.context.evaluated_depsgraph_get();wt=tree(n2,dg);ft=tree(foot,dg)
    def surface(x,z,o):
        hit,p=actual_ray(scene,dg,x,z)
        assert hit==o,(x,z,hit.name,o.name)
        q,*_=(ft if z<.345 else wt).ray_cast(Vector((x,low(x)+.22,z)),Vector((0,-1,0)),.5)
        assert q and abs(q.y-low(x))<.0003,(x,z,q)
    probes=legacy=clear=neg=0;ts={}
    for spec in specs():
        label,a,b,z0,z1,d0,d1,mat=spec;o=c.objects["北二实景 · "+label]
        assert o.get(MARK) and not o.hide_render and not o.hide_viewport and o.visible_get()
        v,f=geom(spec)
        assert len(o.data.vertices)==8 and len(o.data.polygons)==6
        assert all((o.matrix_world@p.co-Vector(q)).length<.00012 for p,q in zip(o.data.vertices,v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        ts[label]=tree(o,dg)
        for i in range(1,8):
            x=a+(b-a)*i/8
            if mat!="rib" and any(abs(x-r)<RW/2+.005 for r in RIBS):continue
            if mat=="red" and any(abs(x-r)<.10 for r in (376.4,386.6,397.4,404.5)) and z0<3.14:continue
            for z in (max(z0+.02,.035),(max(z0,.035)+z1)/2,z1-.02):
                surface(x,z,o);probes+=1
    station=bpy.data.collections[PARCEL]
    for x in (374.6,379.4,383.4,389.4,396.4,402.0,404.9):
        for z,label in ((.2,"北侧驿站 · 局部蓝灰墙脚"),(2.0,"北侧驿站 · 局部暗红抹灰")):
            o,_=actual_ray(scene,dg,x,z)
            assert o.name==label,(x,z,o.name)
            legacy+=1
    for x in (368.25,418.75,423.,430.):
        for z in (.2,1.5,3.8):
            for t in ts.values():
                assert t.ray_cast(Vector((x,low(x)+.22,z)),Vector((0,-1,0)),.5)[0] is None
                neg+=1
    # Actual whole-scene longitudinal clearance of former parcel route (not
    # just the old parcel collection). Any new intersecting facade is rejected.
    lane=next(q["polygon"][0]for q in layers["road_surfaces"]if q["key"]==OLD_WALK)
    for x in range(370,419,2):
        y=sum(cut(lane,x))/2
        for dy in (-1.09,-.5,0,.68):
            for z in (.25,1.25,2.2):
                # Existing other objects are permitted only if they are not any
                # of our added wall pieces; the old dedicated aisle QA runs separately.
                ok,_,_,_,o,_=scene.ray_cast(dg,Vector((x,y+dy,z)),Vector((1,0,0)),distance=.45)
                assert not ok or o not in c.objects[:],(x,dy,z,o.name)
                clear+=1
    # All known physical contacts are intentional thin cladding bonds, not
    # duplicate exterior coplanar surfaces. Reject every other overlap, even
    # if a neighboring object appears later in the combined campus.
    expected_old={
        "西续灰脚":{foot.name,n2.name},"东续灰脚":{foot.name,n2.name},
        "西续红墙":{n2.name},"东续红墙":{n2.name},
        "连续上红带":{n2.name},"实见深灰上边":{n2.name},
        "西端灰竖分隔1":set(),
        **{f"西端灰竖分隔{i}":{"北侧驿站 · 局部暗红抹灰"} for i in (2,3,4)}
    }
    wanted={frozenset(("西续红墙","西端灰竖分隔1"))}
    wanted.update(frozenset(("连续上红带",f"西端灰竖分隔{i}"))for i in range(1,5))
    pairs=set();old_contacts=0;checked=0;reference_contacts=set()
    def bounds(o):
        bb=[o.matrix_world@Vector(p)for p in o.bound_box]
        return tuple((min(v[i]for v in bb),max(v[i]for v in bb))for i in range(3))
    old_candidates=[(o,bounds(o))for o in scene.objects if o not in c.objects[:] and o.type=="MESH" and not o.hide_render and not o.hide_viewport and o.visible_get()]
    for label,t in ts.items():
        old_hits=set();bb=bounds(c.objects["北二实景 · "+label])
        for o,b in old_candidates:
            if any(hi<lo2 or hi2<lo for (lo,hi),(lo2,hi2)in zip(bb,b)):continue
            checked+=1
            if t.overlap(tree(o,dg)):
                if o==reference:reference_contacts.add(label)
                else:old_hits.add(o.name)
        assert old_hits==expected_old[label],(label,old_hits,expected_old[label])
        old_contacts+=len(old_hits)
        for label2,t2 in ts.items():
            if label<label2 and t.overlap(t2):pairs.add(frozenset((label,label2)))
    assert pairs==wanted,(pairs,wanted)
    return {"new_closed_meshes":len(specs()),"nominal_visible_wall_extent_m":round(X1-X0,3),"new_red_continuation_area_m2":round(((A-.001-X0)+(X1-B-.001))*(3.620-.711)+(X1-X0)*(3.94-3.621),3),"new_visible_west_ribs":4,"actual_surface_and_old_wall_support_probes":probes,"old_parcel_wall_probes":legacy,"outside_scope_probes":neg,"whole_scene_new_wall_clearance_probes":clear,"actual_old_mesh_overlap_tests":checked,"named_bonded_old_contacts":old_contacts,"native_cartographic_reference_overlap_pairs":len(reference_contacts),"named_bonded_new_pairs":len(pairs)}
