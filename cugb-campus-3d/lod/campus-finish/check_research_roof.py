"""With Blender, check the B010 roof before applying or after reopening."""
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_research_roof import BASE, COL, RIM_RISE, RIM_WIDTH, ZONES, apply_research_roof, frame

def check(scene):
    root, _, pt, z, w, h = frame(scene)
    def cast(coords):
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        out = []
        for u, v in coords:
            hit, p, _, _, obj, _ = scene.ray_cast(
                deps, pt(u, v, z+3), Vector((0, 0, -1)), distance=10)
            assert hit, (u, v)
            out.append((obj.name, p.z))
        return out

    controls = [(u,v) for u in (.02,.05,.11,.40,.60,.80,.91,.96,.98) for v in (.08,.15)]
    controls += [(u,v) for u in (.04,.93,.97) for v in (.4,.55,.75,.85)]
    controls += [(u,.975) for u in (.11,.50,.80)]
    interiors, rims = [], []
    for name, (lo, hi, back, front), dz in ZONES:
        interiors += [(name,lo+(hi-lo)*a,back+(front-back)*b,z+dz)
                      for a in (.15,.32,.5,.68,.85) for b in (.2,.5,.8)]
        cap_name, cap_z = name+" · 压边", z+dz+RIM_RISE
        for u in (lo+RIM_WIDTH/w*.52, hi-RIM_WIDTH/w*.52):
            rims += [(cap_name,u,back+(front-back)*v,cap_z) for v in (.25,.5,.75)]
        rims += [(cap_name,(lo+hi)/2,v,cap_z)
                 for v in (front-RIM_WIDTH/h*.52,back+RIM_WIDTH/h*.52)]

    before = cast(controls)
    assert all(name == BASE and abs(hit_z-z) < .002 for name, hit_z in before), before
    targets = [(u,v) for _,u,v,_ in interiors+rims]
    existed = bpy.data.collections.get(COL) is not None
    def original_signature(obj):
        return (obj.as_pointer(), tuple(float(x) for row in obj.matrix_world for x in row),
                obj.hide_viewport, obj.hide_render)
    original = {o.name: original_signature(o) for o in scene.objects}
    if not existed:
        baseline = cast(targets)
        assert all(name == BASE and abs(hit_z-z) < .002 for name, hit_z in baseline), set(baseline)

    collection = apply_research_roof(scene)
    n = len(original)+(0 if existed else 6)
    assert len(scene.objects) == n and len(collection.objects) == 6
    assert apply_research_roof(scene) == collection and len(scene.objects) == n
    assert cast(controls) == before
    for (name,u,v,expect), (actual,hit_z) in zip(interiors+rims,cast(targets)):
        assert actual == "B010 · 屋面 · "+name and abs(expect-hit_z) < .002, (name,u,v,actual,hit_z)
    for obj in collection.objects:
        assert obj.parent == root and len(obj.data.materials) == 1 and not obj.hide_render
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            assert all(e.is_manifold for e in bm.edges), obj.name
            assert bm.calc_volume(signed=True) > 0, obj.name
        finally:
            bm.free()
    for name,sig in original.items():
        assert original_signature(scene.objects[name]) == sig, name
    print("B010 roof PASS", "REOPEN" if existed else "APPLY", len(interiors),
          "platform rays",len(rims),"rim rays",len(controls),"unchanged-roof rays",
          len(collection.objects),"closed editable meshes", "datum",round(z,4))

if __name__ == "__main__":
    check(bpy.context.scene)
