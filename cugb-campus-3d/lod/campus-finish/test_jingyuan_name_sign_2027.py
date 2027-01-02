import bpy,sys,gzip,json,hashlib,array
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
project=Path(sys.argv[sys.argv.index('--')+2]).resolve().parent.parent.parent
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'campus-east0101am'),str(project),str(project/'lod'),str(project/'lod/campus-finish')]
from refine_jingyuan_name_sign_2027 import apply_jingyuan_name_sign_2027 as build,check_jingyuan_name_sign_2027 as check
from refine_jingyuan_north_entry_2027 import check_jingyuan_north_entry_2027
from jingyuan_bamboo_walk import verify
def sig(o):
    h=hashlib.sha256()
    h.update(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,tuple(m.name for m in o.modifiers))).encode())
    if o.type=='MESH':
        h.update(repr(tuple(m.name for m in o.data.materials)).encode())
        for typ,items,attr,count in [('f',o.data.vertices,'co',3),('i',o.data.loops,'vertex_index',1),('i',o.data.polygons,'loop_start',1),('i',o.data.polygons,'material_index',1)]:
            values=array.array(typ,[0])*(len(items)*count);items.foreach_get(attr,values);h.update(values.tobytes())
    return h.hexdigest()
def main():
    mode,lpath,target,oldfile=sys.argv[sys.argv.index('--')+1:]
    l=json.load(gzip.open(lpath,'rt'));s=bpy.context.scene
    if mode=='apply':
        old={o.name:sig(o) for o in s.objects};Path(oldfile).write_text(json.dumps(old));print('PRE',len(old),flush=True);build(s);print('BUILT',flush=True)
    else:old=json.loads(Path(oldfile).read_text())
    assert all(sig(s.objects[n])==h for n,h in old.items())
    print('ACTUAL',check(s),'37',check_jingyuan_north_entry_2027(s,l),'ORIGINAL',verify(s),'UNCHANGED',len(old),flush=True)
    if mode=='apply':bpy.ops.wm.save_as_mainfile(filepath=str(Path(target).resolve()),compress=True)
if __name__=='__main__':main()
