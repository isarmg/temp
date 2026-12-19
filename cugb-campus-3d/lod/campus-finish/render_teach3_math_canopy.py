"""Render the actual reopened canopy at the western campus portal. No model writes."""
import gzip,json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from refine_teach3_math_canopy import reference,check_teach3_math_canopy

def render(output):
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    with gzip.open(HERE.parent/"conference-east/scope-layers.json.gz","rt") as stream:
        layers=json.load(stream)
    print(check_teach3_math_canopy(scene,layers),flush=True)
    root,wall,u=reference(scene,layers)
    keep={root,*root.children_recursive}
    for ob in scene.objects:
        if ob not in keep and not any(c.name.startswith("03 · 数理学院") for c in ob.users_collection):
            ob.hide_render=True
    bpy.ops.mesh.primitive_plane_add(size=40,location=wall.p(u,6,.022))
    b=bpy.context.object
    ground=bpy.data.materials.new("雨罩预览临时灰坪");ground.diffuse_color=(.31,.33,.33,1)
    b.data.materials.append(ground)
    lamp=bpy.data.lights.new("局部光源","SUN");lamp.energy=2;lamp.angle=.19
    lo=bpy.data.objects.new("局部光源",lamp);scene.collection.objects.link(lo)
    lo.rotation_euler=Vector((.50,.61,-.78)).to_track_quat("-Z","Y").to_euler()
    w=bpy.data.worlds.new("局部预览环境");w.use_nodes=True;scene.world=w
    node=w.node_tree.nodes["Background"]
    node.inputs["Color"].default_value=(.59,.69,.86,1);node.inputs["Strength"].default_value=.62
    cam=bpy.data.objects.new("数理学院门近景",bpy.data.cameras.new("数理学院门近景"))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=wall.p(u-4.2,8.3,4.05)
    cam.rotation_euler=(Vector(wall.p(u+.14,.31,1.97))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO";cam.data.ortho_scale=6.25
    scene.render.engine="CYCLES";scene.cycles.samples=42;scene.cycles.use_denoising=False
    scene.render.resolution_x=1120;scene.render.resolution_y=890;scene.render.resolution_percentage=100
    scene.render.use_border=False;scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(Path(output).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
