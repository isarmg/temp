"""Comparative geometry and scene ray checks for B009 only."""
import gzip,json,sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach2_corner import (TITLE,SIDE,byname,cuboids,get_geometry,
                                  selection,udz,window_layout)

def study_teach2_corner(scene,layers,baseline=False):
    s,e,owner,south,east=get_geometry(scene,layers)
    dg=bpy.context.evaluated_depsgraph_get()
    a,b,p=window_layout(s)
    rail={}
    for ag,bg,k in (
        ("炭灰石基","暗灰石板勒脚","stone_apron"),
        ("连续石腰带","浅灰分层腰线","horizontal_belt"),
    ):
        aobj=byname(south,SIDE+ag);bobj=byname(east,bg)
        ar,=[cuboids(aobj)[i] for i in selection(aobj,s)]
        br,=cuboids(bobj)
        def outside_corner(pts,face,is_east):
            bottom=[p for p in pts if p.z<=min(x.z for x in pts)+.001]
            outside_d=max(udz(p,face)[1] for p in bottom)
            choose=min if is_east else max
            return choose([p for p in bottom if udz(p,face)[1]>=outside_d-.001],
                          key=lambda p:udz(p,face)[0])
        ap=outside_corner(ar,s,False)
        bp=outside_corner(br,e,True)
        rail[k]=round((Vector(ap)-Vector(bp)).length*1000,2)
    assert all((z>100 if baseline else z<.2) for z in rail.values()),rail

    walk={}
    for label,u,d,height in (
      ("pavers",.4,1.01,.149),
      ("curb",e.w*.3,2.74,.237),
    ):
        mesh=byname(east,"教2东 · "+("窄灰铺砖步道" if label=="pavers" else "巷边矮石路缘"))
        pp,=cuboids(mesh)
        low=min(x.z for x in pp)
        hit,top,*_,obj,_=scene.ray_cast(dg,e.p(u,d,.30),Vector((0,0,-1)))
        assert hit and obj==mesh and abs(top.z-height)<.004,(top,obj.name)
        ground=-.020
        walk[label]={"finish_mm":round(top.z*1000,1),"air_gap_mm":max(0,round((low-ground)*1000,1))}
        assert walk[label]["air_gap_mm"]>100 if baseline else walk[label]["air_gap_mm"]==0
    ray=scene.ray_cast(dg,s.p(a+.25,1.55,2.24),-s.n,distance=1.6)
    assert ray[0] and ray[4].parent==owner
    prefix=SIDE+("玻璃门窗" if baseline else "红砖主体面")
    assert ray[4].name.startswith(prefix),ray[4].name
    fixed=scene.ray_cast(dg,s.p(b-p+.25,1.55,2.14),-s.n,distance=1.6)
    assert fixed[0] and fixed[4].name.startswith(SIDE+"玻璃门窗")
    angle=[]
    names=[]
    if baseline:
        assert TITLE not in bpy.data.collections
    else:
        c=bpy.data.collections[TITLE]
        assert all(o.parent==owner and o.type=="MESH" and not o.hide_render and not o.hide_viewport
                   and o.library is None and o.animation_data is None for o in c.objects)
        for i in (1,2):
            obj=byname(c,f"教2东角 · 外开窗扇{i} · 青灰")
            pts,=cuboids(obj)
            d=(pts[1]-pts[0]).normalized()
            from math import atan2,degrees
            angle.append(round(degrees(atan2(d.dot(s.n),d.dot(s.v))),2))
            assert abs(angle[-1]-(64,71)[i-1])<.1
            center=sum(pts,Vector())/8
            tree=BVHTree.FromPolygons(pts,[tuple(p.vertices) for p in obj.data.polygons])
            position=center+0.30*(s.n if d.dot(s.n)<.01 else s.v)
            point,*_=tree.ray_cast(position,(center-position).normalized())
            assert point is not None and udz(point,s)[1]>.76
            names.append(obj.name)
    return {"miter_corner_gap_mm":rail,"walk":walk,"open_sash_degrees":angle,
            "open_sash_glass":names,"blank_corner_ray":ray[4].name,"untouched_nearby_glass":fixed[4].name}

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    p=Path(args[0]).resolve();r=p.parents[2]
    sys.path[:0]=[str(r),str(r/"lod"),str(r/"lod/campus-finish")]
    with gzip.open(p,"rt") as f:d=json.load(f)
    print("TEACH2_CORNER_QA",json.dumps(study_teach2_corner(bpy.context.scene,d,"--baseline" in args),ensure_ascii=False))
