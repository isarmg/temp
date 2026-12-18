#!/usr/bin/env python3
"""Reproducible 30 s / 900 frame native Blender campus flythrough.

Calibrated in the isarmg/temp campus coordinate frame (EPSG 32650); the
caller pins an audited .blend, named landmarks are checked, and the source
file is never overwritten. The default baseline below is dc547e8daf4d.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
import hashlib
import re
from json import dump
from math import cos, sin, radians, hypot, floor, acos, degrees
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree

FPS=30
LAST=900
BASE="87f7fcaea00ebe0186455c62e81704081765b726c150ecd7e439e7c60addd829"
# Seconds, east / north / height in metres of the official campus scene.
# Roads: East Gate central opening, winter plaza diagonal, stadium north edge,
# Zhongbei Road, north gate exterior loop and the dining centre north entrance.
PATH=[
 (0.,536.8,10.65,1.82),(1.21,520.1,10.6,2.13),(2.03,505.4,11.35,3.25),
 (2.87,488.2,16.58,6.1),(3.58,469.0,24.15,9.15),(4.45,452.40,44.19,12.55),
 (5.61,431.91,71.29,14.5),(6.76,412.27,100.74,15.78),(7.73,394.65,127.5,17.0),
 (8.57,361.0,128.72,17.05),(10.40,273.0,125.15,16.65),(12.54,154.8,121.54,15.45),
 (13.27,130.1,123.86,14.8),(14.13,130.47,151.18,14.0),(16.13,130.28,223.86,14.3),
 (17.70,129.32,280.80,12.65),(18.64,128.46,310.28,6.70),
 (19.62,126.77,328.61,3.12),(20.38,126.62,340.43,3.10),
 (21.47,129.18,347.20,3.83),(22.26,132.10,344.65,3.67),
 (23.16,132.29,333.05,3.33),(23.70,131.17,320.00,7.00),
 (24.19,130.37,295.10,10.90),(24.70,129.73,264.10,15.50),
 (25.19,129.11,240.3,16.70),(25.75,111.59,231.61,15.93),
 (26.91,61.60,231.72,13.55),(27.65,23.78,234.13,11.47),
 (28.30,-7.00,238.05,9.58),(28.92,-34.37,241.86,6.83),
 (29.49,-58.69,242.20,3.40),(29.966666667,-66.80,241.40,2.25),
]
# Unwrapped yaw (0 north, 90 east), camera elevation and focal length.
# The single editorial cut is intentional; route position remains continuous.
CUT=612
AIM_IN=[
 (0.,270.,.15,25.),(1.20,271.,-1.1,24.5),(2.00,269.,-3.0,24.0),
 (2.87,292.,-9.1,23.),(3.58,313.,-10.4,22.5),(4.85,325.,-11.3,23.2),
 (6.62,324.,-15.0,22.5),(7.92,287.,-18.7,22.),(8.85,257.,-21.4,21.6),
 (10.67,258.,-16.1,23.),(12.32,274.,-9.3,25.),(13.96,341.,-8.6,23.7),
 (15.63,359.,-6.4,24.6),(18.1,363.,-4.06,26.),(18.82,364.,-8.46,25.7),
 (19.43,370.,-18.3,25.4),(19.87,383.,-27.8,25.2),
 (20.4,390.,-30.5,24.6),
]
AIM_OUT=[
 (20.35,150.,18.,17.),(20.87,168.,11.0,17.4),(21.44,178.5,8.0,16.5),
 (22.27,194.0,8.,16.7),(22.90,188.3,4.75,19.5),(23.43,181.,-3.6,21.7),
 (24.48,200.,-15.,23.3),(25.65,267.,-15.8,23.5),(26.84,271.,-13.,23.8),
 (27.55,267.,-13.0,24.0),(28.30,244.,-10.0,25.0),
 (29.02,205.,-3.0,27.0),(29.966666667,166.6,5.15,30.0),
]
DEFAULT_STILLS=(1,111,265,443,646,900)
TIMING_ANCHORS=(1,111,265,443,CUT,646,900)


class MonotonicCurve:
    """Piecewise cubic Hermite with shape-preserving and resting endpoints."""
    def __init__(self, keys, stop=True):
        self.t=[k[0] for k in keys]
        self.fields=[]
        dh=[b-a for a,b in zip(self.t,self.t[1:])]
        for column in zip(*(k[1:] for k in keys)):
            slope=[(b-a)/dx for a,b,dx in zip(column,column[1:],dh)]
            d=[0. if stop else slope[0]]
            for j,(a,b) in enumerate(zip(slope,slope[1:])):
                if a*b<=0.:
                    d.append(0.)
                else:
                    w=2*dh[j+1]+dh[j]
                    q=dh[j+1]+2*dh[j]
                    d.append((w+q)/(w/a+q/b))
            d.append(0. if stop else slope[-1])
            self.fields.append((column,d))
    def at(self,t):
        t=max(self.t[0],min(self.t[-1],t))
        j=min(len(self.t)-2,max(0,bisect_right(self.t,t)-1))
        dt=self.t[j+1]-self.t[j]
        u=(t-self.t[j])/dt
        h00=2*u**3-3*u*u+1
        h10=u**3-2*u*u+u
        h01=-2*u**3+3*u*u
        h11=u**3-u*u
        return tuple(a[j]*h00+d[j]*dt*h10+a[j+1]*h01+d[j+1]*dt*h11
                     for a,d in self.fields)


def direction(heading,pitch):
    a,b=radians(heading),radians(pitch)
    return Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b)))


def retimed_seconds(path, aim_in, aim_out):
    """Redistribute time without moving a single route spline or anchor camera.

    The p-norm apportions extra time to fast translation or turning and avoids
    a hard knee. Exact editorial cut, gate view, and storyboard frames stay put.
    """
    times=[i/FPS for i in range(LAST)]
    xyz=[Vector(path.at(t)) for t in times]
    dirs=[direction(*(aim_in if f<CUT else aim_out).at(t)[:2])
          for f,t in enumerate(times,1)]
    weights=[]
    for i in range(1,LAST):
        speed=(xyz[i]-xyz[i-1]).length*FPS
        angle=degrees(acos(max(-1.,min(1.,dirs[i-1].dot(dirs[i])))))*FPS if i+1!=CUT else 0.
        weights.append((speed/50.)**8+(angle/72.)**8)
    result=[]
    for start,end in zip(TIMING_ANCHORS,TIMING_ANCHORS[1:]):
        n=end-start
        v=weights[start-1:end-1]
        lo,hi=0.,1.
        for _ in range(32):
            c=(lo+hi)/2.
            if sum((c**8+w)**.125 for w in v)>n:hi=c
            else:lo=c
        smooth=((lo+hi)/2.)**8
        widths=[(smooth+w)**.125 for w in v]
        ratio=n/sum(widths)
        grid=[0.]
        for d in widths:grid.append(grid[-1]+d*ratio)
        for i in range(n):
            k=min(len(widths)-1,bisect_right(grid,float(i))-1)
            u=(i-grid[k])/(grid[k+1]-grid[k])
            result.append((start-1+k+u)/FPS)
    result.append(times[-1])
    assert all(abs(result[f-1]-times[f-1])<1e-10 for f in TIMING_ANCHORS)
    return result


def poses():
    p=MonotonicCurve(PATH)
    a,b=MonotonicCurve(AIM_IN,stop=False),MonotonicCurve(AIM_OUT,stop=False)
    result=[]
    last=None
    for f,t in enumerate(retimed_seconds(p,a,b),1):
        route=a if f<CUT else b
        y,e,l=route.at(t)
        y0=route.at(t-.033334)[0]
        y1=route.at(t+.033334)[0]
        roll=max(-1.62,min(1.62,-.065*(y1-y0)*15.))
        q=direction(y,e).to_track_quat("-Z","Y")@Quaternion((0,0,-1),radians(roll))
        if last is not None and q.dot(last)<0.:q.negate()
        last=q
        result.append((Vector(p.at(t)),q,l,y,e))
    return result


def visible(ob):
    return not ob.hide_render and not (ob.users_collection and all(c.hide_render for c in ob.users_collection))


def obstacle_bvh(s, ps, dg):
    size=5.
    groups=defaultdict(list)
    for p,q in zip(ps,ps[1:]):
        for t in (0.,.25,.5,.75,1.):
            v=p[0].lerp(q[0],t)
            groups[(floor(v.x/size),floor(v.y/size))].append(tuple(v))
    vs,fs=[],[]
    n=0
    pad=.76
    blo,bhi=[[f(q[0][i] for q in ps) for i in range(3)] for f in (min,max)]
    for ob in s.objects:
        if ob.type!="MESH" or not visible(ob) or not ob.data.polygons:
            continue
        box=[ob.matrix_world@Vector(v) for v in ob.bound_box]
        (lo,hi)=[[f(v[i] for v in box) for i in range(3)] for f in (min,max)]
        if any(hi[i]<blo[i]-pad or lo[i]>bhi[i]+pad for i in range(3)):
            continue
        k=pad
        hit=False
        for i in range(floor((lo[0]-k)/size),floor((hi[0]+k)/size)+1):
            for j in range(floor((lo[1]-k)/size),floor((hi[1]+k)/size)+1):
                pts=groups.get((i,j),())
                if any(all(lo[q]-k<=v[q]<=hi[q]+k for q in (0,1,2)) for v in pts):
                    hit=True
                    break
            if hit:break
        if not hit:continue
        e=ob.evaluated_get(dg)
        faces=e.data.polygons
        index=len(vs)
        vs.extend(e.matrix_world@v.co for v in e.data.vertices)
        fs.extend(tuple(index+j for j in face.vertices) for face in faces)
        n+=1
    assert fs
    return BVHTree.FromPolygons(vs,fs),n,len(fs)


def anchors(s):
    found={}
    for key,needle in (
      ("east_gate_camera","04 · 东门视线与教五楼"),
      ("north_gate_beam","中北门 · 门梁 · 主承重横梁"),
      ("dining_hall","B036 · 餐饮中心 · w627109330"),
      ("dining_entry_camera","餐饮中心 · 北门及银白格栅题字"),
      ("stadium","pitch · w171762250"),
      ("diagonal","东门斜路 · 连续车步共享灰面")
    ):
        o=s.objects.get(needle)
        if not o:
            raise ValueError("Missing route landmark: "+needle)
        found[key]=o
    return found


def verify(s,ps,out):
    found=anchors(s)
    dg=bpy.context.evaluated_depsgraph_get()
    tree,obstacles,polygons=obstacle_bvh(s,ps,dg)
    target_radius=.39
    dangers=[]
    vmin=float('inf')
    speeds=[]
    for i,(p,*_) in enumerate(ps):
        prev=ps[i-1][0] if i else p
        checks=[(1.,p)]
        if i:
            checks.extend((u,prev.lerp(p,u)) for u in (.25,.50,.75))
        for u,probe in checks:
            nearest=tree.find_nearest(probe,.76)
            if nearest[0] is None:continue
            vmin=min(vmin,nearest[3])
            if nearest[3]<target_radius:
                dangers.append((round(i+u,2),"clearance",tuple(round(v,3) for v in probe),round(nearest[3],4)))
        if i==0:continue
        d=p-prev
        speeds.append(d.length*FPS)
        if d.length and tree.ray_cast(prev,d.normalized(),d.length)[0] is not None:
            dangers.append((i+1,"crossing",tuple(round(v,3) for v in p)))
    north_rays=[i+1 for i,(p,*_) in enumerate(ps) if 334.13<p.y<336.08]
    assert north_rays and min(ps[f-1][0].z for f in north_rays)>2.85
    assert max(ps[f-1][0].z for f in north_rays)<4.41
    assert 125.<ps[0][0].x-ps[389][0].x and ps[0][0].x>531.
    dining=found["dining_hall"]
    box=[dining.matrix_world@Vector(v) for v in dining.bound_box]
    last=ps[-1][0]
    assert 12.<last.y-max(v.y for v in box)<29. and min(v.x for v in box)<last.x<max(v.x for v in box)
    dining_camera=found["dining_entry_camera"]
    assert (last-dining_camera.matrix_world.translation).length<1.25
    dining_facing=dining_camera.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
    assert ((ps[-1][1]@Vector((0.,0.,-1.))).dot(dining_facing))>.997
    pace=[]
    for i in range(1,len(ps)):
        if i+1==CUT:continue
        a,b=ps[i-1][1],ps[i][1]
        pace.append(degrees(2*acos(min(1.,abs(a.dot(b)))))*FPS)
    assert max(pace)<79.,max(pace)
    assert max(speeds)<52.,max(speeds)
    result=dict(frames=LAST,fps=FPS,duration_sec=LAST/FPS,
        camera_path_metres=round(sum(speeds)/FPS,2),fastest_mps=round(max(speeds),2),
        max_deg_per_sec_excluding_cut=round(max(pace),2),
        editorial_cut_frame=CUT,body_clearance_m=target_radius,
        clearance_sample_count=LAST+3*(LAST-1),timing_anchors=list(TIMING_ANCHORS),
        objects_tested=obstacles,polygons_tested=polygons,collisions=dangers,
        northgate_crossing_frames=north_rays,
        minimum_observed_clearance=(round(vmin,3) if vmin!=float('inf') else '>=0.76'),
        start_m=list(ps[0][0]), finish_m=list(last),
        samples=[[i,list(p),round(y,2),round(e,2),round(l,2)] for i,(p,_,l,y,e) in enumerate(ps,1)])
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8") as f:
        dump(result,f,ensure_ascii=False,indent=1)
    print("NATIVE CLEARANCE",obstacles,"objects,",polygons,"faces;", len(dangers),"failed samples;",flush=True)
    print("NATIVE CAMERA", round(sum(speeds)/FPS,1),"m, peak",round(max(speeds),1),"m/s,",
          round(max(pace),1),"deg/s excluding frame",CUT,"cut",flush=True)
    if dangers:
        raise ValueError(dangers[:20])


def apply_camera(s,ps):
    data=bpy.data.cameras.new("校园漫游 · 30 s")
    data.sensor_fit="HORIZONTAL"
    data.sensor_width=36.
    data.clip_start=.09
    data.clip_end=2200.
    ob=bpy.data.objects.new(data.name,data)
    ob.rotation_mode="QUATERNION"
    s.collection.objects.link(ob)
    s.camera=ob
    for i,(p,q,l,*_) in enumerate(ps,1):
        ob.location=p;ob.rotation_quaternion=q;data.lens=l
        ob.keyframe_insert("location",frame=i)
        ob.keyframe_insert("rotation_quaternion",frame=i)
        data.keyframe_insert("lens",frame=i)
    for id in (ob,data):
        act=id.animation_data.action if id.animation_data else None
        for fc in getattr(act,"fcurves",[]):
            for point in fc.keyframe_points:
                point.interpolation="LINEAR"
    s.frame_start=1
    s.frame_end=LAST
    s.render.fps=FPS
    s.render.fps_base=1.
    return ob


def setup_light(s):
    for o in s.objects:
        if o.type=="LIGHT":
            o.hide_render=True
    s.world=bpy.data.worlds.new("校园漫游 · 晴昼")
    s.world.use_nodes=True
    n,l=s.world.node_tree.nodes,s.world.node_tree.links
    sky=n.new("ShaderNodeTexSky");sky.sky_type="NISHITA";sky.sun_disc=False
    sky.sun_rotation=radians(90.-126.)
    sky.sun_elevation=radians(44.)
    sky.altitude=.2
    sky.air_density=.95
    sky.dust_density=.63
    sky.ozone_density=1.02
    bg=n.get("Background");bg.inputs["Strength"].default_value=.34
    l.new(sky.outputs[0],bg.inputs["Color"])
    lamp=bpy.data.lights.new("漫游日照 · 东南",type="SUN")
    lamp.energy=2.42;lamp.angle=radians(1.22);lamp.color=(1.,.95,.88)
    o=bpy.data.objects.new(lamp.name,lamp)
    s.collection.objects.link(o)
    o.rotation_euler=(-direction(126.,44.)).to_track_quat("-Z","Y").to_euler()
    s.view_settings.view_transform="AgX"
    s.view_settings.look="AgX - Medium High Contrast"
    s.view_settings.exposure=.045
    s.render.film_transparent=False


def settings(s,a):
    s.render.engine="CYCLES" if a.engine=="cycles" else "BLENDER_EEVEE_NEXT"
    if a.engine=="cycles":
        s.cycles.device="CPU"
        s.cycles.samples=a.samples
        s.cycles.use_adaptive_sampling=True
        s.cycles.adaptive_min_samples=max(1,min(a.samples,10))
        s.cycles.adaptive_threshold=.049
        s.cycles.use_denoising=a.native_denoise
        if a.native_denoise:
            try:
                s.cycles.denoiser="OPENIMAGEDENOISE"
            except TypeError as e:
                raise RuntimeError("This Blender build lacks OIDN; omit --native-denoise or use a build with OIDN") from e
            s.cycles.denoising_input_passes="RGB_ALBEDO_NORMAL"
            s.cycles.denoising_prefilter="ACCURATE"
        s.cycles.max_bounces=3
        s.cycles.diffuse_bounces=1
        s.cycles.glossy_bounces=1
        s.cycles.transmission_bounces=2
        s.cycles.transparent_max_bounces=5
        s.cycles.volume_bounces=0
    else:
        s.eevee.taa_render_samples=a.samples
    s.render.threads_mode="FIXED"
    s.render.threads=a.threads
    s.render.resolution_x=a.width
    s.render.resolution_y=a.height
    s.render.resolution_percentage=100
    s.render.use_motion_blur=False
    s.render.use_persistent_data=True


def main():
    p=ArgumentParser()
    p.add_argument("--audit",type=Path)
    p.add_argument("--stills",type=Path)
    p.add_argument("--keyframes",nargs="+",type=int,default=list(DEFAULT_STILLS))
    p.add_argument("--frames",type=Path,help="frame-%04d.jpg sequence for FFmpeg, resumable with start and end")
    p.add_argument("--start",type=int,default=1)
    p.add_argument("--end",type=int,default=LAST)
    p.add_argument("--width",type=int,default=1920)
    p.add_argument("--height",type=int,default=1080)
    p.add_argument("--samples",type=int,default=20)
    p.add_argument("--threads",type=int,default=7)
    p.add_argument("--engine",choices=("cycles","eevee"),default="cycles")
    p.add_argument("--expect-baseline",action="store_true")
    p.add_argument("--baseline-sha256",help="Explicit SHA-256 of the authorized official baseline")
    p.add_argument("--native-denoise",action="store_true",help="Enable OIDN when supported by the Blender build")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1<=a.start<=a.end<=LAST or not all(1<=n<=LAST for n in a.keyframes):
        p.error("Frame numbers are 1–900")
    if a.expect_baseline and a.baseline_sha256:
        p.error("Select either the default baseline or an explicit baseline SHA-256")
    digest=a.baseline_sha256 or (BASE if a.expect_baseline else None)
    if digest:
        if not re.fullmatch(r"[0-9a-f]{64}",digest):
            p.error("Expected a lower-case 64-digit SHA-256")
        with Path(bpy.data.filepath).open("rb") as f:
            actual=hashlib.file_digest(f,"sha256").hexdigest()
        if actual!=digest:
            raise ValueError(f"Official baseline mismatch: requested {digest}; got {actual}")
    s=bpy.context.scene
    anchors(s)
    ps=poses()
    if a.audit:
        verify(s,ps,a.audit)
    if a.stills is None and a.frames is None:
        return
    count=sum(o.type=="MESH" for o in s.objects)
    apply_camera(s,ps)
    setup_light(s)
    settings(s,a)
    assert count==sum(o.type=="MESH" for o in s.objects)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        s.render.image_settings.file_format="PNG"
        s.render.image_settings.color_mode="RGB"
        for f in sorted(set(a.keyframes)):
            s.frame_set(f)
            s.render.filepath=str((a.stills/f"frame-{f:04d}.png").resolve())
            print("NATIVE FRAME",f, tuple(round(v,3) for v in s.camera.location), flush=True)
            bpy.ops.render.render(write_still=True)
    if a.frames:
        a.frames.mkdir(parents=True,exist_ok=True)
        s.render.image_settings.file_format="JPEG"
        s.render.image_settings.color_mode="RGB"
        s.render.image_settings.quality=94
        s.render.filepath=str((a.frames/"frame-").resolve())
        s.frame_start,s.frame_end=a.start,a.end
        bpy.ops.render.render(animation=True)


if __name__=="__main__":
    main()
