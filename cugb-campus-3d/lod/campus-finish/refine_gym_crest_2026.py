"""B005's current painted center-court crest, verified against the 2026 venue photo."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

SCENE_ID=81848569
GROUP="B005 · 篮球馆校徽 · 2026地板漆"
PANO="https://www.cugb.edu.cn/pano/tyg/"
PHOTO="https://tyg.cugb.edu.cn/upload/resources/image/2026/03/24/301499.jpg"
AI="https://cms.cugb.edu.cn/vis/upload/resources/file/xhgf/12.ai"
WIDTH=3.60
Z=.0128
OLD=("中圈蓝边","中圈内白线","中线")

# Approximate thin white keyline following the photographed painted silhouette,
# not an official asset contour. Coordinates are in the public PDF page basis.
DOC_CENTER=(422.9668,297.6400)
DOC_WIDTH=227.8550
UNDERLAY=(
    ((307.7,212.1),(307.7,209.4),(309.0,207.7),(312.1,207.8)),
    ((312.1,207.8),(314.2,208.0),(317.3,209.2),(319.7,208.4)),
    ((319.7,208.4),(319.7,202.5),(319.7,197.7),(323.8,197.8)),
    ((323.8,197.8),(334.3,198.5),(342.9,201.7),(349.8,207.0)),
    ((349.8,207.0),(369.2,189.4),(395.0,179.3),(423.0,179.45)),
    ((423.0,179.45),(451.4,179.34),(477.0,189.4),(496.2,207.0)),
    ((496.2,207.0),(504.0,201.0),(513.4,198.2),(522.15,197.8)),
    ((522.15,197.8),(526.25,197.5),(526.20,202.2),(526.20,208.4)),
    ((526.20,208.4),(529.3,209.3),(532.0,208.0),(534.0,207.8)),
    ((534.0,207.8),(536.4,207.6),(538.23,209.7),(538.23,212.1)),
    ((538.23,212.1),(538.23,244.0),(538.23,277.0),(538.23,308.6)),
    ((538.23,308.6),(538.0,356.8),(496.8,415.6),(423.0,415.7)),
    ((423.0,415.7),(348.2,415.7),(308.0,356.8),(307.7,308.6)),
    ((307.7,308.6),(307.7,276.0),(307.7,246.0),(307.7,212.1)),
)


def targets():
    out=[]
    for s in bpy.data.scenes:
        if "篮球馆" not in s.name:
            continue
        out.extend((s,c) for c in s.collection.children if c.get("场景 ID")==SCENE_ID
                   and str(c.get("官方全景","")).rstrip("/")==PANO.rstrip("/"))
    if len(out)!=1:
        raise ValueError("Expected exactly one scene from official panorama 81848569")
    return out[0]


def linear(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4


def paint(name,rgb):
    diffuse=tuple(linear(x) for x in rgb)+(1,)
    m=bpy.data.materials.new(name)
    m.diffuse_color=diffuse
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value=diffuse
    bs.inputs["Roughness"].default_value=.36
    return m


def surface(c,name,rings,material,z):
    mesh=bpy.data.meshes.new(name)
    vertices=[(x,y,z) for ring in rings for x,y in ring]
    faces=[]; i=0
    for ring in rings:
        faces.append(tuple(range(i,i+len(ring))))
        i+=len(ring)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    mesh.materials.append(material)
    ob=bpy.data.objects.new(name,mesh)
    c.objects.link(ob)
    ob.visible_shadow=False
    return ob


def backing(c,material):
    outline=[]
    for p,a,b,q in UNDERLAY:
        for i in range(20):
            t=i/20
            w=1-t
            x,y=(w**3*p[k]+3*w*w*t*a[k]+3*w*t*t*b[k]+t**3*q[k] for k in (0,1))
            outline.append(((x-DOC_CENTER[0])*WIDTH/DOC_WIDTH,(DOC_CENTER[1]-y)*WIDTH/DOC_WIDTH))
    return surface(c,"校徽按实景·近白描边底漆", [outline[::-1]],material,Z)


def add_midline(c,material):
    # End just beneath the backing. There is no additional visible FIBA-circle ring.
    near,far=-1.849,1.849
    return surface(c,"中线 · 徽志处断开", [
        [(-.025,-7.50),(.025,-7.50),(.025,near),(-.025,near)],
        [(-.025,far),(.025,far),(.025,7.50),(-.025,7.50)],
    ],material,Z-.00007)


def apply_gym_crest():
    from campus_crest import add_crest
    scene,parent=targets()
    if bpy.data.collections.get(GROUP):
        raise ValueError("Basketball crest already exists")
    prev=[o for o in parent.all_objects if any(o.name==n or o.name.startswith(n+".") for n in OLD)]
    if len(prev)!=3:
        raise ValueError(f"Unexpected previous painted lines: {[o.name for o in prev]}")
    c=bpy.data.collections.new(GROUP)
    parent.children.link(c)
    c["官方现状实照"]=PHOTO
    c["精确矢量"]=AI
    c["官方全景场景 ID"]=SCENE_ID
    c["时相说明"]="2026馆方照片为现状，早期全景中的圆形旧徽不作为当前地板图样。"
    c["落位说明"]="馆方照片相对边线（28×15m模型锚）透视估宽约3.60m；场地中心，−Y看向+Y时正读；不是测绘。"
    c["表现说明"]="蓝色官方矢量轮廓及白字，加实景可见薄白外衬；均为平贴木地板原生可编辑几何。"
    blue=paint("B005中圈地质蓝漆",(.018,.222,.466))
    blue_shader=next(n for n in blue.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    blue_shader.inputs["Roughness"].default_value=.47
    blue_shader.inputs["Specular IOR Level"].default_value=.22
    white=paint("B005校徽与中线近白地漆",(.88,.91,.89))
    backing(c,white)
    add_midline(c,white)
    objects=add_crest(c,"B005 · 2026现行校徽",Matrix.Identity(4),WIDTH,blue,white,layer_gap=.000012)
    for ob in objects:
        if ob is not None:
            # Bake this planar translation into vertices independently of the active scene.
            for v in ob.data.vertices:
                v.co.z += Z+.00016
            ob.data.update()
            ob.visible_shadow=False
    for o in prev:
        o.hide_render=o.hide_viewport=True
    return c


def check_gym_crest():
    scene,parent=targets()
    c=bpy.data.collections[GROUP]
    new=list(c.objects)
    assert len(new)==4 and set(new).issubset(set(parent.all_objects))
    assert all(o.type=="MESH" and not o.hide_render and not o.visible_shadow for o in new)
    assert all(all(n.type!="TEX_IMAGE" for n in m.node_tree.nodes) for o in new for m in o.data.materials)
    assert c["官方全景场景 ID"]==SCENE_ID and c["官方现状实照"]==PHOTO
    assert [s for s in bpy.data.scenes if any(o.name in s.objects for o in new)]==[scene]
    old=[o for o in parent.all_objects if any(o.name==n or o.name.startswith(n+".") for n in OLD)]
    assert len(old)==3 and all(o.hide_render and o.hide_viewport for o in old)
    real=[o for o in new if "2026现行校徽" in o.name]
    assert len(real)==2
    assert all(len(o.data.polygons)>0 for o in real)
    for ob in new:
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            assert Z-.00009<=p.z<=Z+.0012, (ob.name,p.z)
    blue=next(o for o in real if any("地质蓝" in m.name for m in o.data.materials))
    v=[blue.matrix_world@p.co for p in blue.data.vertices]
    dx=min(p.x for p in v),max(p.x for p in v)
    dy=min(p.y for p in v),max(p.y for p in v)
    assert abs(dx[1]-dx[0]-WIDTH)<.005 and abs(sum(dx))<.005 and abs(sum(dy))<.09
    # Locate the paint from the actual selected room. No original ring sits above paint.
    if bpy.context.window:
        old_scene=bpy.context.window.scene
        bpy.context.window.scene=scene
    else:
        old_scene=None
    try:
        graph=bpy.context.evaluated_depsgraph_get()
        at=[
            (0.,0.,"2026现行校徽"),(0.,-6.,"中线"),(0.,6.,"中线"),
            (-.25,-.20,"校徽"),(.25,-.20,"校徽"),(0.,1.30,"2026现行校徽"),
        ]
        for x,y,label in at:
            hit,p,*_,ob,_=scene.ray_cast(graph,Vector((x,y,.20)),Vector((0,0,-1)),distance=.21)
            assert hit and ob in new and label in ob.name,(x,y,ob.name if ob else None)
    finally:
        if old_scene is not None:
            bpy.context.window.scene=old_scene
    return {"official_scene":SCENE_ID,"native_editable_meshes":len(new),"paint_width_m":round(dx[1]-dx[0],4),"rays_visible":len(at),"scene_total":len(bpy.data.scenes)}


def prepare_preview(scene,path):
    lens=bpy.data.cameras.new("当前校徽验收")
    cam=bpy.data.objects.new("当前校徽验收",lens)
    scene.collection.objects.link(cam)
    cam.location=(1.10,-5.20,8.10)
    cam.rotation_euler=(Vector((0,0,.01))-cam.location).to_track_quat("-Z","Y").to_euler()
    lens.lens=46
    scene.camera=cam
    scene.render.engine="CYCLES";scene.cycles.samples=35;scene.cycles.use_denoising=False
    scene.render.resolution_x=1160;scene.render.resolution_y=925
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
    scene.render.filepath=str(path)
    if bpy.context.window:
        bpy.context.window.scene=scene
    bpy.ops.render.render(write_still=True,scene=scene.name)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--helper-dir",type=Path)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--preview",type=Path)
    parser.add_argument("--check",action="store_true")
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if a.helper_dir:
        sys.path.insert(0,str(a.helper_dir.resolve()))
    if not a.check:
        apply_gym_crest()
    print(json.dumps(check_gym_crest(),ensure_ascii=False))
    if a.out:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    if a.preview:
        prepare_preview(targets()[0],a.preview.resolve())
