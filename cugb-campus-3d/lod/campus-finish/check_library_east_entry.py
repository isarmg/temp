"""Test the saved B016 first-storey recess, connected canopy and unchanged vicinity."""
import json
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east import OLD, frame
from refine_library_east_entry import (COL, PREFIX, CUT, CUTTER, MASK, BACK, HOOD,
                                       entry_removes)


def check_library_east_entry(scene):
    root,u,v,x,_=frame(scene)
    col=bpy.data.collections[COL]
    assert col["批次"]=="B016-E-ENTRY-1" and len(col.objects)==15
    cutter=col.objects[CUTTER]
    assert root.modifiers[CUT].object==cutter and cutter.hide_render and cutter.hide_get()
    volume=[]
    for ob in col.objects:
        assert ob.parent==root and ob.type=="MESH" and len(ob.data.materials)==1
        assert ob.name.startswith(PREFIX)
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            vol=bm.calc_volume(signed=True)
            assert vol>0,ob.name
            volume.append(vol)
        finally:
            bm.free()
    deltas=[]
    for label in OLD:
        ob=scene.objects["B016 · "+label]
        group=ob.vertex_groups.get(MASK)
        m=ob.modifiers.get(MASK)
        hidden=0
        for k in range(0,len(ob.data.vertices),8):
            pts=ob.data.vertices[k:k+8]
            mid=sum((ob.matrix_local @ p.co for p in pts), Vector()) / 8
            removed=entry_removes(mid,u,v,x)
            if group:
                assert m and m.show_render and m.show_viewport
                for p in pts:
                    assert any(g.group==group.index and g.weight>.5 for g in p.groups) != removed
            else:
                assert not removed
            hidden+=int(removed)
        deltas.append(hidden)
    assert deltas==[2,0,1,1,2,2]
    dg=bpy.context.evaluated_depsgraph_get()
    samples={}
    def ray(d,n,z,direction,expected,depth=None):
        q=root.matrix_world@(u*(x+d)+v*n+Vector((0,0,z)))
        hit,p,_,_,ob,_=scene.ray_cast(dg,q,direction,distance=5.0)
        assert hit and expected in ob.name,(d,n,z,expected,ob and ob.name,p)
        p=root.matrix_world.inverted()@p
        if depth is not None:
            assert abs(p.dot(u)-x-depth)<.014,(expected,depth,p.dot(u)-x)
        samples[expected]=samples.get(expected,0)+1
        return p
    for n in (.90,2.29,3.69):
        for z in (.58,1.38,2.50):
            ray(2,n,z,-u,PREFIX+"退后玻璃面",BACK+.05)
    for n in (.78,2.22,3.57):
        for d in (-.36,.38,.84):
            ray(d,n,3.35,Vector((0,0,-1)),PREFIX+"雨棚薄玻璃",d)
    for n in (.58,3.91):
        for z in (3.36,3.68,4.00,4.24):
            ray(2,n,z,-u,PREFIX+"斜拉撑")
        ray(2,n,4.43,-u,PREFIX+"上端安装座")
        ray(2,n,HOOD+.029,-u,PREFIX+"下端安装座")
    for n in (1.,2.,4.):
        p=ray(.25,n,.78,Vector((0,0,-1)),PREFIX+"入口浅石门槛")
        assert abs(p.z-.129)<.003
    for n in (4.8,5.52,6.25):
        ray(2,n,1.35,-u,PREFIX+"深灰石基座",BACK+.085)
    for n in (7.3,11.1,14.7):
        ray(1.5,n,1.42,-u,root.name,-.006)
    ray(2,-.62,1.55,-u,"B016东 · 蓝绿玻璃转角")
    for n in (1.89,5.60):
        ray(1.5,n,5.2,-u,"B016 · 侧墙蓝灰窗")
    return {"objects":len(col.objects)-1,"hidden_schematic_boxes":sum(deltas),"rays":samples,
            "total_rays":sum(samples.values())}


if __name__=="__main__":
    print("PASS B016-E-ENTRY",json.dumps(check_library_east_entry(bpy.context.scene),ensure_ascii=False))
