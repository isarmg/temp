"""Separate Blender readback and preservation checks for 学10 B015 west entry."""
from __future__ import annotations

import hashlib
import json
import sys
from array import array
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_dorm10_west_entry import (
 BANDS,COL,CUTTER,Face,MOD,PREFIX,TARGET,VIEW,VISIBLE,WINDOWS,apply_dorm10_west_entry,target,
)
from check_dorm_east import check_dorm_east


def fingerprint(o):
    test=hashlib.sha256()
    def add(v):test.update(repr(v).encode("utf-8","backslashreplace"));test.update(bytes((0,)))
    add(o.name);add(o.type);add(o.parent.name if o.parent else "")
    add(tuple(float(k) for q in o.matrix_world for k in q))
    add(sorted(g.name for g in o.users_collection))
    add((o.hide_render,o.hide_viewport,o.hide_get()))
    add(tuple((m.name,m.type,m.show_viewport,m.show_render,
               getattr(getattr(m,"object",None),"name",None),getattr(m,"operation",None))
               for m in o.modifiers if m.name!=MOD))
    if o.type=="MESH":
        m=o.data
        add((m.name,len(m.vertices),len(m.polygons),len(m.edges),len(m.loops)))
        for items,dtype,n,label in ((m.vertices,"f",3,"co"),(m.edges,"i",2,"vertices"),
            (m.loops,"i",1,"vertex_index"),(m.polygons,"i",1,"loop_start"),
            (m.polygons,"i",1,"loop_total"),(m.polygons,"i",1,"material_index")):
            cpu=array(dtype,[0])*(len(items)*n);items.foreach_get(label,cpu);test.update(cpu.tobytes())
        add(tuple(x.name if x else "" for x in o.data.materials))
    elif o.type=="FONT":
        add((o.data.body,o.data.size,o.data.extrude,o.data.font.name))
    return test.hexdigest()


def trace(scene,objects):
    deps=bpy.context.evaluated_depsgraph_get()
    vertices,polys,lookup=[],[],[]
    for o in objects:
        e=o.evaluated_get(deps)
        mesh=e.to_mesh()
        try:
            k=len(vertices)
            vertices.extend(e.matrix_world@v.co for v in mesh.vertices)
            for p in mesh.polygons:
                polys.append(tuple(k+j for j in p.vertices));lookup.append(o.name)
        finally:e.to_mesh_clear()
    bvh=BVHTree.FromPolygons(vertices,polys,epsilon=0.)
    def cast(a,b):
        t=b-a
        p,_,hit,_=bvh.ray_cast(a,t.normalized(),t.length)
        return (lookup[hit],p) if hit is not None else ("",None)
    return cast

def _only_original_visible(r):
    return [o for o in r.children_recursive if o.type=="MESH" and not o.hide_render
            and not o.name.startswith(PREFIX)]

def controls(scene,r,f):
    # Unchanged bald geometry on the opposite side/rim is tested with the root
    # evaluated, so real Boolean side effects cannot hide in the raw-mesh hash.
    hull=trace(scene,[r]); result={}
    for label,a,b,z,u in (
        ("far-north",(-65.0,154.0),(-20.0,155.4),(3.4,6.4,11.2),range(1,6)),
        ("south",(-93.388,129.149),(-58.102,130.153),(1.5,4.5,8.5,13.2),range(1,10)),
        ("roof",(-90.0,140.0),(-67.0,140.8),(16.5,),range(1,10)),
    ):
        for j in u:
            r0,r1=Vector((*a,0.)),Vector((*b,0.));d=r1-r0
            p=r0+d*j/10
            for h in z:
                p.z=h
                if label=="roof":ax=Vector((0,0,-1.))
                elif label=="south":ax=Vector((-.028,1.0,0))
                else:ax=Vector((.028,-1.0,0))
                n,w=hull(p-ax*.70,p+ax*3.0)
                if label in ("roof","south"):
                    assert n==r.name and w is not None,(label,j,h,n,p)
                result[label,j,h]=((n,*[round(c,5) for c in w]) if n else (n,))
    # Test the original three projecting front rail/solid planes on the complete
    # west evaluation, not just on an isolated old collection with new work off.
    full=trace(scene,[r,*_only_original_visible(r),*
                     [o for o in r.children_recursive if o.name.startswith(PREFIX) and not o.hide_render]])
    for z in (5.15,8.12,11.09):
        for u,height in ((.361,.400),(-.361,.40),(.35,.935),(0.,.78),(.30,-.09)):
            n,w=full(f.p(f.center+u,1.60,z+height),f.p(f.center+u,.385,z+height))
            assert "学10西短面挑阳台 · " in n,(z,height,u,n)
            result["old-balcony",z,u,height]=(n,*[round(c,5) for c in w])
    return {str(k):list(v) for k,v in result.items()}


def check_dorm10_west_entry(scene):
    r=target(scene);f=Face(r)
    g=bpy.data.collections[COL]
    c=r.modifiers[MOD]
    loc=bpy.context.view_layer
    assert len(g.objects)==18 and len(g.children)==0
    assert g.objects[CUTTER]==c.object
    assert c.type=="BOOLEAN" and c.solver=="EXACT" and c.operation=="DIFFERENCE"
    assert c.show_render and c.show_viewport
    assert g.objects[CUTTER].hide_render and g.objects[CUTTER].hide_get()
    live=[]
    for tag in sorted(VISIBLE|{"浅凹校准刀"}):
        o=g.objects[PREFIX+tag]
        assert o.parent==r and scene.objects.get(o.name)==o and o.type=="MESH"
        assert not o.animation_data and not o.library and not o.data.library
        assert o.get("档案编号") is None and o.get("地图ID") is None
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert bm.verts and bm.faces and all(e.is_manifold for e in bm.edges),(tag,len(bm.edges))
            assert bm.calc_volume(signed=True)>0,(tag,bm.calc_volume(signed=True))
        finally:bm.free()
        if o.name!=CUTTER:
            assert not o.hide_render and not o.hide_viewport and o.visible_get() and o.data.materials
            live.append(o)
    h=trace(scene,[r,*_only_original_visible(r),*live])
    def west(u,z,far=-.73,near=1.10):
        n,p=h(f.p(u,near,z),f.p(u,far,z))
        return n,f.local(p)[1] if p is not None else None
    windows=0
    for x,z,w,dz in WINDOWS:
        for xx in (-.30,-.17,.17,.30):
            for zz in (-.20,0.,.20):
                n,depth=west(x+xx*w,z+zz*dz)
                assert n==PREFIX+"西侧窄窗玻璃" and .119<depth<.125,(x,z,xx,zz,n,depth)
                windows+=1
        n,depth=west(x,z+dz/2-.308)
        assert n==PREFIX+"窗台与铝分格" and .154<depth<.161,(x,z,n,depth)
        windows+=1
    a,b,z0,z1=f.mouth
    hollow=0
    for u in (-.74,-.49,-.28,.28,.49,.74):
        for z in (.6,.93,1.25,1.68,2.03):
            n,depth=west(f.center+u,z)
            assert n==PREFIX+"进深玻璃门" and -.505<depth<-.495,(u,z,n,depth)
            hollow+=1
    for x in (a-.055,b+.055):
        n,d=west(x,1.46)
        assert n==PREFIX+"暗色门框与上亮格" and .142<d<.151,(x,n,d)
    timber=0
    for x in (1.28,2.78,11.20,f.length-1.02):
        for z in BANDS:
            n,d=west(x,z)
            assert n==PREFIX+"浅灰外伸层梁和收檐" and .218<d<.224,(x,z,n,d)
            timber+=1
    for x in (11.18,12.52,14.12):
        for z in (2.26,4.60,7.04,9.65,12.70):
            n,d=west(x,z)
            assert n==PREFIX+"暖红砖与西窗退边" and .039<d<.048,(x,z,n,d)
    tread=trace(scene,live)
    for u in (-.68,-.27,.27,.68):
        n,p=tread(f.p(f.center+u,.28,.26),f.p(f.center+u,.28,.02))
        assert n==PREFIX+"门口门槛" and abs(p.z-.096)<.00012,(u,n,p)
    # With the Boolean off, the real original wall occupies the same entrance
    # slice. This guards against replacing the wall with a decorative dark sticker.
    actual=trace(scene,[r])
    for u in (-.73,0,.73):
        top=f.p(f.center+u,.21,1.47);low=f.p(f.center+u,-.61,1.47)
        assert actual(top,low)==("",None)
    c.show_viewport=False
    loc.update()
    try:
        restored=trace(scene,[r])
        for u in (-.73,0,.73):
            n,p=restored(f.p(f.center+u,.17,1.33),f.p(f.center+u,-.61,1.33))
            assert n==r.name and abs(f.local(p)[1])<.00005,(u,n,p)
    finally:
        c.show_viewport=True
        loc.update()
    old_controls=controls(scene,r,f)
    return dict(editable_meshes=len(live),windows_and_frames=windows,door_recess_rays=hollow,
                door_edges=2,signed_layer_bands=timber,unverified_south_flank_solid=15,
                threshold_contacts=4,boolean_restores_original_wall=3,old_controls=len(old_controls))

def exterior():
    scene,=[s for s in bpy.data.scenes if s.name.startswith("主场景")]
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    return scene

def render(scene,p,camera=VIEW):
    title,eye,at,lens=camera
    data=bpy.data.cameras.new(title)
    obj=bpy.data.objects.new(title,data);scene.collection.objects.link(obj)
    obj.location=eye;obj.rotation_euler=(Vector(at)-obj.location).to_track_quat("-Z","Y").to_euler()
    data.lens=lens;scene.camera=obj
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU";scene.cycles.samples=12;scene.cycles.use_denoising=False
    scene.render.resolution_x=1000;scene.render.resolution_y=760;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG";scene.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)

def main():
    mode,*args=sys.argv[sys.argv.index("--")+1:]
    scene=exterior();r=target(scene);f=Face(r)
    if mode=="verify":
        print("DORM10_WEST",json.dumps(check_dorm10_west_entry(scene),ensure_ascii=False))
        return
    if mode=="render":
        render(scene,Path(args[0]))
        return
    out,snapshot=map(Path,args[:2])
    if mode=="apply":
        assert COL not in bpy.data.collections and MOD not in r.modifiers
        old=check_dorm_east(scene)
        before={o.name:fingerprint(o) for o in scene.objects}
        shape=controls(scene,r,f)
        snapshot.write_text(json.dumps({"objects":before,"shape":shape,"previous":old},ensure_ascii=False))
        group=apply_dorm10_west_entry(scene)
        assert apply_dorm10_west_entry(scene)==group
        print("DORM10_WEST_APPLY",json.dumps(check_dorm10_west_entry(scene),ensure_ascii=False),flush=True)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    elif mode=="reopen":
        records=json.loads(snapshot.read_text());before=records["objects"]
        now={o.name:fingerprint(o) for o in scene.objects}
        assert set(now)-set(before)=={PREFIX+s for s in VISIBLE}|{CUTTER}
        assert not (set(before)-set(now))
        diff=[n for n,v in before.items() if v!=now[n]]
        assert not diff,("old object drift",diff[:40])
        assert controls(scene,r,f)==records["shape"]
        old=check_dorm_east(scene)
        assert json.loads(json.dumps(old,ensure_ascii=False))==records["previous"]
        check=check_dorm10_west_entry(scene)
        print("DORM10_WEST_REOPEN",json.dumps({"before":len(before),"after":len(now),
              "old_geometry_objects_unchanged":len(before),"legacy_old_QA":old,**check},ensure_ascii=False))
    else: raise ValueError(mode)

if __name__=="__main__":main()
