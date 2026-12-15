"""Read-only checks on the building, reversible masks, and visible north window geometry.
blender -b MODEL.blend -t 2 --python-exit-code 3 -P check_library_north.py
"""
from pathlib import Path
import json
import sys
import bpy
import bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_north import COL, MASK, OLD, PREFIX, AXES, ROWS, W, FACE, frame


def check_library_north(scene):
    root,u,v,x,y = frame(scene)
    col = bpy.data.collections[COL]
    assert col["批次"]=="B016-N-1" and len(col.objects)==26
    assert len({ob.data for ob in col.objects})==26
    assert {ob for ob in scene.objects if ob.modifiers.get(MASK)}=={
        scene.objects["B016 · "+key] for key in OLD}
    wins = {}
    faces = 0
    for ob in col.objects:
        assert ob.parent==root and ob.type=="MESH" and ob.name.startswith(PREFIX)
        assert ob.visible_get() and not ob.hide_render and all(ob.data.materials)
        assert ob["立面归属"]=="B016" and ob["估测"] and ob["判断依据"]
        if "北面窗轴" in ob:
            key = (ob["自上排号"]-1,ob["北面窗轴"]-1)
            assert key not in wins and bool(ob.get("仅窗角"))==(key==(4,4))
            assert abs(ob.location.dot(u)-AXES[key[1]]) < .0001
            assert abs(ob.location.dot(v)-y)<.0001 and abs(ob.location.z-ROWS[key[0]][0])<.0001
            wins[key] = ob
        bm = bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert all(f.calc_area()>1e-8 for f in bm.faces),ob.name
            assert bm.calc_volume(signed=True)>0,ob.name
            faces += len(bm.faces)
        finally:
            bm.free()
        points = [ob.matrix_local @ pt.co for pt in ob.data.vertices]
        for q in points:
            assert -.010 < q.dot(v)-y < .226 and 3.684 < q.z < 15.041
            assert (-24.401 if q.z>8.024 else -21.351) < q.dot(u) < -12.199
        # Every cladding back touches the original wall. Every window touches its backing.
        assert min(q.dot(v)-y for q in points) < (.019 if "北面窗轴" in ob else -.008)
    assert len(wins)==21 and faces==3072
    dg = bpy.context.evaluated_depsgraph_get()
    # Check the three original sources by index *and* position. No partial boxes allowed.
    retained = []
    for label in OLD:
        ob = scene.objects["B016 · "+label]
        assert ob.parent==root and len(ob.data.vertices)==640
        group = ob.vertex_groups[MASK]
        mod = ob.modifiers[0]
        assert mod.name==MASK and mod.vertex_group==MASK and mod.show_render and mod.show_viewport
        counts = [0,0,0,0]
        for k in range(0,640,8):
            pts = ob.data.vertices[k:k+8]
            mid = sum((ob.matrix_local @ p.co for p in pts),Vector())/8
            a = mid.dot(u)
            side = -1 if a<0 else 1
            c = round(abs(a)*10/(x-1.25)-.5)
            h = mid.z+(1.04 if label==OLD[2] else 0)
            r = round((h-2.16)/3.5)
            assert 0<=r<=3 and 0<=c<=9
            masked = side<0 and ((r>=2 and 4<=c<=7) or (r==1 and 4<=c<=6))
            for pt in pts:
                kept = any(g.group==group.index and g.weight>.5 for g in pt.groups)
                assert kept!=masked,(label,k,r,c)
            if masked:
                counts[r] += 1
            elif label==OLD[1]:
                retained.append((a,h))
        assert counts==[0,3,4,4]
        if label!=OLD[-1]:
            assert len(ob.evaluated_get(dg).data.vertices)==69*8
    assert len(retained)==69
    rays = []
    def cast(a,z,name,d):
        start = root.matrix_world @ (a*u+(y+.71)*v+Vector((0,0,z)))
        hit,p,n,_,ob,_ = scene.ray_cast(dg,start,-v,distance=.78)
        assert hit and ob.name==name,(a,z,name,ob and ob.name)
        depth = (root.matrix_world.inverted() @ p).dot(v)-y
        assert abs(depth-d)<.001,(name,a,z,d,depth)
        assert n.dot(v)>.99
        rays.append(name)
    for (i,j),ob in wins.items():
        z,dh,*_ = ROWS[i]
        a = AXES[j]
        # Glass on either side, upper light, transom, lower stile, sill, real reveal.
        for s in (-1,1):
            cast(a+s*.31,z-.14,ob.name,.068)
        corner = (i,j)==(4,4)
        cast(a,z+.39*dh,ob.name,.068 if corner else .064)
        cast(a,z+.215*dh,ob.name,.068 if corner else .095)
        cast(a+(.074 if j%2==0 else -.074),z-.16,ob.name,.068 if corner else .092)
        cast(a,z-.5*dh,ob.name,FACE+.021)
        name = PREFIX+"分板及中缝 · "+str(i+1)
        cast(a+W/2+.078,z+.045,name,FACE)
    assert len(rays)==147
    for i,(z,*_) in enumerate(ROWS):
        cast((AXES[2]+AXES[3])*.5,z+.065,PREFIX+"分板及中缝 · "+str(i+1),FACE-.029)
    for a,z in retained:
        cast(a,z,"B016 · "+OLD[1],.181)
    assert len(rays)==221
    return dict(objects=26,faces=faces,windows=21,plain_corner=1,masked=11,
                kept=69,detail_rays=147,seam_rays=5,original_rays=69,total_rays=len(rays))


if __name__=="__main__":
    print("PASS B016-N",json.dumps(check_library_north(bpy.context.scene)))
