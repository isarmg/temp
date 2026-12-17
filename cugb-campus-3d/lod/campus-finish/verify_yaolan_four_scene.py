"""Apply/verify against an unmodified independent re-open."""
import argparse,hashlib,json,os,struct,sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import importlib.util
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,file)
    fn=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fn)
    return fn
r=module('paving','refine_yaolan_junction.py')
q=module('paint','refine_yaolan_four_crossings.py')
def shape(o):
    h=hashlib.sha256()
    for row in o.matrix_world:
        h.update(struct.pack('<4d',*row))
    h.update(struct.pack('<3Q',len(o.data.vertices),len(o.data.edges),len(o.data.polygons)))
    for v in o.data.vertices:h.update(struct.pack('<3d',*v.co))
    for p in o.data.polygons:
        h.update(struct.pack('<2Q',p.material_index,len(p.vertices)))
        for i in p.vertices:h.update(struct.pack('<Q',i))
    return h.hexdigest()
def state():
    s=bpy.context.scene
    meshes={o.name:shape(o) for o in s.objects if o.type=='MESH'}
    buildings=[o.name for o in s.objects if o.get('档案编号')]
    trees=[o.name for o in s.objects if o.type=='MESH' and any(k in o.name for k in ('树','枝','叶'))]
    return meshes,buildings,trees
def blocker_check(s):
    pts=[];fcs=[];names=[]
    for o in s.objects:
        if o.type!='MESH' or not o.name.startswith(q.GUIDES):continue
        p=q.coords(o);ids={}
        for f in o.data.polygons:
            vs=[p[i] for i in f.vertices]
            if not q.overlap(vs,[(0,120,145),(1,107,132),(2,.075,1.35)]):continue
            fr=[]
            for i in f.vertices:
                if i not in ids:ids[i]=len(pts);pts.append(p[i])
                fr.append(ids[i])
            fcs.append(fr);names.append(o.name)
    if not fcs:return 0,0,{}
    b=BVHTree.FromPolygons(pts,fcs)
    from collections import Counter
    seen=Counter()
    tests=0
    for d in q.AXES:
        o=s.objects[q.BASE if d=='N' else '摇篮路口 · '+q.DNAME[d]+'侧斑马线']
        p=q.coords(o)
        for f in o.data.polygons:
            vs=[p[i] for i in f.vertices];cm=sum(vs,Vector())/len(vs);tests+=1
            z,n,it,dist=b.ray_cast(Vector((cm.x,cm.y,1.35)),Vector((0,0,-1)),1.275)
            if it is not None:seen[(d,names[it])]+=1
    return tests,sum(seen.values()),{':'.join(k):v for k,v in seen.items()}
base=state()
assert len(sys.argv[sys.argv.index('--')+1:])==1
out=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=out)
new=state()
s=bpy.context.scene
print('WIDTH',json.dumps(r.verify_yaolan_junction(s),ensure_ascii=False),flush=True)
print('CROSSINGS',json.dumps(q.verify_yaolan_four_crossings(s),ensure_ascii=False),flush=True)
geom,build,tree=base;ng,nb,nt=new
assert build==nb and tree==nt
assert all(geom[k]==ng[k] for k in tree) and all(geom.get(k)==ng.get(k) for k in build)
assert len(set(geom)-set(ng))==0
changes=sorted(k for k in geom if geom[k]!=ng[k])
assert all(n==q.BASE or n.startswith(q.PATHS+q.GUIDES) for n in changes),changes
bars,blocks,at=blocker_check(s)
print("GEOMETRY",len(geom),len(ng),"BUILDINGS",len(build),"TREES",len(tree),
      "CHANGED",len(changes),"RAIL_PROBES",bars,"RAIL_BLOCKS",blocks,at,flush=True)
print("CHANGED_MESHES",changes,flush=True)
assert not blocks,at
