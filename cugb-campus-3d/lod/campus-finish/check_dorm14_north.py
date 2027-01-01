"""Verify the north elevation, environmental clearance, and original campus state."""
import hashlib
import json
from array import array
from collections import Counter
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm14_north import COL,GROUND,LOW,PREFIX,UP,VENTS,Facade,apply_dorm14_north

def snapshot(scene):
    meshes={}
    results={}
    for o in scene.objects:
        shell=(o.type,o.data.name if o.data else None,
               tuple(round(v,7)for r in o.matrix_world for v in r),
               o.parent.name if o.parent else None, o.hide_render,o.hide_viewport,o.hide_get(),
               tuple(c.name for c in o.users_collection),tuple((m.type,m.name)for m in o.modifiers),
               tuple(m.material.name if m.material else "" for m in o.material_slots),
               str(o.get("档案编号","")))
        ms=""
        if o.type=="MESH":
            try: ms=meshes[o.data.as_pointer()]
            except KeyError:
                h=hashlib.sha256()
                for p,decode,typ,c in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),
                                     (o.data.polygons,"loop_start","i",1),(o.data.polygons,"loop_total","i",1),
                                     (o.data.polygons,"material_index","i",1)):
                    a=array(typ,[0])*(len(p)*c)
                    p.foreach_get(decode,a)
                    h.update(len(p).to_bytes(8,"little"));h.update(a.tobytes())
                ms=meshes[o.data.as_pointer()]=h.hexdigest()
        results[o.name]=hashlib.sha256(repr((shell,ms)).encode()).hexdigest()
    return results

def local_mesh(f,exclude=frozenset()):
    P=[];F=[];names=[]
    for ob in [f.root,*f.root.children]:
        if ob.name in exclude or ob.type!="MESH" or ob.hide_render or ob.hide_viewport: continue
        start=len(P)
        P.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        for p in ob.data.polygons:
            F.append([start+i for i in p.vertices]);names.append(ob.name)
    return BVHTree.FromPolygons(P,F),names

def find(bvh,pt,v,d):
    tree,names=bvh
    p,normal,index,length=tree.ray_cast(pt,v,d)
    return (names[index],p,normal) if index is not None else (None,None,None)

def controls(f,bvh):
    rays=[]
    # Control probes outside the edited wall, including the previously complete
    # west wing, the south windows and the original unchanged roof.
    def shoot(o,n):
        name,p,_=find(bvh,Vector(o),Vector(n),3.6)
        return (name,[round(x,4)for x in p] if p is not None else None)
    for y in (214.0,219.3,224.6):
        for z in (1.7,4.6,7.72,11.0,13.42):
            rays.append(shoot((-1.9,y,z),(1.,0.,0.)))
    for x in (27.4,28.95,30.4,32.1):
        for z in (1.43,2.4,5.0,10.7):
            rays.append(shoot((x,165.1,z),(0.,1.,0.)))
    for x,y in ((4.,223.),(19.5,220.1),(27.,224.3),(14.,214.1),(13.,177.8)):
        r=shoot((x,y,17.0),(0.,0.,-1.))
        assert r[0]==f.root.name and abs(r[1][2]-15.24)<.001,r
        rays.append(r)
    assert len(rays)==36 and all(q[0] is not None for q in rays),rays
    return rays

def north(f,bvh,s,z,depth=.36):
    name,p,n=find(bvh,f.p(s,depth,z),-f.n,depth+.072)
    assert name is not None,(s,z)
    return name,f.point(p)[1],n.dot(f.n)

def verify(scene,parts):
    f=Facade(scene); geom=local_mesh(f); stats=Counter()
    assert len(parts.objects)==23,len(parts.objects)
    assert apply_dorm14_north(scene)==parts
    assert all(o.type=="MESH" and o.parent==f.root and o.name.startswith(PREFIX) and len(o.data.materials)==1
               for o in parts.objects)
    for ob in parts.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,ob.name
        finally: bm.free()
        pts=[f.point(ob.matrix_world@v.co)for v in ob.data.vertices]
        assert all(-.04<s<f.length+.04 and -.023<d<.30 and -.033<z<15.21
                   for s,d,z in pts),ob.name
    start,end=.38,f.length-.38
    from math import ceil
    for limits,d,guard in ((LOW,.078,True),(UP,.089,False)):
        lo,hi=limits
        count=ceil((end-start)/(.86 if guard else .96))
        for i in range(1,count-1,3):
            s0=start+(end-start)*i/count
            # Find an open bay between the modeled rails at two heights.
            found=0
            for s in (s0+(end-start)/count*q for q in (.27,.33,.39,.44,.50,.57,.63,.70)):
                for z in (lo+(hi-lo)*.31,lo+(hi-lo)*.84):
                    n,dd,nz=north(f,geom,s,z)
                    if "玻璃" in n:
                        assert abs(dd-d)<.0001 and nz>.999,(n,dd,nz)
                        found+=1
            assert found>=6,(i,found)
            stats["ground_glass" if guard else "upper_glass"]+=found
    for t in (.035,.17,.33,.50,.66,.83,.965):
        s=start+(end-start)*t
        n,d,nz=north(f,geom,s,LOW[0]+(LOW[1]-LOW[0])*.53)
        assert n==PREFIX+"首层防护栏横撑" and abs(d-.208)<.0001 and nz>.999,(n,d,nz)
        stats["guard"]+=1
    for a,b in VENTS:
        for t in (.21,.367,.71,.84):
            for i in (1,3,5,8,10):
                n,d,nz=north(f,geom,a+(b-a)*t,.08+.084+i*.070+.001)
                assert n==PREFIX+"浅灰百叶斜片" and .193<d<.195 and nz>.99,(n,d,nz)
                stats["louvers"]+=1
    for s in (1.,5.9,12.8,19.5,24.6,27.3,29.7):
        for z in (3.7,5.5,8.9,11.2):
            n,d,nz=north(f,geom,s,z)
            assert n==PREFIX+"北墙同色实面" and abs(d-.017)<.001,(n,d,nz)
            stats["retained_no_unsupported_openings"]+=1
    dg=bpy.context.evaluated_depsgraph_get()
    for s in (1.05,6.25,12.0,16.0,21.1,26.3,29.55):
        # Newly documented louver at this exact original open-foot control only.
        # The current physical hit is separately authenticated; rerun the old
        # original foot probe with just the three new exact meshes hidden.
        if s==26.3 and bpy.data.collections.get("学14东北096 · 两组实见楼脚百叶"):
            from refine_dorm14_north_vents096 import legacy_native_foot
            a,p,_,_,m,_=legacy_native_foot(scene,f,s)
            dg=bpy.context.evaluated_depsgraph_get()
        else:
            a,p,_,_,m,_=scene.ray_cast(dg,f.p(s,.15,.45),Vector((0.,0.,-1.)),distance=.70)
        assert a and abs(p.z)<.17 and m.name!="B014 · 夏日广场北面 · 红褐窗下墙",(s,p,m)
        stats["native_foot_clearance"]+=1
    return dict(stats)

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    if args==["verify"]:
        scene=bpy.context.scene
        assert COL in {c.name for c in scene.collection.children_recursive}, "Published B014 north elevation missing"
        parts=bpy.data.collections[COL]
        bpy.context.view_layer.update()
        f=Facade(scene)
        assert controls(f,local_mesh(f))==controls(f,local_mesh(f,{o.name for o in parts.objects}))
        print("B014 RELEASE PASS",len(parts.objects),"editable; 36 protected facade/roof rays",verify(scene,parts),flush=True)
        return
    mode,target,memo=args
    target,memo=Path(target),Path(memo)
    scene=bpy.context.scene; f=Facade(scene)
    assert scene and mode in ("apply","reopen")
    bpy.context.view_layer.update()
    if mode=="apply":
        assert bpy.data.collections.get(COL) is None and not target.exists()
        assert Path(bpy.data.filepath).resolve()!=target.resolve()
        before=local_mesh(f)
        for s in (2,6,12,18,24,29):
            for z in (1.78,5.50,10.3,13.66):
                n,d,nz=north(f,before,s,z)
                assert n==f.root.name and abs(d)<.001,(n,d,nz)
        original=snapshot(scene)
        cc=controls(f,before)
        memo.write_text(json.dumps({"original":original,"controls":cc},ensure_ascii=False))
        parts=apply_dorm14_north(scene)
        assert controls(f,local_mesh(f))==cc
        after=snapshot(scene)
        assert all(after.get(n)==v for n,v in original.items())
        print("B014 APPLIED",len(parts.objects),verify(scene,parts),flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    else:
        assert Path(bpy.data.filepath).resolve()==target.resolve()
        data=json.loads(memo.read_text());parts=bpy.data.collections[COL]
        assert json.loads(json.dumps(controls(f,local_mesh(f))))==data["controls"]
        after=snapshot(scene); original=data["original"]
        changed=[n for n,v in original.items() if after.get(n)!=v]
        assert not changed,changed[:25]
        assert set(after)-set(original)=={o.name for o in parts.objects}
        print("B014 REOPEN PASS",len(original),len(parts.objects),"unchanged original / new editable",
              "36 protected façade/roof rays",verify(scene,parts),flush=True)

if __name__=="__main__":
    main()
