import bpy,sys,gzip,json,hashlib,array
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
project=Path(sys.argv[sys.argv.index("--")+2]).resolve().parent.parent.parent
sys.path[:0]=[str(project),str(project/'lod'),str(project/'lod/campus-finish')]
from refine_teach11_south_entry_walk_2027 import build,check
from refine_teach11_south_road_edges_2027 import check as prior29
from check_teach11_southeast import check_teach11_southeast
def sig(o):
    h=hashlib.sha256()
    h.update(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,tuple(m.name for m in o.modifiers))).encode())
    if o.type=="MESH":
        h.update(repr(tuple(m.name for m in o.data.materials)).encode())
        for typ,items,attr,count in [('f',o.data.vertices,'co',3),('i',o.data.loops,'vertex_index',1),('i',o.data.polygons,'loop_start',1),('i',o.data.polygons,'material_index',1)]:
            values=array.array(typ,[0])*(len(items)*count);items.foreach_get(attr,values);h.update(values.tobytes())
    return h.hexdigest()
def main():
    mode,lpath,target,oldfile=sys.argv[sys.argv.index('--')+1:]
    l=json.load(gzip.open(lpath,'rt'));full=json.load(gzip.open(project/'model/campus-layers.json.gz','rt'));s=bpy.context.scene
    if mode=='apply':
        old={o.name:sig(o) for o in s.objects};Path(oldfile).write_text(json.dumps(old));print("PRE",len(old),flush=True);build(s,l);print("BUILT",flush=True)
    else:old=json.loads(Path(oldfile).read_text())
    assert all(sig(s.objects[n])==h for n,h in old.items())
    print('ACTUAL',check(s,l),'29',prior29(s,l),'OLD unchanged',len(old),flush=True)
    print('OLD SOUTHEAST',check_teach11_southeast(s,full,l),flush=True)
    if mode=='apply':bpy.ops.wm.save_as_mainfile(filepath=str(Path(target).resolve()),compress=True)
if __name__=='__main__':main()
