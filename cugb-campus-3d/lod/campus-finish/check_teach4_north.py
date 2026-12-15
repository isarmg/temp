"""Actual and reversible v56 north-Teach4 geometry verification."""
from collections import Counter
from pathlib import Path
import sys,json

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach4_north import (BAND_CUT, BOOLD, BOOLB, FACE, F, LOW_BAND, MASK, POCKETS,
                                STOP, START, SCOPE, TAG, VG, frame, legacy, root_of, windows)


def bv(scene,objects):
    vl=scene.view_layers[0];vl.update()
    dg=vl.depsgraph
    vs,fs,ns=[],[],[]
    for o in objects:
        if o.type not in {'MESH','FONT','CURVE'} or o.hide_render or o.hide_viewport:
            continue
        e=o.evaluated_get(dg); m=e.to_mesh()
        try:
            n=len(vs)
            vs.extend(e.matrix_world@v.co for v in m.vertices)
            fs.extend(tuple(n+i for i in p.vertices) for p in m.polygons)
            ns.extend([o.name]*len(m.polygons))
        finally:
            e.to_mesh_clear()
    tree=BVHTree.FromPolygons(vs,fs,epsilon=0)
    def ray(a,b):
        d=b-a
        p,_,k,_=tree.ray_cast(a,d.normalized(),d.length)
        return (ns[k],p) if k is not None else ('',None)
    return ray


def controls(f,q):
    # The archived polygon may be stored in either winding/order. Skip
    # the actual fitted north recess instead of relying on ring indices.
    from mathutils import Vector
    pairs=list(zip(q,q[1:]+q[:1]))
    ccw=sum(a[0]*b[1]-a[1]*b[0] for a,b in pairs)>0
    for a,b in pairs:
        ua,da,_=f.local(Vector((*a,0)))
        ub,db,_=f.local(Vector((*b,0)))
        if abs(da)<.002 and abs(db)<.002 and abs(ua-ub)>34.78:
            continue
        g=F(a,b) if ccw else F(b,a)
        for x in range(13):
            u=(x+.5)*g.w/13
            for j in range(14):
                z=.184+j*1.10
                yield 'other_edge',g.world(u,1.37,z),g.world(u,-.75,z)
    for x in (.18,.52,1.97,2.82,4.45,5.428,7.35,8.83,9.81,24.54,25.97,26.58,29.45,30.11,32.51,f.w-.18):
        for j in range(25):
            z=.188+j*.59
            yield 'north_outside',f.world(x,1.33,z),f.world(x,-.95,z)
    for i in range(12):
        u=START+(STOP-START)*(i+.51)/12
        for z in (.144,.556,1.104,14.426,14.621,14.912):
            yield 'north_roof_base',f.world(u,1.33,z),f.world(u,-.81,z)


def check_teach4_north(scene,layers):
    f,q=frame(layers)
    root=root_of(scene)
    C=bpy.data.collections[SCOPE]
    blades=[bpy.data.objects[k] for k in (POCKETS,BAND_CUT)]
    masked=legacy(root,f)
    assert C['罩去的旧独立块']==sum(n for _,_,n in masked.values())
    vis=set(C.objects)-set(blades)
    assert len(vis)>=10 and all(o.type=='MESH' and o.parent==root and not o.hide_render for o in vis)
    assert all(o.parent==root and o.hide_render and o.hide_get(view_layer=scene.view_layers[0])
               and o.display_type=='WIRE' for o in blades)
    face=bpy.data.objects[FACE]
    oldband=bpy.data.objects[LOW_BAND]
    mm=[o.modifiers[MASK] for o,_,_ in masked.values()]
    bo=[root.modifiers[BOOLD],face.modifiers[BOOLD],oldband.modifiers[BOOLB]]
    for o,ids,_ in masked.values():
        k=o.vertex_groups[VG].index
        actual={v.index for v in o.data.vertices if any(g.group==k and g.weight>.99 for g in v.groups)}
        assert set(ids)==actual
        assert o.modifiers[MASK].type=="MASK" and o.modifiers[MASK].invert_vertex_group
    for m in bo:
        assert m.type=='BOOLEAN' and m.operation=='DIFFERENCE' and m.solver=='EXACT'
    scene.view_layers[0].update()
    for o in vis:
        for p in (f.local(o.matrix_world@v.co) for v in o.data.vertices):
            assert START-.014<p[0]<STOP+.014 and -.453<p[1]<.348 and 1.35<p[2]<13.82,(o.name,p)
    d=set(root.children)|{root}
    later=bv(scene,d)
    old_body=bv(scene,[root])
    masks=mm+bo
    check=[]
    for _,k,a,b,z,h in windows():
        hit=TAG+("近地深玻璃","中层窗玻璃","上层窗玻璃")[k]
        for x in (a+(b-a)*.25,b-(b-a)*.23):
            for z0 in (z+.31*(h-z),z+.57*(h-z)):
                s,t=f.world(x,.79,z0),f.world(x,-.62,z0)
                n,p=later(s,t)
                assert n==hit and abs(f.local(p)[1]+.211)<.00013,(n,f.local(s),f.local(p) if p else "")
                n,p=old_body(s,t)
                assert n==root.name and abs(f.local(p)[1]+.461)<.00013
                check.append((s,t))
    med=[]
    from refine_teach4_north import CONFIRMED
    for x,_ in CONFIRMED:
        for z in (5.72,9.612):
            a,b=f.world(x,.78,z),f.world(x,-.43,z)
            n,p=later(a,b)
            assert n==TAG+"窗裙凹心" and abs(f.local(p)[1]-.257)<.00010
            med.append((a,b))
        a,b=f.world(x,.78,4.665),f.world(x,-.43,4.665)
        n,p=later(a,b)
        assert n==TAG+"北面实见浅石横带" and abs(f.local(p)[1]-.346)<.00010
    checks=Counter()
    try:
        for m in masks:m.show_viewport=False
        for o in vis:o.hide_render=True
        prior=bv(scene,d)
        for mode,a,b in controls(f,q):
            n,p=prior(a,b);k,v=later(a,b)
            assert n==k and (p is None or (p-v).length<.00013),(mode,n,k,f.local(a))
            checks[mode]+=1
        for a,b in check:
            n,p=prior(a,b)
            assert n and not n.startswith(TAG) and f.local(p)[1]>-.08
        # The former low band must reappear when this stage is disabled.
        n,_=prior(f.world(17.03,.77,3.754),f.world(17.03,-.35,3.754))
        assert n==LOW_BAND
    finally:
        for m in masks:m.show_viewport=True
        for o in vis:o.hide_render=False
        scene.view_layers[0].update()
    return dict(archive='B029',native_meshes=len(vis),active_north_bays=3,confirmed_rows=3,
                actual_window_recess_probes=len(check),clipped_panel_core_probes=len(med),
                opaque_legacy_blocks= C['罩去的旧独立块'],untouched_rays=sum(checks.values()),
                controls=dict(checks))


if __name__=='__main__':
    import gzip
    path=Path(sys.argv[sys.argv.index('--')+1])
    with gzip.open(path,'rt') as src:layers=json.load(src)
    print('TEACH4_NORTH_REOPEN',json.dumps(check_teach4_north(bpy.context.scene,layers),ensure_ascii=False))
