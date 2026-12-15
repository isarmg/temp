"""Validate every leaf, sidelight, two transom rows, and canopy/threshold invariants."""
import bpy
from mathutils import Vector
from refine_teach13_entry_steps import NORTH,find,placements
from refine_teach13_north_glazing import CENTERS,WIDTHS,DOOR_RAIL,TRANSOM_RAIL,HEAD,SURROUND,MARK,GLASS,FRAME


def check_teach13_north_glazing(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221" and root.get(MARK)
    glass=find(root,GLASS);frame=find(root,FRAME)
    assert all(o.parent==root and o.get(MARK) and o.type=="MESH" and o.library is None for o in (glass,frame))
    _,edge,_=placements(layers)[0]
    z0=NORTH.top
    # The previous stair component, sign and original canopy remain invariant.
    canopy=find(root,"北面：照片见深色连续悬挑雨棚")
    cp=[canopy.matrix_world@v.co for v in canopy.data.vertices]
    assert abs(min(v.z for v in cp)-4.03)<.0002
    assert abs(max(v.z for v in cp)-4.47)<.0002
    count=0
    for ob in (glass,frame):
        points=[ob.matrix_world@v.co for v in ob.data.vertices]
        bounds=[(p.x-edge.ax)*edge.x+(p.y-edge.ay)*edge.y for p in points]
        assert min(bounds)>=SURROUND[0]-.001 and max(bounds)<=SURROUND[1]+.001
        assert abs(min(p.z for p in points)-z0)<.0002
        assert abs(max(p.z for p in points)-HEAD)<.0002
        count+=len(ob.data.polygons)
    assert count>600
    dg=bpy.context.evaluated_depsgraph_get()
    stats={}
    def material(section,u,z,owner,prefix):
        camera=Vector(edge.p(u,.9,z))
        h,loc,normal,i,o,m=scene.ray_cast(dg,camera,Vector((-edge.nx,-edge.ny,0)),distance=.83)
        assert h and o==owner,(section,u,z,o.name if o else None)
        mat=owner.data.materials[owner.data.polygons[i].material_index].name
        assert prefix in mat,(section,u,z,mat)
        assert normal.dot(Vector((edge.nx,edge.ny,0)))>.95,(section,u,z,normal)
        stats[section]=stats.get(section,0)+1
    for c,w in zip(CENTERS,WIDTHS):
        a,b=c-w/2,c+w/2
        p=a+w*.167;q=b-w*.167
        for l,r in ((a,p),(p,c),(c,q),(q,b)):
            material("lower_glass",(l+r)/2,z0+.27,glass,"分格玻璃")
        for top in ((DOOR_RAIL+TRANSOM_RAIL)*.5,(TRANSOM_RAIL+HEAD)*.5):
            for l,r in ((a,p),(p,q),(q,b)):
                material("upper_transoms",(l+r)/2,top,glass,"分格玻璃")
        for v in (DOOR_RAIL,TRANSOM_RAIL):
            material("silver_crossrails",c+.38,v,frame,"实景银灰")
        material("metal_stile",c,z0+.28,frame,"实景银灰")
    for i in range(len(CENTERS)-1):
        a=CENTERS[i]+WIDTHS[i]/2
        b=CENTERS[i+1]-WIDTHS[i+1]/2
        material("dark_separating_piers",(a+b)/2,z0+.61,glass,"柱间深灰")
    return {"door_banks":len(CENTERS),"separately_divided_leaves":len(CENTERS)*2,
            "native_objects":2,"north_threshold_origin_m":z0,"old_glass_head_m":HEAD,"tested_materials":stats}
