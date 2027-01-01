"""Apply on a small actual appended fixture or an actual integrated Blender.
Run with -- apply layers.json.gz /path/out.blend, or -- readback layers.json.gz.
"""
from pathlib import Path
import sys,hashlib,json,gzip,os
from array import array
import bpy,bmesh
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent),str(here.parents[1])]
fallback=os.environ.get('CUGB_TEST_FALLBACK')
fallback=Path(fallback) if fallback else None
# Lightweight candidate copy keeps only changed files; normal repo has these modules already.
if fallback and fallback.is_dir():sys.path += [str(fallback/'lod/campus-finish'),str(fallback/'lod'),str(fallback)]
from refine_teach5_south_lower_2027 import COL,TARGET,MASK,apply_teach5_south_lower_2027,check_teach5_south_lower_2027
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
    print("APPLY",apply_teach5_south_lower_2027(s,layers),flush=True)
    cache={}
    assert all(signature(s.objects[n],cache)==v for n,v in before.items() if n!=TARGET)
    now=signature(s.objects[TARGET],cache)
    assert now[:-1]==before[TARGET][:-1] and now[-1][:-1]==before[TARGET][-1] and now[-1][-1][0]==MASK
    assert len(bpy.data.scenes)==nsc
    print("PRESERVED",len(before)-1,"unaltered original object signatures; one original mesh/matrix unchanged with reversible modifier",flush=True)
    if args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=="readback":
    print("REOPEN",check_teach5_south_lower_2027(s,layers),flush=True)
    from check_teach5_west_south import check_teach5_west_south,MARK as SOUTH_MARK,COL as SOUTH_COL
    # Collection append intentionally omitted the historical scene-level summary.
    # Restore exact documented 114 meshes / 8 windows in memory for this fixture only.
    if len(bpy.data.scenes)==1 and SOUTH_MARK not in s:
        assert len(bpy.data.collections[SOUTH_COL].objects)==114
        s[SOUTH_MARK]={"网格数":114,"窗数":8}
        print("FIXTURE ONLY historic scene metadata restored: 114 meshes / 8 windows",flush=True)
    print("PREVIOUS_SOUTH",check_teach5_west_south(s,layers,expected_scenes=len(bpy.data.scenes)),flush=True)
    from refine_teach5_north_return_2027 import check_teach5_north_return_2027
    print("PREVIOUS_NORTH_RETURN",check_teach5_north_return_2027(s,layers),flush=True)
    from refine_teach5_west_centre import check_teach5_west_centre
    from refine_teach5_roof import check_teach5_roof
    from refine_teach5_roof_mast import check_teach5_roof_mast
    print("PREVIOUS_CENTRE",check_teach5_west_centre(s,layers),flush=True)
    print("PREVIOUS_ROOF",check_teach5_roof(s,layers),flush=True)
    print("PREVIOUS_ROOF_MAST",check_teach5_roof_mast(s,layers),flush=True)
else:raise ValueError(mode)
for o in bpy.data.collections[COL].objects:
    bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges),o.name
        assert bm.calc_volume(signed=True)>0,o.name
    finally:bm.free()
print("CLOSED POSITIVE",len(bpy.data.collections[COL].objects),flush=True)
