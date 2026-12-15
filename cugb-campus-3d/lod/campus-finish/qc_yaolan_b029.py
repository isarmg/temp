"""Reopen the B029 poplar study and verify geometric contact and limited scope."""
import argparse
from array import array
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yaolan_b029 import CAMERA,LEGACY,LOD,MASK,TITLE,axes,find_site,project

EPS=.00025  # metre coordinates; summing rim vertices uses Blender float32


def xyz(points):
    return Counter(tuple(round(v,4) for v in p) for p in points)


def contact(p,segments):
    assert min(project(p,a,b)[1] for a,b in segments)<EPS,tuple(p)


def inspect_template(o):
    v=[i.co for i in o.data.vertices]
    assert len(v)==42*7+49*8 and o.hide_render
    # First 42 folded blades, followed by 7 shoots and their 42 petioles.
    start=42*7
    centres=[sum(v[i:i+4],Vector())/4 for i in range(start,len(v),4)]
    rods=list(zip(centres[::2],centres[1::2]))
    for j in range(7):
        shoot=rods[7*j]
        assert shoot[0].length<1e-6
        for n in range(6):
            base,tip=rods[7*j+n+1]
            contact(base,[shoot])
            assert (tip-v[(6*j+n)*7]).length<1e-6
    return 42


def check(scene,data,expected_rooms=21):
    bpy.context.window.scene=scene
    root,trunks,trees,clouds=find_site(scene,data)
    group,=[g for g in root.children if g.name==TITLE]
    assert len(group.children)==4 and len(group.all_objects)==20
    assert not bpy.data.actions and not bpy.data.libraries
    assert all(i.packed_file for i in bpy.data.images if i.source=="FILE")
    assert len(bpy.data.scenes)==expected_rooms+1
    ids=[o["档案编号"] for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号") and
         (o.get("校区边界内") or o["档案编号"]=="B023")]
    assert len(ids)==len(set(ids))==55
    assert not any(o.get("档案编号") or o.animation_data for o in group.all_objects)
    dg=bpy.context.evaluated_depsgraph_get()
    seen=defaultdict(list)
    for inst in dg.object_instances:
        if inst.is_instance and inst.parent and '杨树' in inst.parent.original.name:
            seen[inst.parent.original.name].append(inst.matrix_world.translation.copy())
    mask=defaultdict(set)
    for _,points in trees.values():
        for old,index,pos,r in points:mask[old].add(index)
    retained=0
    for cloud in clouds:
        assert cloud.modifiers[0].name==LEGACY and cloud.modifiers[0].show_render
        marked={i for i,v in enumerate(cloud.data.attributes[MASK].data) if v.value}
        assert marked==mask[cloud]
        expected=xyz(cloud.matrix_world@v.co for v in cloud.data.vertices if v.index not in marked)
        assert xyz(seen[cloud.name])==expected
        retained+=len(seen[cloud.name])
    assert retained==(len(trunks)-len(trees))*280
    cam=scene.objects[CAMERA]
    old_missing=projected=joins=stems=leaders=blades=hits=0
    for i,(k,(wood,pts)) in enumerate(sorted(trees.items()),1):
        sub,=[g for g in group.children if g["原树数组索引"]==k]
        for ob in sub.objects:
            assert ob.type=="MESH" and not ob.data.validate(verbose=False)
            assert all(302<v.x<365 and 125<v.y<139 and 1.9<v.z<19
                       for v in (ob.matrix_world@c.co for c in ob.data.vertices))
        a,b=wood[0]
        mid=a.lerp(b,.24)
        projected_trunk=world_to_camera_view(scene,cam,mid)
        if 0<projected_trunk.x<1 and 0<projected_trunk.y<1 and projected_trunk.z>0:
            eye=cam.matrix_world.translation
            d=mid-eye
            hit,_,_,_,found,_=scene.ray_cast(dg,eye,d.normalized(),distance=d.length+.03)
            assert hit and found==root.objects["高大杨树 · 微弯树干"]
            hits+=1
        # Conservative exclusion, not a visual count: surround each old
        # ellipsoid and each tapered tube by their maximum-radius envelopes.
        for _,_,p,s in pts:
            gap=min(project(p,a,b)[1]-.018*b.z/.91,
                    min(project(p,x,y)[1]-.069 for x,y in wood[1:]))-max(s)
            if gap>EPS:
                old_missing+=1
                fr=world_to_camera_view(scene,cam,p)
                if 0<fr.x<1 and 0<fr.y<1 and fr.z>0:projected+=1
        prefix=f"教4 · 杨树{i} · "
        links=axes(sub.objects[prefix+"枝基接榫"],6)
        assert len(links)==11
        for (x,y),branch in zip(links,wood[1:]):
            contact(x,[wood[0]])
            contact(y,[branch])
        joins+=len(links)
        forks=axes(sub.objects[prefix+"二级分叉"],6)
        for x,y in forks:contact(x,wood)
        leaders+=len(forks)
        tips=axes(sub.objects[prefix+"枝尖"],6)
        assert len(tips)==560
        holder=sub.objects[prefix+"挂接叶梢"]
        assert holder.modifiers[0].show_render
        centres=[holder.matrix_world@v.co for v in holder.data.vertices]
        assert xyz(seen[holder.name])==xyz(centres)==xyz(p for _,_,p,_ in pts)
        unmatched=set(range(len(centres)))
        for (base,kink),(joint,tip) in zip(tips[::2],tips[1::2]):
            contact(base,wood+forks)
            assert (joint-kink).length<EPS
            best=min(unmatched,key=lambda n:(centres[n]-tip).length_squared)
            unmatched.remove(best)
            assert (centres[best]-tip).length<EPS
        assert not unmatched
        proto,=[node.inputs["Object"].default_value for node in holder.modifiers[0].node_group.nodes
                if node.bl_idname=="GeometryNodeObjectInfo"]
        assert proto in sub.objects[:] and len(centres)==280
        blades+=len(centres)*inspect_template(proto)
        stems+=len(centres)
    assert hits==2
    return dict(target_trees=len(trees),unmodified_trees=len(trunks)-len(trees),
                retained_old_instances=retained,legacy_no_direct_wood_contact=old_missing,
                in_frame_centres=projected,old_trunks_hit=hits,branch_base_links=joins,
                lateral_leaders=leaders,attached_sprays=stems,attached_blades=blades)


def signature(scene):
    """Optional same-revision comparison. Ignore only the new local objects and mask."""
    out={}
    skip={o.name for g in scene.collection.children_recursive if g.name==TITLE for o in g.all_objects}
    for o in scene.objects:
        if o.name in skip:continue
        q=hashlib.sha256(o.type.encode())
        q.update(struct.pack("16f",*(v for row in o.matrix_world for v in row)))
        q.update(bytes([o.hide_render,o.hide_viewport]))
        if o.type=="MESH":
            m=o.data
            v=array("f",[0])*3*len(m.vertices)
            m.vertices.foreach_get("co",v)
            q.update(v.tobytes())
            p=array("i",[0])*len(m.loops)
            m.loops.foreach_get("vertex_index",p)
            q.update(p.tobytes())
            q.update(repr([n.name for n in m.materials if n]).encode())
            if "cugb_leaf_scale" in m.attributes:
                m.attributes["cugb_leaf_scale"].data.foreach_get("vector",v)
                q.update(v.tobytes())
            for modifier in o.modifiers:
                if modifier.name!=LEGACY:q.update((modifier.name+modifier.type).encode())
        if o.type=="CAMERA":q.update(struct.pack("3f",o.data.lens,o.data.clip_start,o.data.clip_end))
        out[o.name]=q.hexdigest()
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--layers",type=Path,default=LOD/"conference-east/scope-layers.json.gz")
    p.add_argument("--base",type=Path,help="Optional pre-repair master of the same revision")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    with gzip.open(args.layers,"rt") as fp:
        result=check(scene,json.load(fp))
    if args.base:
        measured=signature(scene)
        bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()))
        baseline=signature(next(s for s in bpy.data.scenes if s.name.startswith("主场景")))
        assert measured==baseline,[k for k in set(measured)|set(baseline) if measured.get(k)!=baseline.get(k)][:10]
        result["baseline_exterior_objects_compared"]=len(baseline)
    print(json.dumps(result,ensure_ascii=False))

