"""Re-open independently and confirm stairs, door fit, support and the unchanged west entry."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach13_entry_steps import MARK,BOTTOM,placements,find,feet


def mesh_tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [list(p.vertices) for p in o.data.polygons])


def check_teach13_entry_steps(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221" and root.get(MARK)
    down=Vector((0,0,-1));up=Vector((0,0,1))
    dg=bpy.context.evaluated_depsgraph_get()
    audit={}
    for p,e,u in placements(layers):
        body=find(root,p.tag+" · 台阶")
        tread=find(root,p.tag+" · 踏沿")
        apron=find(root,p.apron)
        rail=find(root,p.rail) if p.rail else tread
        floor=mesh_tree(body)
        cheek=mesh_tree(tread)
        outer=mesh_tree(apron)
        rails=mesh_tree(rail)
        samples=[]
        for k in range(1,p.count+1):
            d=p.leading(k)-(p.going*.45 if k<p.count else p.landing*.42)
            for x in (u-p.width*.36,u,u+p.width*.36):
                q,n,*_=floor.ray_cast(Vector(e.p(x,d,4)),down)
                assert q and n.z>.99 and abs(q.z-p.top_at(k))<.00013,(p.tag,k,q,n)
                under,*_=floor.ray_cast(Vector(e.p(x,d,BOTTOM-.1)),up)
                assert under and abs(under.z-BOTTOM)<.00012
            samples.append(round(q.z,4))
        columns=0
        overlap=0
        for x in (u-p.width/2+p.hand_inset,u+p.width/2-p.hand_inset):
            for i,(d,z) in enumerate(feet(p)):
                levels=[]
                for bvh in (floor,cheek,outer):
                    q,*_=bvh.ray_cast(Vector(e.p(x,d,z+.0048)),down,.017)
                    if q is not None:levels.append(q.z)
                assert levels and -.0002<max(levels)-z<.0024,(p.tag,x,d,z,levels)
                # Ten support vertices are native, not an image; bottom penetrates making no air gap.
                vertices=[(rail.matrix_world@v.co) for v in rail.data.vertices]
                expected=Vector(e.p(x,d,z-.006))
                atfoot=[q for q in vertices if abs(q.z-expected.z)<.00008 and (q-expected).length<.018]
                assert len(atfoot)==10,(p.tag,x,d,z,len(atfoot))
                assert .0057<max(levels)-min(q.z for q in atfoot)<.0084
                columns+=1
        for subname in (p.glass,p.jamb):
            o=find(root,subname)
            lo=min((o.matrix_world@v.co).z for v in o.data.vertices)
            assert abs(lo-p.top)<.00011,(p.tag,subname,lo,p.top)
            overlap+=1
        # Aperture is visibly above its new landing, check centre pane with a horizontal ray.
        origin=Vector(e.p(u+.35,1.65,p.top+.53))
        h,q,n,i,o,m=scene.ray_cast(dg,origin,Vector((-e.nx,-e.ny,0)),distance=1.69)
        assert h and o.name==p.glass,(p.tag,o.name if o else None)
        ap=mesh_tree(apron);q,n,*_=ap.ray_cast(Vector(e.p(u,p.nose+.16,p.base+.45)),down)
        assert q and abs(q.z-p.base)<.00011
        q,n,*_=ap.ray_cast(Vector(e.p(u,p.nose+.16,BOTTOM-.1)),up)
        assert q and abs(q.z-BOTTOM)<.00013
        assert all(o.get(MARK) for o in (body,tread,rail))
        audit[p.tag]={"risers":len(samples),"height_above_approach_m":round(p.top-p.base,3),
                      "top_m":round(p.top,4),"each_tread_support_rays":len(samples)*3,
                      "each_tread_underside_rays":len(samples)*3,"supported_rail_posts":columns,
                      "door_bottom_alignments":overlap}
    from check_teaching13_west import check_teaching13_west
    audit["west_unchanged"]=check_teaching13_west(scene,layers)
    return audit
