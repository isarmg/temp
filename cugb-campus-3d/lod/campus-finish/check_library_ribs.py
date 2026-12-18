"""Reopen coverage for the northwest folds; the original west and north QA remain valid."""
import sys
import json
from pathlib import Path
from mathutils import Vector
import bpy
import bmesh
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east_entry import MASK as ENTRY_MASK, entry_removes
from refine_library_ribs import (COL, PREFIX, FRONT, WALL, RISE, STARTS, WIDTH, END, BASE,
                                 TOP, OUTER, SLOTS, COUNTS, NORTH, frame, OLD)
from refine_library_west import EAST_MASK, MASK as WEST_MASK


def check_library_ribs(scene):
    root,u,v,x,y = frame(scene)
    col = bpy.data.collections[COL]
    assert col["批次"]=="B016-NW-1" and len(col.objects)==19
    assert len({ob.data for ob in col.objects})==19
    assert bpy.data.collections[NORTH].get("批次")=="B016-N-1"
    faces = 0
    folds,lights = {},{}
    for ob in col.objects:
        assert ob.parent==root and ob.type=="MESH" and ob.name.startswith(PREFIX)
        assert ob.visible_get() and not ob.hide_render and len(ob.data.materials)>0
        assert ob["立面归属"]=="B016" and ob["估测"] and ob["判断依据"]
        assert ob.matrix_world.to_3x3().determinant()>.999
        i = ob.get("石肋序号",0)-1
        j = ob.get("自顶排号",0)-1
        if j>=0:
            assert (i,j) not in lights and bool(ob.get("仅暗口"))==((i,j)==(1,4))
            lights[i,j] = ob
        elif i>=0:
            assert i not in folds
            folds[i] = ob
        else:
            backing = ob
        bm = bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert all(f.calc_area()>1e-8 for f in bm.faces),ob.name
            assert bm.calc_volume(signed=True)>0,ob.name
            faces += len(bm.faces)
        finally:
            bm.free()
        pts = [ob.matrix_local @ p.co for p in ob.data.vertices]
        bounds = [(min(q),max(q)) for q in ([-p.dot(u)-x for p in pts],
                  [y-p.dot(v) for p in pts],[p.z for p in pts])]
        (d0,d1),(s0,s1),(z0,z1) = bounds
        assert -.015<d0 and d1<FRONT+.001 and -.001<s0 and s1<END+.001
        assert BASE-.013<z0 and z1<TOP+.013<15.2
        if i<0:
            assert d0<-.01 and WALL-.001<d1<WALL+.001
        elif j<0:
            assert d0<.46 and abs(d1-FRONT)<.001
            assert abs(s0-STARTS[i])<.001 and abs(s1-s0-WIDTH)<.001
        else:
            assert s0<STARTS[i] and s1>STARTS[i]+.126
            assert abs(d0-WALL)<.001 and abs(d1-OUTER)<.001
    assert len(folds)==5 and len(lights)==13 and faces==6990
    assert [sum(n==i for n,j in lights) for i in range(5)]==list(COUNTS)
    dg = bpy.context.evaluated_depsgraph_get()
    inv = root.matrix_world.inverted()
    counts = {}
    def local(d,s,z):
        return root.matrix_world @ (-(x+d)*u+(y-s)*v+Vector((0,0,z)))
    def ray(kind,d,s,z,vec,expected=None,length=2.5):
        hit,p,n,_,ob,_ = scene.ray_cast(dg,local(d,s,z),vec,distance=length)
        assert hit and (expected is None or ob==expected),(kind,d,s,z,ob and ob.name,expected)
        # One original centre falls on a 22.5-degree stone arris, not a broad face.
        assert n.dot(-vec)>(.90 if kind=="covered" else .98),(ob.name,n,vec)
        q = inv @ p
        counts[kind] = counts.get(kind,0)+1
        return -q.dot(u)-x, y-q.dot(v), ob
    # No windows perforate the broad west-facing panels. Check 4 tiles across and
    # 3 heights for each fold, then look through the 5 intervals to the backing.
    prev = 0.
    for i,s in enumerate(STARTS):
        for z in (4.45,8.64,13.71):
            for t in (.125,.375,.625,.875):
                d,_,_ = ray("west_faces",2.03,s+t*WIDTH,z,u,folds[i])
                assert abs(d-FRONT)<.001
            d,_,_ = ray("valleys",2.03,prev+.332*(s-prev),z,u,backing)
            assert abs(d-WALL)<.001 and abs(FRONT-d-RISE)<.001
        prev = s+WIDTH
        # The outward stone lip exists on the short north return, beside the slit.
        _,q,_ = ray("returns",FRONT-.171,s-.54,11.49,-v,folds[i])
        assert abs(q-s)<.001
    # Each aperture is looked into *from north to south*. The centre of the
    # glazing is recessed behind the two intermediate rails. No cloned sash at #2/5.
    for (i,j),win in lights.items():
        lo,hi = SLOTS[j]
        s = STARTS[i]
        for a in (.12,.263,.50,.737,.88):
            _,q,_ = ray("slots",WALL+.235,s-.51,lo+(hi-lo)*a,-v,win)
            expected = .091 if j==4 else (.076 if a in (.263,.737) else .094)
            assert abs(q-s-expected)<.001
    # Original batches and modifier order are untouched. Exactly 12 old upper
    # windows sit behind the backing, and 16 original west windows stay exposed.
    for key in OLD:
        ob = scene.objects["B016 · "+key]
        expected=[EAST_MASK,WEST_MASK]
        if bpy.data.collections.get("B016 · 图书馆 | 东侧玻璃雨棚与凹入口") and any(
            entry_removes(sum((ob.matrix_local@p.co for p in ob.data.vertices[k:k+8]),Vector())/8,u,v,x)
            for k in range(0,len(ob.data.vertices),8)
        ):
            expected.append(ENTRY_MASK)
        assert [m.name for m in ob.modifiers if m.type=="MASK"]==expected
        assert ob.parent==root and ob.visible_get() and not ob.hide_render
        pts = [ob.matrix_local @ p.co for p in ob.evaluated_get(dg).data.vertices]
        assert max(-q.dot(u)-x for q in pts)<.446
    ob = scene.objects["B016 · 侧墙铝梃"]
    for j in range(7):
        s = y-(j+.5)*(2*y-1.28)/14
        for k in range(4):
            z = 2.16+3.5*k
            if k>0 and j>=3:
                d,_,hit = ray("covered",1.95,s,z,u)
                assert hit.name.startswith(PREFIX) and d>.45
            else:
                d,_,_ = ray("retained",1.95,s,z,u,ob)
                assert abs(d-.208)<.001
    assert counts==dict(west_faces=60,valleys=15,returns=5,slots=65,covered=12,retained=16)
    return dict(objects=len(col.objects),faces=faces,folds=5,lights=12,shadow_only=1,
                details=counts,total_rays=sum(counts.values()))


if __name__=="__main__":
    print("PASS B016-NW",json.dumps(check_library_ribs(bpy.context.scene)))
