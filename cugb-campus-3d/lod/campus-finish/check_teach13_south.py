"""QA for the seven south-wall openings and preservation of other directions."""
import bpy
from mathutils import Vector
from refine_teach13_south import edge,MARK,VISIBLE,UNITS,X,Z,SCOPE,W


def check_teach13_south(scene,layers):
    e=edge(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    group=bpy.data.collections[SCOPE]
    assert all(o.parent==root and o.get(MARK) and o.type=="MESH" for o in group.objects)
    deps=bpy.context.evaluated_depsgraph_get()
    outward=Vector((e.nx,e.ny,0))
    def hit(x,d,z,norm=-outward,dist=1.4):
        h,loc,_,_,o,_=scene.ray_cast(deps,Vector(e.p(x,d,z)),norm,distance=dist)
        return o if h else None
    for row,col in VISIBLE:
        x,z=X[col],Z[row]
        k=f"南墙 {row+1}-{col+1} · "
        for dx in (-.96,-.28,.28,.96):
            for dz in (-.46,.72):
                assert hit(x+dx,1,z+dz).name.startswith(k+"蓝灰玻璃"),(row,col,dx,dz,hit(x+dx,1,z+dz))
        for dx in (-.69,0,.69):
            assert hit(x+dx,1,z-.36).name.startswith(k+"铝竖梃")
        assert hit(x+1.25,1,z).name.startswith(k+"石边")
        assert hit(x,1,z-1.013).name.startswith(k+"细滴水窗台")
        assert hit(x+W/2+.18,.3,z,dist=.32)==root,(x,z,"body face beside recess")
    for row,col in UNITS:
        assert hit(X[col]+(.33 if col==0 else .20),1,Z[row]-1.26).name.startswith(f"南墙 {row+1}-{col+1} · 空调外机")
    for x,z in ((23,28.65),(29,25.44),(8.75,22.23),(5.55,16),(33,20.65)):
        assert hit(x,1,z) == root,(x,z,"unverified south preserved")
    return {"glazing_rays":8*len(VISIBLE),"frame_and_sill_rays":5*len(VISIBLE),
            "backing_rays":len(VISIBLE),"unit_rays":len(UNITS),"rough_area_unchanged_probes":5,
            "editable_meshes":len(group.objects)}
