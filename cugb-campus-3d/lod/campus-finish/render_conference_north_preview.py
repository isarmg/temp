"""Two neutral static previews from the reopened B023 fixture."""
from pathlib import Path
import sys
from math import radians

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_conference_north import SCOPE, world


def preview(scene, out):
    assert bpy.data.collections.get(SCOPE)
    dest = Path(out).resolve()
    dest.mkdir(exist_ok=True, parents=True)
    sky = bpy.data.worlds.new("北塔检视 · 天光")
    sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs["Color"].default_value = (.42, .51, .64, 1)
    sky.node_tree.nodes["Background"].inputs["Strength"].default_value = .83
    scene.world = sky
    floor = bpy.data.meshes.new("隔离检验 · 临时地")
    floor.from_pydata([world(x,y,-.02) for x,y in [(-81,-50),(80,-50),(80,94),(-81,94)]],[],[(0,1,2,3)])
    ground = bpy.data.objects.new("隔离检验 · 临时地", floor)
    scene.collection.objects.link(ground)
    mat = bpy.data.materials.new("隔离检验 · 灰坪")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.27, .28, .28, 1)
    ground.data.materials.append(mat)
    lamp = bpy.data.objects.new("北塔检视 · 交角日光",bpy.data.lights.new("北塔检视 · 交角日光","SUN"))
    scene.collection.objects.link(lamp)
    lamp.data.energy = 2.25
    lamp.data.angle = radians(4.0)
    lamp.rotation_euler = Vector((-.63,-.30,-1.05)).to_track_quat('-Z','Y').to_euler()
    cam = bpy.data.objects.new("北塔检视 · 固定",bpy.data.cameras.new("北塔检视 · 固定"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.clip_end = 300
    cam.data.type = 'ORTHO'
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    for ID, p, q, k, (sx, sy) in (
        ("b023-northeast-tower", (13.3,32.5,25.2),(67,96,33.5),55,(1100,886)),
        ("b023-north-stone", (17.4,46.3,32),(42,96,33.0),11.1,(820,960)),
    ):
        a, b = world(*p), world(*q)
        cam.location = b
        cam.rotation_euler = (a-b).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale = k
        scene.render.resolution_x, scene.render.resolution_y = sx, sy
        scene.render.filepath = str(dest / (ID+".png"))
        bpy.ops.render.render(write_still=True)
        print('B023_PREVIEW',ID, scene.render.filepath)

if __name__=="__main__":
    [out] = sys.argv[sys.argv.index("--")+1:]
    preview(bpy.context.scene, out)
