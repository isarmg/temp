"""Drive/walk separation and regression checks for the photographed frontage."""
import bmesh

from check_yaolan_west_square_link import combined,hit
import refine_qiuzhen_west_mouth as road
import refine_qiuzhen_b066_frontage as p


def verify_qiuzhen_b066_frontage(s):
    c=s.collection.children.get(p.COL)
    assert c and {o.name for o in c.objects}==p.NEW
    old,z=road.old_profile(s);step=p.limit_from_step(s)
    for n,limit in ((p.FILL,.55),(p.RAMP,.004)):
        bm=bmesh.new()
        try:
            bm.from_mesh(s.objects[n].data)
            assert all(e.is_manifold for e in bm.edges)
            assert bm.calc_volume(signed=True)>limit,(n,bm.calc_volume(signed=True))
        finally:bm.free()
    q=combined(s,lo=(141.90,260.45,-.13),hi=(151.31,267.2,.69))
    count=join=curb=pad=protected=0
    pavement={p.FILL,p.SKIN,p.RAMP,road.SOUTH}
    for x in (142.40,142.91,143.68,144.33,145.05,145.66,146.12,146.57,147.09,147.61,148.45,149.21,150.12,150.58):
        y0=p.backing_edge(step,x)
        y1,_,y2,_=p.foot_profile(old,z,x)
        for i in range(22):
            y=road.mix(y0+.011,y1-.011,(i+.3)/22)
            a,n,tag=hit(q,x,y,.128)
            assert a and .048<a.z<.102 and n.z>.94 and tag in pavement,(x,y,a,n,tag)
            count+=1
        for i in range(16):
            y=y1-.074+.01*i
            a,n,tag=hit(q,x,y,.170)
            assert a and .08<a.z<.105 and tag in pavement,(x,y,a,tag)
            join+=1
        for i in range(21):
            y=road.mix(y1+.09,y2-.012,(i+.3)/21)
            a,n,tag=hit(q,x,y,.160)
            assert a and a.z<.122 and tag==road.SOUTH,(x,y,a,tag)
            count+=1
    for i in range(98):
        x=road.mix(144.58,148.22,(i+.2)/98)
        a,b=road.bounds(x,old);h=road.h(x,z)
        for d in (.023,.043,.07,.115):
            q0,n,tag=hit(q,x,a-d,.170)
            assert q0 and h+.064<q0.z<h+.076 and tag==road.CURB_S,(x,d,q0,tag)
            curb+=1
        for d in (.021,.098,.31,.58,1.55):
            q0,n,tag=hit(q,x,a+d,.170)
            assert q0 and h-.006<q0.z<h+.006 and tag in (road.PAVING,road.PAINT),(x,d,q0,tag)
            protected+=1
    x0,x1,db,dt=p.ramp_spec(s,step)
    for i in range(19):
        x=road.mix(x0+.012,x1-.012,(i+.3)/19)
        y=road.wall_y(x)
        expect=(p.TREAD,p.RAMP,p.RAMP,p.RAMP,pavement)
        offsets=(db-.024,db+.008,(db+dt)*.5,dt-.009,dt+.009)
        h=[]
        for d,name in zip(offsets,expect):
            a,n,tag=hit(q,x,y+d,.160)
            accepted=name if isinstance(name,set)else{name}
            assert a and tag in accepted,(x,y+d,a,tag,accepted)
            h.append(a.z);pad+=1
        assert max(abs(h[0]-h[1]),abs(h[-1]-h[-2]))<.006,(x,h)
        assert h[1]>h[2]>h[3] and h[0]>.086,(x,h)
    for x in (141.99,150.85,151.15):
        for y in (260.99,261.13,261.33,262.57,264.71,265.62):
            q0,n,tag=hit(q,x,y,.44)
            assert tag not in p.NEW,(x,y,q0,tag)
            protected+=1
    result=dict(walking=count,old_sidewalk_join=join,continuous_curb=curb,door_pad=pad,
                protected_road_or_bounds=protected,editable_new=len(c.objects))
    print("QZ B066 FRONTAGE REOPEN",result,flush=True)
    return result


def old_topology(s):
    t=s.objects[road.SOUTH].data
    signature=(tuple(tuple(q.co) for q in t.vertices),
               tuple((tuple(q.vertices),q.material_index)for q in t.polygons))
    c=s.objects[road.CURB_S].data
    return signature,tuple(tuple(q.co)for q in c.vertices),tuple(tuple(q.vertices)for q in c.polygons)


def verify_precise_delta(after,before):
    via,cv,cf=after
    v0,c0,f0=before
    assert via[0][:len(v0[0])]==v0[0] and via[1][:len(v0[1])]==v0[1]
    assert cf==f0 and len(cv)==len(c0)
    raised=[]
    for i,(a,b) in enumerate(zip(cv,c0)):
        assert a[:2]==b[:2],(i,a,b)
        if a[2]!=b[2]:
            assert p.DIP[0]<a[0]<p.DIP[1] and 0<a[2]-b[2]<.075
            raised.append(i)
    assert 36<=len(raised)<=42
    print("FRONTAGE EXACT LOCAL GEOMETRY",len(v0[1]),"existing sidewalk faces kept,",
          len(via[1])-len(v0[1]),"tile faces added;",len(raised),"height-only curb vertices",flush=True)
