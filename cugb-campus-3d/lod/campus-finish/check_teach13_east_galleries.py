"""Check every east tier/an edited native collection and old teaching entrance QA."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach13_east_galleries import MARK,SCOPE,LEVELS,DEPTH,SKIRT,SLAB,TOP_RAIL,LIGHTS,walks


def mesh_tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [tuple(p.vertices) for p in o.data.polygons])


def check_teach13_east_galleries(scene,layers):
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B011"]
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]==row["key"]=="w244249221" and root.get(MARK)
    grp=bpy.data.collections[SCOPE]
    assert len(grp.objects)==48 and all(o.type=="MESH" and o.parent==root and o.get(MARK) and
                                      o.library is None and not o.hide_render for o in grp.objects)
    e,l,u=walks(layers)
    assert e.nx>.99
    assert LEVELS[0]-SLAB>4.665+.12
    assert LEVELS[-1]+TOP_RAIL<row["height"]-3
    bvhs={o.name:mesh_tree(o) for o in grp.objects}
    dg=bpy.context.evaluated_depsgraph_get()
    down=Vector((0,0,-1));up=-down;n=Vector((e.nx,e.ny,0))
    data={"anchored_slab_rays":0,"face_rays":0,"baluster_foot_points":0,
          "recessed_circular_lights":0,"east_edge_vertices":len(row["polygon"][0])}
    for i,z in enumerate(LEVELS,1):
        k=f"东廊 {i:02d}"
        slab=grp.objects[k+" · 连续挑板"]
        sx=[slab.matrix_world@v.co for v in slab.data.vertices]
        depths=[(q.x-e.ax)*e.nx+(q.y-e.ay)*e.ny for q in sx]
        assert abs(min(depths)+.132)<.0001 and abs(max(depths)-(DEPTH-.035))<.0001
        coords=[(q.x-e.ax)*e.x+(q.y-e.ay)*e.y for q in sx]
        assert abs(min(coords)-l)<.0001 and abs(max(coords)-u)<.0001
        for t in (.15,.50,.85):
            x=l+(u-l)*t
            for d in (-.071,.33,1.51):
                q,n0,*_=bvhs[slab.name].ray_cast(Vector(e.p(x,d,z+.18)),down)
                assert q and n0.z>.99 and abs(q.z-z)<.00012
                data["anchored_slab_rays"]+=1
            h,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,DEPTH+.33,z+.135)),-n,distance=.41)
            assert h and o.name==k+" · 外沿厚方砖裙" and n0.dot(n)>.98
            assert abs((p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny-DEPTH)<.00014
            data["face_rays"]+=1
        rr=grp.objects[k+" · 护栏和竖梃"]
        mm=rr.matrix_world
        vp=[mm@v.co for v in rr.data.vertices]
        under=z+SKIRT-.012;top=z+TOP_RAIL
        assert abs(min(v.z for v in vp)-under)<.00011
        assert abs(max(v.z for v in vp)-top)<.00011
        assert len([v for v in vp if abs(v.z-under)<.00010])>820
        # At four real forward bars, the cheek under their feet is continuous and intersects the feet.
        us0=l+.066;us1=u-.066
        count=round((us1-us0)/.128)
        for j in (0,39,104,count):
            x=us0+(us1-us0)*j/count
            where=Vector(e.p(x,DEPTH-.075,under))
            assert sum(1 for v in vp if abs(v.z-under)<.00013 and (v-where).length<.03)>=4
            qq,nn,*_=bvhs[k+" · 外沿厚方砖裙"].ray_cast(where+Vector((0,0,.051)),down)
            assert qq and abs(qq.z-(under+.012))<.00016 and nn.z>.98
            data["baluster_foot_points"]+=1
        for frac in LIGHTS:
            x=l+(u-l)*frac
            h,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,1.32,z-SLAB-.069)),up,distance=.40)
            assert h and o.name==k+" · 圆灯罩" and abs(p.z-(z-SLAB-.028))<.00011,(k,frac,o.name if o else None,p.z)
            data["recessed_circular_lights"]+=1
    data["first_deck_m"]=LEVELS[0];data["highest_deck_m"]=LEVELS[-1]
    data["editable_meshes"]=len(grp.objects);data["tiers"]=len(LEVELS)
    return data
