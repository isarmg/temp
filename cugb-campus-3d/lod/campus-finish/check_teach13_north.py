"""Check reopened native components, flush contact, order and normal-view visibility."""
import bpy
from mathutils import Vector
from refine_teach13_north import MARK,WALL_NAME,axes


def check_teach13_north(scene,layers):
    pose=axes(); inv=pose.inverted()
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221"
    items=sorted((o for o in root.children if o.get(MARK)),key=lambda o:o[MARK])
    assert len(items)==11 and all(o.library is None for o in items)
    assert [o.type for o in items]==["MESH"]*3+["FONT"]*6+["MESH"]*2
    glyphs=items[3:9]
    assert "".join(o.data.body for o in glyphs)=="教13楼13"
    assert all(o.data.font.packed_file for o in glyphs)
    assert all(o.matrix_world.to_3x3().determinant()>0 for o in items)
    normals=[o.matrix_world.to_3x3().col[2].normalized() for o in items]
    assert all(n.y>.99 for n in normals)
    assert [round((inv@o.matrix_world.translation).x,3) for o in glyphs]==sorted(round((inv@o.matrix_world.translation).x,3) for o in glyphs)
    dg=bpy.context.evaluated_depsgraph_get(); n=normals[0]
    # Probe the underlying existing pier from inside the mounting bodies.
    for x,y in [(-.54,.13),(-.1,.17),(.17,.13),(.3,-.15),(.50,-.10),(-.32,-.16)]:
        h,loc,normal,i,o,m=scene.ray_cast(dg,pose@Vector((x,y,.002)),-n,distance=.012)
        assert h and o.name==WALL_NAME and abs((inv@loc).z)<.0012,(x,y,o.name if o else None)
    counts=[]
    for ob in (*glyphs,items[-2]):
        ev=ob.evaluated_get(dg); mesh=ev.to_mesh()
        try:
            vs=[ob.matrix_world@v.co for v in mesh.vertices]
            nfront=max((inv@v).z for v in vs)
            samples=[]
            front=[p for p in mesh.polygons if p.normal.z>.5 and (inv@(ob.matrix_world@p.center)).z>=nfront-.002]
            for p in sorted(front,key=lambda p:p.area,reverse=True)[:18]:
                center=ob.matrix_world@p.center
                h,loc,normal,i,o,m=scene.ray_cast(dg,center+n*1.2,-n,distance=1.24)
                if h and o==ob:samples.append(loc)
                if len(samples)>=5:break
            assert samples,(ob.name,len(vs))
            counts.append(len(samples))
        finally:ev.to_mesh_clear()
    return {"objects":len(items),"packed_lettering_runs":len(glyphs),
            "existing_pier_mount_rays":6,"frontal_ink_samples":counts}
