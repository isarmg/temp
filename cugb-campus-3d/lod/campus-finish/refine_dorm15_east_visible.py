"""B026 east wall: the visible north-end upper windows and near ground band from public 082–084."""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

GROUP="B026 · 学15东墙082–084 · 可辨窗格与底层"
TAG="dorm15_east_visible_20270101"
ROOT="B026 · 学15楼 · w346765171"
OLD=ROOT+" · 示意门窗"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES=(PANO+"63820801/imgs/mobile_r.jpg",PANO+"63820802/imgs/mobile_r.jpg",PANO+"63820803/imgs/mobile_b.jpg")
UP=Vector((0,0,1))
A=Vector((108.981,193.54,0.0))
B=Vector((109.993,161.732,0.0))
T=(B-A).normalized()
N=UP.cross(T)
L=(B-A).length
MASK="学15东实景局部替换" # historic trial mask, must not exist
UPPER_ROWS=(7.71,10.67,13.63)
UPPER_SPANS=((.32,3.88),(4.10,7.28))
LOWER_SPANS=((.32,3.88),(4.10,7.28),(7.50,11.14),(17.10,20.54))
DOOR=(14.7,16.05)
# Preserved original footprint and unobserved facade. Exact old model quads only,
# not whole side/other windows. A shallow physical wall skin leaves the legacy mask unchanged.
MASKED_INDICES={104,108,112,116,118,119,120,122,123}

def _world(s,d,z):return A+T*s+N*d+UP*z

def root_for(scene):
    o=scene.objects.get(ROOT)
    assert o and o.get("档案编号")=="B026" and o.get("地图ID")=="w346765171"
    p=[o.matrix_world@v.co for v in o.data.vertices]
    assert abs(min(x.z for x in p)-.04)<.002 and abs(max(x.z for x in p)-15.24)<.002
    for q in A,B:
        assert min((Vector((x.x,x.y,0))-q).length for x in p)<.002
    return o

def mat(label,original,color):
    m=bpy.data.materials.get(original)
    if m:return m
    m=bpy.data.materials.new(GROUP+" · "+label)
    m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=.75 if "玻璃" not in label else .29
    return m

class Boxes:
    def __init__(self):self.v=[];self.f=[]
    def box(self,s0,s1,d0,d1,z0,z1):
        assert s0<s1 and d0<d1 and z0<z1
        q=len(self.v)
        self.v.extend(_world(s,d,z) for s,d,z in ((s0,d0,z0),(s1,d0,z0),(s1,d1,z0),(s0,d1,z0),(s0,d0,z1),(s1,d0,z1),(s1,d1,z1),(s0,d1,z1)))
        self.f.extend(tuple(q+i for i in t) for t in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))
    def install(self,c,name,m,root):
        assert self.v
        mesh=bpy.data.meshes.new(GROUP+" · "+name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh);c.objects.link(obj);mesh.materials.append(m)
        obj.parent=root;obj.matrix_parent_inverse=root.matrix_world.inverted()
        obj[TAG]=True;obj["part_id"]=name;obj["实景来源"]=" ; ".join(SOURCES);return obj

def observed_old_quads(root,scene):
    old=scene.objects.get(OLD);assert old and old.parent==root and len(old.data.polygons)==216
    p=[old.matrix_world@v.co for v in old.data.vertices]
    ids=[]
    for f in old.data.polygons:
        c=sum((p[i] for i in f.vertices),Vector())/len(f.vertices)
        u,n=(c-A).dot(T),(c-A).dot(N)
        if abs(n-.042)<.006 and (
            (.0<u<20.6 and 1.9<c.z<2.2) or
            (0.0<u<7.3 and 9.4<c.z<13.6)):
            ids.append(f.index)
    assert set(ids)==MASKED_INDICES,(ids,MASKED_INDICES)
    assert old.vertex_groups.get(MASK) is None and old.modifiers.get(MASK) is None
    return old,ids

def apply(scene):
    if bpy.data.collections.get(GROUP):
        raise RuntimeError("B026 east visible group already present")
    root=root_for(scene);old,ids=observed_old_quads(root,scene)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=" ; ".join(SOURCES)
    c["限制"]="B026东面以北端靠三处可辨上排和底层格栅、单一可辨门为限。背面、树后窗和室内均不推定；图像、旧模型比例估配非测绘。"
    c["原示意窗实墙薄壳遮蔽数"]=len(ids)
    sp=mat("裙带","学15 · 沿窗深粉红裙",(.50,.24,.18))
    glass=mat("蓝灰玻璃","学15 · 蓝灰封窗",(.13,.26,.31))
    alt=mat("浅玻璃","学15 · 稍浅封窗",(.23,.37,.40))
    frame=mat("浅色铝框","学15 · 淡灰铝窗框",(.73,.76,.72))
    grd=mat("竖格栅","学15 · 暗灰格栅",(.40,.44,.41))
    dark=mat("门框后暗底","学15 · 暗灰门窗退缝",(.16,.20,.21))
    ac=mat("外机外壳","学15 · 灰白室外机",(.72,.73,.68))
    wire=mat("外机栅面","学15 · 室外机灰架",(.18,.23,.21))
    skin=Boxes(); skirts=Boxes(); main=Boxes(); transom=Boxes(); frames=Boxes(); lower=Boxes(); bars=Boxes(); door=Boxes(); dframe=Boxes(); units=Boxes(); unitface=Boxes()
    # Thin same-material physical surfaces, above original d=.042 generic
    # window quads but behind new visible glass. Reversible independent mesh.
    skin.box(.215,20.65,.043,.052,.04,3.18)
    skin.box(.245,7.31,.043,.052,6.88,14.5)
    skin.install(c,"局部原红墙色遮示意窗薄面",root.data.materials[0],root)
    # Only northernmost clearly exposed corner, two adjacent window divisions.
    for z in UPPER_ROWS:
        for lo,hi in UPPER_SPANS:
            skirts.box(lo-.04,hi+.04,.012,.155,z-1.04,z-.62)
            # The image shows a blue-grey narrow upper transom over white mullions.
            for i in range(3):
                a=lo+(hi-lo)*i/3;b=lo+(hi-lo)*(i+1)/3
                main.box(a+.034,b-.034,.057,.115,z-.58,z+.37)
                transom.box(a+.034,b-.034,.058,.117,z+.423,z+.83)
            for i in range(4):
                s=lo+(hi-lo)*i/3
                frames.box(s-.031,s+.031,.117,.176,z-.62,z+.86)
            for zz in (z-.62,z+.397,z+.86):
                frames.box(lo,hi,.117,.176,zz-.027,zz+.027)
    # Ground grille and glazing, visible through two independent views.
    for lo,hi in LOWER_SPANS:
        skirts.box(lo-.04,hi+.04,.012,.13,.05,.91)
        for i in range(4):
            a=lo+(hi-lo)*i/4;b=lo+(hi-lo)*(i+1)/4
            lower.box(a+.024,b-.024,.055,.112,1.04,2.64)
        for i in range(5):
            s=lo+(hi-lo)*i/4
            frames.box(s-.027,s+.027,.114,.168,1.01,2.69)
        for zz in (1.01,2.69):
            frames.box(lo,hi,.115,.168,zz-.027,zz+.027)
            bars.box(lo-.015,hi+.015,.205,.239,zz-.024,zz+.024)
        count=round((hi-lo)/.23)
        for i in range(1,count):
            s=lo+(hi-lo)*i/count
            bars.box(s-.013,s+.013,.204,.241,1.046,2.656)
    # One shallow visual door leaf, NOT cut into the building or made accessible.
    a,b=DOOR
    door.box(a,b,.012,.055,.04,2.31)
    door.box(a+.10,b-.10,.057,.097,.15,2.18)
    dframe.box(a-.03,a+.063,.102,.171,.04,2.32)
    dframe.box(b-.063,b+.03,.102,.171,.04,2.32)
    dframe.box((a+b)/2-.031,(a+b)/2+.031,.102,.171,.09,2.263)
    dframe.box(a-.03,b+.03,.102,.171,.08,.145)
    dframe.box(a-.03,b+.03,.102,.171,2.22,2.32)
    dframe.box(a-.12,b+.12,.011,.31,2.32,2.47)
    # Four individually seen wall-side machine shapes. No wiring or unknown count.
    for s,z in ((3.65,12.59),(4.82,12.59),(5.10,.78),(9.70,.78)):
        units.box(s-.33,s+.33,.153,.545,z-.30,z+.30)
        unitface.box(s-.24,s+.24,.545,.562,z-.21,z+.21)
        for i in range(5):
            zz=z-.17+i*.085
            frames.box(s-.23,s+.23,.562,.580,zz-.012,zz+.012)
    for pieces,label,m in ((skirts,"红窗裙及一下层基带",sp),(main,"上三排可见主窗",glass),
        (transom,"上三排可见窄亮窗",alt),(frames,"上下白灰铝框与外机格条",frame),
        (lower,"底层可见窗带",glass),(bars,"底层可见竖铁格栅",grd),
        (door,"可辨单处门扇暗面",dark),(dframe,"可辨门浅灰框及眉",frame),
        (units,"四处可辨外机外形",ac),(unitface,"四处外机暗格面",wire)):
        pieces.install(c,label,m,root)
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    root=root_for(scene);c=bpy.data.collections.get(GROUP);old=scene.objects.get(OLD)
    assert c and len(c.objects)==11 and old
    assert c["原示意窗实墙薄壳遮蔽数"]==len(MASKED_INDICES)
    observed_old_quads(root,scene) # legacy modifiers and vertex groups were not edited
    meshes={}
    for o in c.objects:
        assert o.type=="MESH" and o.parent==root and o.get(TAG) and not o.hide_render and not o.hide_viewport
        v=[o.matrix_world@x.co for x in o.data.vertices]
        s=[(x-A).dot(T) for x in v];d=[(x-A).dot(N) for x in v]
        assert min(s)>.20 and max(s)<20.7 and min(d)>.005 and max(d)<.582 and min(x.z for x in v)>.03 and max(x.z for x in v)<14.55
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free();meshes[o["part_id"]]=BVHTree.FromPolygons(v,[tuple(f.vertices) for f in o.data.polygons],all_triangles=False)
    def hit(tree,s,z,d=1.0):
        loc,normal,idx,dist=tree.ray_cast(_world(s,d,z),-N,2.0)
        assert loc is not None,(s,z)
        return (loc-A).dot(N)
    rays=0
    main=meshes["上三排可见主窗"];small=meshes["上三排可见窄亮窗"]
    for z in UPPER_ROWS:
        for lo,hi in UPPER_SPANS:
            for i in range(3):
                s=lo+(hi-lo)*(i+.5)/3
                assert abs(hit(main,s,z)-.115)<.003;assert abs(hit(small,s,z+.62)-.117)<.003;rays+=2
    down=meshes["底层可见窗带"];bar=meshes["底层可见竖铁格栅"]
    for lo,hi in LOWER_SPANS:
        for i in range(4):
            s=lo+(hi-lo)*(i+.5)/4
            assert abs(hit(down,s,1.85)-.112)<.003;rays+=1
        count=round((hi-lo)/.23)
        for i in range(1,count):
            s=lo+(hi-lo)*i/count
            assert abs(hit(bar,s,1.8)-.241)<.003;rays+=1
    assert abs(hit(meshes["可辨单处门扇暗面"],sum(DOOR)/2,1.25)-.097)<.003;rays+=1
    skin=meshes["局部原红墙色遮示意窗薄面"]
    skinobj=next(o for o in c.objects if o["part_id"]=="局部原红墙色遮示意窗薄面")
    assert skinobj.data.materials[0]==root.data.materials[0]
    # Every original quad beneath the same-material physical skin is
    # sampled at its centre and four interior near-corners.
    for j in MASKED_INDICES:
        v=[old.matrix_world@old.data.vertices[i].co for i in old.data.polygons[j].vertices]
        centre=sum(v,Vector())/len(v)
        for q in [centre]+[centre*.18+x*.82 for x in v]:
            u=(q-A).dot(T)
            assert abs(hit(skin,u,q.z)-.052)<.003
            assert (q-A).dot(N)<.043
            rays+=1
    # Original root still opaque, new work did not imply any interior apertures.
    whole=[root.matrix_world@v.co for v in root.data.vertices]
    base=BVHTree.FromPolygons(whole,[tuple(f.vertices) for f in root.data.polygons])
    for s in (1.,4.,8.,15.3,21.,30.):
        for z in (1.8,5.5,9.5,13.5):
            assert abs(hit(base,s,z))<.003;rays+=1
    return {"objects":len(c.objects),"facade_length_m":round(L,3),"upper_verified_rows":3,"upper_visible_span_m":7.28,"windows_lower_spans":4,"old_generic_quads_physically_covered":len(MASKED_INDICES),"new_and_root_rays":rays,"estimated":True}
