"""Real .blend tests for independent geometry, existing B026/B028 root remains identical."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm15_16_rooftop_covers as r
def signature(scene):
    roots=[r.root_frame(scene,k)[0] for k in r.SPECS]
    ids={o.name for root in roots for o in scene.objects if o==root or o.parent==root}
    return {o.name:hashlib.sha256(repr((len(o.data.vertices),len(o.data.polygons),[tuple(o.matrix_world@v.co) for v in o.data.vertices])).encode()).hexdigest() for o in scene.objects if o.name in ids and o.type=='MESH'}
args=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene
if args[0]=='apply':
    old=signature(scene);print('ORIGINAL MESH COUNT',len(old));r.apply(scene)
    new=signature(scene);assert all(new[k]==v for k,v in old.items());assert len(new)-len(old)==8
    print('OLD MESH SIGNATURES RETAINED',len(old));Path(args[1]+'.json').write_text(json.dumps(old))
    bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
else:
    old=json.loads(Path(args[1]+'.json').read_text());new=signature(scene)
    assert all(new[k]==v for k,v in old.items()) and len(new)-len(old)==8
    r.check(scene);print('REOPEN ORIGINAL MESH SIGNATURES RETAINED',len(old))
