"""Side guard is open above, and seated into old floors at the side."""
from __future__ import annotations
import bpy

from check_dorm18_upper import tracing
from refine_dorm18_east_crown import grid
from refine_dorm18_eave import SWITCH, local, new_floor, set_enabled
from refine_dorm18_east_returns import (CUTTER, LEVELS, MODIFIER, PIER_X,
                                      SCOPE, first_pier)
from refine_dorm18_south import frame, root_of


def check_dorm18_east_returns(scene,full):
    view=scene.view_layers[0]
    view.update()
    root=root_of(scene)
    group=bpy.data.collections[SCOPE]
    objects=list(group.all_objects)
    assert len(objects)==3 and all(o.type=="MESH" and o.parent==root
                                    and o.library is None for o in objects)
    p=first_pier()
    cutter=bpy.data.objects[CUTTER]
    pmod=p.modifiers[MODIFIER]
    assert cutter.hide_render and cutter.hide_get(view_layer=view)
    assert pmod.type=="BOOLEAN" and pmod.object==cutter and pmod.operation=="DIFFERENCE"
    assert root[SWITCH]==1
    _,fs=frame(full)
    f=fs[2]
    ww,xx=grid(f)
    def cast(t,x0,d,z,x1):
        name,p=t(f.p(x0,d,z),f.p(x1,d,z))
        return name,None if p is None else local(f,p)
    old_raw=len(p.data.polygons)
    try:
        set_enabled(scene,root,False)
        assert all(not o.evaluated_get(view.depsgraph).data.polygons for o in objects)
        assert len(p.evaluated_get(view.depsgraph).data.polygons)==old_raw
    finally:
        set_enabled(scene,root,True)
    on=p.evaluated_get(view.depsgraph)
    assert len(on.data.polygons)>old_raw
    shell=tracing(scene,[p])
    rail=tracing(scene,[o for o in objects if o!=cutter])
    slab=tracing(scene,[o for o in bpy.data.collections["B013 · 东墙阳台"].objects
                         if o.name.split(".")[0].endswith("薄楼板")])
    x=PIER_X+.076
    clears=floor_hits=side_hits=anchors=0
    for k in LEVELS:
        z=new_floor(k)
        for d in (.185,.317,.441,.624,.803):
            for dz in (.42,1.25,2.7):
                name,loc=cast(shell,PIER_X-.27,d,z+dz,PIER_X+.33)
                assert not name and loc is None,(k,d,dz,name)
                clears+=1
            name,loc=cast(rail,PIER_X-.15,d,z+1.03,PIER_X+.34)
            assert "侧横栏" in name,(k,d,name)
            side_hits+=1
            name,p0=slab(f.p(x+.010,d,z+.20),f.p(x+.010,d,z-.08))
            assert "薄楼板" in name and abs(p0.z-z-.0865)<.00009,(k,d,name)
            floor_hits+=1
        for d in (.08,.64):
            name,loc=cast(shell,PIER_X-.27,d,z+.035,PIER_X+.33)
            assert name==p.name,(k,d,name)
            anchors+=1
    for k in (2,4,13):
        name,loc=cast(shell,PIER_X-.27,.67,new_floor(k)+1.25,PIER_X+.33)
        assert name==p.name,(k,name)
    return {"side_guard_floors":len(LEVELS),"editable_guard_objects":2,
        "open_side_probes":clears,"side_bar_probes":side_hits,
        "slab_contacts":floor_hits,"pier_anchors":anchors}
