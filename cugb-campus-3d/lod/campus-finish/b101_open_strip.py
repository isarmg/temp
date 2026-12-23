"""B101 source archive: replace unsupported rectangular bungalow with open hardscape."""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import noise_mat

ID="B101"
KEY="w1046074497"
GROUP="B101 · 学院路西侧实证开放条带"
FACE="B101 · 露天浅灰铺面"
# B101 source footprint encloses the corridor in the four independent imagery
# versions, but is not a measurement of the pavement edges. Keep this footprint
# only as the bounded correction envelope; do not touch neighbouring surface.
RING=((503.375,275.374),(504.265,236.052),(510.857,236.204),(509.959,275.526))
GROUND=-.020
TOP=.006
BOTTOM=-.027
NONPHYSICAL=("S2B_","仅渲染用背景地面","校区参考边界","校园与街区模型底板","OSM 校园地表")

def _archive(scene):
    r,=[o for o in scene.objects if o.get("档案编号")==ID and o.get("地图ID")==KEY]
    w,=[o for o in r.children if "示意门窗" in o.name]
    label=scene.objects[ID+" · 屋顶编号"]
    assert w.type=="MESH" and r.type=="MESH" and label.type=="FONT"
    return r,w,label

def _bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [tuple(p.vertices) for p in o.data.polygons])

def _probe_points(n=30,m=7):
    a,b,c,d=map(Vector,RING)
    for i in range(1,n+1):
        u=i/(n+1)
        for j in range(1,m+1):
            v=j/(m+1)
            yield a.lerp(b,u).lerp(d.lerp(c,u),v)

def _overlap_meshes(scene, excluded):
    """AABB-filter the actual existing mesh set; exclude nonphysical scene aids."""
    result=[]
    for o in scene.objects:
        if o.name in excluded or o.type!="MESH" or o.hide_render or o.hide_viewport or o.name.startswith(NONPHYSICAL):
            continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        if max(v.x for v in bb)<503.375 or min(v.x for v in bb)>510.857:continue
        if max(v.y for v in bb)<236.052 or min(v.y for v in bb)>275.526:continue
        result.append((o.name,_bvh(o)))
    return result

def _check_base(scene,excluded):
    terrain=_bvh(scene.objects["OSM 校园地表"])
    overlap=_overlap_meshes(scene,excluded)
    for xy in _probe_points():
        p=Vector((xy.x,xy.y,15))
        h,*_=terrain.ray_cast(p,Vector((0,0,-1)),30)
        assert h is not None and abs(h.z-GROUND)<1e-5,(xy,h)
        for name,bvh in overlap:
            t,*_=bvh.ray_cast(p,Vector((0,0,-1)),30)
            assert not t or t.z<GROUND-.001,(xy,name,t)
    return len(overlap)

def apply(scene,layers):
    assert GROUP not in bpy.data.collections and FACE not in scene.objects
    r,w,label=_archive(scene)
    vl=scene.view_layers[0];vl.update()
    assert not r.hide_render and not w.hide_render
    row,=[x for x in layers["buildings"] if x.get("archive_code")==ID]
    assert row["key"]==KEY and row["height"]==11.2
    assert {tuple(x) for x in row["polygon"][0]}==set(RING)
    # The original strip is bare terrain in this formal scene: no existing
    # road, pavement, or wall is duplicated at the candidate's footprint.
    excluded={r.name,w.name,label.name}
    overlap_count=_check_base(scene,excluded)
    for o in (r,w,label):
        o.hide_viewport=True;o.hide_render=True;o.hide_set(True,view_layer=vl)
    r["实景校正"]="原始OSM档案保留，四期公开原生影像明确非连续楼体；隐藏11.2m概念楼、示意门窗及屋顶编号。"
    r["当前形态"]="学院路西侧开放浅色硬质条带（用途不确定，不计为实物楼栋）"
    coll=bpy.data.collections.new(GROUP);scene.collection.children.link(coll)
    coll["证据"]="Esri Wayback 34007/41468/49999/12718，z19 y198501 x431585–431586；OSM w1046074497档案保留。"
    coll["检查"]="保守保留原归档四角作为修正范围；不将本条带认作停车场或确定宽度、铺装材料，不改其他楼、街道或绿化。"
    verts=[(x,y,z) for z in (BOTTOM,TOP) for x,y in RING]
    faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    mesh=bpy.data.meshes.new(FACE);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(FACE,mesh);coll.objects.link(ob)
    ob.data.materials.append(noise_mat("B101 · 浅灰硬质面估配","a2a095","c0bdb0",.92,8,125,.002))
    ob["来源"]="四版原生影像存在浅色露天条带；位置估配、非实测。"
    scene["B101实景校正"]="保留B101来源档案，隐藏错误概念实体，实际补一块可编辑开放硬质面。"
    vl.update()
    return {"prior_bbox_meshes":overlap_count,"prior_bare_terrain_probes":210}

def check(scene,layers):
    r,w,label=_archive(scene);vl=scene.view_layers[0];vl.update()
    assert r.get("当前形态") and r.get("实景校正")
    assert all(o.hide_render and o.hide_viewport and o.hide_get(view_layer=vl) for o in (r,w,label))
    row,=[x for x in layers["buildings"] if x.get("archive_code")==ID]
    assert row["key"]==KEY and row["scope_cut_fraction"]==1.
    assert set(tuple(p) for p in row["polygon"][0])==set(RING)
    # Blender excludes hide_viewport objects from evaluation after reopening:
    # their matrix_world may be identity, though original RNA local transform
    # remains stored. This root is unparented; matrix_basis is its actual
    # stored world transform, confirmed against exact archive coordinates.
    assert r.parent is None and len(r.constraints)==0
    basis=r.matrix_basis
    assert all(abs(basis[i][j]-(1. if i==j else 0.))<1e-6 for i in range(3) for j in range(3))
    assert len(r.data.vertices)==8 and len(r.data.polygons)==8
    world=[basis@v.co for v in r.data.vertices]
    assert abs(max(p.z for p in world)-11.24)<1e-4
    assert abs(min(p.z for p in world)-BOTTOM)<1e-4
    assert {(round(p.x,3),round(p.y,3)) for p in world if abs(p.z-11.24)<1e-4}==set(RING)
    assert {(round(p.x,3),round(p.y,3)) for p in world if abs(p.z-BOTTOM)<1e-4}==set(RING)
    c=bpy.data.collections[GROUP];ob,=c.objects
    assert ob.name==FACE and ob.type=="MESH" and not ob.hide_render and not ob.hide_viewport
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert len(bm.verts)==8 and len(bm.faces)==6
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free()
    terrain_count=_check_base(scene,{r.name,w.name,label.name,ob.name})
    s=_bvh(ob);count=0
    for xy in _probe_points():
        h,*_=s.ray_cast(Vector((xy.x,xy.y,15)),Vector((0,0,-1)),30)
        assert h and abs(h.z-TOP)<1e-5,xy
        count+=1
    for y in (237.2,243.,252.,263.,274.):
        for x in (501.8,502.8,511.5,512.3):
            h,*_=s.ray_cast(Vector((x,y,15)),Vector((0,0,-1)),30)
            assert not h,(x,y)
    # Adjacent source archives remain present and visible, never inferred
    # from this corridor evidence to be the same structure or parking.
    for code in ("B096","B097","B098","B099","B100","B102"):
        n,=[x for x in scene.objects if x.get("档案编号")==code]
        assert not n.hide_render and not n.hide_viewport
    return {"archived_source_root":1,"hidden_root_window_label":3,
            "editable_closed_meshes":1,"new_top_probes":count,
            "prior_terrain_probes":count,"outside_exclusion_probes":20,
            "other_prior_bbox_meshes":terrain_count,
            "untouched_neighbor_archives":6}
