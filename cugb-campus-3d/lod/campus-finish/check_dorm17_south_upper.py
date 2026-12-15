"""Verify the southern six-bay upper elevation and preserve all obscured low geometry."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_south_upper import B, BAYS, LEGACY, LOWER_LEGACY, PITCH, REPEATS, SCOPE, STAGE, frame, read_layers, root_of
from refine_dorm19_arcades import _surface, geometry_signature


def check_dorm17_south_upper(scene,layers):
    v=scene.view_layers[0]
    v.update()
    root=root_of(scene)
    col=bpy.data.collections[SCOPE]
    assert geometry_signature(root)==col["原体量签名"]
    legacy=bpy.data.collections[LEGACY]
    assert len([o for o in legacy.objects if o.name.startswith(LOWER_LEGACY)
               and not o.hide_render and not o.hide_viewport])==col["保留首层对象"]
    assert len([o for o in legacy.objects if o.hide_render and o.hide_viewport])==col["可逆隐藏早期上段对象"]
    f=frame(layers)
    local=tuple(col.objects)
    for o in local:
        assert o.type=="MESH" and o.parent==root and not o.hide_render and not o.hide_viewport and o.data.polygons
        for vv in o.data.vertices:
            p=o.matrix_world@vv.co
            u,d=(p-f.a).dot(f.v),(p-f.a).dot(f.n)
            assert -.015<=u<=f.w+.015 and -.10<=d<1.002 and STAGE<=p.z<=49.95
    walls={o.name:_surface(o,v.depsgraph) for o in local}
    checked=0
    vents=0
    for a,b in BAYS:
        for j in range(REPEATS):
            z=4.86+j*PITCH
            def first(u,q):
                p=f.p(u,1.90,q)
                found=[]
                for n,h in walls.items():
                    r=h.ray_cast(p,-f.n,1.96)
                    if r[0] is not None:found.append((r[3],n))
                return min(found)[1] if found else ""
            assert first(a+.42,z+1.47).startswith(B+"深框三分面窗"),(a,j,first(a+.42,z+1.47))
            checked+=1
            uv=(b-.12 + (b-.12-(b-a)*.21-.062))/2
            assert first(uv,z+.877+6*.101).startswith(B+"右端窄窗金属百叶"),(uv,j)
            vents+=1
    return {"upper_window_rays":checked,"upper_louvre_rays":vents,"bays":len(BAYS),"new_meshes":len(local),
            "new_faces":sum(len(o.data.polygons) for o in local),"original_south_ground_objects":col["保留首层对象"]}


def verify(base,changed,layers):
    bpy.ops.wm.open_mainfile(filepath=str(base))
    s=bpy.context.scene
    s.view_layers[0].update()
    def state(o):
        return (o.hide_render,o.hide_viewport, o.data.name if o.data else None,
                o.parent.name if o.parent else None,tuple(v for r in o.matrix_world for v in r),
                tuple((m.name,m.type,getattr(m,"vertex_group","")) for m in o.modifiers))
    original={o.name:state(o) for o in s.objects}
    low=bpy.data.collections[LEGACY].objects
    kept={o.name:geometry_signature(o) for o in low if o.name.startswith(LOWER_LEGACY)}
    hidden={o.name for o in low if o.name not in kept}
    root=geometry_signature(root_of(s))
    bpy.ops.wm.open_mainfile(filepath=str(changed))
    s=bpy.context.scene
    s.view_layers[0].update()
    col=bpy.data.collections[SCOPE]
    assert root==geometry_signature(root_of(s))
    aft={o.name:state(o) for o in s.objects}
    assert set(aft)-set(original)==set(col.objects.keys())
    assert set(original)<=set(aft)
    assert {n for n in original if aft[n]!=original[n]}==hidden
    assert all(aft[n][2:]==original[n][2:] and aft[n][:2]==(True,True) for n in hidden)
    assert {n:geometry_signature(s.objects[n]) for n in kept}==kept
    result=check_dorm17_south_upper(s,layers)
    result["unchanged_scene_objects"]=len(original)-len(hidden)
    return s,result


def preview(scene,layers,dest):
    f=frame(layers)
    w=bpy.data.worlds.new("南墙验证晴空")
    w.use_nodes=True;scene.world=w
    bg=w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.45,.56,.70,1.);bg.inputs["Strength"].default_value=.63
    l=bpy.data.objects.new("南墙检验太阳",bpy.data.lights.new("南墙检验太阳","SUN"))
    scene.collection.objects.link(l);l.data.energy=2.08
    l.rotation_euler=Vector((.44,.84,-.92)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("南墙检验相机",bpy.data.cameras.new("南墙检验相机"))
    scene.collection.objects.link(c);scene.camera=c
    scene.render.engine="CYCLES";scene.cycles.samples=12;scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    for filename,pos,target,typ,lens in (
        ("B021-south-upper-elevation",(19.,93.,27.),(24.,0.,26.7),"ORTHO",58.5),
        ("B021-south-upper-in-context",(-29.,43.,6.),(10.,-.7,27.),"PERSP",36.0),
    ):
        restore={}
        if typ=="ORTHO":
            root=root_of(scene)
            keep={root.name,l.name,c.name,"OSM 校园地表"}
            keep.update(o.name for o in root.children_recursive)
            restore={o:o.hide_render for o in scene.objects if o.name not in keep}
            for o in restore:o.hide_render=True
        c.location=f.p(*pos)
        c.rotation_euler=(f.p(*target)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.type=typ
        if typ=="ORTHO":c.data.ortho_scale=lens
        else:c.data.lens=lens
        scene.render.resolution_x=1040
        scene.render.resolution_y=840
        scene.render.filepath=str(dest/(filename+".png"))
        bpy.ops.render.render(write_still=True)
        for o,old in restore.items():o.hide_render=old


if __name__=="__main__":
    base,subject,layer,dest=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index("--")+1:])
    layers=read_layers(layer)
    scene,result=verify(base,subject,layers)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"B021-south-upper-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_SOUTH_UPPER_REOPEN_PASS",result,flush=True)
    preview(scene,layers,dest)
