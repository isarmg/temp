"""Legacy full-view camera gate against exact archived east arc; independent current-view rays."""
import ast,contextlib
import bpy
from bpy_extras.object_utils import world_to_camera_view
from refine_dining_b036 import VIEWS
import refine_b036_southeast_arc as se
import refine_b036_north_portal2027 as north

@contextlib.contextmanager
def east_arc_history(scene):
    """Narrow ten-object rollback; do not relink/hide the unrelated east core."""
    ar=scene.collection.children.get(se.ARCHIVE)
    if ar is None:
        yield
        return
    cur=scene.collection.children[se.COL]
    group,=[g for g in scene.collection.children_recursive if g.name.startswith("11 · B036 餐饮中心")]
    assert ar.hide_render and ar.hide_viewport and not cur.hide_render and not cur.hide_viewport
    assert all(not o.hide_render and not o.hide_viewport for o in cur.objects)
    prior=ast.literal_eval(ar['历史网格签名、世界矩阵及原归属'])
    owner=scene.objects[ar['原父级']]
    assert owner.get('档案编号')=='B036' and owner.get('地图ID')=='w627109330'
    assert set(prior)==set(se.OLD)=={o.name for o in ar.objects}
    assert len([n for n in prior if n.startswith("东弧段 · 可编辑玻璃窗分樘")])==1
    old=[]
    for n,(sig,xform,g) in prior.items():
        o=scene.objects[n];original=bpy.data.collections[g]
        assert original in group.children_recursive[:] or original==group
        assert o.type=='MESH' and se.signature(o)==sig and se.matrix_signature(o)==xform
        assert o.hide_render and o.hide_viewport and o.parent is None and set(o.users_collection)=={ar}
        old.append((o,o.matrix_basis.copy(),o.matrix_parent_inverse.copy(),o.matrix_world.copy(),original))
    try:
        for o,_,_,world,g in old:
            g.objects.link(o);ar.objects.unlink(o)
            o.parent=owner;o.matrix_world=world;o.hide_render=False;o.hide_viewport=False
        cur.hide_render=True;cur.hide_viewport=True
        bpy.context.view_layer.update()
        for o,_,_,_,g in old:
            sig,xform,_=prior[o.name]
            assert o.parent==owner and set(o.users_collection)=={g}
            assert se.signature(o)==sig and se.matrix_signature(o)==xform
        yield
    finally:
        for o,basis,inv,world,g in old:
            if ar not in o.users_collection:ar.objects.link(o)
            if g in o.users_collection:g.objects.unlink(o)
            o.parent=None;o.matrix_parent_inverse=inv;o.matrix_basis=basis
            o.hide_render=True;o.hide_viewport=True
        cur.hide_render=False;cur.hide_viewport=False
        bpy.context.view_layer.update()
        for o,basis,inv,world,g in old:
            sig,xform,_=prior[o.name]
            assert o.parent is None and set(o.users_collection)=={ar}
            assert o.matrix_basis==basis and o.matrix_parent_inverse==inv and o.matrix_world==world
            assert o.hide_render and o.hide_viewport and se.signature(o)==sig and se.matrix_signature(o)==xform
        assert ar.hide_render and ar.hide_viewport and not cur.hide_render and not cur.hide_viewport

def legacy_views(fn,scene):
    """Replay the unmodified older camera test on both narrow historical geometries."""
    with east_arc_history(scene):
        return north.legacy_check(fn,scene)

def current_views(scene):
    """Same original cameras, actual new geometry and no temporary visibility flags."""
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ncam=scene.objects[VIEWS["dining-north"][0]]
    pcam=scene.objects[VIEWS["dining-plaza"][0]]
    def visible(o,cam,point):
        projection=world_to_camera_view(scene,cam,point)
        if not (0<projection.x<1 and 0<projection.y<1 and projection.z>0):return False
        start=cam.matrix_world.translation;ray=point-start
        hit,_,_,_,found,_=scene.ray_cast(dg,start,ray.normalized(),distance=ray.length+.003)
        return hit and found==o
    signs=[o for o in scene.collection.children[north.COL].objects if o.type=='FONT']
    assert len(signs)==6 and len({o.data.font for o in signs})==1
    assert "".join(o.data.body for o in sorted(signs,key=lambda o:o.matrix_world.translation.x,reverse=True))=="地大餐饮中心"
    for o in signs:
        assert not o.hide_viewport and not o.hide_render and o.data.extrude>0
        ev=o.evaluated_get(dg);glyph=ev.to_mesh()
        try:
            front=max((q for q in glyph.polygons if q.normal.z>.99),key=lambda q:q.area)
            point=o.matrix_world@front.center
        finally:ev.to_mesh_clear()
        assert visible(o,ncam,point),o.name
    arc=scene.objects[se.PREFIX+"三排独立玻璃窗扇"]
    assert not arc.hide_render and not arc.hide_viewport
    panes=[q for q in arc.data.polygons if q.normal.x>.3 and abs(q.normal.z)<.01]
    rows=(5.875,9.325,12.885);counts=[];tested=[]
    for z in rows:
        qs=[q for q in panes if abs(q.center.z-z)<.1]
        counts.append(sum(visible(arc,pcam,arc.matrix_world@q.center) for q in qs))
        tested.append(len(qs))
    assert all(n>0 for n in counts),counts
    return {'new_north_visible_glyphs':len(signs),'current_arc_camera_faces_tested':tested,
            'current_arc_camera_faces_visible':counts,'plaza_visible_rows':len(rows)}
