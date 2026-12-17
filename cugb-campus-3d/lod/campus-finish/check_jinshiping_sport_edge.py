"""Fresh-file verification for the field-side Jinshiping backdrop."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from random import Random
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="金石坪 · 051至055展位后的常绿树与围网"
LIB="金石坪 · 常绿枝叶母版（供实例）"
SLOPE=.034
MID=247.49
X0=193.93
X1=239.90
YF=107.87
DY=108.89
GAPS=(196.1,209.0,221.9,234.8)


def fingerprint(scene):
    result={}
    for o in scene.objects:
        if COL in [c.name for c in o.users_collection]:
            continue
        h=sha256(repr([o.type,tuple(tuple(v) for v in o.matrix_world),
                o.hide_render,o.hide_viewport,[(m.name,m.type) for m in o.modifiers],
                [m.name for m in o.material_slots]]).encode())
        if o.type=="MESH":
            for items,property,code,n in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),
                                          (o.data.polygons,"material_index","i",1),(o.data.polygons,"loop_total","i",1)):
                vec=array(code,[0])*(len(items)*n)
                items.foreach_get(property,vec)
                h.update(vec.tobytes())
        result[o.name]=h.hexdigest()
    return result


def bvh(items, dg, evaluate=False):
    vs, fs = [],[]
    for ob in items:
        e=ob.evaluated_get(dg) if evaluate else ob
        if e.type!="MESH" or not e.data.polygons:continue
        k=len(vs)
        vs.extend(e.matrix_world@v.co for v in e.data.vertices)
        fs.extend(tuple(k+i for i in f.vertices) for f in e.data.polygons)
    return BVHTree.FromPolygons(vs,fs)


def ground(tree,x,y,z=4.):
    p=Vector((x,y+(x-MID)*SLOPE,z))
    m=tree.ray_cast(p,(0,0,-1),12.)[0]
    return m.z if m is not None else None


def across(tree,x,z):
    p=Vector((x,YF+(x-MID)*SLOPE+1.0,z))
    return tree.ray_cast(p,(0,-1,0),2.)[0] is not None


def verify():
    s=bpy.context.scene
    c=bpy.data.collections[COL]
    lib=bpy.data.collections[LIB]
    assert len(lib.objects)==3 and lib not in s.collection.children_recursive
    assert all(len(o.data.polygons)>120 and not o.hide_render for o in lib.objects)
    dg=bpy.context.evaluated_depsgraph_get()
    anchors={}
    roots=sorted((o for o in c.objects if o.type=="EMPTY"),key=lambda o:o.name)
    assert len(roots)==15
    heights=[]
    for i,root in enumerate(roots,1):
        children=list(root.children)
        assert len(children)==4 and root.name.endswith(f"{i:02d}") and not root.hide_render
        x,y,z=root.matrix_world.translation
        assert 196<x<247 and .66<(YF+(x-MID)*SLOPE-y)<1.37 and -.028<z<-.025
        trunk,=[o for o in children if "分枝" in o.name]
        # The first 14 rings form the continuous stem; upturned twig ends can
        # reach slightly above it. Verify stem height as well as woody envelope.
        h=sum(trunk.data.vertices[k].co.z for k in range(130,140))/10
        hmax=max(v.co.z for v in trunk.data.vertices)
        heights.append(round(h,2))
        assert len(trunk.data.polygons)>900 and abs(min(v.co.z for v in trunk.data.vertices))<.07
        assert 6.1<h<9.7 and hmax<h+.43,(root.name,h,hmax)
        assert 6664863<=root["实景站点"]<=6664867
        for cloud in (o for o in children if o!=trunk):
            assert len(cloud.data.vertices)>65 and len(cloud.data.polygons)==0
            for prop in ("timber_spray_rotation","timber_spray_scale"):
                assert len(cloud.data.attributes[prop].data)==len(cloud.data.vertices)
            modifier,=list(cloud.modifiers)
            nodes=modifier.node_group.nodes
            assert any(n.bl_idname=="GeometryNodeInstanceOnPoints" for n in nodes)
            assert not any(n.bl_idname=="GeometryNodeRealizeInstances" for n in nodes)
            oi,=[n for n in nodes if n.bl_idname=="GeometryNodeObjectInfo"]
            assert oi.inputs["Object"].default_value.name in lib.objects
            anchors[cloud.name]=len(cloud.data.vertices)
    assert len(set(heights))==15,heights
    assert len({r["轮廓"] for r in roots})==3
    observed=Counter()
    for it in dg.object_instances:
        if it.is_instance and it.parent:
            parent=it.parent.original.name
            if parent in anchors:
                observed[parent]+=1
    assert observed==anchors,list((k,v,observed[k]) for k,v in anchors.items() if observed[k]!=v)[:7]
    assert sum(observed.values())==4331
    wires=bvh([c.objects["金石坪后缘 · 可透视菱形网丝"]],dg)
    uprights=bvh([c.objects["金石坪后缘 · 绿钢立柱"],c.objects["金石坪后缘 · 横档收边"]],dg)
    r=Random(43892);holes=0;strands=0
    for i in range(15):
        a=X0+i*(X1-X0)/15; b=X0+(i+1)*(X1-X0)/15
        assert across(uprights,a,1.04)
        assert across(uprights,(a+b)/2,3.084)
        v=[across(wires,r.uniform(a+.12,b-.12),r.uniform(.22,3.0)) for _ in range(164)]
        assert 11<sum(v)<63,(a,sum(v))
        holes+=len(v)-sum(v);strands+=sum(v)
    assert across(bvh([s.objects["操场围网 · 七立柱"]],dg),X1,1.04)

    grass=bvh([c.objects["金石坪后缘 · 矮篱折叶"],c.objects["金石坪后缘 · 修剪篱体基底"]],dg)
    pads=bvh([c.objects["金石坪后缘 · 四处石铺凹口"]],dg)
    for x in GAPS:
        for dd in (-.30,0.,.30):
            assert ground(grass,x+dd,DY) is None
            assert abs(ground(pads,x+dd,110.2)-.051)<.001
        for dd in (-.93,.98):
            assert ground(grass,x+dd,DY)>.28
    # Verify native trunks stay grounded on field-side floor, and preserve the
    # pavement / centerpiece keep-outs with geometry-only rays.
    floor=bvh([s.objects["OSM 校园地表"]],dg)
    for o in roots:
        x,y,z=o.matrix_world.translation
        base=ground(floor,x,y-(x-MID)*SLOPE)
        assert base is not None and abs(base-z)<.018,(x,y,z,base)
    checking=bvh(list(c.objects),dg)
    for i in range(163):
        x=193.00+i*.35
        for y in (113.23,114.92,116.72,119.28,120.84,122.07,124.22):
            assert ground(checking,x,y,12.) is None,(x,y)
    print(f"JINSHIPING SPORT EDGE REOPEN PASS: {len(roots)} tree anchors, {sum(observed.values())} evaluated twig instances, {holes} true wire gaps / {strands} strand hits, 1141 route and display keep-outs",flush=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]=="--record-baseline":
        with open(args[1],"w") as f:
            json.dump(fingerprint(bpy.context.scene),f,ensure_ascii=False)
    else:
        verify()
        if args and args[0]=="--compare-baseline":
            with open(args[1]) as f:
                native=json.load(f)
            candidate=fingerprint(bpy.context.scene)
            assert candidate==native,[k for k in sorted(candidate.keys()|native.keys()) if candidate.get(k)!=native.get(k)][:18]
            print(f"{len(native)} original main-scene objects preserved",flush=True)
