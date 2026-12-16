"""Blender re-open tests for two real L configurations; no hidden stairs accepted."""
from __future__ import annotations

import bpy,bmesh
from math import cos,pi,sin,hypot,ceil
from mathutils import Vector
from refine_dorm19_b1_side_stairs import (
    BLADE,CUT,GRADE,GROUND,LEVEL_POSTS,LEVEL_RAIL,LOW,PLANS,SCOPE,SLOPE_FIX,SLOPE_POSTS,SLOPE_RAIL,
    SOUTH_BACKING,SOUTH_BASE,TAG,WALK_RIM,WING_CHECK_Y,approach,frame,grade_surfaces,ortho,
    root_of,route,straight_rails,translate,
)
from check_dorm19_south_entry import check_dorm19_south_entry,eq,trace
from refine_dorm19_south_entry import TARGET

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
# smaller envelopes.  Twelve points per ring and both vertical and moving
# segments are checked, not only a line at the eye position.
BODY=((.048,.065),(.172,.112),(.344,.146),(.564,.171),(.741,.224),
      (.884,.270),(1.034,.270),(1.246,.270),(1.469,.263),(1.646,.162),(1.812,.103))
ANGLES=tuple((cos(2*pi*i/12),sin(2*pi*i/12)) for i in range(12))

def _walk(p,f,world):
    """Trace both flights in travel order, not just the top step or a plan arrow."""
    way=approach(p)
    root=TAG+p.label+" · "
    _,_,end,spans,_=route(p)
    first,last=spans
    segments=[(a,b,GRADE,None) for a,b in zip(way,(*way[1:],p.start))]
    for k,(a,b,d,n,z,w) in enumerate(spans):
        part=root+("竖向首跑 · " if k==0 else "贴墙横跑 · ")
        go=hypot(b[0]-a[0],b[1]-a[1])/n
        for i in range(n):
            segments.append((translate(a,d,i*go),translate(a,d,(i+1)*go),z-(i+1)*p.rise,part))
        if k==0:
            segments.extend(((b,p.corner,p.knee_z,None),(p.corner,last[0],p.knee_z,None)))
        else:
            segments.append((b,_land_origin(end),LOW,None))
    body=ground=samples=0
    rises=[];last_pose=None;last_level=None;previous=None
    for u,w,level,part in segments:
        if previous is not None:assert hypot(u[0]-previous[0],u[1]-previous[1])<.000001
        previous=w
        length=hypot(w[0]-u[0],w[1]-u[1])
        n=max(1,ceil(length/.067))
        for j in range(n):
            t=(j+.5)/n;x=u[0]+(w[0]-u[0])*t;y=u[1]+(w[1]-u[1])*t
            label,contact=world(f.p(x,y,.14),f.p(x,y,LOW-.19))
            assert label and abs(contact.z-level)<.008,(p.label,x,y,"foot",label,contact,level)
            if part:
                assert label in (part+"防滑踏面",part+"踏鼻"),(p.label,x,y,label)
            elif level==GRADE:
                assert label in (GROUND,root+"贴庭院起步板"),(p.label,x,y,label)
            else:
                assert label==root+("B层下平台" if level==LOW else "可步行转向平台"),(p.label,x,y,label)
            if last_level is not None:
                dz=last_level-contact.z
                if dz>.095:
                    assert part and j==0 and abs(dz-p.rise)<.009,(p.label,x,y,label,dz)
                    rises.append((x,y,contact.z))
                else:assert abs(dz)<.009,(p.label,x,y,label,dz)
            for dx,dy in ((.061,0),(-.057,0),(0,.042),(0,-.039)):
                name,pt=world(f.p(x+dx,y+dy,.11),f.p(x+dx,y+dy,LOW-.19))
                assert name and (abs(pt.z-level)<.009 or
                    abs(abs(pt.z-level)-p.rise)<.009 and min(t,1-t)*length<.077),(
                    p.label,x,y,dx,dy,name,pt,level)
                ground+=1
            # A small heel envelope transfers its weight only after clearing
            # each riser. Keep all radial, vertical and sweep tests on.
            z=level
            if part:z+=(p.rise+.004)*min(1.,max(0.,(.166-t*length)/.061))
            pose=[]
            for h,r in BODY:
                center=f.p(x,y,z+h)
                ring=[f.p(x+dx*r,y+dy*r,z+h) for dx,dy in ANGLES]
                checks=[("radius",[center]*len(ring))]
                if last_pose:checks.append(("sweep",last_pose[len(pose)]))
                if pose:checks.append(("vertical",pose[-1]))
                for kind,origins in checks:
                    for a,b in zip(origins,ring):
                        nm,hit=world(a,b)
                        assert not nm,(p.label,x,y,h,kind,nm,hit)
                        body+=1
                pose.append(ring)
            last_pose=pose;last_level=contact.z;samples+=1
    assert len(rises)==sum(p.steps) and abs(last_level-LOW)<.008,(p.label,rises,last_level)
    # Independent direction checks on measured drops. +Y locally is SOUTH.
    a,b=rises[:p.steps[0]],rises[p.steps[0]:]
    side=-1 if p.label=="西" else 1
    assert a[0][0]*side>0 and b[-1][0]*side>0
    assert all(q[1]<r[1] and abs(q[0]-r[0])<.001 for r,q in zip(a,a[1:]))
    assert all((q[0]-r[0])*side<0 and abs(q[1]-r[1])<.001 for r,q in zip(b,b[1:]))
    assert a[-1][1]>b[0][1] and abs(a[-1][0])>abs(b[0][0])
    return dict(ground_foot_support_rays=ground,body_volume_clearance_rays=body,
                march_samples=samples,measured_descending_risers=len(rises),
                route_xy=tuple((round(x,3),round(y,3)) for x,y in (way[0],p.start,p.corner,p.bottom)),
                actual_drops_xyz=[tuple(round(i,3) for i in xyz) for xyz in rises])

def _guard_checks(scene,p,f,c,whole,ground,runs):
    (a,b),(u,v)=straight_rails(p)
    root=TAG+p.label+" · "
    railobs=[q for q in c.objects if q.name.startswith(root)
             and any(k in q.name[len(root):] for k in ("栏","扶手"))]
    assert {q.name for q in railobs}=={root+k for k in
                (LEVEL_RAIL,LEVEL_POSTS,SLOPE_RAIL,SLOPE_POSTS,SLOPE_FIX)}
    track=trace(scene,railobs)
    for o,axis in ((c.objects[root+SLOPE_RAIL],0),(c.objects[root+LEVEL_RAIL],1)):
        vals=[f.local(o.matrix_world@q.co)[axis] for q in o.data.vertices]
        assert max(vals)-min(vals)<.045,(o.name,min(vals),max(vals))
    n=0
    for t in (.012,.12,.25,.50,.75,.88,.988):
        x=a[0]+t*(b[0]-a[0]);y=a[1]
        name,pt=whole(f.p(x,y,1.13),f.p(x,y,.78))
        assert name==root+LEVEL_RAIL and .88<pt.z<.907,(p.label,name,pt)
        name,pt=ground(f.p(x,y,.1),f.p(x,y,GRADE-.113))
        assert name==GROUND and abs(pt.z-GRADE)<.00014,(p.label,name,pt)
        n+=1
    y0,y1=p.head_y,p.front_y
    pitch=(p.knee_z-GRADE)/(y0-y1)
    slope=[];feet=0
    for k in range(p.steps[0]):
        y=y0-(k+.54)*(y0-y1)/p.steps[0]
        zs=GRADE+(y0-y)*pitch+.906
        name,pt=track(f.p(u[0],y,zs+.12),f.p(u[0],y,zs-.073))
        assert name==root+SLOPE_RAIL and abs(pt.z-zs)<.032,(p.label,y,name,pt,zs)
        here=GRADE-(k+1)*p.rise
        x=u[0]+p.side*.080
        name,pt=whole(f.p(x,y,here+.060),f.p(x,y,here-.022))
        assert name==root+SLOPE_FIX and .0237<pt.z-here<.0413,(p.label,k,name,pt)
        slope.append(pt.z);feet+=1
    assert all(a>b+.09 for a,b in zip(slope,slope[1:])),(p.label,slope)
    # No cross-member blocks approaches or lower turning platform.
    x,y=p.start;clear=0
    for scale in (-.436,-.237,0.,.237,.436):
        dx=scale*p.widths[0]
        for h in (.115,.48,.737,.884,1.03,1.46,1.81):
            name,pt=whole(f.p(x+dx,y+.53,h),f.p(x+dx,y-.21,h))
            assert not name,(p.label,dx,h,name,pt)
            clear+=1
    a,b=straight_rails(p)[0]
    x=(a[0]+b[0])/2
    name,pt=whole(f.p(x,a[1]+.44,.884),f.p(x,a[1]-.16,.884))
    assert name==root+LEVEL_RAIL,(p.label,name,pt)
    return dict(open_mouth_probes=clear,supported_horizontal_guard=n,
                true_slope_supported_footings=feet,horizontal_guard_segments=1,slope_guard_segments=1)

def _against_wall_bounds(scene,p,f,root,c,whole,ground,runs,knee,end):
    # The actual short return, what is above the first run, and the
    # retaining wall below it are three separate things in this model.
    existing=[root,*[o for o in root.children if not o.name.startswith(TAG)]]
    old=trace(scene,existing)
    reference=[]
    for y in (WING_CHECK_Y-.14,WING_CHECK_Y,WING_CHECK_Y+.22):
        nm,p0=old(f.p(p.side*16.11,y,.022),f.p(p.side*22.,y,.022))
        assert nm.startswith("底座深灰横段") and p0 is not None,(p.label,y,nm,p0)
        reference.append(f.local(p0)[0])
    assert max(abs(x-p.wing_x) for x in reference)<.00034,(p.label,reference)
    wall=TAG+p.label+" · "+WALK_RIM
    first,second=runs
    a,b,d,n,z,w=first
    lo=.007;step_probes=0;near=0
    for i in range(n):
        for t in (.21,.5,.79):
            x=p.wing_x-p.side*lo
            y=translate(a,d,(i+t)*abs(b[1]-a[1])/n)[1]
            zz=z-(i+1)*p.rise
            nm,q=whole(f.p(x,y,zz+.023),f.p(x,y,zz-.033))
            assert nm==TAG+p.label+" · 竖向首跑 · 防滑踏面" and abs(q.z-zz)<.00012,(p.label,i,nm,q)
            nm,q=whole(f.p(x-p.side*.16,y,zz+.052),f.p(x+p.side*.047,y,zz+.052))
            assert nm==wall and abs(f.local(q)[0]-p.wing_x)<.0011,(p.label,i,nm,q)
            step_probes+=1
            nm,q=old(f.p(x-p.side*.15,y,.022),f.p(x+p.side*.85,y,.022))
            near+=bool(nm and abs(f.local(q)[0]-p.wing_x)<.05)
            nm,q=old(f.p(x-p.side*.15,y,zz+.052),f.p(x+p.side*.85,y,zz+.052))
            assert not nm,(p.label,i,nm,q)
    # The horizontal contact is with the original south stone plane,
    # independently measured in the reopened scene, not the vaulted wing.
    base,=[o for o in bpy.data.collections[TARGET].objects if o.name.split(".")[0]==SOUTH_BASE]
    original=trace(scene,[base])
    prefix=TAG+p.label+" · "
    backing=c.objects[prefix+SOUTH_BACKING]
    assert backing.data.materials[0]==base.data.materials[0]
    a,b,d,n,z,w=second
    parts=[(prefix+"贴墙横跑 · 防滑踏面",a[0]+(b[0]-a[0])*i/n,a[0]+(b[0]-a[0])*(i+1)/n,
            z-(i+1)*p.rise) for i in range(n)]
    parts.extend(((prefix+"可步行转向平台",*knee[:2],p.knee_z),(prefix+"B层下平台",*end[:2],LOW)))
    square_alignment=[];probes=0
    for surface,x0,x1,zz in parts:
        for t in (.20,.50,.80):
            x=x0+(x1-x0)*t
            nm,q=original(f.p(x,.93,.026),f.p(x,-.06,.026))
            assert nm==base.name,(p.label,surface,x,nm,q)
            y=f.local(q)[1]
            nm,q=whole(f.p(x,y+.23,zz+.043),f.p(x,y-.06,zz+.043))
            assert nm==backing.name,(p.label,surface,x,nm,q)
            off=abs(f.local(q)[1]-y)
            assert off<.00018,(p.label,surface,x,off)
            square_alignment.append(off)
            nm,q=whole(f.p(x,y+.004,zz+.019),f.p(x,y+.004,zz-.031))
            assert nm==surface and abs(q.z-zz)<.00012,(p.label,surface,x,nm,q)
            nm,q=ground(f.p(x,y+.004,GRADE+.045),f.p(x,y+.004,zz+.008))
            assert not nm,(p.label,surface,x,nm,q)
            probes+=1
    # Verify two physically traversable grade paths through preserved
    # arcade bays beyond the localized wells, in addition to legacy sweeps.
    count=0
    for y in (8.12,9.19,10.63,11.36):
        for x in (p.side*16.,p.side*17.2,p.side*18.,p.side*18.71,p.side*19.6,p.side*20.4):
            nm,q=ground(f.p(x,y,.06),f.p(x,y,-.08))
            assert nm==GROUND and abs(q.z-GRADE)<.00015,(p.label,x,y,nm,q)
            count+=1
    return dict(actual_belowgrade_stairwell_contacts=step_probes,original_upper_wall_contacts=near,
                original_wall_reference_x=round(sum(reference)/len(reference),4),
                horizontal_real_facade_contact_probes=probes,
                max_south_facade_plane_delta_mm=round(max(square_alignment)*1000,4),
                no_ground_strip_between_treads_and_wall=True,
                preserved_arcade_ground_controls=count)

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
    count=steps=turning=continuous=void=0
    details={};approaches={}
    positive=[];wells=[]
    for p in PLANS:
        start,knee,end,runs,rectangles=route(p)
        wells.extend(rectangles)
        rootname=TAG+p.label+" · "
        vertex=(p.corner[0],p.corner[1],p.knee_z)
        direct=[d for _,_,d,_,_,_ in runs]
        assert abs(direct[0][0]*direct[1][0]+direct[0][1]*direct[1][1])<.00000001
        for k,(r,level,name) in enumerate(((start,GRADE+.004,"贴庭院起步板"),(knee,p.knee_z,"可步行转向平台"),(end,LOW,"B层下平台"))):
            t=trace(scene,[c.objects[rootname+name]])
            x,y=_land_origin(r)
            hx,hy=(r[1]-r[0])*.32,(r[3]-r[2])*.32
            for a,b in ((0.,0.),(-hx,-hy),(-hx,hy),(hx,-hy),(hx,hy)):
                # The original stone plinth projects over the near-wall
                # joint at grade. Inspect the floor beneath that lip.
                top,down=f.p(x+a,y+b,.271 if k==0 else GRADE-.013),f.p(x+a,y+b,LOW-.201)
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
        for k,(a,b,d,n,z,w) in enumerate(runs):
            assert (k==0 and d[1]<-.9999) or (k==1 and d[0]*p.start[0]<0 and abs(d[0])>.9999)
            ln=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5;nrm=ortho(d)
            part=rootname+("竖向首跑 · " if k==0 else "贴墙横跑 · ")
            tread=c.objects[part+"防滑踏面"]
            vv=[f.local(tread.matrix_world@x.co) for x in tread.data.vertices]
            q=list(zip(*vv))[k]
            inner=min(q) if k==0 else p.back_y
            if k:assert min(q)<inner and inner-min(q)<.003
            assert abs(max(q)-inner-p.old_treads[k]*1.5)<.00009,(p.label,k,max(q)-inner,p.old_treads[k])
            for i in range(n):
                t=(i+.5)/n;pt=translate(a,d,t*ln);zz=z-(i+1)*p.rise
                for lateral in (-.421*w,0.,.421*w):
                    x,y=translate(pt,nrm,lateral)
                    s0,s1=f.p(x,y,.212),f.p(x,y,LOW-.201)
                    # Below the existing plinth lip, inspect the tread.
                    # The walking-envelope test separately checks real headroom above.
                    nm,pos=whole(f.p(x,y,GRADE-.013) if k else s0,s1)
                    assert nm==part+"防滑踏面" and abs(pos.z-zz)<.00011,(p.label,k,i,lateral,nm,pos,zz)
                    assert not ground(s0,f.p(x,y,zz+.002))[0]
                    steps+=1;void+=1
                if i==0:positive.append(pt)
                pp=translate(a,d,(i+1.5)*ln/n) if i<n-1 else b
                h0=f.p(*pt,zz+1.26);h1=f.p(*pp,zz+1.18)
                assert not whole(h0,h1)[0],(p.label,k,i,h0,h1,whole(h0,h1))
                continuous+=1
        z=p.knee_z+1.22
        for a,b in ((runs[0][1],p.corner),(p.corner,runs[1][0])):
            assert not whole(f.p(*a,z),f.p(*b,z))[0],(p.label,a,b)
            continuous+=1
        approaches[p.label]={**_walk(p,f,whole),**_guard_checks(scene,p,f,c,whole,ground,runs),
                              **_against_wall_bounds(scene,p,f,root,c,whole,ground,runs,knee,end)}
        details[p.label]={"各几级":p.steps,"平台转角_deg":90,"第一跑方向":direct[0],"第二跑方向":direct[1],
                          "平台_z":round(p.knee_z,3),"B层估配_z":LOW,
                          "原踏面宽_m":p.old_treads,"加宽踏面宽_m":p.widths}
        count+=1
    prev=[]
    for xx in (-18.679,-17.685,-7.546,-6.462,-4.12,.0,4.33,6.42,7.548,17.743,18.46):
        for y in (.230,.621,1.125,1.913,2.478,3.11,3.401,3.625,3.909,4.062,5.30):
            if any(a-.045<xx<b+.045 and c-.045<y<d+.045 for a,b,c,d in wells):continue
            outside.append((f.p(xx,y,.215),f.p(xx,y,-.186)))
    # Recheck intact courtyard on both sides, including the non-overlapping
    # parts of the two old excavations, against the original uncut surface.
    for side in (-1,1):
        for i in range(43):
            x=side*(8.076+i*.229)
            for j in range(26):
                y=.25+j*.215
                if any(a-.045<x<b+.045 and c-.045<y<d+.045 for a,b,c,d in wells):continue
                outside.append((f.p(x,y,.215),f.p(x,y,-.186)))
    oldpoints=[ground(a,b) for a,b in outside]
    assert all(nm==GROUND and abs(pt.z-GRADE)<.00014 for nm,pt in oldpoints)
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
                exposed_real_treads_and_platforms=void,
                unchanged_courtyard=len(outside),original_grade_restored=len(prev),old_main=main,
                pedestrian_from_plaza=approaches,body_envelope_height_m=1.812,body_shoulder_width_m=.540)
