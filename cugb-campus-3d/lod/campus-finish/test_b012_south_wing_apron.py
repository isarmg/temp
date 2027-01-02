import bpy,sys,json,hashlib,struct,gzip
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path('../campus-recover-0102/stage97-99/cugb-campus-3d/lod/campus-finish').resolve()))
from refine_b012_south_wing_apron import *
from refine_dorm19_arcades import check_dorm19_arcades
from check_dorm19_east import check_dorm19_east
s=bpy.context.scene
mode=sys.argv[sys.argv.index("--")+1]
data=json.load(gzip.open('../campus-recover-0102/stage97-99/cugb-campus-3d/lod/conference-east/scope-layers.json.gz'))
def hashes():
    sig={}
    for o in s.objects:
        if o.name.startswith(P):continue
        if o.type!='MESH':continue
        h=hashlib.sha256()
        h.update(repr([[round(x,8) for x in r]for r in o.matrix_world]).encode())
        h.update(repr((o.parent.name if o.parent else None,o.hide_viewport,o.hide_render,tuple(m.name if m else None for m in o.data.materials),tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers))).encode())
        v=[0.]*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v)
        import array
        h.update(array.array('f',v).tobytes());del v
        for f in o.data.polygons:
            ids=tuple(f.vertices);h.update(struct.pack('<II',len(ids),f.material_index));h.update(struct.pack(f'<{len(ids)}I',*ids))
        sig[o.name]=h.hexdigest()
    return sig
def old():
    r=check_dorm19_arcades(s,data)
    e=check_dorm19_east(s,data)
    return [r,e]
def collision():
    dg=bpy.context.evaluated_depsgraph_get()
    def tree(ob,w):
        q=ob.evaluated_get(dg)
        m=q.to_mesh()
        try:return BVHTree.FromPolygons([w@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons],all_triangles=False)
        finally:q.to_mesh_clear()
    obs=list(bpy.data.collections[COL].objects)
    fresh={o.name:tree(o,o.matrix_world)for o in obs}
    pts=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
    lo=[min(p[i]for p in pts)-.0002 for i in range(3)];hi=[max(p[i]for p in pts)+.0002 for i in range(3)]
    local=0;support=0;ins=0
    for i in dg.object_instances:
        o=i.object
        if o.type!="MESH" or o.name in fresh or o.hide_render or o.hide_viewport:continue
        w=i.matrix_world
        pts=[w@Vector(v)for v in o.bound_box]
        if any(max(p[j]for p in pts)<lo[j] or min(p[j]for p in pts)>hi[j]for j in range(3)):continue
        t=tree(o,w)
        if i.is_instance:ins+=1
        else:local+=1
        for name,tt in fresh.items():
            ov=tt.overlap(t)
            if o.name==GROUND:support+=len(ov)
            else:assert not ov,(name,o.name,len(ov),i.is_instance)
    return {"local_bvh":local,"actual_instances":ins,"ground_boundary_contacts":support}
if mode=='apply':
    sig=hashes();a=old();print('ORIGINAL',len(sig),a,flush=True)
    r=apply(s);print('NEW',r,flush=True)
    assert hashes()==sig
    assert old()==a
    print('COLLISION',collision(),flush=True)
    with open('old-south.json','w')as f:json.dump({"sig":sig,"old":a},f,ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('candidate-south.blend').resolve()))
else:
    with open('old-south.json')as f:h=json.load(f)
    assert hashes()==h["sig"]
    assert old()==h["old"] or json.loads(json.dumps(old()))==h["old"]
    r=check(s);print('SIDE',old_controls(s),flush=True);print('COLD',len(h["sig"]),r,collision(),flush=True)
