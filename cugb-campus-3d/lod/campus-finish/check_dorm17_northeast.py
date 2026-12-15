"""Reopened full-scene check of B021's northeast return."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_northeast import B, FACES, SCOPE, SCREENS, dorm_frame, read_layers, root_of
from refine_dorm19_arcades import _surface, geometry_signature


def check_dorm17_northeast(scene,layers):
    v=scene.view_layers[0]
    v.update()
    col=bpy.data.collections[SCOPE]
    root=root_of(scene)
    assert col["原体量签名"]==geometry_signature(root)
    assert col["替换粗门窗面"]==28
    _,fs=dorm_frame(layers)
    f=fs[3]
    obs=tuple(col.objects)
    assert obs and all(o.parent==root and o.type=="MESH" and o.data.polygons and
                       not o.hide_render and not o.hide_viewport for o in obs)
    bvhs={o.name:_surface(o,v.depsgraph) for o in obs}
    def first(wall,u,z):
        a=wall.p(u,1.,z)
        hh=[]
        for n,bvh in bvhs.items():
            h=bvh.ray_cast(a,-wall.n,1.04)
            if h[0] is not None: hh.append((h[3],n))
        return min(hh)[1] if hh else ""
    n=0
    shutter_gap=0
    shutter_bar=0
    # Two editable ground glass fronts have different identity: only right has door hardware.
    for tag,u in (("地面深框固定玻璃",f.w*.31),("地面深灰框玻璃门组",f.w*.86),
                  ("中间灰麻石通高隔柱",f.w*.583)):
        for z in (1.94,2.22,2.58):
            assert first(f,u,z).startswith(B+tag),(u,z,first(f,u,z))
            n+=1
    for lo,hi in SCREENS:
        c=.579*f.w
        for a,b in ((.096,c-.435),(c+.445,f.w-.090)):
            count=max(2,int((b-a)/.194))
            for j in range(2,count-1):
                for z in (lo+(hi-lo)*.115,lo+(hi-lo)*.388):
                    x=a+(b-a)*j/count
                    near=first(f,x,z)
                    gap=first(f,x+(b-a)/count*.5,z)
                    assert near.startswith(B+"米白格栅细竖条"),(x,z,near)
                    assert gap.startswith(B+"通高格栅暗面"),(x,z,gap)
                    shutter_bar+=1
                    shutter_gap+=1
    return {"editable_meshes":len(obs),"replaced_ne_placeholders":col["替换粗门窗面"],
            "door_and_pier_rays":n,"vert_bar_rays":shutter_bar,"open_reveal_rays":shutter_gap,
            "face_count":sum(len(o.data.polygons) for o in obs)}


def verify(baseline, output, layers):
    bpy.ops.wm.open_mainfile(filepath=str(baseline))
    scene=bpy.context.scene
    scene.view_layers[0].update()
    def snapshot(scene):
        return {o.name:(o.data.name if o.data else None,o.parent.name if o.parent else None,
                        o.hide_render,o.hide_viewport,tuple((m.type,m.name,getattr(m,"vertex_group","")) for m in o.modifiers))
                for o in scene.objects}
    legacy=snapshot(scene)
    old=next(o for o in root_of(scene).children if "示意门窗" in o.name)
    oldkey=old.name
    original=oldkey,geometry_signature(old)
    bpy.ops.wm.open_mainfile(filepath=str(output))
    scene=bpy.context.scene
    scene.view_layers[0].update()
    col=bpy.data.collections[SCOPE]
    now=snapshot(scene)
    assert set(now)-set(legacy)==set(col.objects.keys()) and set(legacy)<=set(now)
    changed={k for k in legacy if legacy[k]!=now[k]}
    assert changed=={oldkey},changed
    assert now[oldkey][:-1]==legacy[oldkey][:-1] and now[oldkey][-1][:-1]==legacy[oldkey][-1]
    assert geometry_signature(scene.objects[oldkey])==original[1]
    # Previous east/north/older mask modifiers and their vertex groups are untouched.
    p=scene.objects[oldkey]
    group=p.vertex_groups[p.modifiers[-1].vertex_group]
    pts=[p.matrix_world@vv.co for vv in p.data.vertices]
    _,fs=dorm_frame(layers)
    for poly in p.data.polygons:
        selected=[any(m.group==group.index for m in p.data.vertices[i].groups) for i in poly.vertices]
        assert len(set(selected))==1
        c=sum((pts[i] for i in poly.vertices),Vector())/len(poly.vertices)
        def dist(k):
            a=fs[k];x=max(0.,min(a.w,(c-a.a).dot(a.v)))
            d=c-a.p(x,0.,c.z)
            return d.length
        assert selected[0]==(min(range(12),key=dist) in FACES)
    r=check_dorm17_northeast(scene,layers)
    r["unchanged_scene_objects"]=len(legacy)-1
    return scene,r


def preview(scene,layers,out):
    _,fs=dorm_frame(layers)
    f=fs[3]
    s=scene
    w=bpy.data.worlds.new("东北验证晴空")
    w.use_nodes=True
    w.node_tree.nodes["Background"].inputs["Color"].default_value=(.42,.50,.63,1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value=.70
    s.world=w
    l=bpy.data.objects.new("东北验证光",bpy.data.lights.new("东北验证光","SUN"))
    s.collection.objects.link(l)
    l.data.energy=2.55
    l.data.angle=math.radians(6.)
    l.rotation_euler=Vector((-.64,-.66,-.87)).to_track_quat("-Z","Y").to_euler()
    c=bpy.data.objects.new("东北验证相机",bpy.data.cameras.new("东北验证相机"))
    s.collection.objects.link(c)
    s.camera=c
    s.render.engine="CYCLES"
    s.cycles.samples=12
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.resolution_x=810
    s.render.resolution_y=900
    s.render.image_settings.file_format="PNG"
    for name,pos,aim,lens in (
        ("B021-northeast-street",(3.2,19.,2.8),(6.15,0.,8.1),40.),
        ("B021-northeast-height",(3.,65.,16.),(6.2,0.,26.),45.),
    ):
        c.location=f.p(*pos)
        c.rotation_euler=(f.p(*aim)-c.location).to_track_quat("-Z","Y").to_euler()
        c.data.lens=lens
        if name.endswith("height"):
            keep={l.name,c.name,root_of(s).name,"OSM 校园地表"}
            keep.update(o.name for o in root_of(s).children_recursive)
            for o in s.objects:
                if o.name not in keep:o.hide_render=True
        s.render.filepath=str(out/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    base,out,layers,dest=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index("--")+1:])
    data=read_layers(layers)
    scene,summary=verify(base,out,data)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"B021-northeast-verification.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    print("DORM17_NORTHEAST_REOPEN_PASS",summary,flush=True)
    preview(scene,data,dest)
