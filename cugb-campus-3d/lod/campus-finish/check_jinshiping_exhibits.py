"""Fresh-file check for the eight Jinshiping stations and the road keep-out."""
from collections import Counter
from hashlib import sha256
from json import dump, load
from math import isclose
from pathlib import Path
from struct import pack
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="金石坪 · 图书馆南侧标本序列"
PREFIX="金石坪标本 · "
SLOPE=.034
X0=247.49
NAMES={
 47:"锑铅锌矿石",48:"矽卡岩型铅锌矿石",49:"铜镍硫化物矿石",
 50:"铜金矿石",52:"矽卡岩型铜矿石",53:"斑岩型铜矿石",
 54:"石英脉型金矿石",55:"蚀变岩型金矿石",
}

def scene_fingerprint(scene):
    result={}
    for o in scene.objects:
        if COL in [c.name for c in o.users_collection]:
            continue
        h=sha256()
        h.update(repr([o.type,tuple(tuple(v) for v in o.matrix_world),
           o.hide_render,o.hide_viewport, tuple(m.name for m in o.material_slots),
           [(m.type,m.name) for m in o.modifiers]]).encode())
        if o.type=="MESH":
            for v in o.data.vertices:
                h.update(pack("<fff",*v.co))
            for f in o.data.polygons:
                h.update(repr((tuple(f.vertices),f.material_index)).encode())
        result[o.name]=h.hexdigest()
    return result


def world_box(o):
    b=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return tuple(tuple(fn(v[k] for v in b) for k in range(3)) for fn in (min,max))


def ray(o,x,y,z=5.):
    m=o.matrix_world.inverted()
    ok,p,_,_=o.ray_cast(m@Vector((x,y,z)),m.to_3x3()@Vector((0,0,-1)),distance=8)
    return (o.matrix_world@p).z if ok else None


def tree(objects, depsgraph, evaluated=False):
    vv,ff=[],[]
    for o in objects:
        if o.type!="MESH" or o.hide_render or not o.data.polygons:
            continue
        e=o.evaluated_get(depsgraph) if evaluated else o
        k=len(vv)
        vv.extend(e.matrix_world@v.co for v in e.data.vertices)
        ff.extend(tuple(k+i for i in p.vertices) for p in e.data.polygons)
    if not ff:
        raise ValueError("Missing validation geometry")
    return BVHTree.FromPolygons(vv,ff)


def verify():
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    c=bpy.data.collections[COL]
    dg=bpy.context.evaluated_depsgraph_get()
    stations,probes=[],0
    assert len([o for o in c.objects if o.type=="EMPTY"])==8
    assert len([o for o in c.objects if o.type=="FONT"])==8
    assert len([o for o in c.objects if o.type=="MESH"])==78

    for n,label in NAMES.items():
        name=PREFIX+f"{n:03d} "+label
        parent=scene.objects[name]
        part=f"展位 {n:03d}"
        rock=scene.objects[part+" · 标本"]
        base=scene.objects[part+" · 红花岗岩座"]
        plaque=scene.objects[part+" · 说明牌身"]
        pad=scene.objects[part+" · 灰板接地"]
        text=scene.objects[part+" · 官方英文标本名"]
        x,y,z=parent.matrix_world.translation
        stations.append((n,x))
        assert parent["站点"]==6664918-n and parent["标本名称"]==label
        assert isclose(y,114.39+(x-X0)*SLOPE,abs_tol=.001)
        assert not rock.hide_render and rock.parent==parent
        assert all(o.parent==parent for o in (base,plaque,pad,text))
        assert text.data.body==parent["英文名"]
        assert rock.data.users==1 and len(rock.data.polygons)>150
        edges=Counter(tuple(sorted(e)) for f in rock.data.polygons for e in f.edge_keys)
        assert set(edges.values())=={2},name
        (a,b)=world_box(rock)
        (aa,bb)=world_box(base)
        assert -.011 < a[2]-bb[2] < -.002 and b[2]-a[2] > .61,(name,a,b,bb)
        assert aa[0]+.030 < a[0] < b[0] < bb[0]-.030,(name,a,b,aa,bb)
        assert aa[1]+.020 < a[1] < b[1] < bb[1]-.020,(name,a,b,aa,bb)
        for dx,dy in ((0,0),(-.13,-.08),(.13,.08),(-.10,.12),(.10,-.12),(.16,0)):
            zb,zr=ray(base,x+dx,y+dy),ray(rock,x+dx,y+dy)
            assert zb and zr and zr-zb>.35,(name,dx,dy,zb,zr)
            probes+=2
        assert ray(pad,x,y+1.62)>.05,name
        assert world_box(plaque)[0][2] < .022,name
        probes+=2
    assert all(b[0]-a[0] > 0 and a[1]-b[1] > 11 for a,b in zip(stations,stations[1:]))

    new=tree(c.objects,dg)
    roads=[scene.objects[n] for n in ("摇篮路东段 · 东段连续沥青双向轴",
          "摇篮路东段 · 分段低缘石，入口平降","摇篮路")]
    road=tree(roads,dg,True)
    old=[scene.objects[n] for n in ("金石坪 · 矽卡岩型铜多金属矿石",
        "操场围网 · 七立柱","金石坪 · 中央西草坪","金石坪 · 中央东草坪")]
    old_bvh=tree(old,dg,True)
    positive_road=0
    for i in range(213):
        x=192.50+.52*i
        for yy in (119.57,120.14,120.85,121.51,122.27,123.05,124.08):
            pp=Vector((x,yy+(x-X0)*SLOPE,4.))
            d=Vector((0,0,-1))
            if road.ray_cast(pp,d,8)[0] is not None:
                positive_road+=1
            assert new.ray_cast(pp,d,8)[0] is None,(x,yy)
            probes+=1
    assert positive_road>=980,positive_road
    for i in range(37):
        x=239.49+.51*i
        for yy in (107.86,110.22,112.91,113.72,114.64,115.88,116.55):
            pp=Vector((x,yy+(x-X0)*SLOPE,4.))
            if old_bvh.ray_cast(pp, (0,0,-1),8)[0] is not None:
                assert new.ray_cast(pp,(0,0,-1),8)[0] is None,(x,yy)
                probes+=1
    for side,xa,xb in (("西",194.25,238.75),("东",258.50,301.10)):
        paving=scene.objects[f"金石坪标本 · {side}段人行层"]
        verge=scene.objects[f"金石坪标本 · {side}段草边"]
        for i in range(31):
            x=xa+(xb-xa)*i/30
            assert ray(paving,x,118.4+(x-X0)*SLOPE)>.060
            assert ray(verge,x,117.074+(x-X0)*SLOPE)>.035
            probes+=2
    print(f"JINSHIPING EXHIBITS REOPEN PASS: 8 new / 1 kept, 78 editable meshes, 8 labels, {probes} physical probes, road controls {positive_road}",flush=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]=="--record-baseline":
        with open(args[1],"w") as f:
            dump(scene_fingerprint(bpy.context.scene),f,ensure_ascii=False)
    else:
        verify()
        if args and args[0]=="--compare-baseline":
            with open(args[1]) as f:
                old=load(f)
            new=scene_fingerprint(bpy.context.scene)
            assert new==old, [n for n in sorted(old.keys()|new.keys()) if old.get(n)!=new.get(n)][:20]
            print(f"ALL {len(old)} original objects preserve geometry, transforms, materials, modifier identities and visibility",flush=True)
