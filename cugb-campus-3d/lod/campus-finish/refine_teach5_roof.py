"""B006: two round rooftop masses and one north-wing rectangular housing.
Visible volume only; do not infer mechanical function or restore old lettering.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teaching_5 import frame,MAP_ID,INNER,OUTER,REAR,WING

COL='B006 · 教5楼 | 两翼屋面实景构件'
MARK='教5屋面2026影像交叉核对'
PHOTO='https://sgit.cugb.edu.cn/upload/resources/file/2023/09/19/230691.pdf#page=2'
PHOTO2='https://bm.cugb.edu.cn/kjc/upload/resources/file/2024/03/27/242009.pdf#page=3'
Z=19.422
# Fit current ortho roof landmarks to original model's fixed wing footprint;
# dark pixels include shadow, so dimensions are approximate.
ROUND=(('北翼',43.2,-1.5,1.55,1.62),('南翼',-37.7,-.6,1.46,1.46))
SQUARE=('北翼',39.7,-12.4,2.7,2.9,1.68)


def root_and_frame(scene,data):
    root,=[o for o in scene.objects if o.get('档案编号')=='B006']
    assert root.get('地图ID')==MAP_ID
    return root,frame(data)


def mat(name,rgb,rough=.78,metal=0.):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m


def apply_teach5_roof(scene,data):
    if any(q.name==COL for q in scene.collection.children_recursive):return check_teach5_roof(scene,data)
    root,(c,u,v)=root_and_frame(scene,data)
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col['实景资料']=PHOTO+'；'+PHOTO2+'；Esri 19/198505–6/431584, current, 34007,49999。'
    col['精度边界']='当前图和历史图可辨数量及相对位置；侧面来自官方早期照片。尺度、外壁色与细部仍为估配，不推断设备用途。'
    inv=root.matrix_world.inverted()
    teal=mat('教5屋面 · 低饱和青绿色立壁',(.16,.37,.37))
    dark=mat('教5屋面 · 深灰旧顶盖',(.19,.22,.21),.83)
    grey=mat('教5屋面 · 灰青压边',(.30,.37,.35),.7,.13)
    stone=mat('教5屋面 · 浅米箱体',(.67,.58,.46),.8)
    cap=mat('教5屋面 · 淡灰檐盖',(.61,.60,.55),.85)
    def prism(name,poly,z0,z1,m):
        n=len(poly)
        points=[inv@(c+u*x+v*y+Vector((0,0,z))) for z in (z0,z1) for x,y in poly]
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))]
        if u.cross(v).z<0:faces=[tuple(reversed(f)) for f in faces]
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],faces);mesh.materials.append(m);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=root;o[MARK]=True
        return o
    def disk(name,x,d,r,z0,z1,m):
        return prism(name,[(x+r*math.cos(i*math.tau/48),d+r*math.sin(i*math.tau/48)) for i in range(48)],z0,z1,m)
    def box(name,x,d,a,b,z0,z1,m):
        return prism(name,[(x+i*a/2,d+j*b/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],z0,z1,m)
    for wing,x,d,r,h in ROUND:
        label=f'教5屋面 · {wing}圆形构件'
        disk(label+'基缘',x,d,r+.08,Z-.02,Z+.08,grey)
        mass=disk(label+'青灰立壁',x,d,r,Z+.08,Z+h-.06,teal)
        mass['形状']='公开照片可见；用途未核实'
        disk(label+'圆形顶盖',x,d,r+.035,Z+h-.06,Z+h+.015,dark)
        # Only the north roof close-up resolves a squat rectangular plate on its lid.
        if wing=='北翼':box(label+'可辨顶片',x+.10,d-.25,.58,.43,Z+h+.015,Z+h+.085,grey)
    wing,x,d,a,b,h=SQUARE
    label=f'教5屋面 · {wing}浅米方形构件'
    box(label+'基脚',x,d,a+.04,b+.04,Z-.02,Z+.09,grey)
    body=box(label+'实体',x,d,a,b,Z+.09,Z+h-.12,stone)
    body['形状']='正射与公开航空照可辨；用途未核实'
    box(label+'薄檐顶盖',x,d,a+.19,b+.19,Z+h-.12,Z+h+.025,cap)
    return check_teach5_roof(scene,data)


def check_teach5_roof(scene,data):
    root,(c,u,v)=root_and_frame(scene,data)
    col=bpy.data.collections[COL];objects=list(col.objects)
    assert len(objects)==10 and all(o.parent==root and o.get(MARK) and o.type=='MESH' for o in objects)
    assert not any(o.hide_render or o.hide_viewport for o in objects)
    bpy.context.view_layer.update()
    surfaces=[o for o in scene.objects if o.type=='MESH' and '端翼平屋顶' in o.name and o.parent==root]
    assert len(surfaces)==2,[o.name for o in surfaces]
    verts=[];faces=[]
    for o in surfaces:
        off=len(verts);verts.extend(o.matrix_world@p.co for p in o.data.vertices)
        faces.extend(tuple(off+i for i in p.vertices) for p in o.data.polygons)
    bvh=BVHTree.FromPolygons(verts,faces)
    # All point footprints stay inside the original wing roof geometry. Probe
    # bases below new objects (not the objects themselves).
    probes=0
    for o in objects:
        for p in o.data.vertices:
            w=o.matrix_world@p.co;delta=w-c;x=delta.dot(u);d=delta.dot(v)
            assert INNER+.25<abs(x)<OUTER-.25 and REAR+.25<d<WING-.25,(o.name,x,d)
            loc,_,_,_=bvh.ray_cast(Vector((w.x,w.y,30)),Vector((0,0,-1)))
            assert loc is not None and abs(loc.z-Z)<.015,(o.name,loc)
            probes+=1
    return {'roof_structures':3,'editable_meshes':len(objects),'footprint_probes':probes,'old_lettering_restored':False}
