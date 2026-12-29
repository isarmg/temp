"""B015 north-east brick projection photographed in two stations; not its main door."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="B015 · 学10北侧105 · 暖砖附属小体量"
SOURCE="校方105/6664813 r、106/6664812 r独立两站：与近端深灰主门分开的暖红砖凸体、灰色平檐与西向浅框门；照片估配非测绘。"
A=Vector((-64.235,154.007,0));B=Vector((2.391,155.911,0));U=(B-A).normalized();N=Vector((-U.y,U.x,0));L=(B-A).length
# Near eastern end only; leave the existing main dark-stone door at x~-12.8 m.
S0=L-6.85;S1=L-3.30;D0=.045;D1=2.03;Z0=.105
PAVING="夏广南缘105 · 两侧暖砖闭合基层"
def pt(s,d,z):return A+U*s+N*d+Vector((0,0,z))
def material(name,old,col,rough=.8):
    m=bpy.data.materials.get(old)
    if m:return m
    m=bpy.data.materials.new(COL+" · "+name);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
class Shape:
    def __init__(self):self.v=[];self.f=[]
    def box(self,a,b,c,d,e,f):
        k=len(self.v);self.v.extend(pt(s,y,z)for z in(e,f)for s,y in((a,c),(b,c),(b,d),(a,d)))
        self.f.extend(tuple(k+i for i in q)for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def install(self,c,name,mat):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(COL+" · "+name,me);c.objects.link(o);me.materials.append(mat);o["依据"]=SOURCE;return o
def ground(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B015"]
    assert root.get("地图ID")=="w244249226"
    vs=[root.matrix_world@v.co for v in root.data.vertices]
    assert all(min((Vector((v.x,v.y,0))-q).length for v in vs)<.01 for q in (A,B))
    road=scene.objects[PAVING];dg=bpy.context.evaluated_depsgraph_get()
    tree=BVHTree.FromObject(road,dg);inv=road.matrix_world.inverted()
    for s in (S0+.1,(S0+S1)/2,S1-.1):
        for d in (.18,1.0,D1-.12):
            p=pt(s,d,.5);hit=tree.ray_cast(inv@p,inv.to_3x3()@Vector((0,0,-1)),.65)[0]
            assert hit is not None and .096<(road.matrix_world@hit).z<.112,(s,d,hit)
def apply(scene):
    ground(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SOURCE
    brick=material("暖红砖","学10北面暖红砖",(.45,.22,.16))
    foot=material("深灰石脚","学10深蓝灰石板基脚",(.20,.23,.25))
    roof=material("灰石平檐","学10灰白层梁与框柱",(.43,.44,.41))
    metal=material("浅框","浅灰乳白铝分格",(.61,.62,.58),.50)
    glass=material("暗玻璃","暗绿灰窗玻璃",(.12,.18,.19),.32)
    body,base,top,door,frames=Shape(),Shape(),Shape(),Shape(),Shape()
    # The opaque brick side and shallow stone base remain outside the existing
    # shell; no deletion or access route into resident rooms.
    body.box(S0,S1,D0,D1,Z0+.38,Z0+2.65)
    base.box(S0,S1,D0,D1,Z0,Z0+.38)
    top.box(S0-.10,S1+.10,D0,D1+.11,Z0+2.65,Z0+2.86)
    top.box(S0-.07,S1+.07,D0,D1+.08,Z0+2.86,Z0+2.92)
    # Seen narrow door on west return only; front long red wall remains blank.
    y0,y1=.66,1.60
    door.box(S0-.039,S0-.017,y0,y1,Z0+.035,Z0+2.18)
    for d in (y0,(y0+y1)/2,y1):
        frames.box(S0-.075,S0-.038,d-.025,d+.025,Z0+.02,Z0+2.20)
    for z in (Z0+.035,Z0+.82,Z0+1.81,Z0+2.18):
        frames.box(S0-.075,S0-.038,y0,y1,z-.023,z+.023)
    top.box(S0-.14,S0-.015,y0-.06,y1+.06,Z0,Z0+.045)
    for p,n,m in ((body,"暖红砖实体",brick),(base,"深灰石脚",foot),(top,"连续灰色平檐门槛",roof),(door,"西向可见浅门内扇",glass),(frames,"西向浅框分格",metal)):
        p.install(c,n,m)
    bpy.context.view_layer.update()
def check(scene):
    ground(scene)
    c=scene.collection.children[COL];assert len(c.objects)==5
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co-A
            assert S0-.15<=p.dot(U)<=S1+.11 and 0.04<=p.dot(N)<=D1+.12 and Z0-.001<=v.co.z<=Z0+2.921
    return {"new_editable_meshes":5,"separate_from_existing_main_door":True,"retained_paving_support_probes":9,"estimated_width_m":S1-S0,"estimated_depth_m":D1-D0}
