"""Static front and close views from the reopened teach4 QA model."""
from pathlib import Path
from math import radians
import sys,json,gzip
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach4_north import frame, SCOPE


def render(s,layers,out):
    f,_=frame(layers)
    assert bpy.data.collections.get(SCOPE)
    dest=Path(out).resolve()
    dest.mkdir(exist_ok=True)
    sky=bpy.data.worlds.new("教4北院验收天空")
    sky.use_nodes=True
    sky.node_tree.nodes['Background'].inputs['Color'].default_value=(.42,.51,.66,1)
    sky.node_tree.nodes['Background'].inputs['Strength'].default_value=.82
    s.world=sky
    mesh=bpy.data.meshes.new("教4北墙验收临时地")
    mesh.from_pydata([f.world(x,d,-.021) for x,d in ((-24,-35),(-24,45),(60,45),(60,-35))],[],[(0,1,2,3)])
    g=bpy.data.objects.new(mesh.name,mesh)
    s.collection.objects.link(g)
    m=bpy.data.materials.new("验收中性灰地")
    m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.275,.266,.248,1)
    g.data.materials.append(m)
    sun=bpy.data.objects.new("教4北墙检视斜光",bpy.data.lights.new("教4北墙检视斜光",'SUN'))
    s.collection.objects.link(sun)
    sun.data.angle=radians(5.0);sun.data.energy=2.15
    sun.rotation_euler=Vector((.44,-.64,-.93)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new('教4北院静帧',bpy.data.cameras.new('教4北院静帧'))
    s.collection.objects.link(cam)
    s.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=170
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
    s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
    for k,p,q,w,xy in (
      ('b029-north-recess',(17.4,0,7.74),(17.4,48,9.7),49,(1260,570)),
      ('b029-north-panel-and-window',(17.1,.08,8.15),(16.2,35,8.98),14.4,(975,995)),
    ):
        a,b=f.world(*p),f.world(*q)
        cam.location=b
        cam.rotation_euler=(a-b).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=w
        s.render.resolution_x,s.render.resolution_y=xy
        s.render.filepath=str(dest/(k+'.png'))
        bpy.ops.render.render(write_still=True)
        print('TEACH4_NORTH_PREVIEW',s.render.filepath)

if __name__=='__main__':
    a,b=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a,'rt') as p:layers=json.load(p)
    render(bpy.context.scene,layers,b)
