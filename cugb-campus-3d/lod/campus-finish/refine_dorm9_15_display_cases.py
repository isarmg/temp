"""Four seen fixed display units between dorm 9/15, with their local brick forecourt."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="学9／学15西廊 · 四段固定展示窗"
TAG="dorm9_15_display_cases_114l_115b"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES=(PANO+"63820833/imgs/mobile_l.jpg",PANO+"63820834/imgs/mobile_b.jpg")
SLAB="学9／学15西侧 · 连续灰石步道与两个支口"
GROUND="OSM 校园地表"
ROOT9="B024 · 学9楼 · w312370921"
ROOT15="B026 · 学15楼 · w346765171"
# Recovered relative positions from 114/l and original root corners; not survey.
POSTS=(145.62,149.41,153.20,157.02,160.82)
Y0,Y1=145.45,161.05
ZBASE,DECK=-.02,.165
OVER=.45
ZLOW=.54
ZHIGH=2.53
HEADER0=2.69
HEADER1=3.73
POSTHEIGHT=3.76

def axis(y):return 51.50-.028*(y-POSTS[0])
def path_edge(y):
    # Same edge as original continuous stone walk; retain model's varying alignment.
    cx=41.2715-.019218*(y-117.696) if y<=158.449 else 40.4885-.019147*(y-158.449)
    return cx+2.8

def _pt(y,d,z):return Vector((axis(y)+d,y,z))
def _bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],all_triangles=False)
def _ray(b,x,y,z=5,d=(0,0,-1),dist=8):
    return b.ray_cast(Vector((x,y,z)),Vector(d),dist)[0]
def _bounds(o):
    v=[o.matrix_world@Vector(p) for p in o.bound_box]
    return min(p.x for p in v),max(p.x for p in v),min(p.y for p in v),max(p.y for p in v),min(p.z for p in v),max(p.z for p in v)
def _material(name,rgb,rough=.66,metallic=0):
    m=bpy.data.materials.get(COL+" · "+name)
    if m:return m
    m=bpy.data.materials.new(COL+" · "+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metallic
    return m
def _brick_material():
    rgb=(.49,.46,.41)
    m=_material("暖灰砖面",rgb,.85)
    ns=m.node_tree.nodes;ls=m.node_tree.links
    if ns.get("可编辑错缝砖") is not None:return m
    g=ns.new("ShaderNodeNewGeometry");b=ns.new("ShaderNodeTexBrick");b.name="可编辑错缝砖";b.offset=.5;b.offset_frequency=2
    b.inputs["Color1"].default_value=(*(v*.94 for v in rgb),1)
    b.inputs["Color2"].default_value=(*(v*1.06 for v in rgb),1)
    b.inputs["Mortar"].default_value=(.35,.34,.32,1);b.inputs["Scale"].default_value=1
    b.inputs["Brick Width"].default_value=.31;b.inputs["Row Height"].default_value=.16
    b.inputs["Mortar Size"].default_value=.0035;b.inputs["Mortar Smooth"].default_value=.001
    ls.new(g.outputs["Position"],b.inputs["Vector"]);ls.new(b.outputs["Color"],ns["Principled BSDF"].inputs["Base Color"])
    bb=ns.new("ShaderNodeBump");bb.inputs["Strength"].default_value=.27;bb.inputs["Distance"].default_value=.003;bb.invert=True
    ls.new(b.outputs["Fac"],bb.inputs["Height"]);ls.new(bb.outputs["Normal"],ns["Principled BSDF"].inputs["Normal"])
    return m

class Parts:
    def __init__(self):self.v=[];self.f=[];self.mi=[]
    def prism_xy(self,points,z0,z1,mat=0):
        assert len(points)==4 and z0<z1
        n=len(self.v);self.v.extend((x,y,z) for z in (z0,z1) for x,y in points)
        self.f.extend(tuple(n+i for i in f) for f in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))
        self.mi.extend([mat]*6)
    def box(self,y0,y1,d0,d1,z0,z1,mat=0):
        assert y0<y1 and d0<d1 and z0<z1
        self.prism_xy([(axis(y0)+d0,y0),(axis(y0)+d1,y0),(axis(y1)+d1,y1),(axis(y1)+d0,y1)],z0,z1,mat)
    def install(self,c,title,mats,part):
        mesh=bpy.data.meshes.new(title);mesh.from_pydata(self.v,[],self.f);mesh.update()
        o=bpy.data.objects.new(title,mesh);c.objects.link(o)
        for m in mats:mesh.materials.append(m)
        for p,i in zip(mesh.polygons,self.mi):p.material_index=i
        o[TAG]=True;o["display_part"]=part;o["来源"]=" ; ".join(SOURCES);return o

def _root_check(scene):
    a=scene.objects.get(ROOT9);b=scene.objects.get(ROOT15);slab=scene.objects.get(SLAB);ground=scene.objects.get(GROUND)
    assert a and b and slab and ground
    for root,xy,z in ((a,(50.608,144.977),13.12),(b,(53.212,159.942),15.24)):
        v=[root.matrix_world@q.co for q in root.data.vertices]
        assert min((Vector((q.x,q.y))-Vector(xy)).length for q in v)<.003
        assert abs(max(q.z for q in v)-z)<.003
    return slab,ground

def _apron_shape(edge0,edge1,far0,far1):
    return ((edge0,Y0),(far0,Y0),(far1,Y1),(edge1,Y1))

def apply(scene):
    if bpy.data.collections.get(COL):raise ValueError("already built")
    slab,ground=_root_check(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["来源"]=" ; ".join(SOURCES)
    c["精度"]="四面固定展示窗和可见局部支承砖坪。整体落位按旧两楼转角/通道和照片比例估配；不做现有宣传内容、临时物品、监控、地下结构或不可见后场。"
    stone=_material("灰石缘",(.59,.57,.53),.84)
    blue=_material("蓝色楣板与立柱下段",(.075,.286,.425),.58)
    alum=_material("暖灰金属外框",(.57,.58,.55),.39,.24)
    dark=_material("中性展示窗底",(.20,.225,.23),.64)
    front=_material("无字深灰展示窗面",(.25,.285,.30),.35,.09)
    # Raised paver surface visible immediately west of the cases in 114/l.
    # Retain original stone walk and terrain; show only local forecourt,
    # terminating slightly behind the visible support posts.
    ledge=Parts();paver=Parts()
    # Break shape at the original path's turning point so the east edge
    # is mathematically the same on both sides of its old alignment break.
    for ya,yb in ((Y0,158.449),(158.449,Y1)):
        w0,w1=path_edge(ya)+.008,path_edge(yb)+.008
        e0,e1=axis(ya)+OVER,axis(yb)+OVER
        ledge.prism_xy(((w0,ya),(w0+.15,ya),(w1+.15,yb),(w1,yb)),ZBASE,DECK)
        paver.prism_xy(((w0+.15,ya),(e0,ya),(e1,yb),(w1+.15,yb)),ZBASE,DECK)
    ledge.install(c,"学9学15展示窗 · 临路浅石边",[stone],"curb")
    paver.install(c,"学9学15展示窗 · 局部暖灰砖坪",[_brick_material()],"apron")
    # Five shared, blue-bottomed, gray rectangular uprights, four visibly
    # separate cases between them; their feet genuinely meet the new slab.
    posts=Parts()
    for y in POSTS:
        posts.box(y-.072,y+.072,-.071,.071,DECK,DECK+1.07,0)
        posts.box(y-.072,y+.072,-.071,.071,DECK+1.07,DECK+POSTHEIGHT,1)
    posts.install(c,"学9学15展示窗 · 五根固定蓝脚灰柱",[blue,alum],"posts")
    for i,(lo,hi) in enumerate(zip(POSTS,POSTS[1:]),1):
        p=Parts();a=lo+.079;b=hi-.079
        f=.065
        # Silver frame pieces meet (rather than fill or hide) blue header.
        for z0,z1 in ((HEADER0,HEADER1),(ZLOW,ZHIGH)):
            p.box(a,a+f,-.170,.105,DECK+z0,DECK+z1,1)
            p.box(b-f,b,-.170,.105,DECK+z0,DECK+z1,1)
            p.box(a+f,b-f,-.170,.105,DECK+z0,DECK+z0+f,1)
            p.box(a+f,b-f,-.170,.105,DECK+z1-f,DECK+z1,1)
        p.box(a+f,b-f,-.126,.057,DECK+HEADER0+f,DECK+HEADER1-f,0)
        # Opaque neutral backing and shaded face, no temporary contents.
        p.box(a+f,b-f,-.070,.105,DECK+ZLOW+f,DECK+ZHIGH-f,2)
        p.box(a+f,b-f,-.127,-.090,DECK+ZLOW+f,DECK+ZHIGH-f,3)
        # Thin separate lower header rail visible in both photos.
        p.box(a,b,-.16,.12,DECK+2.58,DECK+2.64,1)
        p.install(c,f"学9学15展示窗 · 第{i}段蓝楣和中性窗",[blue,alum,dark,front],f"panel-{i}")
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    slab,ground=_root_check(scene)
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==7
    assert {o["display_part"] for o in c.objects}=={"curb","apron","posts",*[f"panel-{i}" for i in range(1,5)]}
    by={o["display_part"]:o for o in c.objects}
    geom={k:_bvh(o) for k,o in by.items()}
    base=_bvh(ground);walk=_bvh(slab)
    for o in by.values():
        assert o.type=="MESH" and o.get(TAG) and not o.hide_render
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            assert path_edge(p.y)+.007 < p.x <=axis(p.y)+OVER+.002 and Y0-.001<=p.y<=Y1+.001 and ZBASE-.001<=p.z<=DECK+POSTHEIGHT+.001
    # Explicit physical support: old OSM ground below the new slab;
    # old pavement remains at its prior height on the other side of the edge.
    rays=0
    for y in (145.60,146.1,149.41,151.4,153.2,157.02,158.35,158.55,160.82,160.98):
        e=path_edge(y);far=axis(y)+OVER
        assert abs(_ray(walk,e-.025,y).z-.082)<.001;rays+=1
        assert _ray(walk,e+.06,y) is None;rays+=1
        assert abs(_ray(geom["curb"],e+.08,y).z-DECK)<.001;rays+=1
        for f in (.12,.36,.62,.90,.98):
            x=e+.159+(far-e-.159)*f
            g=_ray(base,x,y,.3,dist=.5);a=_ray(geom["apron"],x,y)
            low=_ray(geom["apron"],x,y,ZBASE-.05,(0,0,1),.10)
            assert g is not None and abs(g.z-ZBASE)<.001,(x,y,g)
            assert a is not None and abs(a.z-DECK)<.001 and low is not None and abs(low.z-ZBASE)<.001;rays+=3
    for y in POSTS:
        for dx in (-.045,0.,.045):
            x=axis(y)+dx
            assert abs(_ray(geom["apron"],x,y).z-DECK)<.001
            bottom=_ray(geom["posts"],x,y,DECK-.025,(0,0,1),.10)
            top=_ray(geom["posts"],x,y,5)
            assert bottom is not None and abs(bottom.z-DECK)<.001 and top is not None and abs(top.z-DECK-POSTHEIGHT)<.001;rays+=3
    for i,(lo,hi) in enumerate(zip(POSTS,POSTS[1:]),1):
        tree=geom[f"panel-{i}"]
        for u in (.22,.5,.78):
            yy=lo+(hi-lo)*u
            for z,d in ((DECK+3.15,-.126),(DECK+1.52,-.127)):
                loc=tree.ray_cast(_pt(yy,-1,z),Vector((1,0,0)),2)[0]
                assert loc is not None and abs(loc.x-axis(yy)-d)<.001;rays+=1
        # Void between upper and lower case/rail, and truly separate cases.
        for yy,z in ((lo+.24,DECK+2.553),(lo+.24,DECK+2.665),(lo-.018,DECK+2.0),(hi+.018,DECK+3.10)):
            assert tree.ray_cast(_pt(yy,-1,z),Vector((1,0,0)),2)[0] is None;rays+=1
    # Independent geometry collision audit: inspect every actually overlapping
    # bounding box in the outdoor scene, then use exact original mesh BVHs.
    skip={GROUND,"校园与街区模型底板","仅渲染用背景地面","校区参考边界","S2B_50TMK_20260923_0_L2A"}
    candidates=0;tested=0
    for o in scene.objects:
        if o.type!="MESH" or not o.data.polygons or o.get(TAG) or o.hide_render or o.name in skip:continue
        if any("Sentinel-2" in u.name for u in o.users_collection):continue
        a,b,d,e,z0,z1=_bounds(o)
        if b<43 or a>52.2 or e<Y0-.02 or d>Y1+.02 or z1<ZBASE-.02 or z0>DECK+POSTHEIGHT+.01:continue
        old=_bvh(o);candidates+=1
        for name,new in geom.items():
            tested+=1
            assert not old.overlap(new),(o.name,name,"old/new surface intersection")
    assert candidates>=4
    out={"new_meshes":len(c.objects),"display_panels":4,"support_posts":5,
         "row_length_m_nominal":round(POSTS[-1]-POSTS[0],2),
         "old_support_and_new_geometry_rays":rays,
         "actual_old_candidate_meshes":candidates,"old_new_BVH_pairs_clear":tested,"estimated":True}
    print("DORM9/15 DISPLAY CASES",out);return out
