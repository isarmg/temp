"""Actual selective fixture apply+reopen check (also callable on full campus)."""
import bpy,sys,gzip,json,hashlib
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(sys.argv[sys.argv.index("--")+2]).resolve().parent.parent/"campus-finish"))
from refine_yifu_north_walk_2027 import COL,RANGES,PITS,limits,road,height,patches,build,check
from refine_yifu_north_ramp import check_yifu_north_ramp
from refine_yifu_west_cap_2027 import check_yifu_west_cap_2027
from refine_yifu_roof_fields import check as check_roof
def signature(o):
    h=hashlib.sha256()
    h.update(repr((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,tuple(m.name for m in o.modifiers))).encode())
    if o.type=="MESH":
        h.update(repr((tuple(m.name for m in o.data.materials),tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode())
    return h.hexdigest()
def physical(s,layers):
    result=check(s,layers)
    g=bpy.context.evaluated_depsgraph_get();paved=pit_count=road_clear=0
    def hit(x,y):
        flag,p,n,i,o,m=s.ray_cast(g,Vector((x,y,1)),Vector((0,0,-1)),distance=2)
        return (o,p.z) if flag else (None,-99)
    for a,b,poly in patches(road(layers)):
        for t in (.19,.5,.81):
            x=poly[0][0]+t*(poly[1][0]-poly[0][0])
            lo=poly[0][1]+t*(poly[1][1]-poly[0][1]);hi=poly[3][1]+t*(poly[2][1]-poly[3][1])
            for f in (.18,.5,.82):
                y=lo+(hi-lo)*f;o,z=hit(x,y)
                assert o and COL in o.name and abs(z-height(x,a,b))<.002,(x,y,o,z)
                paved+=1
            _,yy=limits(road(layers),x)
            o,z=hit(x,yy+.35)
            assert o and COL not in o.name and '摇篮路东段' in o.name,(x,yy,o,z)
            road_clear+=1
    for a,b,c,d in PITS:
        for j,k in ((.15,.15),(.15,.85),(.85,.15),(.85,.85),(.5,.5)):
            o,z=hit(a+(b-a)*j,c+(d-c)*k)
            assert o and COL not in o.name,(o,z)
            pit_count+=1
    for x in (450.51,451.67,453.03):
        for y in (122.0,123.0,124.7,126.3):
            o,z=hit(x,y)
            assert not o or COL not in o.name
    print('ACTUAL',result,'paved',paved,'road clear',road_clear,'pit clear',pit_count,flush=True)
    print('OLD ramp',check_yifu_north_ramp(s,layers),'west cap',check_yifu_west_cap_2027(s,layers),'roof',check_roof(s),flush=True)
def main():
    mode,lpath,target,oldfile=sys.argv[sys.argv.index('--')+1:]
    layers=json.load(gzip.open(lpath,'rt'));s=bpy.context.scene
    if mode=='apply':
        old={o.name:signature(o) for o in s.objects}
        Path(oldfile).write_text(json.dumps(old))
        build(s,layers)
    else:old=json.loads(Path(oldfile).read_text())
    assert all(signature(s.objects[n])==h for n,h in old.items()),'old model changed'
    physical(s,layers);print('OLD unchanged',len(old),flush=True)
    if mode=='apply':bpy.ops.wm.save_as_mainfile(filepath=str(Path(target).resolve()),compress=True)
if __name__=='__main__':main()
