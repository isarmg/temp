import bpy,sys,gzip,json,hashlib,array
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(sys.argv[sys.argv.index("--")+2]).resolve().parent.parent/"campus-finish"))
from refine_teach2_south_forecourt_2027 import build,check
from refine_teach2_south_lawn import check_teach2_south_lawn
from check_teaching_lane import check_teaching_lane
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'campus-east0101ad'))
from refine_yifu_north_walk_2027 import check as prior28
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'campus-east0101ae'))
from refine_teach11_south_road_edges_2027 import check as prior29
def signature(o):
    h=hashlib.sha256()
    h.update(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,tuple(m.name for m in o.modifiers))).encode())
    if o.type=="MESH":
        h.update(repr(tuple(m.name for m in o.data.materials)).encode())
        for typ,items,attr,count in [('f',o.data.vertices,'co',3),('i',o.data.loops,'vertex_index',1),('i',o.data.polygons,'loop_start',1),('i',o.data.polygons,'material_index',1)]:
            values=array.array(typ,[0])*(len(items)*count);items.foreach_get(attr,values);h.update(values.tobytes())
    return h.hexdigest()
def main():
    mode,lpath,target,oldfile=sys.argv[sys.argv.index('--')+1:]
    l=json.load(gzip.open(lpath,'rt'));s=bpy.context.scene
    if mode=='apply':
        old={o.name:signature(o) for o in s.objects}
        Path(oldfile).write_text(json.dumps(old));print("PRE",len(old),flush=True);build(s,l);print("BUILT",flush=True)
    else:old=json.loads(Path(oldfile).read_text())
    assert all(signature(s.objects[n])==h for n,h in old.items())
    print("ACTUAL",check(s,l),"LAWN",check_teach2_south_lawn(s),"LANE",check_teaching_lane(s,l),"28",prior28(s,l),"29",prior29(s,l),"OLD unchanged",len(old),flush=True)
    if mode=='apply':bpy.ops.wm.save_as_mainfile(filepath=str(Path(target).resolve()),compress=True)
if __name__=='__main__':main()
