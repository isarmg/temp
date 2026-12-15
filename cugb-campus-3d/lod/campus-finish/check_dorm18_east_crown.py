"""Reopened Blender QA for B013 east façade eave balconies."""
from __future__ import annotations

import bpy

from check_dorm18_upper import tracing
from refine_dorm18_east_crown import LEVELS, SCOPE, grid
from refine_dorm18_eave import ROOF_Z, SWITCH, local, new_floor, set_enabled
from refine_dorm18_south import frame, root_of


def check_dorm18_east_crown(scene, full):
    view=scene.view_layers[0]
    view.update()
    root=root_of(scene)
    assert root[SWITCH] == 1
    col=bpy.data.collections[SCOPE]
    assert len(col.children) == len(LEVELS)
    obs=list(col.all_objects)
    assert len(obs) == 27 and all(o.parent==root and o.type=="MESH"
        and o.data.users==1 and o.library is None and o.data.library is None for o in obs)
    assert {o["东墙上排层序"] for o in obs} == set(LEVELS)
    try:
        set_enabled(scene,root,False)
        assert all(not o.evaluated_get(view.depsgraph).data.polygons for o in obs)
    finally:
        set_enabled(scene,root,True)
    assert all(o.evaluated_get(view.depsgraph).data.polygons for o in obs)
    _, fs=frame(full)
    f=fs[2]
    wd,cx=grid(f)
    def cast(q, x, a, b, c, d, label):
        n,p=q(f.p(x,a,b),f.p(x,c,d))
        assert n and label in n,(x,a,b,n,label)
        return local(f,p)
    lens = 0
    for k in LEVELS:
        z=new_floor(k)
        top=new_floor(k+1)
        rows=[o for o in obs if o["东墙上排层序"]==k]
        panes=tracing(scene,[o for o in rows if o.name.endswith("双扇玻璃")])
        whole=tracing(scene,rows)
        slab=tracing(scene,[o for o in rows if o.name.endswith("整块挑台楼板")])
        rail=next(o for o in rows if o.name.endswith("栏杆立条"))
        bottom=min((rail.matrix_world@v.co).z for v in rail.data.vertices)
        assert abs(bottom-z-.079)<.00009
        for x in cx:
            _,d,_=cast(panes,x+.27,.78,z+1.2,.12,z+1.2,"双扇玻璃")
            assert .189 < d < .191
            for y in (.08,.46,.89):
                _,_,zz=cast(slab,x,y,z+.11,y,z-.095,"整块挑台楼板")
                assert abs(zz-z-.0865)<.00009 and zz>bottom
                lens+=1
            # The recess is open between its screen and the back wall or
            # glazing; it is not a painted window or a solid infill block.
            n,p=whole(f.p(x+.271,.417,z+.271), f.p(x+.271,.79,z+.271))
            assert not n and p is None,(k,x,n)
            top_slabs=[o for o in obs if (o.name.endswith("整块挑台楼板") and
                o["东墙上排层序"]==k+1) or (k==15 and o.name.endswith("檐口实体顶板"))]
            roof=tracing(scene,top_slabs)
            label="檐口实体顶板" if k==15 else "整块挑台楼板"
            _,_,zz=cast(roof,x,.60,top-.32,.60,top+.10,label)
            assert abs(zz-top-(-.189 if k==15 else -.0865))<.00009
    assert len(cx)==5 and lens==30
    return {"editable_meshes":len(obs),"balcony_cells":2*len(cx),
            "slab_rays":lens,"recess_air_rays":2*len(cx),"eave_z":ROOF_Z}
