"""Teach 2 SE corner: re-cut the model at the photographed physical joints."""
import argparse
import gzip
import json
import math
from pathlib import Path
import sys
from statistics import mean
import bpy
from mathutils import Vector

VIEW=("教2 · 东南角近景和真实开启窗扇",(456.3,174.8,2.55),(450.0,186.3,4.3),27)
TITLE="教2 · 东南角真实窗扇和石构转角"
SIDE="教2 · 砖红端楼浅格窗 · "

def get_geometry(scene,layers):
    from refine_teaching_1 import Front
    from refine_teaching24_ends import faces,SCOPE
    e=faces(layers)["B009"]
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B009"]
    q=row["polygon"][0]
    s=Front(q[6],q[5])
    assert (e.a-s.p(s.w,0,0)).length<.001
    owner,=[o for o in scene.objects if o.get("档案编号")=="B009"]
    east=next(c for c in bpy.data.collections[SCOPE].children if c.name.startswith("B009"))
    main=next(c for c in scene.collection.children_recursive if c.name.startswith("12 · 教2与教4"))
    south=next(c for c in main.children if c.name.startswith("B009")).children[0]
    return s,e,owner,south,east

def udz(p,face):
    d=p-face.a
    return d.dot(face.v),d.dot(face.n),p.z

def cuboids(o):
    assert len(o.data.vertices)%8==0 and len(o.data.vertices)//8==len(o.data.polygons)//6
    return [[o.matrix_world@v.co for v in o.data.vertices[i:i+8]] for i in range(0,len(o.data.vertices),8)]

def selection(o,face):
    return [j for j,pts in enumerate(cuboids(o)) if
            (lambda u,d: -.4<u<face.w+.4 and -.38<d<.50)(
                mean(udz(p,face)[0] for p in pts),mean(udz(p,face)[1] for p in pts))]

def rewrite(o,parts,material=None):
    old=o.data
    out=bpy.data.meshes.new(old.name+" · 东角物证校准")
    inv=o.matrix_world.inverted()
    vs=[inv@p for cuboid in parts for p in cuboid]
    ps=[tuple(j+8*i for j in f) for i in range(len(parts)) for f in
        [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    out.from_pydata(vs,[],ps)
    out.update()
    for m in old.materials:
        out.materials.append(m)
    if material is not None:out.materials[0]=material
    o.data=out
    if not old.users:bpy.data.meshes.remove(old)

def byname(col,prefix):
    res=[o for o in col.objects if o.name.startswith(prefix)]
    assert len(res)==1,(prefix,len(res))
    return res[0]

def wrap_pts(pts,face,other,east,dlim,zlim=None):
    """Each rectangular course ends on the same shared bisector at this corner."""
    coords=[udz(p,face) for p in pts]
    mind=min(d for _,d,_ in coords);maxd=max(d for _,d,_ in coords)
    minz=min(p.z for p in pts);maxz=max(p.z for p in pts)
    out=[]
    for u,d,z in coords:
        d=dlim[0]+(d-mind)/(maxd-mind)*(dlim[1]-dlim[0])
        if zlim is not None:
            z=zlim[0]+(z-minz)/(maxz-minz)*(zlim[1]-zlim[0])
        end=(u<.025) if east else (u>face.w-.025)
        p=face.p(u,d,z)
        if end:
            p+=face.v*((d-(p-other.a).dot(other.n))/face.v.dot(other.n))
        out.append(p)
    return out

def align_wrap(s,e,south,east,g):
    for southkey,eastkey,dlim,zlim in (
        ("炭灰石基","暗灰石板勒脚",(.068,.2425),(0,1.35)),
        ("连续石腰带","浅灰分层腰线",(.0025,.3635),(3.38,3.80)),
    ):
        a=byname(south,SIDE+southkey)
        b=byname(east,eastkey)
        apts=cuboids(a);bpts=cuboids(b)
        hit=selection(a,s)
        assert len(hit)==1
        # The older B009 object batches two independent ends; do not recolor the other end.
        j=hit[0]
        apts[j]=wrap_pts(apts[j],s,e,False,dlim,zlim)
        rewrite(a,apts)
        assert len(bpts)==1
        rewrite(b,[wrap_pts(bpts[0],e,s,True,dlim,zlim)])
    lip=byname(east,"腰线上沿")
    lippts=cuboids(lip)
    assert len(lippts)==1
    mat=lip.data.materials[0]
    s.box(g,"教2东角 · 西侧连续浅石压边",mat,s.w/2,.211,3.821,s.w,.415,.079)
    k=(("教2东角 · 西侧连续浅石压边",mat))
    pts,ps=g.registry[k]
    g.registry[k]=(wrap_pts(list(map(Vector,pts)),s,e,False,(.0035,.4185)),ps)
    rewrite(lip,[wrap_pts(lippts[0],e,s,True,(.0035,.4185))])

def window_layout(s):
    n=max(2,math.floor(s.w/3.50))
    p=(s.w-.53)/n
    return (s.w-(.265+p*.5),s.w-(.265+p*1.5),p)

def clear_old_ground(s,south):
    near,center,pitch=window_layout(s)
    remove={}
    for key in ("深窗洞","玻璃门窗","深灰竖分框","横窗梃","浅石窗台"):
        q=byname(south,SIDE+key)
        groups=cuboids(q)
        picked=set(selection(q,s))
        def nearby(pts):
            u=mean(udz(p,s)[0] for p in pts)
            return min(abs(u-near),abs(u-center))<pitch*.49
        keep=[pts for j,pts in enumerate(groups) if j not in picked or
              max(p.z for p in pts)>3.1 or not nearby(pts)]
        remove[key]=len(groups)-len(keep)
        rewrite(q,keep)
    assert remove=={"深窗洞":2,"玻璃门窗":2,"深灰竖分框":6,"横窗梃":6,"浅石窗台":2},remove
    return remove

def opened(s,g,m):
    _,u,pitch=window_layout(s)
    # The reference shows two opening leaves over a wide horizontal bank.
    # Relative opening angles and the dark channel are visual estimates, not a measured fit.
    w=3.44
    h=1.42
    z=2.40
    s.box(g,"教2东角 · 真实首层窗暗槽",m["opening"],u,.242,z,w+.105,.134,h+.089)
    s.box(g,"教2东角 · 右侧固定玻璃",m["glass"],u+.97,.322,z,.99,.038,h-.09)
    for a in (-w/2,-.58,.57,w/2):
        s.box(g,"教2东角 · 银白固定竖框",m["frame"],u+a,.345,z,.074,.084,h+.04)
    for dz in (-h/2,h/2):
        s.box(g,"教2东角 · 银白固定横框",m["frame"],u,.346,z+dz,w+.078,.086,.074)
    a=s.p(u-w/2+.046,.378,z);b=s.p(u-.58+.036,.378,z)
    for i,(hinge,degrees) in enumerate(zip((a,b),(64,71)),1):
        label=f"教2东角 · 外开窗扇{i}"
        alpha=math.radians(degrees)
        vec=s.v*math.cos(alpha)+s.n*math.sin(alpha)
        end=hinge+vec*1.03
        up=Vector((0,0,h*.47))
        lam=hinge.lerp(end,.5)
        g.box(label+" · 青灰透光璃",m["glass"],*lam,.95,.030,h*.89,math.atan2(vec.y,vec.x))
        for loc in (hinge,end):
            g.box(label+" · 银白竖框",m["frame"],*loc,.075,.053,h*.97,math.atan2(vec.y,vec.x))
        for dz in (-up,up):
            g.between(label+" · 银白横框",m["frame"],hinge+dz,end+dz,.059,.069)
        g.between(label+" · 小把手",m["frame"],end-vec*.12-Vector((0,0,.048)),end-vec*.12+Vector((0,0,.048)),.035,.035)

def ground_walk(east):
    # The finished tops stay at .149 and .237 m. Lower only the buried faces.
    for key in ("教2东 · 窄灰铺砖步道","教2东 · 巷边矮石路缘"):
        obj=byname(east,key)
        parts=cuboids(obj)
        assert len(parts)==1
        pts,=parts
        lo=min(x.z for x in pts)
        for pt in pts:
            if pt.z<lo+.0001:
                assert lo>.08
                pt.z=-.027
        rewrite(obj,[pts])

def apply_teach2_corner(scene,parent,layers):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_teaching_1 import materials
    s,e,owner,south,east=get_geometry(scene,layers)
    extra=collection(TITLE,south)
    extra["实景依据"]="https://www.cugb.edu.cn/pano/qjxy/b/ · 016/6664902 · l 左下 2 扇开窗和转角石线。"
    extra["精度"]="开窗角度、分格比例与施工细节是贴合照片的近似，非测绘。"
    g=Batches(extra)
    metrics=clear_old_ground(s,south)
    align_wrap(s,e,south,east,g)
    ground_walk(east)
    opened(s,g,materials(noise_mat))
    for o in g.flush():
        w=o.matrix_world.copy()
        o.parent=owner;o.matrix_parent_inverse=owner.matrix_world.inverted();o.matrix_world=w
    return metrics

def render(path,title,eye,target,lens):
    scene=bpy.context.scene
    cam=bpy.data.cameras.new(title);cam.lens=lens
    o=bpy.data.objects.new(title,cam);scene.collection.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=o;scene.render.engine="CYCLES";scene.cycles.samples=24
    scene.cycles.use_denoising=False;scene.render.resolution_x=1080;scene.render.resolution_y=720
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG"
    scene.render.filepath=str(path.resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--before-only",action="store_true")
    p.add_argument("--no-render",action="store_true");a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:d=json.load(f)
    if not a.before_only:
        scene=bpy.context.scene
        print("Removed old near-corner window instances:",apply_teach2_corner(scene,scene.collection,d))
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    if not a.no_render:
        render(a.out.with_suffix(".jpg"),*VIEW)
