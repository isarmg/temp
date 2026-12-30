"""B026 open court: the two visible adjoining façades in official b23 orientation photo."""
import bpy
import bmesh
from mathutils import Vector

GROUP = "B026 · 学15北凹庭 · 官方迎新实景"
SOURCE = "https://yingxin.cugb.edu.cn/cugbyx/building_x15.shtml"
PHOTO = "https://yingxin.cugb.edu.cn/cugbyx/images/b23.png"
CODE = "B026"
KEY = "w346765171"
# North-facing back wall and east-facing western return; original vertices
# read from the published 5b69848 integrated model. The north-east inner return,
# farther off camera, deliberately stays untouched.
FACES = (
    ("北向内庭长墙", (94.710, 177.817), (71.123, 177.070), 5),
    ("东向内庭西翼", (71.123, 177.070), (70.652, 191.881), 3),
)
FLOORS = (3.13, 6.09, 9.05, 12.01)
UP = Vector((0, 0, 1))


def root_for(scene):
    root, = [o for o in scene.objects if o.get("档案编号") == CODE and o.get("地图ID") == KEY]
    verts = [root.matrix_world @ v.co for v in root.data.vertices]
    assert abs(max(p.z for p in verts) - 15.24) < .005
    low = [p for p in verts if p.z < .10]
    for _label, a, b, _count in FACES:
        for xy in (a, b):
            assert min((Vector((p.x, p.y))-Vector(xy)).length for p in low) < .002, xy
    return root


def material(name, rgb, rough=.8):
    name = GROUP + " · " + name
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1.)
    p.inputs["Roughness"].default_value = rough
    return m


class Face:
    def __init__(self, label, a, b, count):
        self.label = label
        self.a = Vector((*a, 0.))
        self.b = Vector((*b, 0.))
        self.u = (self.b - self.a).normalized()
        self.n = self.u.cross(UP)
        self.length = (self.b - self.a).length
        self.count = count

    def point(self, s, d, z):
        return self.a + self.u * s + self.n * d + UP * z


class Batch:
    def __init__(self, face):
        self.face = face
        self.v, self.f = [], []

    def box(self, s0, s1, d0, d1, z0, z1):
        assert s1>s0 and d1>d0 and z1>z0
        k = len(self.v)
        self.v.extend(self.face.point(s, d, z) for z in (z0,z1)
                      for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        self.f.extend(tuple(k+i for i in t) for t in (
            (0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))

    def slant(self, s0,z0,s1,z1,d,thickness=.023):
        # Visible diamond-pattern solid bars. Rectangular section, oriented in
        # the wall plane, independent of the shading/material behind.
        p0,p1 = Vector((s0,z0)), Vector((s1,z1))
        tangent = (p1-p0).normalized()
        q = Vector((-tangent.y,tangent.x))*thickness/2
        ring = (p0-q,p1-q,p1+q,p0+q)
        k=len(self.v)
        self.v.extend(self.face.point(p.x, dep, p.y) for dep in
                      (d-thickness/2,d+thickness/2) for p in ring)
        self.f.extend(tuple(k+i for i in t) for t in (
            (0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))

    def install(self, collection, name, mat, root):
        mesh = bpy.data.meshes.new(GROUP + " · " + self.face.label + " · " + name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(mesh.name, mesh)
        collection.objects.link(o)
        mesh.materials.append(mat)
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o["来源"] = PHOTO
        o["内庭墙面"] = self.face.label
        o["构件组"] = name
        return o


def apply(scene):
    root = root_for(scene)
    if bpy.data.collections.get(GROUP):
        raise ValueError("B026 courtyard already applied")
    c = bpy.data.collections.new(GROUP)
    scene.collection.children.link(c)
    c["来源"] = SOURCE + " ; " + PHOTO
    c["范围"] = "唯一北向凹庭照片可见相邻内墙；方位为足迹与相邻墙面透视估配，非测绘；未见东长外墙及另一内回墙不改。"
    c["估配"] = "四层突出阳台带；首层菱形金属栏，阳台后可见深色墙/窗简化；不制作住户和临时晾晒物。"
    mats = {
        "slabs":material("玫红阳台和混凝土板",(.58,.32,.29)),
        "trim":material("浅粉白檐口",(.75,.61,.53)),
        "pink":material("浅玫红阳台栏板",(.68,.42,.37)),
        "shadow":material("阳台深影",(.23,.16,.15)),
        "glass":material("阳台后暗窗玻璃",(.19,.27,.28),.37),
        "frame":material("淡灰白门窗边",(.73,.71,.65)),
        "rail":material("首层灰白铁条",(.57,.61,.56),.55)
    }
    for label,a,b,count in FACES:
        e=Face(label,a,b,count)
        q = {key: Batch(e) for key in mats}
        lo, hi = .24, e.length-.24
        width=hi-lo
        pitch=width/count
        depth=1.08
        # Projected open balcony behind its solid outer pink panel, capped by
        # a continuous cream slab. This is geometry, not a photo decal.
        for z in FLOORS:
            q["slabs"].box(lo,hi,.01,depth,z-.20,z)
            q["trim"].box(lo,hi,depth-.03,depth+.045,z-.09,z+.05)
            q["pink"].box(lo,hi,depth-.115,depth-.025,z+.05,z+.91)
            q["trim"].box(lo,hi,depth-.13,depth+.005,z+.91,z+.985)
            # Upper-story ceiling beams and visible partitions.
            for i in range(count+1):
                s=lo+i*pitch
                a0=max(lo,s-.105);a1=min(hi,s+.105)
                q["slabs"].box(a0,a1,.035,depth-.13,z,z+2.80)
            for i in range(count):
                x=lo+(i+.50)*pitch
                # Shadowed wall behind the open front. No claim of surveyed
                # exact door/window positions or interior rooms.
                q["shadow"].box(x-pitch*.35,x+pitch*.35,.012,.035,z+.85,z+2.41)
                q["glass"].box(x-pitch*.28,x+pitch*.28,.037,.057,z+.94,z+2.31)
                w=pitch*.56
                for xx in (x-w/2,x,x+w/2):
                    q["frame"].box(xx-.023,xx+.023,.058,.103,z+.94,z+2.31)
                for zz in (z+.96,z+1.91,z+2.30):
                    q["frame"].box(x-w/2,x+w/2,.057,.103,zz-.023,zz+.023)
        q["slabs"].box(lo,hi,.015,depth,14.98,15.19)
        q["trim"].box(lo,hi,depth-.06,depth+.065,15.10,15.22)
        # Lowest row has fixed pale railings with repeated diamond motif.
        # Its visible external geometry is clipped to the same two faces.
        z0,z1=.77,2.84
        q["pink"].box(lo,hi,.01,.91,.20,.77)
        q["trim"].box(lo,hi,.79,1.02,.70,.80)
        for i in range(count):
            s0=lo+i*pitch+.14; s1=lo+(i+1)*pitch-.14
            q["shadow"].box(s0,s1,.025,.046,z0,z1)
            n=max(5,round((s1-s0)/.17))
            for j in range(n+1):
                s=s0+(s1-s0)*j/n
                q["rail"].box(s-.009,s+.009,.925,.95,z0,z1)
            for z in (z0,1.66,z1):
                q["rail"].box(s0,s1,.915,.964,z-.024,z+.024)
            for j in range(max(1,round((s1-s0)/1.15))):
                k=max(1,round((s1-s0)/1.15))
                x=s0+(s1-s0)*(j+.5)/k
                h=.31; w=min(.42,(s1-s0)/k*.42)
                pts=((x-w,1.66),(x,1.66+h),(x+w,1.66),(x,1.66-h),(x-w,1.66))
                for (sa,za),(sb,zb) in zip(pts,pts[1:]):
                    q["rail"].slant(sa,za,sb,zb,.968)
        for key,batch in q.items():
            batch.install(c,key,mats[key],root)
    bpy.context.view_layer.update()
    return c


def check(scene):
    root=root_for(scene)
    c=scene.collection.children[GROUP]
    assert len(c.objects)==14
    for label,a,b,count in FACES:
        e=Face(label,a,b,count)
        objects=[o for o in c.objects if o.get("内庭墙面")==label]
        assert len(objects)==7
        for o in objects:
            assert o.parent==root and o.type=="MESH"
            assert o.get("来源")==PHOTO
            bm=bmesh.new()
            bm.from_mesh(o.data)
            try:
                assert bm.calc_volume(signed=True)>0 and all(edge.is_manifold for edge in bm.edges),o.name
            finally:
                bm.free()
            for v in o.data.vertices:
                p=o.matrix_world@v.co-e.a
                assert .16<p.dot(e.u)<e.length-.16
                assert 0<p.dot(e.n)<1.18
                assert .19<p.z<15.24
        for component in ("slabs","pink","trim","rail"):
            assert any(o.get("构件组")==component for o in objects)
    return {"new_meshes":14,"visible_adjacent_faces":2,"open_balcony_rows":4,
            "model_back_wall_m":round(Face(*FACES[0]).length,3),
            "model_return_m":round(Face(*FACES[1]).length,3),
            "footprint_unchanged":True,"opposite_return_unmodeled":True}
