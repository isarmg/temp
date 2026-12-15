"""Inspect reopened south-base meshes, masks and street separation."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_south_lower import B, LEGACY, L, MASK, R, SCOPE, TOP, VG, WINDOWS, details_to_mask, frame, read_layers, root_of
from refine_dorm19_arcades import _surface,geometry_signature


def check_dorm17_south_lower(scene,layers):
    v=scene.view_layers[0]
    v.update()
    col=bpy.data.collections[SCOPE]
    root=root_of(scene)
    f=frame(layers)
    assert geometry_signature(root)==col["原体量签名"]
    members=tuple(col.objects)
    assert all(o.parent==root and o.type=="MESH" and o.data.polygons and not o.hide_render and not o.hide_viewport
               for o in members)
    bvh={o.name:_surface(o,v.depsgraph) for o in members}
    selected=[o for o in bpy.data.collections[LEGACY].objects if MASK in o.modifiers]
    assert len(selected)==col["原首层子件可逆遮罩数"]
    total=0
    for o in selected:
        assert not o.hide_render and not o.hide_viewport
        assert o.modifiers[MASK].invert_vertex_group and o.modifiers[MASK].vertex_group==VG
        group=o.vertex_groups[VG].index
        used={p.index for p in o.data.vertices if any(x.group==group for x in p.groups)}
        assert used==set(details_to_mask(o,f))
        total+=len(used)
    assert total==col["原首层被罩顶点数"]
    def hit(u,z):
        start=f.p(u,1.,z)
        candidates=[]
        for n,b in bvh.items():
            q=b.ray_cast(start,-f.n,1.05)
            if q[0] is not None:candidates.append((q[3],n))
        return min(candidates)[1] if candidates else ""
    wins=sum(hit(u+.17,2.117).startswith(B+"深槽独立青灰玻璃") for u,w,h in WINDOWS)
    bars=0
    ground_rays=0
    surface=_surface(scene.objects["OSM 校园地表"],v.depsgraph)
    base=bvh[B+"连续石勒脚和贴墙低基"]
    for j in range(20):
        u=L+(j+.5)*(R-L)/20
        assert hit(u,.423).startswith(B+"通风格栅薄脊"),u
        bars+=1
        g=surface.ray_cast(f.p(u,.325,1.),Vector((0,0,-1)),1.2)[0]
        foot=base.ray_cast(f.p(u,.325,-.1),Vector((0,0,1)),.35)[0]
        assert g is not None and foot is not None and foot.z<=g.z+.002,(u,g,foot)
        ground_rays+=1
    assert wins==len(WINDOWS),wins
    vtx=[o.matrix_world@vv.co for o in members for vv in o.data.vertices]
    assert min((p-f.a).dot(f.v) for p in vtx)>=L-.02
    assert max((p-f.a).dot(f.v) for p in vtx)<=R+.02
    assert max((p-f.a).dot(f.n) for p in vtx)<.405
    assert max(p.z for p in vtx)<=TOP+.024
    return {"editable_meshes":len(members),"wall_projection_max_bound_m":.405,
            "masked_legacy_meshes":len(selected),"masked_legacy_vertices":total,
            "separate_windows":wins,"louvre_rays":bars,"ground_contacts":ground_rays}


def verify(base,subject,layers):
    bpy.ops.wm.open_mainfile(filepath=str(base))
    s=bpy.context.scene
    s.view_layers[0].update()
    def state(o):
        return (o.hide_render,o.hide_viewport,o.data.name if o.data else None,
                o.parent.name if o.parent else None,tuple(tuple(r) for r in o.matrix_world),
                tuple((m.name,m.type,getattr(m,"vertex_group","")) for m in o.modifiers))
    old={o.name:state(o) for o in s.objects}
    low={o.name:geometry_signature(o) for o in bpy.data.collections[LEGACY].objects if o.type=="MESH"}
    bpy.ops.wm.open_mainfile(filepath=str(subject))
    s=bpy.context.scene
    s.view_layers[0].update()
    col=bpy.data.collections[SCOPE]
    new={o.name:state(o) for o in s.objects}
    assert set(new)-set(old)==set(col.objects.keys()) and set(old)<=set(new)
    assert {n:geometry_signature(s.objects[n]) for n in low}==low
    masked={o.name for o in bpy.data.collections[LEGACY].objects if MASK in o.modifiers}
    assert {n for n in old if old[n]!=new[n]}==masked
    for n in masked:
        assert old[n][:-1]==new[n][:-1] and old[n][-1]==new[n][-1][:-1]
    result=check_dorm17_south_lower(s,layers)
    result["unmodified_existing_scene_objects"]=len(old)-len(masked)
    return s,result


def preview(s,layers,dest):
    f=frame(layers)
    root=root_of(s)
    keep={root.name,"OSM 校园地表"}
    keep.update(o.name for o in root.children_recursive)
    for o in s.objects:
        if o.name not in keep:o.hide_render=True
    w=bpy.data.worlds.new("南首层验收光")
    w.use_nodes=True;s.world=w
    w.node_tree.nodes["Background"].inputs["Color"].default_value=(.42,.54,.68,1.)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value=.69
    l=bpy.data.objects.new("南首层验收太阳",bpy.data.lights.new("南首层验收太阳","SUN"))
    s.collection.objects.link(l)
    l.data.energy=2.45
    l.rotation_euler=Vector((.33,.85,-.85)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("南首层验收相机",bpy.data.cameras.new("南首层验收相机"))
    s.collection.objects.link(c);s.camera=c
    s.render.engine="CYCLES";s.cycles.samples=12;s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    for name,position,look in (
        ("B021-south-low-west",(4.5,10.2,1.90),(19.4,0.,3.05)),
        ("B021-south-low-east",(40.7,10.9,2.09),(28.0,0.,3.40)),
    ):
        c.location=f.p(*position)
        c.rotation_euler=(f.p(*look)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=35.
        s.render.resolution_x=1030
        s.render.resolution_y=680
        s.render.filepath=str(dest/(name+".png"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    base,subject,layer,dest=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index("--")+1:])
    layers=read_layers(layer)
    scene,result=verify(base,subject,layers)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"B021-south-lower-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_SOUTH_LOWER_REOPEN_PASS",result,flush=True)
    preview(scene,layers,dest)
