"""Reopen check for three ordinary balcony cells immediately above B013 porch."""
from __future__ import annotations

import bpy

from check_dorm18_upper import tracing
from refine_dorm18_canopy_row import (COLUMNS,GROUP,LEVEL,MODIFIER,SCOPE,
                                    group_vertices,old_rails)
from refine_dorm18_eave import SHAPE, SWITCH, set_enabled
from refine_dorm18_south import frame, root_of
from refine_dorm18_upper import bay, floor, stems


def check_dorm18_canopy_row(scene,full):
    view=scene.view_layers[0]
    view.update()
    root=root_of(scene)
    assert root[SWITCH]==1
    f,_=frame(full)
    col=bpy.data.collections[SCOPE]
    o,=col.objects
    assert o.type=="MESH" and o.data.users==1 and o.parent==root
    assert o["原层板序"]==LEVEL and tuple(o["跨号0基准"])==COLUMNS
    assert len(o.data.materials)==2 and len(o.data.shape_keys.key_blocks)==2
    for obj,idx in old_rails(root,f).items():
        m=obj.modifiers[MODIFIER]
        assert m.vertex_group==GROUP and m.type=="MASK" and m.invert_vertex_group
        assert m.show_render and m.show_viewport and group_vertices(obj,GROUP)==idx
    original=bpy.data.collections["B013 · 南墙阳台"]
    slab,=[x for x in original.objects if x.name.endswith("· 薄楼板")]
    pier,=[x for x in original.objects if x.name.endswith("· 浅色连续立柱")]
    checks={"cells":len(COLUMNS),"height_states":0,"seated_rods":0,"clear_apertures":0,"pier_joints":0}
    try:
        for on in (False,True):
            set_enabled(scene,root,on)
            checks["height_states"]+=1
            from refine_dorm18_eave import new_floor
            z1=new_floor(LEVEL+1) if on else floor(LEVEL+1)
            z0=floor(LEVEL)
            t=tracing(scene,[o]); ts=tracing(scene,[slab]); tp=tracing(scene,[pier])
            assert abs(o.data.shape_keys.key_blocks[SHAPE].value-float(on))<1e-6
            for j in COLUMNS:
                lo,hi=bay(f,j)
                positions=stems(f,j)
                for x in positions[1::5]:
                    s,p=t(f.p(x,.91,z0+1.6),f.p(x,.80,z0+1.6))
                    assert s==o.name and p is not None
                    s,q=ts(f.p(x,.851,z1-.153),f.p(x,.851,z1+.076))
                    assert s==slab.name and abs(q.z-z1+.0865)<.0001
                    s,p=t(f.p(x,.851,z1+.009),f.p(x,.851,z1-.20))
                    assert s==o.name and abs(z1-.080-p.z)<.00010 and q.z < z1-.080,(on,j,s,p,q)
                    checks["seated_rods"]+=1
                for a,b in zip(positions[1::5],positions[2::5]):
                    q=(a+b)/2
                    n,p=t(f.p(q,1.01,z0+1.6),f.p(q,.79,z0+1.6))
                    assert not n and p is None,(on,j,n)
                    checks["clear_apertures"]+=1
                for x in (lo+.112,hi-.112):
                    for d1,d2,g in ((1.19,.81,tp),(.93,.81,t)):
                        n,p=g(f.p(x,d1,z0+.593),f.p(x,d2,z0+.593))
                        assert n,(on,j,x,n)
                    checks["pier_joints"]+=1
    finally:
        set_enabled(scene,root,True)
    return checks
