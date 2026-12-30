"""Check the B028 road façade on a baseline or a saved patched assembly."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_dorm16_north import BANDS, COL, ROW_Z, SHAFT, apply_dorm16_north, frame
from refine_dorm16_east_south import COL as SOUTH_EAST_COL, check as check_south_east

def check(scene):
    root, walls = frame(scene)
    nc, ec, wc = (walls[k] for k in ("北面", "东侧转角", "西端回片"))
    existed = bpy.data.collections.get(COL) is not None

    def cast(spec):
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        got = []
        for wall, s, z in spec:
            hit, p, n, j, obj, _ = scene.ray_cast(
                deps, wall.point(s,.92,z), -wall.out, distance=1.15)
            got.append((obj.name if hit else None, round((p-wall.point(s,0,z)).dot(wall.out),5)))
        return got

    # All six glazed rows, both lights, and the tight physical northwest corner.
    bright, grille, skirt = [], [], []
    for nam, (lo,hi,d,n) in BANDS.items():
        wall = walls[nam]
        for row,z in enumerate(ROW_Z):
            segments = tuple(sorted(set((0,n//2,n-1))))
            for i in segments:
                s = lo+(hi-lo)*(i+.39)/n
                bright += [(wall,s,z+.86), (wall,s,z+1.48)]
            skirt.append((wall,lo+(hi-lo)*.29,z-(.585 if row else .33)))
        for i in (0,) if n==1 else (0,n//2,n-1):
            s=lo+(hi-lo)*(i+3/7)/n
            grille.append((wall,s,ROW_Z[0]+.73))
    narrow = [(nc, SHAFT[0]+.24,z+.92) for z in ROW_Z[1:]]
    corner = [(nc,-.14,z+.84) for z in ROW_Z]
    controls = [(nc,u,z) for u in (16.2,19.5,21.9,24.4) for z in (1.8,7.75,14.2)]
    controls += [(ec,u,z) for u in (20.5,24,32.8,44.) for z in (1.8,7.75,14.2)]
    controls += [(wc,u,z) for u in (5.,11.25,16.8) for z in (3.0,9.,16.)]
    fix = bright + grille + skirt + narrow
    before=cast(controls)
    # The later, independent, evidence-backed south/east facade deliberately
    # occupies part of the former coarse east control wall. Its geometry is
    # separately verified in full, not treated as an arbitrary tolerated hit.
    south_east = bpy.data.collections.get(SOUTH_EAST_COL)
    if south_east is None:
        assert all(name==root.name and abs(d)<.002 for name,d in before),before
    else:
        assert south_east in scene.collection.children_recursive
        assert check_south_east(scene) == south_east
        allowed = {o.name for o in south_east.objects}
        for (name,d),(wall,s,z) in zip(before,controls):
            if name != root.name:
                assert wall is ec and name in allowed and -.035 < d < .651,(name,d,s,z)
            else:
                assert abs(d)<.002,(name,d,s,z)
        # Hide only the exact tested collection's mesh instances transiently
        # in this view layer. The original backing-wall probe must still hit
        # the actual root at zero, detecting any unrelated object or moved root.
        vl=bpy.context.view_layer
        saved={o:o.hide_get(view_layer=vl) for o in south_east.objects}
        try:
            for o in saved:o.hide_set(True,view_layer=vl)
            backing=cast(controls)
            assert all(name==root.name and abs(d)<.002 for name,d in backing),backing
        finally:
            for o,hidden in saved.items():o.hide_set(hidden,view_layer=vl)
            bpy.context.view_layer.update()
        assert cast(controls)==before,"South/east probe visibility changed"
    if not existed:
        original=cast(fix)
        assert all(name==root.name and abs(d)<.002 for name,d in original), set(original)
    signature=lambda o:(tuple(x for row in o.matrix_world for x in row),o.hide_render,o.hide_viewport)
    baseline={o.name:signature(o) for o in scene.objects}
    col=apply_dorm16_north(scene)
    assert 20<len(col.objects)<80
    assert len(scene.objects)==len(baseline)+(0 if existed else len(col.objects))
    assert apply_dorm16_north(scene)==col
    assert cast(controls)==before
    for specs,tag in ((bright,("玻璃扇","上亮窗")),(grille,("首层防护栏",)),(skirt,("玫红窗裙",)),
                      (narrow,("北面窄窗",)),(corner,("西北拼角",))):
        for (name,d),(_,s,z) in zip(cast(specs),specs):
            assert name and name.startswith("B028 北立面 · ") and any(t in name for t in tag),(tag,name,s,z,d)
            assert .01<d<.52,(tag,name,s,z,d)
    for name,sig in baseline.items():
        assert signature(scene.objects[name])==sig,name
    assert all(o.parent==root and o.type=="MESH" and len(o.data.vertices)>0 for o in col.objects)
    print("B028 north PASS", "PRESENT" if existed else "APPLY", len(col.objects),"editable parts;",
          len(bright),"glass,",len(grille),"grille,", len(skirt),"apron,",len(narrow),"shaft,",
          len(corner),"corner,",len(controls),"unchanged-wall rays")

if __name__=="__main__":
    scene=bpy.context.scene
    if "--" in sys.argv and sys.argv[sys.argv.index("--")+1:] == ["verify"]:
        assert COL in bpy.data.collections, "Published B028 north geometry missing"
        assert COL in {c.name for c in scene.collection.children_recursive}, "Published B028 north collection is not linked to the exterior scene"
    check(scene)
