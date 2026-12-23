"""Independent exact-baseline/roundtrip and render preparation for B021 paving."""
import sys,gzip,json,hashlib,array
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from dorm17_north_apron import build,check,ROAD,PAVING,A,B,CUT_Y,to_bvh

def fingerprint(scene):
    cache={}
    def mesh(o):
        d=o.data
        if d.name not in cache:
            h=hashlib.sha256()
            for coll,attr,n,typ in ((d.vertices,'co',3,'f'),(d.loops,'vertex_index',1,'i'),(d.polygons,'loop_start',1,'i'),(d.polygons,'loop_total',1,'i'),(d.polygons,'material_index',1,'i')):
                a=array.array(typ,[0])*(len(coll)*n);coll.foreach_get(attr,a);h.update(a.tobytes())
            cache[d.name]=h.hexdigest()
        return cache[d.name]
    return {o.name:[o.type,o.hide_viewport,o.hide_render,o.hide_get(),o.parent.name if o.parent else None,
                    list(tuple(row) for row in o.matrix_world),[m.name if m else None for m in (o.data.materials if o.type=='MESH' else [])],
                    mesh(o) if o.type=='MESH' else o.data.name if o.data else None]
            for o in scene.objects if o.name!=ROAD}

def road_points(scene):
    r=to_bvh(scene.objects[ROAD]);result={}
    for x in range(30,136,2):
        for y in range(110,335,2):
            if A<=x<=B and y>=CUT_Y:continue
            q=r.ray_cast(Vector((x+.123,y+.173,.30)),Vector((0,0,-1)),.6)[0]
            if q is not None:result[f'{x},{y}']=round(q.z,6)
    return result

def run(mode,layers,baseline,out=None):
    scene=next(s for s in bpy.data.scenes if s.name.startswith('主场景'));bpy.context.window.scene=scene
    with gzip.open(layers,'rt') as f:data=json.load(f)
    if mode=='apply':
        before=fingerprint(scene);beforepts=road_points(scene)
        Path(baseline).write_text(json.dumps({'objects':before,'road_points':beforepts,'scenes':sorted(s.name for s in bpy.data.scenes)},ensure_ascii=False))
        print('BUILT',build(scene,data),flush=True)
        assert len(scene.objects)==len(before)+2
        bpy.ops.wm.save_as_mainfile(filepath=out)
    elif mode=='verify':
        base=json.loads(Path(baseline).read_text())
        actual=fingerprint(scene);actual.pop(PAVING)
        actual=json.loads(json.dumps(actual))
        assert actual==base['objects'],[k for k in base['objects'] if actual.get(k)!=base['objects'][k]][:20]
        assert road_points(scene)==base['road_points'],'unchanged old road sample mismatch'
        assert sorted(s.name for s in bpy.data.scenes)==base['scenes']
        print('ROUNDTRIP',check(scene,data),'old objects unchanged',len(actual),'old-road hits',len(base['road_points']),'scenes',len(bpy.data.scenes),flush=True)
    else: raise ValueError(mode)
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
