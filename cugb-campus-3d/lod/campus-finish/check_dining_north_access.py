"""Acceptance probes for the editable dining approach in the saved campus."""
from array import array
from hashlib import sha256
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import refine_dining_north_access as p


def scan(s,omit=()):
    by_mesh={}; out={}
    for o in s.objects:
        if o.name in omit:continue
        d=None
        if o.type=="MESH":
            k=o.data.as_pointer()
            if k not in by_mesh:
                h=sha256(); m=o.data
                for seq,attr,dtype,n in ((m.vertices,"co","f",3),(m.edges,"vertices","i",2),
                                        (m.loops,"vertex_index","i",1),(m.polygons,"loop_total","i",1),
                                        (m.polygons,"material_index","i",1)):
                    a=array(dtype,[0])*(len(seq)*n);seq.foreach_get(attr,a)
                    h.update(len(seq).to_bytes(8,"little"));h.update(a)
                h.update(repr(tuple(m.name if m is not None else None for m in m.materials)).encode())
                by_mesh[k]=h.hexdigest()
            d=by_mesh[k]
        out[o.name]=(o.type,d,tuple(tuple(row)for row in o.matrix_world),
            tuple(sorted(x.name for x in o.users_collection)),o.hide_render,o.hide_viewport,
            o.parent.name if o.parent else None,
            tuple((m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers))
    return out,tuple(sorted((s0.name,len(s0.objects))for s0 in bpy.data.scenes if s0!=s))


def _local_surface(s,dg,omit=()):
    lo=(p.A-1.2,220.4,-.09);hi=(p.B+1.2,250.,2.24)
    vs=[];fs=[];tags=[]
    def off(points):
        return any(max(v[i]for v in points)<lo[i] or min(v[i]for v in points)>hi[i] for i in range(3))
    for obj in s.objects:
        if obj.name in omit:continue
        if obj.type!="MESH" or obj.hide_render or not obj.visible_get():continue
        if off([obj.matrix_world@Vector(v) for v in obj.bound_box]):continue
        o=obj.evaluated_get(dg);m=o.data;vertices=[o.matrix_world@v.co for v in m.vertices]
        index={}
        for f in m.polygons:
            if off([vertices[i]for i in f.vertices]):continue
            face=[]
            for j in f.vertices:
                if j not in index:index[j]=len(vs);vs.append(vertices[j])
                face.append(index[j])
            fs.append(face);tags.append(obj.name)
    return BVHTree.FromPolygons(vs,fs),tags


def verify_dining_north_access(s):
    col=s.collection.children.get(p.COL)
    assert col and {o.name for o in col.objects}==p.NEW
    r=p.sections(s.objects[p.OLD]);deps=bpy.context.evaluated_depsgraph_get()
    road_new={p.ROAD,p.BRICK,p.STONE}
    path_new={p.LANDING,p.STONE}
    for name in (p.ROAD,p.LANDING):
        bm=bmesh.new()
        try:
            bm.from_mesh(s.objects[name].data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.01,(name,bm.calc_volume(signed=True))
        finally:bm.free()
    assert len(s.objects[p.STONE].data.polygons)>950 and len(s.objects[p.BRICK].data.polygons)>150

    local,tags=_local_surface(s,deps)
    clean=None
    covered=0
    # The photo-proven north corner balls are above otherwise continuous
    # paving. Only the pavement-volume/elevation probe may look below a
    # positively identified ball, never the walk or head-clearance probe.
    try:
        import refine_dining_west_bollards as balls
        ball_positions={balls.P+n:(x,y,r) for n,x,y,r,h in balls.LAYOUT
                        if n.startswith("北侧")}
    except ImportError:
        ball_positions={}

    def hit(x,y,height=1.20):
        q,n,i,_=local.ray_cast(Vector((x,y,height)),Vector((0,0,-1)),height+.082)
        return q,n,tags[i] if i is not None else None

    def paved_hit(x,y):
        nonlocal clean,covered
        q,n,o=hit(x,y)
        if o in ball_positions:
            from math import hypot
            a,b,r=ball_positions[o]
            ob=s.objects[o]
            assert ob.get("依据")==balls.SRC and hypot(x-a,y-b)<=r*1.035+.001 and q.z>.064
            if clean is None:
                # Validate all physical stone entities before excluding
                # their exact names from the second, ground-only BVH.
                balls.check(s)
                clean=_local_surface(s,deps,ball_positions)
            bv,bt=clean
            q,n,i,_=bv.ray_cast(Vector((x,y,1.20)),Vector((0,0,-1)),1.282)
            o=bt[i] if i is not None else None
            covered+=1
        return q,n,o

    volume_count=joins=width_count=walk_count=opening_count=keep=0
    for i in range(173):
        x=p.mix(p.A,p.B,(i+.5)/173)
        a,b,z=p.at(r,x)
        if -95.50<x<-26.0:
            assert 8.95 < b-a < 11.75,(x,b-a)
            width_count+=1
        for t in (.02,.052,.11,.20,.32,.42,.5,.61,.72,.82,.91,.962,.984):
            y=p.mix(a,b,t)
            q,n,o=paved_hit(x,y)
            assert o in road_new and abs(q.z-z)<.0011 and n.z>.98,(x,y,q,o)
            volume_count+=1
        if i%6==0 and -95.8<x<-26.1:
            for t in (.17,.50,.84):
                y=p.mix(a,b,t)
                q,n,o=hit(x,y,height=2.15)
                assert o in road_new and abs(q.z-z)<.0011,(x,y,q,o)
                if i%30==0 and t in (.17,.84):
                    ok,loc,nm,_,actual,_=s.ray_cast(deps,(x,y,2.15),(0,0,-1),distance=2.24)
                    assert ok and abs(loc.z-z)<.0011 and actual.name in road_new,(x,y,loc,actual)
                walk_count+=1

    for x0,sgn in ((p.A,1),(p.B,-1)):
        a,b,_=p.old_section(s.objects[p.OLD],x0)
        for frac in (.08,.25,.50,.76,.92):
            zz=[]
            for k in range(-7,8):
                x=x0+sgn*(k+.35)*.028
                q,n,o=paved_hit(x,p.mix(a,b,frac))
                assert o in road_new|{p.OLD} and .050<q.z<.062,(x,frac,q,o)
                zz.append(q.z)
            assert max(abs(a-b)for a,b in zip(zz,zz[1:]))<.003
            joins+=len(zz)

    for i in range(46):
        u=(i+.5)/46
        x,y,_=p.landing_pos(r,u,0.)
        q,n,o=hit(x,y-.013,height=.19)
        assert o in (p.TREAD,p.STAIRS) and abs(q.z-.140)<.001,(u,q,o)
        opening_count+=1
        zz=[]
        for t in (.012,.05,.10,.175,.26,.38,.50,.63,.78,.89,.94,.975,1.):
            x,y,z=p.landing_pos(r,u,t)
            q,n,o=hit(x,y)
            assert o in path_new|road_new and abs(q.z-z)<.0035 and n.z>.96,(x,y,t,q,o)
            zz.append(q.z)
            opening_count+=1
        assert max(abs(a-b)for a,b in zip(zz,zz[1:]))<.014

    for x in (-75.2,-66.2,-58.2,-47.7,-40.2,-31.2,-22.4):
        a,b,z=p.at(r,x)
        for y in (b+.24,b+.41,244.1,245.05,246.4,249.15):
            q,n,o=hit(x,y,height=.42)
            assert o not in p.NEW,(x,y,q,o)
            keep+=1
    for x0 in (p.A-.7,p.B+.7):
        for y in (227.7,231.8,234.8,236.9,239.5,242.2,245.3):
            q,n,o=hit(x0,y)
            assert o not in p.NEW,(x0,y,q,o)
            keep+=1

    path=dict(photo_ball_ground_probes=covered,paving=volume_count,width_sections=width_count,head_clearance=walk_count,
              old_joins=joins,entrance_and_first_tread=opening_count,controls=keep,
              editable_meshes=len(col.objects),corridor_length_m=round(p.B-p.A,2))
    print("NORTH DINING ACCESS REOPEN",path,flush=True)
    return path
