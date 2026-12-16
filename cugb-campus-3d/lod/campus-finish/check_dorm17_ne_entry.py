"""Reopen the full .blend. Test both approaches and optionally render two non-saved views."""
from array import array
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_ne_entry import (SCOPE,B,BASE,GROUND,LEVEL,LEFT,TURN,END,BACK,EDGE,RUN,
        RISE,RAIL,POSTS,HIGH,LOW,SIGN_U,SIGN_Z,STRIP,NE,RETURN,slope,read_layers,dorm_frame,root_of)
from refine_dorm19_arcades import _surface,geometry_signature


def check_dorm17_ne_entry(scene,layers):
    v=scene.view_layers[0]
    v.update()
    root=root_of(scene)
    _,fs=dorm_frame(layers)
    f=fs[3]
    col=bpy.data.collections[SCOPE]
    door=bpy.data.collections[RETURN].objects[NE+"地面深灰框玻璃门组 · 横框"]
    assert geometry_signature(door)==col["原门框签名"]
    assert root["高度 m"]==49.95 and len(root.data.vertices)==24
    assert len(col.objects)==27
    assert all(o.name.startswith(B) and o.parent==root and o.type=='MESH' and len(o.data.polygons)
               and not o.hide_viewport and not o.hide_render for o in col.objects)
    assert all(min(poly.area for poly in o.data.polygons)>1.e-9 for o in col.objects)
    objects={o.name[len(B):]:_surface(o,v.depsgraph) for o in col.objects}
    slab=objects["整幅浅石平台"]
    floor=_surface(scene.objects["OSM 校园地表"],v.depsgraph)
    frame=_surface(door,v.depsgraph)
    ramp=objects["侧接灰石坡面"]
    def down(surface,u,d,expect):
        hit=surface.ray_cast(f.p(u,d,1.95),(0,0,-1),2.6)
        assert hit[0] is not None and abs(hit[0].z-expect)<.001,(u,d,expect,hit)
        return hit[0].z
    # Measure against the actual original door, not a constant threshold plane.
    threshold=0
    steps=0
    for u in (6.25,6.76,7.12,7.58,8.03,8.42):
        h=frame.ray_cast(f.p(u,.246,.10),(0,0,1),.35)
        assert h[0] is not None and 0 <= down(slab,u,.246,LEVEL)-h[0].z < .006
        threshold+=1
        for j,d in enumerate((EDGE-.15,EDGE+.17,EDGE+1.5*RUN,EDGE+2*RUN+.15)):
            down((slab,objects["石阶踏板"],objects["石阶踏板"],floor)[j],u,d,LEVEL-j*RISE)
            steps+=1
    # Walk a grid from door to lower side pavement, testing all added geometry
    # vertically up to head height as well as the actual support below each point.
    clear=0
    def walk(u,d,floor_z):
        nonlocal clear
        a=f.p(u,d,floor_z+.045)
        for name,surf in objects.items():
            assert surf.ray_cast(a,(0,0,1),2.06)[0] is None,(name,u,d)
        clear+=1
    for u in (6.24,6.87,7.52,8.14,8.38):
        for d in (.46,.78,1.21,1.63,2.18,2.58,2.98,3.22,EDGE+.17,EDGE+.508,EDGE+.90):
            level=LEVEL if d<EDGE else LEVEL-min(3,1+int((d-EDGE)/RUN))*RISE
            walk(u,d,level)
    ramp_hits=0
    for d in (BACK+.09,BACK+.49,BACK+.92,RAIL-.135):
        for u in (8.28,8.86,9.65,TURN-.006):
            walk(u,d,down(slab,u,d,LEVEL))
        for j in range(35):
            u=TURN+.001+(END-TURN-.002)*j/34
            h=down(ramp,u,d,slope(u))
            walk(u,d,h)
            ramp_hits+=1
        assert abs(down(floor,END+.025,d,GROUND)-down(ramp,END-.004,d,slope(END-.004)))<.001
    feet=0
    for u in POSTS:
        for du,dd in ((-.026,-.021),(.026,-.021),(-.026,.021),(.026,.021),(0.,0.)):
            h=down(ramp,u+du,RAIL+dd,slope(u+du))
            p=objects["柱脚压盘"].ray_cast(f.p(u+du,RAIL+dd,h-.08),(0,0,1),.15)
            assert p[0] is not None and -.02 < p[0].z-h < 0
            feet+=1
        for level in (LOW,HIGH):
            hit=objects["顺坡双横管"].ray_cast(f.p(u+.05,RAIL+.28,slope(u+.05)+level),-f.n,.5)
            assert hit[0] is not None
    for u in (6.35,6.86,7.65,8.26):
        assert objects["双扇玻璃白贴"].ray_cast(f.p(u,.56,STRIP),-f.n,.4)[0] is not None
    for off in (-.60,0,.60):
        assert objects["楼牌白底"].ray_cast(fs[0].p(SIGN_U+off,.60,SIGN_Z),-fs[0].n,.5)[0] is not None
    for z in (.393,.57,.747):
        for u in (.39,1.16):
            assert objects["北向七道百叶"].ray_cast(fs[11].p(u,2.,z),-fs[11].n,1.)[0] is not None
    return dict(mesh_groups=len(objects),threshold_hits=threshold,stair_ground_hits=steps,
                ramp_surface_hits=ramp_hits,walk_clearance_probes=clear,foot_contact_hits=feet,
                rail_heights=2,glass_bands=2,number_plate_face="i0",vent_face="i11")


def snapshot():
    """All old object transforms, visibility and all base mesh geometry, across all scenes."""
    bpy.context.scene.view_layers[0].update()
    geom={}
    def geometry(o):
        if o.type!='MESH':return None
        m=o.data
        if m.name not in geom:
            h=hashlib.sha256()
            for rows,n,field,kind in ((m.vertices,3,'co','f'),(m.loops,1,'vertex_index','i'),
                                      (m.polygons,1,'loop_start','i'),(m.polygons,1,'material_index','i')):
                if len(rows):
                    v=array(kind,[0])*(n*len(rows))
                    rows.foreach_get(field,v)
                    h.update(v)
            geom[m.name]=h.digest()
        return geom[m.name]
    return {o.name:(o.type,o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,
           o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world),
           tuple((m.type,m.name) for m in o.modifiers),tuple(m.name for m in o.material_slots),
           tuple(sorted(c.name for c in o.users_collection)),geometry(o)) for o in bpy.data.objects}


def verify(base,subject,layers):
    bpy.ops.wm.open_mainfile(filepath=str(base))
    old=snapshot()
    before=tuple(sorted(s.name for s in bpy.data.scenes))
    n=len(bpy.context.scene.objects)
    bpy.ops.wm.open_mainfile(filepath=str(subject))
    now=snapshot()
    new=set(bpy.data.collections[SCOPE].objects.keys())
    assert set(now)-set(old)==new and set(old)<=set(now)
    changed=[k for k in old if old[k]!=now[k]]
    assert not changed,(len(changed),changed[:10])
    assert tuple(sorted(s.name for s in bpy.data.scenes))==before
    scene=bpy.context.scene
    assert len(scene.objects)==n+len(new)
    report=check_dorm17_ne_entry(scene,layers)
    report.update(previous_main_scene_objects=n,previous_file_objects_preserved=len(old),
                  reopened_scenes=len(before),changed_legacy_objects=changed)
    return scene,report


def preview(s,layers,dest):
    """Inspection lights and camera are never saved into the model."""
    _,fs=dorm_frame(layers)
    f=fs[3]
    from refine_zhongbei_walk import preview_filter
    preview_filter(s)
    s.render.use_stamp=False
    s.render.use_stamp_filename=False
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
    w=bpy.data.worlds.new("东北门检查天光")
    w.use_nodes=True
    bg=w.node_tree.nodes["Background"].inputs
    bg["Color"].default_value=(.56,.67,.83,1.)
    bg["Strength"].default_value=.82
    s.world=w
    sun=bpy.data.objects.new("临时检查日光",bpy.data.lights.new("临时检查日光","SUN"))
    s.collection.objects.link(sun)
    sun.data.energy=2.85
    sun.data.angle=.055
    sun.rotation_euler=Vector((-.87,-.38,-1.03)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("临时检查相机",bpy.data.cameras.new("临时检查相机"))
    s.collection.objects.link(c)
    s.camera=c
    s.render.engine="CYCLES"
    s.cycles.samples=18
    s.cycles.use_denoising=False
    s.cycles.max_bounces=4
    s.render.resolution_percentage=100
    s.render.resolution_x=1136
    s.render.resolution_y=706
    s.render.image_settings.file_format="PNG"
    for name,pos,aim,lens in (
        ("B021-NE-entry",(2.95,12.49,2.35),(9.91,1.16,2.48),33.5),
        ("B021-NE-return",(23.29,10.64,3.03),(14.83,1.79,2.49),28.0),
    ):
        c.location=f.p(*pos)
        c.rotation_euler=(f.p(*aim)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=lens
        s.render.filepath=str(dest/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    base,subject,data,dest=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index("--")+1:])
    layers=read_layers(data)
    scene,report=verify(base,subject,layers)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"B021-NE-entry.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("B021_NE_ENTRY_VERIFIED",report,flush=True)
    preview(scene,layers,dest)
