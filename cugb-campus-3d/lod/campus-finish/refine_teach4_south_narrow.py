"""B029 south small-door bay: three independently editable recessed upper windows."""
import bmesh
import bpy
from mathutils import Vector
from build_east_gate import Batches
from check_teach2_north import bvh
from refine_teaching_24 import Face

SCOPE = "B029 · 南小门上方红砖窄窗"
MARK = "教4南小门上方 · 实景窄窗"
PREFIX = "教4 · 临路红砖窄窗正段 · "
# Replaces only generic bay #4 (zero-based 3). Keep its neighbors, doorway and fascia.
TRIM = {"奶灰窗裙嵌板":2,"窗裙二次收边":2,"窄浅色窗竖带":1,
        "横窗梃":9,"深灰竖分框":9,"浅石窗台":3,"深窗洞":3,"玻璃门窗":3}
CENTER = 11.58
LEVELS = ((5.57,.94,.76),(8.74,1.05,.95),(12.12,1.02,.85))


def facade(data):
    row, = [r for r in data["buildings"] if r["archive_code"]=="B029"]
    assert row["key"]=="w381398540"
    ring=row["polygon"][0]
    s=Face(ring[8],ring[7])
    assert 38.38<s.width<38.40 and s.n.y<-.99
    return s


def cut_template(root,s):
    for kind,count in TRIM.items():
        obj, = (o for o in root.children_recursive if o.name == PREFIX+kind)
        bm=bmesh.new()
        try:
            bm.from_mesh(obj.data)
            pending=set(bm.verts)
            cuts=[]
            while pending:
                island=[pending.pop()]
                for v in island:
                    for e in v.link_edges:
                        n=e.other_vert(v)
                        if n in pending:
                            pending.remove(n)
                            island.append(n)
                ps=[obj.matrix_world@v.co-s.a for v in island]
                if all(11.05<p.dot(s.t)<13.52 and .015<p.dot(s.n)<.44 and p.z>3.81 for p in ps):
                    assert len(island)==8,(kind,len(island))
                    cuts.append(island)
            assert len(cuts)==count,(kind,len(cuts),count)
            bmesh.ops.delete(bm,geom=[v for i in cuts for v in i],context="VERTS")
            bm.normal_update()
            bm.to_mesh(obj.data)
            obj.data.update()
        finally:
            bm.free()


def cut_cosmetic_openings(root,s):
    """Recreate the same flush wall surface with three punched openings."""
    ob, = (o for o in root.children_recursive if o.name==PREFIX+"红砖主体面")
    mesh=ob.data
    assert len(mesh.vertices)==8 and len(mesh.polygons)==6 and len(mesh.materials)==1
    mat=mesh.materials[0]
    assert ob.matrix_world.to_3x3().determinant() > 0
    inv=ob.matrix_world.inverted()
    local=[ob.matrix_world@v.co-s.a for v in mesh.vertices]
    assert abs(max(v.dot(s.n) for v in local)-.1015)<.003
    assert abs(max(v.z for v in local)-14.605)<.003
    blocks=Batches(None)
    def span(a,b,low,high):
        s.box(blocks,"wall",mat,(a+b)/2,.051,(low+high)/2,b-a,.101,high-low)
    low=-.005
    for z,w,h in LEVELS:
        lo,hi=z-h/2,z+h/2
        span(0,s.width,low,lo)
        span(0,CENTER-w/2,lo,hi)
        span(CENTER+w/2,s.width,lo,hi)
        low=hi
    span(0,s.width,low,14.605)
    verts,faces=blocks.registry[("wall",mat)]
    mesh.clear_geometry()
    mesh.from_pydata([tuple(inv @ Vector(v)) for v in verts],[],faces)
    mesh.update()
    assert len(mesh.materials)==1 and mesh.materials[0]==mat


def apply_teach4_south_narrow(scene,parent,data):
    root, = (o for o in scene.objects if o.get("档案编号")=="B029")
    assert root["地图ID"]=="w381398540" and SCOPE not in bpy.data.collections
    s=facade(data)
    bpy.context.view_layer.update()
    cut_template(root,s)
    cut_cosmetic_openings(root,s)
    src={label:next(o for o in root.children_recursive if o.name==PREFIX+name)
         .data.materials[0] for label,name in {
          "brick":"红砖主体面","stone":"浅石窗台","trim":"深灰竖分框","glass":"玻璃门窗",
          "shade":"深窗洞"}.items()}
    grp=bpy.data.collections.new(SCOPE)
    parent.children.link(grp)
    grp["参照"]="教4修缮校团委214816照片；校方全景009/6664909 63820728 l"
    grp["范围"]="原南小门上方单竖轴三扇红砖浅龛窄窗，安装尺寸按已有比例估配。"
    batch=Batches(grp)
    def box(label,mat,x,d,z,w,depth,h):
        s.box(batch,"教4南窄窗 · "+label,src[mat],x,d,z,w,depth,h)
    def span(label,mat,a,b,lo,hi,d,dep):
        box(label,mat,(a+b)/2,d,(lo+hi)/2,b-a,dep,hi-lo)
    for j,(z,w,h) in enumerate(LEVELS,1):
        a,b=CENTER-w/2,CENTER+w/2
        lo,hi=z-h/2,z+h/2
        span(f"{j} · 窗后阴影","shade",a,b,lo,hi,.026,.01)
        span(f"{j} · 深灰玻璃","glass",a+.038,b-.038,lo+.042,hi-.042,.053,.012)
        for q in (a+.023,CENTER,b-.023):
            box(f"{j} · 窄窗竖梃","trim",q,.072,z,.046,.035,h)
        for zz in (lo+.022,hi-.022):
            box(f"{j} · 窄窗横框","trim",CENTER,.072,zz,w,.035,.044)
        box(f"{j} · 浅石窗台","stone",CENTER,.182,lo-.038,w+.19,.235,.075)
        if j<3:
            box(f"{j} · 浅石过梁","stone",CENTER,.180,hi+.044,w+.19,.232,.083)
    batch.flush()
    for ob in grp.objects:
        tr=ob.matrix_world.copy()
        ob.parent=root
        ob.matrix_parent_inverse=root.matrix_world.inverted()
        ob.matrix_world=tr
        ob[MARK]=True
    return grp


def check_teach4_south_narrow(scene,data):
    root, = (o for o in scene.objects if o.get("档案编号")=="B029")
    s=facade(data)
    grp=bpy.data.collections[SCOPE]
    assert all(o.parent==root and o.type=="MESH" and o.get(MARK) and not o.hide_render for o in grp.objects)
    allgeo=bvh([o for o in [root,*root.children_recursive] if o.type=="MESH" and not o.hide_render])
    new=bvh(grp.objects)
    count=0
    def cast(x,z):
        return allgeo(s.xyz(x,.48,z),-s.n,1.5)
    for j,(z,w,h) in enumerate(LEVELS,1):
        for dx in (-.20,.20):
            pt,ob=cast(CENTER+dx,z)
            assert ob and ob.get(MARK) and "深灰玻璃" in ob.name,(j,dx,ob,pt)
            assert .052<(pt-s.a).dot(s.n)<.066
            count+=1
        _,ob=cast(CENTER,z)
        assert ob and "窄窗竖梃" in ob.name and ob.get(MARK)
        _,ob=cast(CENTER,z-h/2-.039)
        assert ob and "浅石窗台" in ob.name and ob.get(MARK)
        pt,ob=cast(12.75,z)
        assert ob and ob.name==PREFIX+"红砖主体面" and .1<(pt-s.a).dot(s.n)<.104
        count+=3
        if j<3:
            _,ob=cast(CENTER,z+h/2+.041)
            assert ob and "浅石过梁" in ob.name and ob.get(MARK)
            count+=1
    for x,z in ((8.42,5.36),(15.32,8.66),(11.40,3.26),(11.65,1.52),(11.65,14.60)):
        _,added=new(s.xyz(x,.51,z),-s.n,1)
        _,prior=cast(x,z)
        assert added is None and prior and not prior.get(MARK),(x,z,prior)
        count+=1
    return {"editable_meshes":len(grp.objects),"narrow_windows":3,
            "probes":count,"six_glass_points_recessed":True,"two_lintels_and_three_sills":True}
