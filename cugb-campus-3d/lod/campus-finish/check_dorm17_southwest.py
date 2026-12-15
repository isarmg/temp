"""Independent full-scene checks; use reopened Blender mesh, not generator values alone."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_southwest import B, CUTTER, KEEP_LOW, MASK, OLD_SCOPES, SCOPE, SHADOW_GAPS, TOP, WINDOWS, frame, read_layers, root_of
from refine_dorm19_arcades import _surface,geometry_signature


def floor_hits(root,view,xy):
    view.update()
    bvh=_surface(root,view.depsgraph)
    return [round(bvh.ray_cast(Vector((p.x,p.y,58)),Vector((0,0,-1)),58)[0].z,5)
            if bvh.ray_cast(Vector((p.x,p.y,58)),Vector((0,0,-1)),58)[0] else None for p in xy]


def check_dorm17_southwest(scene,layers):
    view=scene.view_layers[0]
    view.update()
    col=bpy.data.collections[SCOPE]
    root=root_of(scene)
    a,b,o=frame(layers)
    assert geometry_signature(root)==col["原体量签名"]
    cutter=bpy.data.objects[CUTTER]
    cut=root.modifiers[MASK]
    assert cut.object==cutter and cutter.hide_render and cut.show_render and cut.show_viewport
    assert cut.operation=="DIFFERENCE" and cut.solver=="EXACT" and cut.material_mode=="TRANSFER"
    superseded=[x for n in OLD_SCOPES for x in bpy.data.collections[n].objects if not x.name.startswith(KEEP_LOW)]
    kept=[x for n in OLD_SCOPES for x in bpy.data.collections[n].objects if x.name.startswith(KEEP_LOW)]
    assert len(kept)==col["保留西南首层对象"] and all(not x.hide_render and not x.hide_viewport for x in kept)
    assert len(superseded)==col["可逆隐藏旧西南上区对象"] and all(x.hide_render and x.hide_viewport for x in superseded)
    core_xy=[o+s*a.v-t*b.v for s,t in ((.49,.57),(2.07,1.8),(4.35,3.91),(5.15,5.83),(1.,5.8))]
    keep_xy=[o+s*a.v-t*b.v for s,t in ((6.67,2.4),(3.4,7.5),(10.5,7.6),(15.2,12.2),(18.1,15.2),(25.,27.),(32.,33.))]
    hit=floor_hits(root,view,core_xy+keep_xy)
    assert all(h is not None and abs(h-TOP)<.003 for h in hit[:len(core_xy)]),hit
    assert all(h is not None and 49.93<=h<=50.03 for h in hit[len(core_xy):]),hit
    point=o+2.1*a.v-2.2*b.v+Vector((0,0,46.))
    bvh=_surface(root,view.depsgraph)
    sub=root.evaluated_get(view.depsgraph)
    mesh=sub.to_mesh()
    mats=[]
    try:
        for direction in (a.v,-b.v,Vector((0,0,-1))):
            hh=bvh.ray_cast(point,direction,12)
            assert hh[0] is not None
            poly=mesh.polygons[hh[2]]
            mats.append(mesh.materials[poly.material_index].name)
    finally:
        sub.to_mesh_clear()
    assert all("赭砖内折墙" in x for x in mats[:2]) and "低平台" in mats[-1],mats
    cut.show_viewport=False
    try:
        restored=floor_hits(root,view,core_xy+keep_xy)
        assert restored[len(core_xy):]==hit[len(core_xy):] and all(h==hit[-1] for h in restored),restored
    finally:
        cut.show_viewport=True
        view.update()
    editable=tuple(x for x in col.objects if x!=cutter)
    bvhs={x.name:_surface(x,view.depsgraph) for x in editable}
    assert all(x.parent==root and x.type=="MESH" and x.data.polygons for x in editable)
    def first(f,u,z):
        start=f.p(u,1.2,z)
        hit=[]
        for obj,bvh in bvhs.items():
            h=bvh.ray_cast(start,-f.n,1.24)
            if h[0] is not None:hit.append((h[3],obj))
        return min(hit)[1] if hit else None
    bar=gap=window=0
    for i,f in enumerate((a,b)):
        def U(x):return x if i==0 else f.w-x
        for lo,hi in SHADOW_GAPS:
            n=int(f.w/.119)
            for j in range(3,n-2,2):
                for z in (lo+(hi-lo)*.185,lo+(hi-lo)*.558):
                    s=first(f,U(j*f.w/n),z)
                    t=first(f,U((j+.5)*f.w/n),z)
                    assert s.startswith(B+"折角真实细竖格条") and not t.startswith(B+"折角真实细竖格条"),(i,j,z,s,t)
                    bar+=1;gap+=1
        for z in WINDOWS:
            for coord in (2.19,3.41,4.57):
                t=first(f,U(coord),z)
                assert t.startswith(B+"侧灰翼三独立窄窗"),(i,coord,z,t)
                window+=1
    return {"local_roof_z":TOP,"unchanged_mesh_roof_z":hit[-1],"retreated_roof_rays":len(core_xy),
            "unchanged_roof_rays":len(keep_xy),"reversible_roof_rays":len(restored),
            "preserved_low_meshes":len(kept),"editable_meshes":len(editable),"bar_rays":bar,
            "open_reveal_rays":gap,"side_window_rays":window,"recess_material_rays":len(mats)}


def verify(base,subject,layers):
    bpy.ops.wm.open_mainfile(filepath=str(base))
    s=bpy.context.scene
    s.view_layers[0].update()
    def state(o):
        return (o.hide_render,o.hide_viewport,o.data.name if o.data else None,
                o.parent.name if o.parent else None,tuple(tuple(r) for r in o.matrix_world),
                tuple((m.name,m.type,getattr(m,"vertex_group","")) for m in o.modifiers))
    old={o.name:state(o) for o in s.objects}
    r=root_of(s)
    rootkey=r.name
    roothash=geometry_signature(r)
    low=[o for name in OLD_SCOPES for o in bpy.data.collections[name].objects if o.name.startswith(KEEP_LOW)]
    before={o.name:geometry_signature(o) for o in low}
    bpy.ops.wm.open_mainfile(filepath=str(subject))
    s=bpy.context.scene
    s.view_layers[0].update()
    r=root_of(s)
    col=bpy.data.collections[SCOPE]
    new={o.name:state(o) for o in s.objects}
    assert set(new)-set(old)==set(col.objects.keys()) and set(old)<=set(new)
    assert {n:geometry_signature(s.objects[n]) for n in before}==before
    hidden={o.name for name in OLD_SCOPES for o in bpy.data.collections[name].objects if not o.name.startswith(KEEP_LOW)}
    ch={n for n in old if old[n]!=new[n]}
    assert ch==hidden|{rootkey},ch
    assert new[rootkey][:-1]==old[rootkey][:-1] and new[rootkey][-1][:-1]==old[rootkey][-1]
    for n in hidden:
        assert old[n][2:]==new[n][2:] and new[n][:2]==(True,True)
    assert roothash==geometry_signature(r)
    result=check_dorm17_southwest(s,layers)
    result["unmodified_existing_scene_objects"]=len(old)-len(ch)
    return s,result


def preview(s,layers,dest):
    a,b,o=frame(layers)
    # Keep B021 and actual terrain; do not load the unrelated 7k objects into Cycles.
    root=root_of(s)
    keep={root.name, CUTTER, "OSM 校园地表"}
    keep.update(obj.name for obj in root.children_recursive)
    for obj in s.objects:
        if obj.name not in keep:
            obj.hide_render=True
    w=bpy.data.worlds.new("西南塔验证晴空");w.use_nodes=True;s.world=w
    w.node_tree.nodes["Background"].inputs["Color"].default_value=(.41,.54,.68,1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value=.66
    l=bpy.data.objects.new("西南塔检验太阳",bpy.data.lights.new("西南塔检验太阳","SUN"))
    s.collection.objects.link(l)
    l.data.energy=2.22
    l.rotation_euler=Vector((.65,.88,-.84)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("西南塔检验相机",bpy.data.cameras.new("西南塔检验相机"))
    s.collection.objects.link(c);s.camera=c
    s.render.engine="CYCLES";s.cycles.samples=12;s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    for name,p,q,lens in (
        ("B021-southwest-full",(-31.,-38.,8.),(4.,2.,27.8),38.),
        ("B021-southwest-entry-distance",(-11.5,-12.5,2.2),(.6,.2,9.15),34.),
        ("B021-southwest-upper",(-28.,-28.,47.),(.9,1.,38.2),53.),
    ):
        c.location=o+Vector(p)
        c.rotation_euler=(o+Vector(q)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=lens
        s.render.resolution_x=880
        s.render.resolution_y=860
        s.render.filepath=str(dest/(name+".png"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    command=sys.argv[sys.argv.index("--")+1:]
    if len(command)==3 and command[0]=="render-only":
        layer,dest=map(lambda x:Path(x).resolve(),command[1:])
        dest.mkdir(exist_ok=True,parents=True)
        preview(bpy.context.scene,read_layers(layer),dest)
        raise SystemExit(0)
    base,subject,layer,dest=map(lambda x:Path(x).resolve(),command)
    layers=read_layers(layer)
    scene,result=verify(base,subject,layers)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"B021-southwest-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_SW_REOPEN_PASS",result,flush=True)
    preview(scene,layers,dest)
