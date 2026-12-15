"""Reopen checks for the north entrance: feet supported, four passes clear."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_north_door import B, DOOR_U, ENTRY, FEET, HEAD, RAIL_U, SCOPE, STRIP_Z, frame, read_layers, root_of
from refine_dorm19_arcades import _surface,geometry_signature


def check_dorm17_north_door(scene,layers):
    v=scene.view_layers[0]
    v.update()
    root=root_of(scene)
    f,_=frame(layers)
    c=bpy.data.collections[SCOPE]
    step,=[x for x in root.children if x.name.startswith(ENTRY)]
    assert geometry_signature(step)==c["原北门台阶签名"]
    contents=tuple(c.objects)
    assert all(o.parent==root and o.type=="MESH" and len(o.data.polygons)>2 and not o.hide_render
               and not o.hide_viewport for o in contents)
    bvhs={o.name:_surface(o,v.depsgraph) for o in contents}
    stair=_surface(step,v.depsgraph)
    pads=bvhs[B+"贴梯逐脚安装盘"]
    i=0
    for d,z in FEET:
        for x in (RAIL_U-.034,RAIL_U,RAIL_U+.034):
            for dd in (d-.026,d,d+.026):
                down=stair.ray_cast(f.p(x,dd,1.6),(0,0,-1),1.8)
                up=pads.ray_cast(f.p(x,dd,z-.11),(0,0,1),.25)
                assert down[0] is not None and up[0] is not None
                assert abs(down[0].z-z)<.001 and -.022 < up[0].z-down[0].z < .001,(x,dd,up,down)
                i+=1
    q=0
    vtx=[o.matrix_world@a.co for o in contents if "扶手" in o.name or "支脚" in o.name or "安装盘" in o.name
         for a in o.data.vertices]
    umin=min((x-f.a).dot(f.v) for x in vtx)
    assert umin>DOOR_U+2.69
    for j in range(4):
        u=DOOR_U+(j-1.5)*.92
        for off in (-.29,0,.29):
            for z in (.657,.938,1.248,1.697,2.31):
                a=f.p(u+off,.72,z)
                for bvh in bvhs.values():
                    assert bvh.ray_cast(a,f.n,1.45)[0] is None,(u,off,z)
                q+=1
    sticker_rays=0
    for j in range(4):
        u=DOOR_U+(j-1.5)*.92
        for off in (-.196,.041,.191):
            assert bvhs[B+"每扇独立酒红门贴"].ray_cast(f.p(u+off,1.,STRIP_Z),-f.n,1.)[0] is not None
            sticker_rays+=1
    return {"editable_meshes":len(contents),"step_foot_support_rays":i,"clear_door_approach_rays":q,
            "four_separate_door_strip_rays":sticker_rays,"rail_lateral_distance_from_door_center_m":round(umin-DOOR_U,4)}


def verify(base,subject,layers):
    bpy.ops.wm.open_mainfile(filepath=str(base))
    scene=bpy.context.scene
    scene.view_layers[0].update()
    def state(o):
        return (o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,o.data.name if o.data else None,
                tuple(tuple(r) for r in o.matrix_world),tuple((m.name,m.type) for m in o.modifiers))
    old={o.name:state(o) for o in scene.objects}
    check=[x for x in root_of(scene).children if x.type=="MESH" and ("北门" in x.name or x.name.startswith(ENTRY))]
    keep={x.name:geometry_signature(x) for x in check}
    bpy.ops.wm.open_mainfile(filepath=str(subject))
    scene=bpy.context.scene
    scene.view_layers[0].update()
    new={o.name:state(o) for o in scene.objects}
    col=bpy.data.collections[SCOPE]
    assert {n:geometry_signature(scene.objects[n]) for n in keep}==keep
    assert set(new)-set(old)==set(col.objects.keys())
    assert all(v==new[k] for k,v in old.items())
    result=check_dorm17_north_door(scene,layers)
    result["unmodified_existing_scene_objects"]=len(old)
    return scene,result


def preview(s,layers,dest):
    f,_=frame(layers)
    root=root_of(s)
    keep={root.name,"OSM 校园地表"}
    keep.update(o.name for o in root.children_recursive)
    for o in s.objects:
        if o.name not in keep:o.hide_render=True
    w=bpy.data.worlds.new("北口验收天光");w.use_nodes=True;s.world=w
    bg=w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.38,.50,.64,1.)
    bg.inputs["Strength"].default_value=.76
    l=bpy.data.objects.new("北口验收光",bpy.data.lights.new("北口验收光","SUN"))
    s.collection.objects.link(l);l.data.energy=1.8
    l.rotation_euler=Vector((-.3,-.82,-.85)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("北口验收相机",bpy.data.cameras.new("北口验收相机"))
    s.collection.objects.link(c);s.camera=c
    s.render.engine="CYCLES";s.cycles.samples=16;s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    for name,loc,target,lens in (
        ("B021-north-door-approach",(DOOR_U+1.6,8.60,2.42),(DOOR_U+.4,0.,2.35),42.),
        ("B021-north-door-rail-clearance",(DOOR_U+4.4,5.2,2.15),(RAIL_U,1.45,.81),64.),
    ):
        c.location=f.p(*loc)
        c.rotation_euler=(f.p(*target)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=lens
        s.render.resolution_x=940
        s.render.resolution_y=660
        s.render.filepath=str(dest/(name+".png"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    base,changed,data,dest=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index("--")+1:])
    layers=read_layers(data)
    scene,result=verify(base,changed,layers)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"B021-north-door-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_NORTH_DOOR_REOPEN_PASS",result,flush=True)
    preview(scene,layers,dest)
