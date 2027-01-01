"""Permanent Summer Plaza name marker located by the western edge.
103/r, 104/f independent campus panorama viewpoints, 2025 winter event image.
Model dimensions are visual estimates, not surveyed; no reproduced logo asset.
"""
import ast
import hashlib
import struct
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
FLOOR='夏日广场 · 连续平面石板与炭灰嵌带'

HERE=Path(__file__).resolve().parent
COL='夏日广场西缘 · 蓝色立式名称牌'
BODY='夏日广场名称牌 · 浅灰背体'
PANEL='夏日广场名称牌 · 蓝色弧肩正面'
CREST='夏日广场名称牌 · 白色标记外轮廓示意'
SOURCE='校方全景103/r及104/f；2025-12-18经管学院活动图842493；2022官方景观命名。位置、尺度为照片和场景估配。'
CX,CY=-43.25,208.70
BASE=.46
# profile in y-z local coordinates, upward asymmetric shoulders and tapered footer
OUTER=((-0.43,0),(.43,0),(.43,1.68),(.40,1.88),(.31,2.025),(.18,2.10),(-.08,2.15),(-.34,2.08),(-.43,1.96))
INNER=((-0.315,.56),(-.28,.40),(-.15,.30),(.03,.245),(.35,.19),(.397,.20),(.397,1.64),(.36,1.84),(.27,1.98),(.12,2.055),(-.08,2.10),(-.27,2.02),(-.315,1.87))
GLYPHS='夏日广场'
ZC=(1.42,1.16,.90,.64)

def p(d,u,z):return (CX+d,CY+u,BASE+z)
def sig(o):
    h=hashlib.sha256()
    for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
    for f in o.data.polygons:h.update(struct.pack('<I',len(f.vertices)));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
    return h.hexdigest()
def mat(name,rgb,rough=.55,metal=0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*rgb,1)
    q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal
    return m
def mesh(c,name,vs,fs,m):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(m);ob['实景来源']=SOURCE;return ob
def prism(c,name,prof,da,db,m):
    n=len(prof);vs=[p(d,u,z) for d in (da,db)for u,z in prof]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    return mesh(c,name,vs,fs,m)
def ring(c,name,center,outer,inner,da,db,m):
    u,z=center;n=len(outer)
    vs=[p(d,u+a,z+b)for d in (da,db) for profile in (outer,inner) for a,b in profile]
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend(((i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)))
    return mesh(c,name,vs,fs,m)
def ray(scene,x,y,z=4):
    ok,hit,_,_,ob,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1)),distance=5)
    assert ok,(x,y)
    return ob.name,round(hit.z,5)
def support():
    return [(CX+d,CY+u)for d in (-.095,0,.095)for u in (-.38,-.19,0,.19,.38)]
def around():
    return [(CX+d,CY+u)for d,u in ((.3,-.46),(.3,0),(.3,.46),(.55,-.6),(.55,0),(.55,.6),(.75,-.65),(.75,.65),(-.22,-.65),(-.22,.65))]
def apply(scene):
    assert COL not in bpy.data.collections
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    floor=scene.objects[FLOOR]
    for x,y in support():
        n,z=ray(scene,x,y);assert n==floor.name and abs(z-BASE)<.00015,(x,y,n,z,'unverified footprint')
    prior=[ray(scene,x,y)for x,y in around()]
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SOURCE
    c['估配位置尺寸 m']=[CX,CY,.86,.234,2.15]
    c['原连续石面签名']=sig(floor);c['原周边探针']=str(prior)
    c['说明']='仅造已辨实体灰背、深蓝弧肩、四色白字及简化白色标记轮廓；不伪造完整校徽、字形、背面文字、基础或植物种属。不改周边地表。'
    grey=mat('夏日名称牌 · 暖浅灰外壳',(.40,.43,.40),.62)
    deep=mat('夏日名称牌 · 深海蓝弧肩',(.014,.11,.29),.42,.08)
    aqua=mat('夏日名称牌 · 浅蓝装饰色',(.016,.25,.47),.46,.08)
    white=mat('夏日名称牌 · 亚光白字',(.86,.89,.91),.60)
    prism(c,BODY,OUTER,-.11,.105,grey)
    prism(c,PANEL,INNER,.105,.124,deep)
    # Blue wave-like colour accent under the name and at the top, evident in
    # the panorama; no literal printed graphic or fine texture reproduction.
    prism(c,'夏日广场名称牌 · 底部浅蓝色带',((-.22,.47),(-.12,.39),(.03,.333),(.16,.28),(.34,.24),(.38,.24),(.38,.37),(.20,.385),(.03,.43),(-.11,.49),(-.20,.57)),.124,.126,aqua)
    prism(c,'夏日广场名称牌 · 顶部浅蓝色带',((-.19,1.985),(-.12,2.035),(-.03,2.062),(.14,2.016),(.26,1.94),(.10,1.96),(-.04,1.93)),.124,.126,aqua)
    emblem=((-0.11,.105),(.11,.105),(.117,.015),(.09,-.061),(0,-.12),(-.09,-.061),(-.117,.015))
    ring(c,CREST,(.035,1.75),emblem,tuple((x*.64,z*.64)for x,z in emblem),.124,.129,white)
    font=bpy.data.fonts.load(str(HERE/'SummerPlazaSignSerif.otf'),check_existing=True)
    if not font.packed_file:font.pack()
    bpy.data.texts.new('Summer Plaza Sign Serif · SIL OFL').write((HERE/'OFL-Summer-Plaza-Sign.txt').read_text())
    for ch,zc in zip(GLYPHS,ZC):
        cv=bpy.data.curves.new('名称牌 · '+ch,'FONT');cv.body=ch;cv.font=font;cv.align_x='CENTER';cv.align_y='CENTER'
        cv.size=.236;cv.extrude=.0009;cv.bevel_depth=.0004;cv.bevel_resolution=1
        o=bpy.data.objects.new('夏日广场名称牌 · 活字 '+ch,cv);c.objects.link(o)
        # local typography axes are across the visible panel (+Y), vertical
        # (+Z), outwards (+X), preserving correct reading from plaza.
        mm=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_4x4();mm.translation=Vector(p(.128,.035,zc));o.matrix_world=mm
        cv.materials.append(white);o['字形说明']='四字原文已辨；开源替代字形，不冒充原书体。'
    bpy.context.view_layer.update();return c

def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)

def check(scene):
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    c=bpy.data.collections[COL];assert len(c.objects)==9
    floor=scene.objects[FLOOR];assert c['原连续石面签名']==sig(floor)
    solids=[o for o in c.objects if o.type=='MESH'];assert len(solids)==5
    for o in solids:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    text=sorted((o for o in c.objects if o.type=='FONT'),key=lambda o:o.matrix_world.translation.z,reverse=True)
    assert ''.join(o.data.body for o in text)==GLYPHS and all(o.data.font.packed_file for o in text)
    assert all(o.dimensions.length>.16 for o in text)
    # Exact ground contact from original surface independent BVH (15 samples)
    old=bvh(floor)
    for x,y in support():
        hit,*_=old.ray_cast(Vector((x,y,BASE+.03)),Vector((0,0,-1)),.06)
        assert hit is not None and abs(hit.z-BASE)<.00015
    body,panel=bvh(c.objects[BODY]),bvh(c.objects[PANEL])
    count=0
    for u in (-.23,-.12,0,.15,.29):
        for z in (.67,.84,1.08,1.31,1.50):
            pos=Vector(p(.3,u,z));d=Vector((-1,0,0))
            a,*_=panel.ray_cast(pos,d,.5);b,*_=body.ray_cast(pos,d,.5)
            assert a and b and abs(a.x-(CX+.124))<.0001 and abs(b.x-(CX+.105))<.0001
            count+=1
    for u,z in ((-.4,1.0),(-.4,1.7),(0,.05),(.2,.05)):
        a,*_=panel.ray_cast(Vector(p(.30,u,z)),Vector((-1,0,0)),.7)
        b,*_=body.ray_cast(Vector(p(.30,u,z)),Vector((-1,0,0)),.7)
        assert a is None and b is not None
    # Typography is packed and its actual evaluated mesh lies on the plate.
    dg=bpy.context.evaluated_depsgraph_get()
    for o in text:
        eo=o.evaluated_get(dg);me=eo.to_mesh()
        assert len(me.vertices)>30
        verts=[eo.matrix_world@v.co for v in me.vertices]
        eo.to_mesh_clear()
        assert min(v.x for v in verts)>CX+.126 and max(v.x for v in verts)<CX+.132
        assert all(-.25<v.y-CY<.30 and .45<v.z-BASE<1.6 for v in verts)
    assert [ray(scene,x,y)for x,y in around()]==ast.literal_eval(c['原周边探针'])
    assert not any(o.get('档案编号') or o.animation_data for o in c.objects)
    return {'new_closed_meshes':5,'editable_packed_glyphs':4,'ground_contacts':len(support()),'face_rays':count+4,'old_perimeter_probes':len(around()),'floor_unchanged':True}
