"""Reopen verification using named, native B011 corner geometry and original wall rays."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach13_sw_openings import (COL,MARK,WEST,SOUTH,INNER,RADIUS,Z_ROUND,
    WEST_SLOTS,W_SLOT_FROM_CORNER,WEST_JOINTS,SOUTH_JOINTS,SOUTH_PRIOR_BANDS,RAILS,STILES,reference,read_layers)


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])


def check_teach13_sw_openings(scene,layers):
    bpy.context.view_layer.update()
    root,faces = reference(scene,layers)
    c = bpy.data.collections[COL]
    objects = set(c.objects)
    expected = {o for o in scene.objects if o.get(MARK) in (WEST,SOUTH)}
    assert len(objects) == len({o.data for o in objects}) == 17 and objects==expected
    assert all(o.type=="MESH" and o.parent==root and o.library is None and o.data.library is None
               and o.visible_get() and not o.hide_render and o.matrix_world.to_3x3().determinant()>.999
               for o in objects)
    dg = bpy.context.evaluated_depsgraph_get()
    wall = tree(root)
    audit = {"base_contacts":0,"ring_faces":0,"recessed_centres":0,"visible_round_rails":0,
             "rail_to_frame_contacts":0,"visible_slit_panes":0,"slit_frame_and_sill":0,
             "short_join_profiles":0,"surrounding_untouched_wall":0,"old_south_band_rays":0}

    for side,(e,u) in faces.items():
        n = Vector((e.nx,e.ny,0))
        name = "教13西南角"+side+" · "
        local = lambda a,d,z: Vector(e.p(a,d,z))
        def visible(a,z,label,expected_depth=None):
            hit,p,normal,_,obj,_=scene.ray_cast(dg,local(a,.72,z),-n,distance=.721)
            assert hit and obj.name==name+label,(side,a,z,obj.name if hit else None)
            assert normal.dot(n)>.60,(side,label,normal.dot(n))
            if expected_depth is not None:
                assert abs((p-local(a,0,z)).dot(n)-expected_depth)<.00014
            return p
        def supported(a,z,d0):
            q,n0,*_ = wall.ray_cast(local(a,.370,z),-n,.373)
            assert q is not None and abs((q-local(a,0,z)).dot(n)) < .00018 and d0 < 0 and n0.dot(n)>.99
            audit["base_contacts"]+=1
        for j in range(12):
            theta = math.tau*j/12
            a,h = (RADIUS-.067)*math.cos(theta),(RADIUS-.067)*math.sin(theta)
            visible(u+a,Z_ROUND+h,"浅色圆框",.181)
            supported(u+a,Z_ROUND+h,-.018)
            audit["ring_faces"]+=1
        for a,h in ((0,.28),(.32,.34),(-.32,.34),(.52,.1),(-.52,.1)):
            visible(u+a,Z_ROUND+h,"开口暗衬",.024)
            audit["recessed_centres"]+=1
        r_t = tree(c.objects[name+"浅色圆框"])
        m_t = tree(c.objects[name+"圆口内栏"])
        for i,h in enumerate(RAILS):
            for a in (-.252,.157,.314):
                visible(u+a,Z_ROUND+h,"圆口内栏",.128)
                audit["visible_round_rails"]+=1
            size = .015 if i==len(RAILS)-1 else .012
            span = math.sqrt((INNER+.010)**2-(abs(h)+size)**2)
            for f in (-1,1):
                # .0003 m inside the rail face, against the real annular section.
                a = u+f*(span-.0003)
                q,*_ = r_t.ray_cast(local(a,.221,Z_ROUND+h),-n,.190)
                back,*_ = r_t.ray_cast(local(a,-.040,Z_ROUND+h),n,.215)
                p,*_ = m_t.ray_cast(local(a,.148,Z_ROUND+h),-n,.085)
                assert p is not None and q is not None and back is not None,(side,i,span)
                assert (q-local(a,0,Z_ROUND+h)).dot(n) > .101
                assert (back-local(a,0,Z_ROUND+h)).dot(n) < .118
                audit["rail_to_frame_contacts"]+=1
        assert all(c.objects[name+k].matrix_world.to_3x3().col[0].normalized().dot(n)>.9999
                   for k in ("浅色圆框","开口暗衬","圆口内栏"))
        if side==WEST:
            w = e.l-W_SLOT_FROM_CORNER
            for i,z in enumerate(WEST_SLOTS,1):
                for a in (-.15,.15):
                    visible(w+a,z,f"小双格 {i} · 两格深底",.023)
                    audit["visible_slit_panes"]+=1
                for a,h in ((0,0),(-.345,0),(.345,0),(0,.17),(0,-.204)):
                    part,face = ("细窗沿",.119) if h < -.19 else ("浅框",.086 if h>.15 else .085)
                    visible(w+a,z+h,f"小双格 {i} · "+part,face)
                    audit["slit_frame_and_sill"]+=1
                supported(w+.346,z,-.015)
        for z in WEST_JOINTS if side==WEST else SOUTH_JOINTS:
            for a in ((e.l-2.61,e.l-.21) if side==WEST else (.24,2.81)):
                visible(a,z,"短水平分缝",.012)
                supported(a,z,-.008)
                audit["short_join_profiles"]+=1
        if side==SOUTH:
            for h in SOUTH_PRIOR_BANDS:
                for a in (.29,2.31):
                    hit,p,nn,j,o,_=scene.ray_cast(dg,local(a,.31,h),-n,distance=.312)
                    assert hit and o.name=="南墙可辨 · 浅蓝层间细带",(a,h,o.name if hit else None)
                    audit["old_south_band_rays"]+=1
        for a,z in [(u,33.21),(u,21.31),(u,19.16)]:
            ok,q,_,_,obj,_ = scene.ray_cast(dg,local(a,.55,z),-n,distance=.552)
            assert ok and obj==root and abs((q-local(a,0,z)).dot(n))<.00018,(side,a,z,obj)
            audit["surrounding_untouched_wall"]+=1
    return dict(audit, axes="west/south", editable_meshes=17)


if __name__=="__main__":
    print("REOPEN_SW_OPENINGS",check_teach13_sw_openings(bpy.context.scene,read_layers(sys.argv[-1])))
