"""Small permanent blue-white interpretive marker beside the existing Yaolan stone."""
import bpy,bmesh,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
GROUP="摇篮石旁 · 蓝白解说矮牌"
TAG="摇篮石解说牌2025"
STONE="摇篮石 · 灰色题刻原石";GRASS="西侧 · 树下疏草"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202512/15213147qwgh.jpg"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820805/imgs/mobile_f.jpg"
VIDEO="https://peking.bjd.com.cn/content/s6ab9c75ee4b0e42f8f00ea44.html"
P=Vector((117.40,129.38,0));D=Vector((.81,-.586,0)).normalized();U=Vector((-D.y,D.x,0));Z=Vector((0,0,1))
C=P+1.58*U+.50*D
W=.36;H=.56
TOP=((-W/2,.487),(-.164,.508),(-.132,.523),(-.095,.529),(-.05,.531),(-.017,.536),(.022,.55),(.063,.561),(.105,.559),(.146,.55),(W/2,.531))
# local plaque face starts z=.035, wavy crowned top deliberately matches visible outline.
FACE=[(-W/2+.012,.035),(W/2-.012,.035),(W/2,.047)]+list(reversed(TOP))+[(-W/2,.047)]
MAT={
 "white":("米白牌壳",(.83,.86,.83)),
 "blue":("深蓝波纹与字",(.035,.19,.43)),
 "mid":("中蓝山图",(.10,.38,.66)),
 "light":("浅青山图",(.46,.72,.82)),
 "foot":("深灰固定脚",(.13,.18,.20)),
}
BASIS=Matrix((U,Z,D)).transposed().to_4x4()
def mat(key):
    n=GROUP+" · "+MAT[key][0];rgb=MAT[key][1]
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.72
    return m
def ground(scene,p):
    o=scene.objects[GRASS];inv=o.matrix_world.inverted()
    hit,v,_,_=o.ray_cast(inv@Vector((p.x,p.y,.6)),inv.to_3x3()@Vector((0,0,-1)),distance=1.4)
    assert hit,(p,GRASS)
    return (o.matrix_world@v).z
def world(s,d,z,b):return C+U*s+D*d+Z*(b+z)
class Part:
    def __init__(self,b):self.b=b;self.v=[];self.f=[]
    def prism(self,ring,d0,d1):
        k=len(self.v);n=len(ring);self.v.extend(world(s,d,z,self.b)for d in (d0,d1)for s,z in ring)
        self.f.extend(tuple(i+k for i in q)for q in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))])
    def stroke(self,a,b,w,d0,d1):
        a,b=Vector(a),Vector(b);u=(b-a).normalized();q=Vector((-u.y,u.x))*w*.5;self.prism((a-q,b-q,b+q,a+q),d0,d1)
    def install(self,c,n,m,i):
        me=bpy.data.meshes.new(GROUP+" · "+n);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(me.name,me);c.objects.link(o);me.materials.append(mat(m));o[TAG]=i;o["来源"]=PHOTO+" ; "+PANO+" ; "+VIDEO;return o
def parts(b):
    body,foot,blue,light,mid=[Part(b)for _ in range(5)]
    body.prism(FACE,-.018,.018)
    foot.prism(((-.107,-.024),(.107,-.024),(.107,.045),(-.107,.045)),-.043,.043)
    # Crown double wave; leave a narrow white border at the upper edge.
    low=[(-.177,.455),(-.125,.448),(-.06,.451),(0,.478),(.06,.515),(.12,.526),(.177,.515)]
    high=[(x*.982,z-.014)for x,z in TOP]
    blue.prism(low+list(reversed(high)),.0181,.020)
    # Bottom geometric mountains (each printed color plane a separate closed thin volume).
    light.prism(((-.176,.050),(-.176,.102),(-.03,.236),(.115,.053)),.0181,.0195)
    mid.prism(((.01,.052),(.088,.181),(.176,.099),(.176,.049)),.0196,.021)
    blue.prism(((-.176,.047),(-.095,.047),(.012,.161),(.125,.048),(.176,.048),(.176,.037),(-.176,.037)),.0211,.0226)
    # Simplified square-outline/roofline icon, not duplicated official logo or unreadable text.
    for a,z in [((-.147,.425),(-.10,.425)),((-.147,.425),(-.147,.374)),((-.10,.425),(-.10,.374)),((-.147,.374),(-.123,.397)),((-.10,.374),(-.123,.397))]:
        blue.stroke(a,z,.004,.0181,.0205)
    return (body,foot,blue,light,mid)
def text(c,scene,b,ch,h,index):
    font=scene.objects["摇篮石 · "+ch+"字"].data.font
    assert font.packed_file
    cu=bpy.data.curves.new(GROUP+" · "+ch,type="FONT");cu.body=ch;cu.font=font;cu.align_x="CENTER";cu.align_y="CENTER";cu.size=.120;cu.extrude=.0006;cu.resolution_u=8
    o=bpy.data.objects.new(cu.name,cu);c.objects.link(o);m=BASIS.copy();m.translation=world(.088,.024,h,b);o.matrix_world=m;cu.materials.append(mat("blue"));o[TAG]=index;o["来源"]=PHOTO+" ; "+PANO
    return o
def bvh(o,dg):
    eo=o.evaluated_get(dg);me=eo.data
    return BVHTree.FromPolygons([eo.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons],all_triangles=False)
def apply(scene):
    assert not bpy.data.collections.get(GROUP) and scene.objects.get(STONE) and scene.objects.get(GRASS)
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (-.107,0,.107):
        for d in (-.043,0,.043):
            p=world(x,d,0,0);gz=ground(scene,p);r=scene.ray_cast(dg,Vector((p.x,p.y,gz+.65)),-Z,distance=1.)
            assert r[0] and r[4].name==GRASS,(p,getattr(r[4],"name",None))
    b=ground(scene,C);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=PHOTO+" ; "+PANO+" ; "+VIDEO
    c["范围"]="2023、2025、2026同位小解说牌；保留原石、原汀步、草地和树。白壳蓝波、竖题字、山形色块及简化图样；不可辨小字留白，不建临时吉祥物。"
    for p,n,m,i in zip(parts(b),("白色波顶牌壳","深灰地脚","蓝波及前景山/图样","浅青山图","中蓝山图"),("white","foot","blue","light","mid"),range(1,6)):p.install(c,n,m,i)
    text(c,scene,b,"摇",.417,6);text(c,scene,b,"篮",.292,7)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=scene.collection.children[GROUP];assert len(c.objects)==7
    obs=[next(o for o in c.objects if o.get(TAG)==i+1)for i in range(7)]
    b=ground(scene,C)
    for o,p in zip(obs[:5],parts(b)):
        assert len(o.data.vertices)==len(p.v) and len(o.data.polygons)==len(p.f)
        assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
    for o,h,ch in zip(obs[5:],(.417,.292),("摇","篮")):
        assert o.type=="FONT" and o.data.body==ch and o.data.font.packed_file and (o.matrix_world.translation-world(.088,.024,h,b)).length<.00008
    dg=bpy.context.evaluated_depsgraph_get();ts=bvh(obs[0],dg);tf=bvh(obs[1],dg)
    support=0
    for x in (-.085,0,.085):
        for d in (-.032,0,.032):
            p=world(x,d,0,b);z=ground(scene,p);hit=tf.ray_cast(Vector((p.x,p.y,b-.20)),Z,.6)[0]
            assert hit is not None and hit.z<z and z-hit.z<.08
            top=tf.ray_cast(Vector((p.x,p.y,b+.15)),-Z,.3)[0]
            assert top is not None and top.z>z
            support+=1
    face=0
    for s in (-.14,-.07,0,.07,.14):
        for h in (.10,.22,.38,.47):
            hit=ts.ray_cast(world(s,.4,h,b),-D,.8)[0]
            assert hit is not None and abs((hit-C).dot(D)-.018)<.002
            face+=1
    # Against every visible evaluated old mesh whose world bounds intersects
    # the newly built low plaque. This does not compare old grass (intentional embedded foot).
    corners=[world(s,d,z,b)for s in (-W*.5,W*.5)for d in (-.044,.027)for z in (-.024,.57)]
    low=[min(v[i]for v in corners) for i in range(3)];high=[max(v[i]for v in corners)for i in range(3)]
    compared=0;evaluated={o.original.name for o in dg.objects}
    for o in scene.objects:
        if o in obs or o.type!="MESH" or o.hide_render or o.name in (GRASS,"OSM 校园地表") or o.name not in evaluated:continue
        box=[o.matrix_world@Vector(v)for v in o.bound_box]
        if any(max(v[i]for v in box)<low[i] or min(v[i]for v in box)>high[i]for i in range(3)):continue
        t=bvh(o,dg);assert not ts.overlap(t) and not tf.overlap(t),o.name;compared+=1
    return {"new_meshes":5,"editable_glyphs":2,"permanent_marker_count":1,"ground_contact_rays":support,"plaque_face_rays":face,"local_bvh_neighbor_checks":compared,"relative_u_d_m":[1.58,.50],"world_xy_m":[round(C.x,3),round(C.y,3)],"unreadable_text_omitted":True}
