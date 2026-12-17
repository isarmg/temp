#!/usr/bin/env python3
"""Light and render the real campus scene, without saving over the input.

blender -b cugb-campus-integrated.blend -t 7 --python-exit-code 1 \
  --python render_cugb_campus_aerial.py -- --output campus-aerial.png

Only the camera, lighting and render settings change in the process.
"""
from argparse import ArgumentParser
from math import cos, sin, radians
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

BASE_SHA256 = "e27c90d4567a395257476c2736e461e875b649c2e84fe2980a8f19e938a3343c"
VIEWS = {
    # Azimuth from geographic north, elevation, sun azimuth and elevation, margins.
    "southeast": (166.5, 47.0, 131., 43., .046),
    "southwest": (188.7, 51.0, 126., 44., .048),
}


def bearing(azimuth, elevation):
    a, b = radians(azimuth), radians(elevation)
    return Vector((sin(a)*cos(b), cos(a)*cos(b), sin(b)))


def portrait_points(s):
    ground = s.objects.get("OSM 校园地表")
    if not ground:
        raise ValueError("Expected the editable CUGB campus scene")
    survey = [ground.matrix_world @ v.co for v in ground.data.vertices]
    platform=s.objects.get("校园与街区模型底板")
    if platform:
        survey.extend(platform.matrix_world@v.co for v in platform.data.vertices)
    for o in s.objects:
        if o.type != "MESH" or o.hide_render or not o.name.startswith("B"):
            continue
        bb = [o.matrix_world@Vector(v) for v in o.bound_box]
        if min(v.z for v in bb)<-3 or max(v.z for v in bb)<2.6:
            continue
        if any(not(-175<v.x<532 and -122<v.y<351 and -3<v.z<85) for v in bb):
            continue
        survey.extend(bb)
    # Show the campus-side road crossing/arrival, not off-site landmarks.
    survey.extend(Vector(p) for p in ((532.,-88.,0.),(545.,2.,0.),(543.,148.,0.),(532.,277.,0.)))
    return survey


def light(s, sun_az, sun_el):
    for o in s.objects:
        if o.type == "LIGHT":
            o.hide_render = True
    s.world = bpy.data.worlds.new("航拍 · 中午清透天光")
    s.world.use_nodes = True
    nt = s.world.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = False  # explicit Sun is the only directional source
    sky.sun_rotation = radians(90.-sun_az)
    sky.sun_elevation = radians(sun_el)
    sky.altitude = .20
    sky.air_density = .95
    sky.dust_density = .63
    sky.ozone_density = 1.02
    bg = nt.nodes.get("Background")
    bg.inputs["Strength"].default_value = .34
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    # Camera-only, neutral blue-grey backplate. No floor, sculpture or building
    # mesh is added; the original extent and solid model edge remain visible.
    camera_ray=nt.nodes.new("ShaderNodeLightPath")
    backdrop=nt.nodes.new("ShaderNodeBackground")
    backdrop.inputs["Color"].default_value=(.103,.145,.171,1.)
    backdrop.inputs["Strength"].default_value=.86
    switch=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(camera_ray.outputs["Is Camera Ray"],switch.inputs[0])
    nt.links.new(bg.outputs[0],switch.inputs[1])
    nt.links.new(backdrop.outputs[0],switch.inputs[2])
    nt.links.new(switch.outputs[0],nt.nodes.get("World Output").inputs["Surface"])
    lamp = bpy.data.lights.new("航拍 · 东南柔光", type="SUN")
    lamp.energy = 2.42
    lamp.angle = radians(1.22)
    lamp.color = (1., .95, .88)
    ob = bpy.data.objects.new(lamp.name, lamp)
    s.collection.objects.link(ob)
    ob.rotation_euler = (-bearing(sun_az,sun_el)).to_track_quat("-Z","Y").to_euler()


def camera(s, pts, cfg, aspect):
    az, el, _, _, margin = cfg
    qdir = bearing(az,el)
    triple = [(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)]
    target = Vector(((a+b)/2 for a,b in triple))
    target.z = 7.5
    orient = (-qdir).to_track_quat("-Z","Y")
    horiz = orient@Vector((1,0,0))
    vert = orient@Vector((0,1,0))
    plane_width = max((b-a) for a,b in triple)
    distance = plane_width*1.70
    u,v=[],[]
    for p in pts:
        rel=p-target
        z=distance-rel.dot(qdir)
        u.append(rel.dot(horiz)/z)
        v.append(rel.dot(vert)/z)
    fit=max(max(u)-min(u),(max(v)-min(v))*aspect)
    data=bpy.data.cameras.new("全校区航拍 · 透视相机")
    data.type="PERSP"
    data.sensor_fit="HORIZONTAL"
    data.sensor_width=36.
    data.clip_start=.65
    data.clip_end=6500.
    data.lens=(1-2*margin)*data.sensor_width/fit
    data.shift_x=(min(u)+max(u))/2*data.lens/data.sensor_width
    data.shift_y=(min(v)+max(v))/2*data.lens/data.sensor_width
    ob=bpy.data.objects.new(data.name,data)
    s.collection.objects.link(ob)
    ob.location=target+qdir*distance
    ob.rotation_euler=orient.to_euler()
    s.camera=ob
    bpy.context.view_layer.update()
    projected=[world_to_camera_view(s,ob,p) for p in pts]
    limits=[[round(fun(p[i] for p in projected),4) for fun in [min,max]] for i in range(2)]
    assert all(.02 <= z[0] < z[1] <= .98 for z in limits),limits
    print("CAMPUS CAMERA",
        tuple(round(x,3) for x in ob.location),
        tuple(round(x,4) for x in ob.rotation_euler),
        round(data.lens,2), "mm; frame extent",limits,flush=True)


def configure(s,width,height,samples,threads,preview):
    s.render.engine="CYCLES"
    s.cycles.device="CPU"
    s.cycles.samples=samples
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.072 if preview else .023
    s.cycles.adaptive_min_samples=6 if preview else min(20,samples)
    # Some distro Blender builds do not include CPU OIDN; never substitute AI.
    s.cycles.use_denoising=False
    s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=2
    s.cycles.transmission_bounces=2
    s.cycles.transparent_max_bounces=6
    s.cycles.volume_bounces=0
    s.render.threads_mode="FIXED"
    s.render.threads=threads
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    s.render.image_settings.file_format="PNG"
    s.render.image_settings.color_mode="RGB"
    s.render.image_settings.color_depth="8"
    s.render.image_settings.compression=29
    s.render.use_persistent_data=False
    s.view_settings.view_transform="AgX"
    s.view_settings.look="AgX - Medium High Contrast"
    s.view_settings.exposure=.045
    s.view_settings.gamma=1.


def main():
    parser=ArgumentParser()
    parser.add_argument("--output",type=Path,default=Path("cugb-campus-aerial.png"))
    parser.add_argument("--view",choices=tuple(VIEWS),default="southwest")
    parser.add_argument("--width",type=int,default=1920)
    parser.add_argument("--height",type=int,default=1080)
    parser.add_argument("--samples",type=int,default=52)
    parser.add_argument("--threads",type=int,default=7)
    parser.add_argument("--preview",action="store_true")
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    s=bpy.context.scene
    pts=portrait_points(s)
    cfg=VIEWS[a.view]
    # Ensure the script does not change any mesh settings, hide any mesh, or
    # persist a camera change to the published .blend.
    count = sum(o.type=="MESH" for o in s.objects)
    configure(s,a.width,a.height,a.samples,a.threads,a.preview)
    light(s,cfg[2],cfg[3])
    camera(s,pts,cfg,a.width/a.height)
    assert count==sum(o.type=="MESH" for o in s.objects)
    s.render.filepath=str(a.output.resolve())
    print("REAL MODEL RENDER",Path(bpy.data.filepath).name, len(pts), "framing points;",
          count,"unchanged mesh objects,",a.width,"x",a.height,flush=True)
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
