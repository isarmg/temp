"""Apply on a small actual appended fixture or an actual integrated Blender.
Run with -- apply layers.json.gz /path/out.blend, or -- readback layers.json.gz.
"""
from pathlib import Path
import sys,hashlib,json,gzip
from array import array
import bpy,bmesh
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent),str(here.parents[1])]
from refine_testing_west_return_runs import (
    COL,apply_testing_west_return_runs,check_testing_west_return_runs,
)
s=bpy.context.scene
mode,layer_path,*args=sys.argv[sys.argv.index("--")+1:]
with gzip.open(layer_path,"rt") as f:layers=json.load(f)

def signature(o,cache):
    h=""
    if o.type=="MESH":
        h=cache.get(o.data.name)
        if h is None:
            hs=hashlib.sha256()
            for seq,field,mult,typ in [(o.data.vertices,"co",3,"f"),(o.data.loops,"vertex_index",1,"i"),(o.data.polygons,"loop_total",1,"i"),(o.data.polygons,"material_index",1,"i")]:
                a=array(typ,[0])*(len(seq)*mult)
                seq.foreach_get(field,a);hs.update(a.tobytes())
            h=hs.hexdigest();cache[o.data.name]=h
    return(o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,
          tuple(c.name for c in o.users_collection),tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))
if mode=="apply":
    cache={};before={o.name:signature(o,cache) for o in s.objects};nsc=len(bpy.data.scenes)
    print("BASE",len(before),"SCENES",nsc,flush=True)
    print("APPLY",apply_testing_west_return_runs(s,layers),flush=True)
    cache={}
    assert all(signature(s.objects[n],cache)==v for n,v in before.items())
    assert len(bpy.data.scenes)==nsc
    print("PRESERVED",len(before),"original object signatures",flush=True)
    if args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=="readback":
    print("REOPEN",check_testing_west_return_runs(s,layers),flush=True)
    from refine_testing_west_top_extension import check_testing_west_top_extension
    print("PREVIOUS_WEST_TOP",check_testing_west_top_extension(s,layers),flush=True)
    from refine_testing_nw_2027 import check_testing_nw_2027
    from refine_testing_north_end_2027 import check_testing_north_end_2027
    from refine_testing_roof_visible import check_testing_roof_visible
    from check_test11_east_upper import check as check_east
    print("PREVIOUS_NORTH_END",check_testing_north_end_2027(s,layers),flush=True)
    print("PREVIOUS_NW",check_testing_nw_2027(s,layers),flush=True)
    print("PREVIOUS_ROOF",check_testing_roof_visible(s,layers),flush=True)
    print("PREVIOUS_EAST",check_east(s),flush=True)
else:raise ValueError(mode)
for o in bpy.data.collections[COL].objects:
    bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges),o.name
        assert bm.calc_volume(signed=True)>0,o.name
    finally:bm.free()
print("CLOSED POSITIVE",len(bpy.data.collections[COL].objects),flush=True)
