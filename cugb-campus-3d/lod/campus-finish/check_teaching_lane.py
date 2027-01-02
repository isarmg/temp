"""Readback QA for local gray pavers: junctions, clearance, no old-object edits."""
import argparse, array, hashlib, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teaching_lane import SCOPE,PAVERS,EDGES

def verts(o):return [o.matrix_world@v.co for v in o.data.vertices]

def _check_teaching_lane(scene,layers=None):
    c=bpy.data.collections[SCOPE];o=scene.objects[PAVERS];e=scene.objects[EDGES]
    assert {item.name for item in c.all_objects}=={PAVERS,EDGES} and not list(c.children)
    for q in (o,e):
        assert q.type=='MESH' and not q.library and not q.data.library and not q.animation_data
        assert not q.hide_viewport and not q.hide_render and len(q.data.materials)==1
    dp=bpy.context.evaluated_depsgraph_get()
    P=verts(o);Q=verts(e);xmin=min(v.x for v in Q);xmax=max(v.x for v in Q)
    assert 14.59<xmax-xmin<14.61
    endpoints=[sorted({round(p.y,5) for p in Q if abs(p.x-x)<1e-5}) for x in (xmin,xmax)]
    assert all(len(a)==4 and 3.7<a[-1]-a[0]<4.0 for a in endpoints)
    def range_y(x):
        t=(x-xmin)/(xmax-xmin)
        return [a+(b-a)*t for a,b in zip(*endpoints)]
    def down(x,y,sz=.5,d=.60):
        ok,p,_,_,item,_=scene.ray_cast(dp,Vector((x,y,sz)),Vector((0,0,-1)),distance=d)
        return (item.name,p.z) if ok else (None,None)
    scan=[]
    for i in range(15):
        x=xmin+(xmax-xmin)*(.035+.93*i/14)
        a,b,f,g=range_y(x)
        for j in (.04,.18,.34,.50,.66,.82,.96):
            y=b+(f-b)*j; tag,z=down(x,y)
            assert tag==PAVERS and abs(z+.013)<.0005,(x,y,tag,z)
            scan.append((x,y))
        for y in ((a+b)/2,(f+g)/2):
            tag,z=down(x,y);assert tag==EDGES and abs(z+.013)<.0005,(x,y,tag,z)
        for y in (a-.16,g+.16):
            tag,z=down(x,y)
            assert tag=='OSM 校园地表' and abs(z+.020)<.001,(x,y,tag,z)
    for end,sgn in ((xmin,1),(xmax,-1)):
        for frac in (.05,.29,.50,.73,.95):
            baseline=[];joined=False
            for t in (-.03,.03,.17,.30,.50):
                x=end+sgn*t;a,b,f,g=range_y(x);y=b+(f-b)*frac
                tag,z=down(x,y)
                new_group=bpy.data.collections.get('B009 · 教2南门至夹道西口实景连续石板')
                if (t<0 and end==xmin and tag and new_group and tag in new_group.objects
                        and tag.startswith(new_group.name+' · 东')
                        and scene.objects[tag].get('教2南院实景连通铺地')):
                    assert 178.00<=y<=180.72 and -.0201<z<-.0189,(x,y,tag,z)
                    joined=True
                else:
                    assert tag==('OSM 校园地表' if t<0 else PAVERS),(x,y,tag)
                baseline.append(z)
            assert ((-.0201<baseline[0]<-.0189) if joined else (-.021<baseline[0]<-.0195)) and -.020<baseline[1]<-.0175
            assert all(0<=b-a<.004 for a,b in zip(baseline,baseline[1:])),baseline
    for q in (o,e):
        assert abs(min(v.z for v in verts(q))+.027)<1e-5
    # North/east old walk and north-south façade roots stay well away from patch.
    for k in ('B008','B009'):
        root,=[p for p in scene.objects if p.get('档案编号')==k]
        assert root and all(root!=x and not x.parent for x in (o,e))
    d=scene.objects['教2东 · 窄灰铺砖步道']
    assert min(v.x for v in verts(d))-xmax>.8 and abs(max(v.z for v in verts(d))-.149)<.001
    # Entire strip remains clear of mapped building/road polygons; optional for integrator.
    if layers:
        from refine_teaching_lane import contains
        blocker=[r for r in layers['road_surfaces']+layers['buildings'] if any(contains(x,y,p) for p in r['polygon'] for x,y in scan)]
        assert not blocker,[r['key'] for r in blocker]
    return {'editable_meshes':2,'paving_surface_rays':105,'rim_rays':30,'unmodified_side_rays':30,'end_transition_rays':50,'end_design_lip_mm':1.0,'old_teach2_walk_top_m':.149}


def check_teaching_lane(scene,layers=None):
    # The 2026 photo-proven east continuation replaces only five original
    # east-end naked-ground witnesses. Authenticate the specific mesh and its
    # live hits first; restore exact historical geometry for every old test.
    if bpy.data.collections.get('教2教3夹道 · 东端实景灰石续面') is None:
        return _check_teaching_lane(scene,layers)
    from refine_teaching_lane_east_extension2027 import verify_historical_join
    ob,n=verify_historical_join(scene)
    assert n==5 and not ob.hide_viewport and not ob.hide_render
    try:
        ob.hide_viewport=True
        bpy.context.view_layer.update()
        result=_check_teaching_lane(scene,layers)
    finally:
        ob.hide_viewport=False
        bpy.context.view_layer.update()
    again,n2=verify_historical_join(scene)
    assert again==ob and n2==n
    result['photo_proven_east_join_live_rays']=n+n2
    return result


def core_signature(v):
    def attr(typ,n,ls,k):
        a=array.array(typ,[0])*n;ls.foreach_get(k,a);return a.tobytes()
    h=hashlib.sha256(str((v.name,v.type,v.hide_render,v.hide_viewport,
                         tuple(tuple(x) for x in v.matrix_world),
                         v.parent.name if v.parent else None,
                         tuple(sorted(c.name for c in v.users_collection)),
                         dict(v.items()),[s.material.name if s.material else '' for s in v.material_slots])).encode())
    if v.type=='MESH':
        d=v.data
        for typ,L,k,m in [('f',d.vertices,'co',3),('i',d.loops,'vertex_index',1),('i',d.polygons,'loop_start',1),('i',d.polygons,'material_index',1)]:
            h.update(attr(typ,m*len(L),L,k))
    if v.type=='FONT':
        h.update(v.data.body.encode())
    return h.hexdigest()

def inventory():
    sc=bpy.context.scene
    return {o.name:core_signature(o) for o in sc.objects}, sorted(s.name for s in bpy.data.scenes)

if __name__=='__main__':
    import gzip,json
    p=argparse.ArgumentParser();p.add_argument('--layers',type=Path);p.add_argument('--base',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    data=json.load(gzip.open(a.layers,'rt')) if a.layers else None
    print('TEACHING_LANE_QA',json.dumps(check_teaching_lane(bpy.context.scene,data),ensure_ascii=False))
    if a.base:
        after,labels=inventory()
        bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()))
        before,oldlabels=inventory()
        assert labels==oldlabels and before.keys()<=after.keys()
        assert after.keys()-before.keys()=={PAVERS,EDGES}
        assert all(after[k]==v for k,v in before.items())
        print('ORIGINAL_OBJECTS_UNCHANGED',len(before),'CURRENT',len(after),'SCENES',len(labels))
