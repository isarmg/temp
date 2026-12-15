"""Reopen full output, verify only west frontage changed, then render static comparisons."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_west import B, BASE, BAYS, OBS, OLD_SCOPE, SCOPE, STOREYS, TOP, frame, read_layers, root_of
from refine_dorm19_arcades import _surface, geometry_signature


def state(o):
    fields=(o.type,o.parent.name if o.parent else None,tuple(round(v,7) for row in o.matrix_world for v in row),
            o.hide_render,o.hide_viewport,
            tuple((m.name,m.type,getattr(m,"vertex_group",""),getattr(m,"invert_vertex_group",False)) for m in o.modifiers))
    if o.type=="MESH":
        fields+=(o.data.name,len(o.data.vertices),len(o.data.polygons),tuple(m.name if m else None for m in o.data.materials))
    return fields


def verify(baseline, subject, layers):
    bpy.ops.wm.open_mainfile(filepath=str(baseline))
    old_scene=bpy.context.scene
    old_scene.view_layers[0].update()
    old={o.name:state(o) for o in old_scene.objects}
    old_root=geometry_signature(root_of(old_scene))
    legacy=[o.name for o in bpy.data.collections[OLD_SCOPE].objects
            if not o.name.startswith(("学17蓝","楼牌可编辑字形"))]
    bpy.ops.wm.open_mainfile(filepath=str(subject))
    scene=bpy.context.scene
    v=scene.view_layers[0]
    v.update()
    root=root_of(scene)
    col=bpy.data.collections[SCOPE]
    created=set(o.name for o in col.objects)
    assert set(scene.objects.keys())-set(old)==created
    assert set(old)<=set(scene.objects.keys())
    assert geometry_signature(root)==old_root==col["原体量签名"]
    assert len(legacy)==col["隐藏旧西墙网格数量"]
    changed=set()
    for name, rec in old.items():
        aft=state(scene.objects[name])
        if rec!=aft:
            assert name in legacy and rec[:3]==aft[:3] and rec[5:]==aft[5:] and aft[3:5]==(True,True),name
            changed.add(name)
    assert changed==set(legacy)
    result=check_dorm17_west(scene,layers)
    result["unmodified_existing_scene_objects"]=len(old)-len(changed)
    return scene,result


def check_dorm17_west(scene,layers):
    v=scene.view_layers[0]
    v.update()
    root=root_of(scene)
    col=bpy.data.collections[SCOPE]
    assert geometry_signature(root)==col["原体量签名"]
    legacy=bpy.data.collections[OLD_SCOPE]
    changed=[o for o in legacy.objects if o.hide_render and o.hide_viewport]
    assert len(changed)==col["隐藏旧西墙网格数量"]
    f=frame(layers)
    local=tuple(col.objects)
    for o in local:
        assert o.parent==root and o.type=="MESH" and o.get(OBS) and not o.hide_render and not o.hide_viewport
        for a in o.data.vertices:
            p=o.matrix_world@a.co
            u,d=(p-f.a).dot(f.v),(p-f.a).dot(f.n)
            assert -.025<=u<=f.w+.025 and -.128<=d<=1.001 and -.039<=p.z<=TOP+.001,(o.name,u,d,p.z)
    surfaces={o.name:_surface(o,v.depsgraph) for o in local}
    def first(u,z):
        a=f.p(u,1.95,z)
        hits=[]
        for name,bvh in surfaces.items():
            hit=bvh.ray_cast(a,-f.n,2.0)
            if hit[0] is not None:
                hits.append((hit[3],name))
        return min(hits)[1] if hits else ""
    tall_glass=sum(first(.36+j*2.332+1.166+.058+.209,2.17).startswith(B+"基座带亮窗")
                   for j in range(15))
    grilles=sum(first(.35+(34.78-.35)*(j+.5)/16,.373).startswith(B+"蓝灰绿底格栅")
                for j in range(16))
    upper=0
    for r in range(STOREYS):
        for lo,hi in BAYS:
            assert first(lo+.435,BASE+r*3.195+1.325).startswith(B+"不等宽深框封阳台"), (lo,r,first(lo+.435,BASE+r*3.195+1.325))
            upper+=1
    assert (upper,tall_glass,grilles)==(70,15,16),(upper,tall_glass,grilles)
    base=surfaces[B+"接地灰石通风矮基"]
    ground=_surface(scene.objects["OSM 校园地表"],v.depsgraph)
    gaps=[]
    for i in range(16):
        u=.35+(34.78-.35)*(i+.5)/16
        a=f.p(u,.235,-.1)
        foot=base.ray_cast(a,(0,0,1),.43)
        pavement=ground.ray_cast(f.p(u,.235,1),(0,0,-1),2)
        assert foot[0] is not None and pavement[0] is not None
        gaps.append(round(foot[0].z-pavement[0].z,5))
    assert max(gaps)<=.002,gaps
    legacy_sign=[o.name for o in bpy.data.collections[OLD_SCOPE].objects
                 if o.name not in legacy and not o.hide_render]
    assert len(legacy_sign)==4
    return {"new_editable_meshes":len(local),"legacy_west_hidden":len(changed),
                  "legacy_signs_preserved":legacy_sign,"west_width_m":round(f.w,5),
                  "upper_window_rays":upper,"ground_window_rays":tall_glass,
                  "grille_rays":grilles,"ground_contact_rays":len(gaps),
                  "maximum_foot_minus_ground_m":max(gaps),
                  "native_mesh_faces":sum(len(o.data.polygons) for o in local)}


def render(scene,layers,dest):
    f=frame(layers)
    settings=scene.render
    settings.engine="CYCLES"
    settings.threads_mode="FIXED"
    settings.threads=8
    scene.cycles.samples=16
    scene.cycles.use_denoising=False
    settings.resolution_percentage=100
    settings.image_settings.file_format="PNG"
    settings.film_transparent=False
    world=bpy.data.worlds.new("西墙校验晴空")
    world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.38,.48,.62,1.)
    bg.inputs["Strength"].default_value=.55
    scene.world=world
    sun=bpy.data.objects.new("西墙检视太阳",bpy.data.lights.new("西墙检视太阳","SUN"))
    scene.collection.objects.link(sun)
    sun.data.energy=2.2
    sun.data.angle=math.radians(7)
    sun.rotation_euler=Vector((.75,-.22,-.9)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("西墙检视相机",bpy.data.cameras.new("西长墙静态"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_end=350
    root=root_of(scene)
    keep={root.name,sun.name,cam.name,"OSM 校园地表"}
    for o in root.children_recursive: keep.add(o.name)
    # Elevation inspection isolates B021; street frame keeps the unmodified road and campus context.
    for key,aim,pos,scale,res,context in (
        ("B021-west-elevation",(19.5,0.,25.15),(23.8,89.,28.),58,(840,930),False),
        ("B021-west-street",(19.5,0.,5.15),(9.8,11.,2.47),29,(1050,700),True),
        ("B021-west-join",(35.4,0.,4.08),(41.2,11.,2.85),47,(820,620),True),
    ):
        if context:
            for o,hide in hiding.items(): o.hide_render=hide
            cam.data.type="PERSP"
            cam.data.lens=scale
        else:
            hiding={o:o.hide_render for o in scene.objects if o.name not in keep}
            for o in hiding: o.hide_render=True
            cam.data.type="ORTHO"
            cam.data.ortho_scale=scale
        cam.location=f.p(*pos)
        cam.rotation_euler=(f.p(*aim)-cam.location).to_track_quat("-Z","Y").to_euler()
        settings.resolution_x,settings.resolution_y=res
        settings.filepath=str(dest/(key+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    baseline,subject,layer_path,dest=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index("--")+1:])
    layers=read_layers(layer_path)
    scene,summary=verify(baseline,subject,layers)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"b021-west-verification.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_WEST_REOPEN_PASS",summary,flush=True)
    render(scene,layers,dest)
