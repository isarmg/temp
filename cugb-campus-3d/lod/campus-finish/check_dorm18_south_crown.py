"""Verify the separated south crown and open roof frame in the Blender scene."""
from __future__ import annotations

import bpy
from check_dorm18_upper import tracing
from refine_dorm18_eave import ROOF_Z, SWITCH, local, new_floor, set_enabled
from refine_dorm18_south import frame, root_of
from refine_dorm18_south_crown import (ROOF_FRAME_H, SCOPE, south_grid)


def check_dorm18_south_crown(scene, full):
    view=scene.view_layers[0]
    view.update()
    root=root_of(scene)
    assert root[SWITCH]==1
    assert len(bpy.data.collections[SCOPE].children)==3
    new=list(bpy.data.collections[SCOPE].all_objects)
    assert len(new)==37 and all(x.type=="MESH" and x.parent==root and x.data.users==1
                                and x.library is None for x in new)
    try:
        set_enabled(scene,root,False)
        assert all(not o.evaluated_get(view.depsgraph).data.polygons for o in new)
    finally:
        set_enabled(scene,root,True)
    assert all(o.evaluated_get(view.depsgraph).data.polygons for o in new)
    f,fs=frame(full)
    width,cx=south_grid(f)
    pts=0
    for k in (14,15):
        z=new_floor(k)
        rows=[x for x in new if x.get("南墙上排层序")==k]
        t=tracing(scene,rows)
        panes=tracing(scene,[o for o in rows if o.name.endswith("双扇玻璃")])
        for x in cx:
            for d in (.05,.44,.92):
                name,p=t(f.p(x-.234,d,z+.115),f.p(x-.234,d,z-.02))
                assert "挑台楼板" in name and abs(p.z-z-.0865)<.00009,(k,x,d,name)
                pts+=1
            name,p=panes(f.p(x+.41,.79,z+1.3),f.p(x+.41,.10,z+1.3))
            assert "双扇玻璃" in name,(k,x,name)
            name,p=t(f.p(x+.27,.38,z+.30),f.p(x+.27,.79,z+.30))
            assert not name and p is None,(k,x,name)
    structure=[x for x in new if x.get("建模依据")]
    assert len(structure)==10
    t=tracing(scene,structure)
    openings=joins=0
    for edge,side,ax in (("东",fs[2],(2.6,6.41,9.25,13.11,17.00,20.75)),
                         ("南",f,(f.w-6.,f.w-2.05))):
        for x in ax:
            for z in (ROOF_Z+.81,ROOF_Z+1.13):
                name,p=t(side.p(x,.21,z),side.p(x,-.52,z))
                assert not name and p is None,(edge,x,z,name)
                openings+=1
            for z,tok in ((ROOF_Z+.115,"底坎"),(ROOF_Z+1.36,"顶梁")):
                name,p=t(side.p(x,.21,z),side.p(x,-.52,z))
                assert tok in name,(edge,x,z,name)
                assert (p-side.a).dot(side.n) < .043
                joins+=1
    # Existing roof remains the sole primary plane, while the new frame
    # roots into (rather than replacing or raising) the original eave.
    h=tracing(scene,[root])
    for side,x in ((fs[2],9.25),(f,f.w-5.5)):
        name,p=h(side.p(x,-.14,ROOF_Z+1.56),side.p(x,-.14,ROOF_Z-.05))
        assert name==root.name and abs(p.z-ROOF_Z)<.00008,(name,p)
    return {"editable_meshes":len(new),"south_balcony_cells":2*len(cx),
        "slab_rays":pts,"open_frame_rays":openings,"frame_contact_rays":joins,
        "roof_height_visual_estimate_m":ROOF_FRAME_H}
