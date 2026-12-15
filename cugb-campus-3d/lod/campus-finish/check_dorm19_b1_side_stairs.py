"""Blender re-open tests for two real L configurations; no hidden stairs accepted."""
from __future__ import annotations

import bpy,bmesh
from math import cos,pi,sin,hypot,ceil
from mathutils import Vector
from refine_dorm19_b1_side_stairs import (
    BLADE,CUT,GRADE,GROUND,LOW,PLANS,SCOPE,TAG,approach,frame,grade_surfaces,ortho,root_of,route,translate,
)
from check_dorm19_south_entry import check_dorm19_south_entry,eq,trace

def _land_origin(rectangle):
    a,b,c,d=rectangle
    return ((a+b)/2,(c+d)/2)

def _area(scene,f):
    def active(l):
        if l.exclude or l.collection.hide_render:return
        yield l.collection
        for k in l.children:yield from active(k)
    visible=set(active(scene.view_layers[0].layer_collection))
    for o in scene.objects:
        if o.type!="MESH" or o.hide_render or o.hide_viewport or not any(q in visible for q in o.users_collection):continue
        us,ds,hs=zip(*(f.local(o.matrix_world@Vector(q)) for q in o.bound_box)) if hasattr(f,"local") else ((),(),())
        if min(us)<18.84 and max(us)>-18.84 and min(ds)<6.24 and max(ds)>-.237 and min(hs)<4.13 and max(hs)>-2.43:
            yield o

# A model walking-envelope test, not a statement of regulatory clearance.
# Shoulder diameter 0.54 m, head height 1.81 m; the foot and head have
# smaller envelopes.  Nine points per ring and both vertical and moving
# segments are checked, not only a line at the eye position.
BODY=((.048,.065),(.172,.112),(.344,.146),(.564,.171),(.741,.224),
      (.884,.270),(1.034,.270),(1.246,.270),(1.469,.263),(1.646,.162),(1.812,.103))
ANGLES=tuple((cos(2*pi*i/12),sin(2*pi*i/12)) for i in range(12))

def _walk_to_first(p,f,world):
    way=approach(p)
    root=TAG+p.label+" · ";first=root+"竖向首跑 · "
    spans=route(p)[3]
    a,b,d,steps,zz=spans[0]
    y0=p.start[1];q=(p.start[0],y0+(b[1]-a[1])*.64/steps)
    way=(*way,q)
    body=0;ground=0;level_decisions=0;rise_steps=0;seen_head=False
    last_pose=None;last_level=None;last_center=None
    for u,w in zip(way,way[1:]):
        N=max(1,ceil(hypot(w[0]-u[0],w[1]-u[1])/.070))
        for j in range(0,N+1):
            if last_center is not None and j==0:continue
            t=j/N; x=u[0]+(w[0]-u[0])*t;y=u[1]+(w[1]-u[1])*t
            label,contact=world(f.p(x,y,.110),f.p(x,y,-.444))
            assert label and contact is not None,(p.label,x,y,"missing route support")
            if y>=y0 and abs(x-p.start[0])<.079:
                assert label==first+"防滑踏面" and abs(contact.z-(GRADE-p.rise))<.00012,(p.label,x,y,label,contact)
                seen_head=True
            else:
                assert label in (GROUND,root+"贴庭院起步板",root+"只沿L形开口的低井壁") and abs(contact.z-GRADE)<.008,(p.label,x,y,label,contact)
            if last_level is not None:
                change=contact.z-last_level
                if change<-.095:
                    assert seen_head and -.165<change<-.145,(p.label,x,y,change,label);rise_steps+=1
                else:assert abs(change)<.009,(p.label,x,y,change,label)
            for a0,b0 in ((.061,0),(-.057,0),(0,.042),(0,-.039)):
                xx,yy=x+a0,y+b0
                label0,pt0=world(f.p(xx,yy,.099),f.p(xx,yy,-.411))
                assert pt0 is not None and (abs(pt0.z-contact.z)<.009 or
                    abs(yy-y0)<.075 and abs(abs(pt0.z-contact.z)-p.rise)<.010),(p.label,xx,yy,label0,pt0,label,contact)
                ground+=1
            # Step over the leading riser with the rear heel clear before
            # lowering the standing envelope. The surveyed route still
            # verifies the floor below, including the exact first riser.
            # No collision check is disabled during this motion.
            clearance=contact.z
            if seen_head:
                t=max(0.,min(1.,(y-y0-.099)/.035))
                clearance=GRADE+.004+(contact.z-GRADE-.004)*t
            poses=[]
            for h,radius in BODY:
                origin=f.p(x,y,clearance+h)
                ring=[f.p(x+dx*radius,y+dy*radius,clearance+h) for dx,dy in ANGLES]
                for k,dest in enumerate(ring):
                    name,pt=world(origin,dest)
                    assert not name,(p.label,x,y,h,"body ring",k,name,pt)
                    body+=1
                if last_pose:
                    for k,(a1,b1) in enumerate(zip(last_pose[len(poses)],ring)):
                        n,t0=world(a1,b1)
                        assert not n,(p.label,x,y,h,"swept shell",k,n,t0)
                        body+=1
                if poses:
                    for k,(a1,b1) in enumerate(zip(poses[-1],ring)):
                        n,p0=world(a1,b1)
                        assert not n,(p.label,x,y,h,"vertical outline",k,n,p0)
                        body+=1
                poses.append(ring)
            last_pose=poses;last_level=contact.z;last_center=(x,y)
            level_decisions+=1
    assert seen_head and rise_steps==1 and hypot(last_center[0]-q[0],last_center[1]-q[1])<.000001,(p.label,last_center,seen_head,rise_steps)
    # Try the wrong way straight across the real front edge at handrail
    # height; it remains blocked by the intended fall guard, not walkable.
    nm,pt=world(f.p(p.start[0],4.835,.884),f.p(p.start[0],3.254,.884))
    assert nm==root+"广场银色横护栏",(p.label,nm,pt)
    return dict(ground_foot_support_rays=ground,body_volume_clearance_rays=body,
                march_samples=level_decisions,correct_first_riser=rise_steps,
                route_xy=tuple((round(a,3),round(b,3)) for a,b in way),
                front_fall_guard_kept=True)

def check_dorm19_b1_side_stairs(scene,layers=None):
    v=scene.view_layers[0];v.update()
    root=root_of(scene);f=frame(root);c=bpy.data.collections[SCOPE]
    knife=c.objects[BLADE];hosts=grade_surfaces(scene)
    assert knife.hide_render and knife.hide_get(view_layer=v)
    assert all(o.parent==root and o.type=="MESH" and not (o.library or o.data.library) for o in c.objects)
    b=bmesh.new()
    try:
        b.from_mesh(knife.data)
        assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1
        # exactly two non-touching cutter shells
        all_v=set(b.verts);components=[]
        while all_v:
            q=all_v.pop();pile=[q];n=0
            while pile:
                q=pile.pop();n+=1
                for e in q.link_edges:
                    v2=e.other_vert(q)
                    if v2 in all_v:all_v.remove(v2);pile.append(v2)
            components.append(n)
        assert len(components)==2
    finally:b.free()
    cuts=[o.modifiers[CUT] for o in hosts]
    assert len(cuts)==c["落空切层"]
    assert all(o.type=="BOOLEAN" and o.operation=="DIFFERENCE" and o.solver=="EXACT" and o.use_hole_tolerant
               and o.object==knife and o.show_render and o.show_viewport for o in cuts)
    whole=trace(scene,list(_area(scene,f)))
    ground=trace(scene,hosts)
    outside=[]
    count=steps=turning=continuous=void=handrails=0
    details={};approaches={}
    positive=[]
    for p in PLANS:
        start,knee,end,runs,rectangles=route(p)
        rootname=TAG+p.label+" · "
        vertex=(p.corner[0],p.corner[1],p.knee_z)
        direct=[d for _,_,d,_,_ in runs]
        assert abs(direct[0][0]*direct[1][0]+direct[0][1]*direct[1][1])<.00000001
        for k,(r,level,name) in enumerate(((start,GRADE+.004,"贴庭院起步板"),(knee,p.knee_z,"可步行转向平台"),(end,LOW,"B层下平台"))):
            t=trace(scene,[c.objects[rootname+name]])
            x,y=_land_origin(r)
            hx,hy=(r[1]-r[0])*.32,(r[3]-r[2])*.32
            for a,b in ((0.,0.),(-hx,-hy),(-hx,hy),(hx,-hy),(hx,hy)):
                top,down=f.p(x+a,y+b,.271),f.p(x+a,y+b,LOW-.201)
                n,q=t(top,down);a0,b0=whole(top,down)
                assert n==a0==rootname+name and eq((n,q),(a0,b0)) and abs(q.z-level)<.00012,(p.label,k,n,a0,q,b0)
                if k>0:
                    assert not ground(top,f.p(x+a,y+b,level+.002))[0],(p.label,k,a,b)
                    void+=1
                else:
                    n0,q0=ground(top,f.p(x+a,y+b,GRADE-.017))
                    assert n0==GROUND and abs(q0.z-GRADE)<.00012,(p.label,k,a,b,n0,q0)
                turning+=1
            positive.append((x,y))
        for k,(a,b,d,n,z) in enumerate(runs):
            assert (k==0 and d[1]>.9999) or (k==1 and d[0]*p.start[0]>0 and abs(d[0])>.9999)
            ln=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5;nrm=ortho(d)
            part=rootname+("竖向首跑 · " if k==0 else "沿墙后跑 · ")
            railface=trace(scene,[c.objects[part+"实坡扶手"]])
            for i in range(n):
                t=(i+.5)/n;pt=translate(a,d,t*ln);zz=z-(i+1)*p.rise
                for lateral in (-.382,0.,.382):
                    x,y=translate(pt,nrm,lateral)
                    s0,s1=f.p(x,y,.212),f.p(x,y,LOW-.201)
                    nm,pos=whole(s0,s1)
                    assert nm==part+"防滑踏面" and abs(pos.z-zz)<.00011,(p.label,k,i,lateral,nm,pos,zz)
                    assert not ground(s0,f.p(x,y,zz+.002))[0]
                    steps+=1;void+=1
                for sign in (-1,1):
                    x,y=translate(pt,nrm,sign*(p.width/2-.093))
                    nm,pos=railface(f.p(x,y,zz+1.22),f.p(x,y,zz+.61))
                    assert nm==part+"实坡扶手" and .89<pos.z-zz<1.01,(p.label,k,i,sign,nm,pos)
                    handrails+=1
                if i==0:positive.append(pt)
                pp=translate(a,d,(i+1.5)*ln/n) if i<n-1 else b
                h0=f.p(*pt,zz+1.26);h1=f.p(*pp,zz+1.18)
                assert not whole(h0,h1)[0],(p.label,k,i,h0,h1,whole(h0,h1))
                continuous+=1
        z=p.knee_z+1.22
        for a,b in ((runs[0][1],p.corner),(p.corner,runs[1][0])):
            assert not whole(f.p(*a,z),f.p(*b,z))[0],(p.label,a,b)
            continuous+=1
        for u in (p.guard[0]+.15,sum(p.guard)/2,p.guard[1]-.15):
            u*=(-1 if p.start[0]<0 else 1)
            n,q=whole(f.p(u,3.469,1.12),f.p(u,3.469,.781))
            assert n==rootname+"广场银色横护栏" and .880<q.z<.907,(p.label,u,n,q)
        approaches[p.label]=_walk_to_first(p,f,whole)
        details[p.label]={"各几级":p.steps,"平台转角_deg":90,"第一跑方向":direct[0],"第二跑方向":direct[1],
                          "平台_z":round(p.knee_z,3),"B层估配_z":LOW}
        count+=1
    prev=[]
    for xx in (-18.679,-17.685,-7.546,-6.462,-4.12,.0,4.33,6.42,7.548,17.743,18.46):
        for y in (.230,.621,1.125,1.913,2.478,3.11,3.401,3.625,3.909,4.062,5.30):
            outside.append((f.p(xx,y,.215),f.p(xx,y,-.186)))
    oldpoints=[ground(a,b) for a,b in outside]
    try:
        for cut in cuts:cut.show_viewport=False;cut.show_render=False
        v.update();prior=trace(scene,hosts)
        assert all(eq(prior(a,b),q) for (a,b),q in zip(outside,oldpoints))
        for x,y in positive:
            nm,q=prior(f.p(x,y,.268),f.p(x,y,LOW-.022))
            assert nm==GROUND and abs(q.z-GRADE)<.00012,(x,y,nm,q)
            prev.append(nm)
    finally:
        for cut in cuts:cut.show_viewport=True;cut.show_render=True
        v.update()
    main=check_dorm19_south_entry(scene,layers)
    return dict(actual_L_routes=count,details=details,editable_tread_probes=steps,
                real_landing_probes=turning,walk_segments=continuous,
                exposed_real_treads_and_platforms=void,slope_rails_physically_fitted=handrails,
                unchanged_courtyard=len(outside),original_grade_restored=len(prev),old_main=main,
                pedestrian_from_plaza=approaches,body_envelope_height_m=1.812,body_shoulder_width_m=.540)
