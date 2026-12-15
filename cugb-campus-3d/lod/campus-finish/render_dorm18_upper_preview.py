"""Static geometry proof for B013 (one south overview and one joint detail)."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm18_south import frame, read_layers
from refine_dorm18_upper import SCOPE


def preview(s, full, dest):
    f, _ = frame(full)
    assert bpy.data.collections.get(SCOPE)
    out = Path(dest).resolve()
    out.mkdir(exist_ok=True)
    sky = bpy.data.worlds.new("学18高竖栅 · 检验天光")
    sky.use_nodes = True
    sky.node_tree.nodes['Background'].inputs['Color'].default_value = (.40,.52,.71,1)
    sky.node_tree.nodes['Background'].inputs['Strength'].default_value = .78
    s.world = sky
    ground=bpy.data.meshes.new("学18独立验收临时地")
    ground.from_pydata([f.p(x,d,-.020) for x,d in [(-40,-24),(-40,70),(83,70),(83,-24)]],[],[(0,1,2,3)])
    g=bpy.data.objects.new("学18独立验收临时地",ground)
    s.collection.objects.link(g)
    mat=bpy.data.materials.new("学18验收中灰坪")
    mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.265,.27,.270,1)
    g.data.materials.append(mat)
    sun=bpy.data.objects.new("学18验收合成太阳",bpy.data.lights.new("学18验收合成太阳","SUN"))
    s.collection.objects.link(sun)
    sun.data.energy=2.25;sun.data.angle=radians(4.5)
    sun.rotation_euler=Vector((-.59,.49,-.93)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("学18高栅检视",bpy.data.cameras.new("学18高栅检视"))
    s.collection.objects.link(cam)
    s.camera=cam
    cam.data.type="ORTHO";cam.data.clip_end=300
    s.render.engine="CYCLES";s.cycles.samples=24;s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    for name,p,q,k,res in (
      ("b013-south-upper-overview",(22.18,.12,22.35),(27,54,24.65),54,(1120,962)),
      ("b013-south-upper-high-rails",(24.15,.56,21.9),(27.5,21.2,22.6),11.9,(1000,712)),
    ):
        a,b=f.p(*p),f.p(*q)
        cam.location=b
        cam.rotation_euler=(a-b).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=k
        s.render.resolution_x,s.render.resolution_y=res
        s.render.filepath=str(out/(name+".png"))
        bpy.ops.render.render(write_still=True)
        print("B013_UPPER_PREVIEW",s.render.filepath)


if __name__=="__main__":
    model, output=sys.argv[sys.argv.index("--")+1:]
    preview(bpy.context.scene,read_layers(model),output)
