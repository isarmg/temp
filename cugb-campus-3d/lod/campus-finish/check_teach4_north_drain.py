"""Reopen check for the one north B029 drain."""
import json,gzip,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_teach4_north import bv
from refine_teach4_north import frame,root_of
from refine_teach4_north_drain import SCOPE,TAG,U,PHOTO

def check_teach4_north_drain(scene,layers):
    f,_=frame(layers)
    root=root_of(scene)
    col,=[c for c in scene.collection.children_recursive if c.name==SCOPE]
    assert col['证据']==PHOTO
    old=set(root.children)-set(col.objects)
    meshes=set(col.objects)
    assert len(meshes)==10 and all(o.type=='MESH' and o.parent==root and not o.hide_render for o in meshes)
    for o in meshes:
        loc=[f.local(o.matrix_world@p.co) for p in o.data.vertices]
        assert all(U-.225<x<U+.225 and .073<d<.569 and .150<z<14.389 for x,d,z in loc),o.name
    current=bv(scene,{root}|old|meshes)
    prior=bv(scene,{root}|old)
    probes=((.209,'低位排口暗面'),(1.1,'主立管'),(4.35,'主立管'),
            (8.11,'主立管'),(12.91,'主立管'),(14.351,'斗口前沿'))
    for z,m in probes:
        a,b=f.world(U,.95,z),f.world(U,-.15,z)
        now,p=current(a,b)
        before,_=prior(a,b)
        assert now==TAG+m and not before.startswith(TAG),(z,now,before, list(f.local(p)) if p else None)
    for u in (U-.08,U,U+.08):
        for z in (2.15,7.15,12.05):
            name,_=prior(f.world(u,.94,z),f.world(u,-.2,z))
            assert name.endswith("红砖主体面"),(u,z,name)
    total=0
    for x in (U-.42,U+.42,11.9,17.12,22.57):
        for z in (.25,1.7,4.4,6.52,10.21,13.56):
            a,b=f.world(x,.99,z),f.world(x,-.70,z)
            name,p=current(a,b);before,v=prior(a,b)
            assert name==before and (p is None and v is None or p is not None and v is not None and (p-v).length<1e-6)
            total+=1
    return {'archive':'B029','rainwater_drops':1,'editable_meshes':len(meshes),
            'pipe_hit_probes':len(probes),'brick_backing_probes':9,'unchanged_nearby_probes':total}

if __name__=='__main__':
    layers_path=Path(sys.argv[sys.argv.index('--')+1])
    with gzip.open(layers_path,'rt') as f:layers=json.load(f)
    root=next(s for s in bpy.data.scenes if s.name.startswith('主场景'))
    print('TEACH4_NORTH_DRAIN_REOPEN',json.dumps(check_teach4_north_drain(root,layers),ensure_ascii=False))
