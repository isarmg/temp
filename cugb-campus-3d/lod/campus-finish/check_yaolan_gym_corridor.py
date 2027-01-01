"""Readback QA: geometry at every opening and against the exact pre-patch scene."""
from pathlib import Path
from math import hypot
import sys,hashlib
import bpy,bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_yaolan_junction as j
import refine_yaolan_west_square_link as w
import refine_yaolan_gym_corridor as p
from check_yaolan_west_square_link import combined,hit,digest,verify_yaolan_west_square_link

def verify_yaolan_gym_corridor(s,prior=True):
    c=s.collection.children.get(p.COL)
    assert c and set(o.name for o in c.objects)==p.NAMES
    l,z=j.axis(s.objects[j.OLD]);o=s.objects[j.WEST_STONES]
    assert len(p.checked_legacy_mask(s,o))==256 and len(w.checked_legacy_mask(s,o))==80
    assert len(j.targeted_west_curb(o))==32
    assert set(p.proved_marks(s))=={p.ZEBRA,p.PAINT}
    bm=bmesh.new()
    try:
        bm.from_mesh(s.objects[p.ROAD].data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>62.
    finally:
        bm.free()
    q=combined(s,lo=(-90.65,105.8,-.14),hi=(62.0,129.8,1.35))
    qsmall=combined(s,lo=(-90.65,104.5,-.14),hi=(62.0,129.8,.132),
                    exclude={p.FEET,p.RAIL,p.BLUE,w.RAIL,w.FEET,w.BLUE})
    asphalt={p.ROAD,w.ROAD,j.OLD,p.PAINT,p.ZEBRA,*p.APRON.values(),w.PAINT}
    nwidth=nhead=nopen=nstripe=nalign=nra=ncontrol=0
    def surf(t,x,y,h,allowed,lo=.046,hi=.073):
        loc,n,o=hit(t,x,y,h)
        assert loc and lo<loc.z<hi and n.z>.935 and o in allowed,(x,y,loc,n,o)
        return loc.z
    for it in range(477):
        x=p.A+(p.END-p.A)*(it+.50)/477.
        a,b=tuple(p.edge(l,k,x) for k in (-1,1))
        if -78.<x<16.:assert 8.35<b-a<8.85,(x,b-a)
        if 49.1<x<55.2:assert 8.22<b-a<8.44,(x,b-a)
        for t in (.018,.052,.095,.15,.22,.33,.44,.50,.56,.67,.78,.85,.905,.948,.982):
            surf(qsmall,x,w.mix(a,b,t),.115,asphalt);nwidth+=1
        if it%4==0:
            yc=w.center(l,x)
            for off in (-2.74,-1.84,-.45,0.,.50,1.73,2.72):
                y=yc+off
                if a+.05<y<b-.05:
                    surf(q,x,y,1.27,asphalt);nhead+=1
    for x0 in (p.A,p.SEAM,p.END):
        for ratio in (-.87,-.49,0.,.49,.87):
            zzs=[]
            for v in range(25):
                x=x0-.192+v*.016
                e=((l(x)[1]-l(x)[0])*.5 if x<=p.A else p.half(-1 if ratio<0 else 1,x))
                y=w.center(l,x)+ratio*e
                zzs.append(surf(qsmall,x,y,.12,asphalt));nalign+=1
            assert max(abs(a-b)for a,b in zip(zzs,zzs[1:]))<.004
    for side in (-1,1):
        xc,mw,tw,n=p.GATE[side]
        gate_names={*asphalt,n}
        for xdelta in (-1.06,-.71,-.35,0.,.36,.73,1.08):
            x=xc+xdelta
            c0=w.center(l,x)
            for d0 in (2.88,3.24,3.60,4.01,4.39,4.83,5.33,5.82,6.30,6.78,7.21,7.74):
                surf(q,x,c0+side*d0,1.05,gate_names,lo=.046,hi=.079);nopen+=1
            for h in (.082,.114,.190,.29,.46,.73,.98):
                loc,*_=q[0].ray_cast(Vector((x,c0+side*2.87,h)),Vector((0,side,0)),4.80)
                assert loc is None,(side,x,h,loc)
                nopen+=1
        # verify first solid curb beyond each rounded gate/crossing opening
        for x in (p.MOUTHS[side][0]-1.70,p.MOUTHS[side][1]+1.70):
            y=p.edge(l,side,x)+side*.081
            loc,nm,name=hit(q,x,y,.28)
            assert loc and .105<loc.z<.157 and name==p.CURBS[side],(x,y,loc,name)
            ncontrol+=1
    for i in range(p.BAR_N):
        off=(i-(p.BAR_N-1)*.5)*1.195
        for zeta in (-.14,0.,.14):
            for x in (51.97,52.45,53.14,53.70,54.21,54.96,55.75,56.24,56.49):
                y=w.center(l,x)+off+zeta+.085
                surf(qsmall,x,y,.117,{p.ZEBRA},lo=.057,hi=.063);nstripe+=1
    for x in (51.27,51.82,52.38,53.18,53.93,54.63,55.39,55.98,56.56,57.28):
        c0=w.center(l,x)
        e=min(p.half(-1,x),p.half(1,x))
        for s0 in (-1,1):
            for d0 in (e-.16,e-.06,e+.063,e+.155,e+.29,e+.48):
                loc,_,name=hit(q,x,c0+s0*d0,1.05)
                assert loc and .047<loc.z<.096 and name in {*asphalt,*p.CURBS.values(),*p.WALK.values(),*w.CURBS.values()},(x,s0,d0,loc,name)
                ncontrol+=1
            for h in (.112,.174,.245,.430,.640,.820,.986):
                loc,*_=q[0].ray_cast(Vector((x,c0,h)),Vector((0,s0,0)),e+.43)
                assert loc is None,(x,s0,h,loc)
                ncontrol+=1
    for side,ranges in p.LIMITS.items():
        for a,b in ranges:
            for i in range(13):
                x=w.mix(a,b,(i+.65)/13.3)
                y=w.center(l,x)+side*p.rail_offset(side,x)
                g,_,name=hit(q,x,y,.61)
                assert g and .47<g.z<.544 and name==p.RAIL,(side,x,y,g,name)
                nra+=1
    for x in (-71.,-59.,-24.,-10.,4.,13.,32.,48.):
        for side in (-1,1):
            y=p.edge(l,side,x)+side*.66
            loc,n,name=hit(q,x,y,.39)
            assert loc and .073<loc.z<.123 and name==p.WALK[side],(x,y,loc,name)
            ncontrol+=1
    stats=dict(width_and_surface=nwidth,full_corridor=nhead,move_openings=nopen,white_bar_hits=nstripe,
                seam_checks=nalign,rail_checks=nra,curb_walk_headroom=ncontrol,editable_meshes=len(c.objects),
                length_m=p.END-p.A)
    if prior:verify_yaolan_west_square_link(s,True)
    print("GYM CORRIDOR REOPEN VERIFIED",stats,flush=True)
    return stats

def scene_state(s,omit=()):
    track={};memo={};r={}
    for o in s.objects:
        if o.name in omit:continue
        if o.type=='MESH':
            key=(o.data.as_pointer(),o.name not in p.REMAP)
            if key not in memo:memo[key]=digest(o.data,key[1])
            m=memo[key]
            if o.name in p.REMAP:r[o.name]=j.world(o)
        else:m=None
        mods=tuple((v.name,v.type,v.show_viewport,v.show_render)for v in o.modifiers
                   if not(o.name==j.WEST_STONES and v.name==p.MASK))
        track[o.name]=(o.type,m,tuple(v for a in o.matrix_world for v in a),
            o.hide_render,o.hide_viewport,mods,o.parent.name if o.parent else None,
            tuple(sorted(a.name for a in o.users_collection)))
    return track,r,tuple(sorted((q.name,len(q.objects))for q in bpy.data.scenes if q!=s))

def verify_preservation(s,after):
    before,vo,indoors=scene_state(s)
    now,vn,other=after
    assert before==now,sorted(k for k in set(before)|set(now) if before.get(k)!=now.get(k))[:18]
    assert indoors==other
    assert len(vo)==len(vn)==len(p.REMAP)
    l,z=j.axis(s.objects[j.OLD]);nd=0
    for n in p.REMAP:
        a,b=vo[n],vn[n]
        assert len(a)==len(b)
        for base,new in zip(a,b):
            expected=p.seam_vertex(n,l,z,base)
            assert (expected-new).length<.000045,(n,base,new,expected)
            if base!=new:
                assert p.SEAM-.00003<=base.x<p.END and abs(base.x-new.x)<.00003
                nd+=1
    assert nd>200
    print("GYM PRESERVATION",len(before)-len(p.REMAP)-1,"unchanged objects; untouched raw curb; five near-lip meshes",nd,
          "vertices; indoor scenes",len(indoors),flush=True)

if __name__=='__main__':
    s=bpy.context.scene
    args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
    from refine_dorm9_west_mouth_stone_balls115 import legacy_clearance_view
    with legacy_clearance_view(s):
        verify_yaolan_gym_corridor(s,'--skip-prior' not in args)
    args=[a for a in args if a!='--skip-prior']
    if args:
        after=scene_state(s,omit=p.NAMES)
        bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()))
        verify_preservation(bpy.context.scene,after)
