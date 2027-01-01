"""Apply and read back B025 NW on the checked-in lightweight real scope.

Usage: blender -b lod/conference-east/cugb-conference-east.blend --python-exit-code 1
  --python lod/campus-finish/test_testing_nw_2027.py -- fixture /tmp/nw.blend
For actual released integrated file: -- actual /tmp/nw.blend ; -- readback.
"""
import sys,gzip,json,hashlib
from pathlib import Path
from array import array
import bpy
import bmesh
here=Path(__file__).resolve().parent
proj=here.parents[1]
sys.path[:0]=[str(here),str(here.parent),str(proj)]
from refine_testing_nw_2027 import apply_testing_nw_2027,check_testing_nw_2027,COL
from refine_testing_east import apply_testing_east
from refine_teach11_southeast import apply_teach11_southeast
from refine_test11_east_upper import apply_test11_east
from refine_testing_roof_visible import apply_testing_roof_visible,check_testing_roof_visible
from check_teach11_southeast import check_teach11_southeast
from check_test11_east_upper import check as check_east_upper

s=bpy.context.scene
mode,*args=sys.argv[sys.argv.index("--")+1:]
with gzip.open(proj/"lod/conference-east/scope-layers.json.gz","rt") as f:layers=json.load(f)
with gzip.open(proj/"model/campus-layers.json.gz","rt") as f:full=json.load(f)

def signature(o,cache):
    if o.type=="MESH":
        h=cache.get(o.data.name)
        if h is None:
            hs=hashlib.sha256()
            for seq,field,mult,typ in [(o.data.vertices,"co",3,"f"),(o.data.loops,"vertex_index",1,"i"),(o.data.polygons,"loop_total",1,"i"),(o.data.polygons,"material_index",1,"i")]:
                a=array(typ,[0])*(len(seq)*mult);seq.foreach_get(field,a);hs.update(a.tobytes())
            h=hs.hexdigest();cache[o.data.name]=h
    else:h=""
    return (o.type,h,tuple(x for row in o.matrix_world for x in row),o.parent.name if o.parent else None,
            o.hide_render,o.hide_viewport,tuple(c.name for c in o.users_collection),
            tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))

def prior():
    print("SE PRIOR CHECK",json.dumps(check_teach11_southeast(s,full,layers),ensure_ascii=False),flush=True)
    check_east_upper(s)
    print("ROOF PRIOR CHECK",check_testing_roof_visible(s,layers),flush=True)

if mode in {"fixture","actual"}:
    if mode=="fixture":
        apply_testing_east(s,s.collection,layers)
        s.view_layers[0].update()
        apply_teach11_southeast(s,s.collection,full)
        s.view_layers[0].update()
        apply_testing_roof_visible(s,layers)
        s.view_layers[0].update()
        apply_test11_east(s)
        s.view_layers[0].update()
    before={};sig={o.name:signature(o,before) for o in s.objects};scene_n=len(bpy.data.scenes)
    print("BASE",len(sig),"SCENES",scene_n,flush=True)
    print("APPLY",apply_testing_nw_2027(s,layers),flush=True)
    after={}
    assert all(signature(s.objects[n],after)==v for n,v in sig.items())
    assert len(bpy.data.scenes)==scene_n
    print("PRESERVED",len(sig),"original mesh signatures/objects",flush=True)
    prior()
    if args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=="readback":
    print("REOPEN",check_testing_nw_2027(s,layers),flush=True)
    prior()
else:raise ValueError(mode)
for ob in bpy.data.collections[COL].objects:
    bm=bmesh.new()
    try:
        bm.from_mesh(ob.data); assert all(e.is_manifold for e in bm.edges)
        assert bm.calc_volume(signed=True)>0,(ob.name,bm.calc_volume(signed=True))
    finally:bm.free()
print("CLOSED POSITIVE MESHES",len(bpy.data.collections[COL].objects),flush=True)
