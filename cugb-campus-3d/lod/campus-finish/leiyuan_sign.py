"""Native sign mesh at the garden corner east of B005, based on two campus panorama stations."""
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

GROUP="磊园 · 体育馆东侧园名牌"
GRASS="冬日广场 · 原边界草皮" # archived base-layer name, not the site's sign
P=Vector((40.35,110.45,0.0))
N=Vector((-.55,.835,0)).normalized() # faces the adjacent promenade
U=Vector((-N.y,N.x,0))
Z=Vector((0,0,1))
WIDTH=1.29
OUTER=((.310,-.010),(.315,.504),(-.270,1.055),(-.330,1.036),(-.330,-.010))
SOURCE="官方学院路全景：113/63820832/f 和115/63820834/l；校新闻43236核园名。"

def xyz(u,d,h):return P+u*U+d*N+h*Z

def mat(name,rgb,rough):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.roughness=rough;return m

def grass(scene,q):
    g=scene.objects[GRASS];a=g.matrix_world.inverted()
    assert g.type=="MESH"
    h,p,*_=g.ray_cast(a@Vector((q.x,q.y,1)),a.to_3x3()@(-Z),distance=1.4)
    assert h,(q.x,q.y)
    return (g.matrix_world@p).z

def slab(c,name,verts,polys,m,closed=True):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],polys);data.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(name,data);c.objects.link(obj);data.materials.append(m)
    return obj

def build(scene):
    if GROUP in scene.collection.children: return check(scene)
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
    col["source"]=SOURCE;col["status"]="按双视角估形和落位，非测绘；不复制校徽、小字、车辆或临展。"
    z=grass(scene,P)
    blue=mat("磊园牌 · 景观蓝",(.025,.265,.53),.66)
    stone=mat("磊园牌 · 浅灰面",(.65,.67,.64),.84)
    ink=mat("磊园牌 · 石纹灰",(.16,.185,.195),.85)
    paper=mat("磊园牌 · 白字",(.91,.94,.91),.65)
    verts=[xyz(u,d,z+h) for u in [-WIDTH/2,WIDTH/2] for d,h in OUTER]
    body=slab(col,"磊园牌 · 封闭斜面金属箱",verts,[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],blue)
    bev=body.modifiers.new("薄边过渡","BEVEL");bev.width=.014;bev.segments=3
    slab(col,"磊园牌 · 浅色下板",[xyz(u,.324,z+h) for u,h in [(-.569,.048),(.569,.048),(.569,.486),(-.569,.486)]],[(0,1,2,3)],stone,False)
    # Three editable overlapping mountain line groups, not a scan of the printed graphic.
    cu=bpy.data.curves.new("磊园牌 · 浅灰板山纹曲线","CURVE")
    cu.dimensions="3D";cu.bevel_depth=.0055;cu.bevel_resolution=1
    for cx,h,w in ((-.32,.309,.256),(.0,.382,.32),(.32,.31,.26)):
        for k in range(3):
            sp=cu.splines.new("POLY");sp.points.add(2)
            for p,(u,v) in zip(sp.points,[(cx-w+k*.036,.105),(cx,h-k*.038),(cx+w-k*.036,.105)]):
                p.co=(*xyz(u,.332,z+v),1)
    strips=bpy.data.objects.new(cu.name,cu);col.objects.link(strips);cu.materials.append(ink)
    rise=(Z*.551-N*.585).normalized()
    normal=U.cross(rise).normalized()
    if normal.dot(N)<0: # vector basis is right-handed: point reader-facing and up-slope.
        raise ValueError("wrong sign face orientation")
    b=xyz(0,.315,z+.504)+rise*.426+normal*.006
    font=bpy.data.fonts.load(str(Path(__file__).with_name("LeiyuanSignSans.otf")),check_existing=True)
    if not font.packed_file:font.pack()
    text=bpy.data.curves.new("磊园牌 · 可编辑园名","FONT")
    text.font=font;text.body="磊 园";text.align_x="CENTER";text.align_y="CENTER"
    text.size=.278;text.resolution_u=8;text.extrude=.0016;text.materials.append(paper)
    ob=bpy.data.objects.new(text.name,text);col.objects.link(ob)
    m=Matrix((U,rise,normal)).transposed().to_4x4();m.translation=b
    ob.matrix_world=m
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    col=scene.collection.children[GROUP]
    body=next(o for o in col.objects if o.name.startswith("磊园牌 · 封闭"))
    text,=[o for o in col.objects if o.type=="FONT"]
    assert len(col.objects)==4 and text.data.body=="磊 园" and text.data.font.packed_file
    bm=bmesh.new();bm.from_mesh(body.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.2
    bm.free();dg=bpy.context.evaluated_depsgraph_get()
    z=grass(scene,P)
    for u in (-.58,0,.58):
        for d in (-.26,0,.26):
            q=xyz(u,d,z);g=grass(scene,q)
            hit,pt,*_=body.ray_cast(q+Z*1.3,-Z,distance=1.35)
            assert hit and pt.z>g
            hit,pt,no,idx,obj,_=scene.ray_cast(dg,q-Z*.03,Z,distance=.10)
            assert hit and obj==body and abs(pt.z-g)<.024,(q,pt,getattr(obj,"name",""))
    bn=text.matrix_world.to_3x3()@Z
    bv=BVHTree.FromObject(body,dg)
    for u in (-.3,0,.3):
        p=text.matrix_world @ Vector((u,0,0))
        h,pos,*_=body.ray_cast(p+bn*.1,-bn,distance=.16)
        assert h and 0.002<=(p-pos).dot(bn)<.020
    box=[min(v.co[k] for v in body.data.vertices) for k in range(3)], [max(v.co[k] for v in body.data.vertices) for k in range(3)]
    ec={o.original.name for o in dg.objects}; n=0
    for o in scene.objects:
        if o.type!='MESH' or o.name not in ec or o.hide_render or o.name==GRASS or o in col.objects[:] or o.get("非实物参考") or "卫星" in o.name:
            continue
        bb=[o.matrix_world@Vector(p) for p in o.bound_box]
        if o.name=="冬日广场":
            assert max(v.z for v in bb)<=z+.001, (o.name,max(v.z for v in bb),z)
            continue # Known old ground plane; intentional 10 mm keyed root only.
        if any(max(p[k] for p in bb)+.018<box[0][k] or min(p[k] for p in bb)-.018>box[1][k] for k in range(3)):continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        try:
            if not m.polygons:continue
            wc=[ev.matrix_world@v.co for v in m.vertices]
            other=BVHTree.FromPolygons(wc,[tuple(p.vertices) for p in m.polygons])
            assert not bv.overlap(other),o.name
            n+=1
        finally:ev.to_mesh_clear()
    return dict(editable_objects=4,base_contacts=9,letter_backing_checks=3,
                nearby_physical_meshes=n,model_ground_z=z,model_center=list(P)[:2])
