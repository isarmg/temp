import bpy,sys,json,gzip,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(sys.argv[sys.argv.index("--")+2]).resolve().parent.parent/"campus-finish"))
from refine_teach11_south_road_edges_2027 import build,check,ROAD
# Previous east batch wrapper supplied beside actual fixture to assure continuity.
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'campus-east0101ad'))
from refine_yifu_north_walk_2027 import check as check_prior
from refine_yifu_north_ramp import check_yifu_north_ramp
def signature(o):
    h=hashlib.sha256()
    h.update(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,tuple(m.name for m in o.modifiers))).encode())
    if o.type=="MESH":
        h.update(repr((tuple(m.name for m in o.data.materials),tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode())
    return h.hexdigest()
def main():
    mode,lpath,target,oldfile=sys.argv[sys.argv.index('--')+1:]
    l=json.load(gzip.open(lpath,'rt'));s=bpy.context.scene
    if mode=='apply':
        old={o.name:signature(o) for o in s.objects}
        Path(oldfile).write_text(json.dumps(old));build(s,l)
    else:old=json.loads(Path(oldfile).read_text())
    assert all(signature(s.objects[n])==h for n,h in old.items())
    print("ACTUAL",check(s,l),"PREVIOUS",check_prior(s,l),"RAMP",check_yifu_north_ramp(s,l),"unchanged",len(old),flush=True)
    if mode=='apply':bpy.ops.wm.save_as_mainfile(filepath=str(Path(target).resolve()),compress=True)
if __name__=='__main__':main()
