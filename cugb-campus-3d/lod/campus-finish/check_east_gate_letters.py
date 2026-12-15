"""Reopen QA: compare actual relief footprints with the reference ink, panel
backs, glyph order, positive orientation and street-side visibility.
blender -b FILE.blend -t 2 --python-exit-code 3 -P check_east_gate_letters.py
"""
from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

VIS = Path(__file__).with_name("east-gate-vis.json")
NAME = "中国地质大学"
NODES = dict(zip(NAME,(72,150,120,205,56,143)))
LOOPS = dict(zip(NAME,(5,8,4,4,1,4)))
DX = .010
W,H = 88,108


def _grid(i,j):
    return ((i+.5-W/2)*DX,(j+.5-H/2)*DX)


@lru_cache(maxsize=6)
def _reference(ch):
    """Independent scanline raster of VIS contours, ignoring the lip bevel."""
    source = json.loads(VIS.read_text(encoding="utf8"))
    assert source["sha256"]=="af4d60ae7d51ed5c15a401541194a3283fe01654eeb4cbfc447587b9e7ccfe73"
    factor = .01436/256
    intersections = [[] for _ in range(H)]
    for ring in source["glyphs"][ch]:
        x0,y0 = [val*factor for val in ring[0]]
        for segment in ring[1:]:
            end = [val*factor for val in segment]
            x1,y1 = x0,y0
            for step in range(1,11):
                u = step/10
                v = 1-u
                if len(end)==2:
                    x2 = x0*v+end[0]*u
                    y2 = y0*v+end[1]*u
                else:
                    x2,y2 = (v**3*a+3*v*v*u*b+3*v*u*u*c+u**3*d
                             for a,b,c,d in zip((x0,y0),end,end[2:],end[4:]))
                low,high = sorted((y1,y2))
                for j,row in enumerate(intersections):
                    y = (j+.5-H/2)*DX
                    if low<=y<high:
                        row.append(x1+(x2-x1)*(y-y1)/(y2-y1))
                x1,y1 = x2,y2
            x0,y0 = end[-2:]
    mask = set()
    for j,row in enumerate(intersections):
        row.sort()
        assert len(row)%2==0
        for i in range(W):
            x,_ = _grid(i,j)
            if bisect_right(row,x)%2:
                mask.add((i,j))
    return mask


def check_east_gate_letters(scene=None):
    scene = scene or bpy.context.scene
    group = bpy.data.collections["东门 · 两翼12件定向金属题字（曲线）"]
    assert len(group.objects)==12
    original = [ob for ob in scene.objects if ob.name.startswith("石牌文字 · ")]
    assert len(original)==12 and all(o.hide_viewport and o.hide_render for o in original)
    dg = bpy.context.evaluated_depsgraph_get()
    eye = scene.objects["字牌 · 东门两翼校名"].matrix_world.translation
    ratios = []
    totals = {"letters":0,"rings":0,"bezier_nodes":0,"front_rays":0,
              "back_rays":0,"street_visible":0}
    for side,reading in (("南翼",NAME),("北翼",NAME[::-1])):
        plaque = scene.objects[side+"字牌 · 赭红石材"]
        objs = sorted((o for o in group.objects if o.name.startswith(side+" · ")),
                      key=lambda ob:ob.matrix_world.translation.y)
        assert "".join(o.name.split(" · ")[1] for o in objs)==reading
        for ob in objs:
            ch = ob.name.split(" · ")[1]
            assert ob.name in scene.objects and ob.type=="CURVE" and ob.data.users==1
            assert not ob.hide_render and not ob.hide_viewport and not ob.animation_data
            assert ob.data.dimensions=="2D" and ob.data.fill_mode=="BOTH"
            assert all(sp.use_cyclic_u and sp.type=="BEZIER" for sp in ob.data.splines)
            assert len(ob.data.splines)==LOOPS[ch]
            assert sum(len(sp.bezier_points) for sp in ob.data.splines)==NODES[ch]
            m = ob.matrix_world
            r = m.to_3x3()
            a,b,n = r.col
            assert a.y>.6 and b.z>.9999 and n.x>.6 and r.determinant()>.9999
            assert .028<=ob.dimensions.z<=.030
            p = plaque.matrix_world.inverted() @ m
            normal = p.to_3x3().col[2].copy()
            ok,_,face_normal,idx = plaque.ray_cast(p.translation+.05*normal,-normal,distance=.1)
            assert ok and face_normal.dot(normal)>.99999
            panel = [p.inverted() @ plaque.data.vertices[i].co for i in plaque.data.polygons[idx].vertices]
            glyph_bounds = list(zip(*ob.bound_box))
            for k in (0,1):
                assert min(v[k] for v in panel)+.045<min(glyph_bounds[k])
                assert max(v[k] for v in panel)-.045>max(glyph_bounds[k])
            assert all(.00045 < v.z-min(glyph_bounds[2]) < .00085 for v in panel)
            evaluated = ob.evaluated_get(dg)
            mesh = evaluated.to_mesh()
            try:
                bvh = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                            [list(poly.vertices) for poly in mesh.polygons])
                solid = set()
                for j in range(H):
                    for i in range(W):
                        x,y = _grid(i,j)
                        hit = bvh.ray_cast((x,y,.060),(0,0,-1),.10)
                        if hit[0] is not None:
                            solid.add((i,j))
                truth = _reference(ch)
                iou = len(truth&solid)/len(truth|solid)
                assert iou>.96,(ob.name,"front silhouette mismatch",iou)
                ratios.append(iou)
                # Probe a known filled point from the reverse side; the slab
                # should hide it. Then require visibility from the street.
                candidates = sorted((i,j) for i,j in truth&solid if
                    all((i+di,j+dj) in solid for di,dj in ((0,1),(0,-1),(1,0),(-1,0))))
                street = False
                for i,j in candidates[::max(1,len(candidates)//9)]:
                    x,y = _grid(i,j)
                    front = m @ Vector((x,y,.01465))
                    back = front-n*.45
                    hit = scene.ray_cast(dg,back,n,distance=.49)
                    assert hit[0] and hit[4].name==plaque.name,(ob.name,"back not stone",hit[4])
                    totals["back_rays"]+=1
                    ray = front-eye
                    hit = scene.ray_cast(dg,eye,ray.normalized(),distance=ray.length+.05)
                    street |= bool(hit[0] and hit[4].name==ob.name)
                assert street,(ob.name,"not visible from east")
            finally:
                evaluated.to_mesh_clear()
            totals["street_visible"]+=1
            totals["letters"]+=1
            totals["front_rays"]+=W*H
            totals["rings"]+=LOOPS[ch]
            totals["bezier_nodes"]+=NODES[ch]
    totals["min_ink_iou_10mm_grid"] = round(min(ratios),5)
    return totals


if __name__=="__main__":
    print("EAST_GATE_LETTERS",json.dumps(check_east_gate_letters()))
