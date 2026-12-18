"""Run on the reopened Blender scene; optionally compare to the exact original release."""
from pathlib import Path
import sys
from math import atan,degrees
from bisect import bisect_right
import bpy,bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_yaolan_west_square_link import combined,hit,digest
import refine_qiuzhen_west_mouth as p

def verify_continuous_alignment(s,old):
    top=p.world(s.objects[p.PAVING])
    n=len(top)//4
    xs=[top[2*i].x for i in range(n)]
    # Read actual mesh segment directions; do not validate only the source spline.
    samples=[]
    for side,begin,end,m in ((0,p.S_W,p.S_E,p.WALL_SLOPE),(1,p.N_W,p.N_E,p.N_SLOPE)):
        face=[top[2*i+side] for i in range(n)]
        def ordinate(x):
            j=min(len(xs)-2,max(0,bisect_right(xs,x)-1))
            return p.mix(face[j].y,face[j+1].y,(x-xs[j])/(xs[j+1]-xs[j]))
        # Use equal physical chord lengths on the float32 saved vertices.
        # A very short subdivision straddling an inserted station shouldn't
        # amplify machine-coordinate quantization into a false turn.
        probes=p.stations(p.A+.125,p.B-.125,.175)
        headings=[degrees(atan((ordinate(x+.12)-ordinate(x-.12))/.24)) for x in probes]
        straight=[a for a,x in zip(headings,probes) if begin+.16<x<end-.16]
        assert len(straight)>62
        assert max(abs(a-degrees(atan(m))) for a in straight)<.022,(side,min(straight),max(straight))
        deltas=[abs(b-a) for a,b in zip(headings,headings[1:])]
        assert max(deltas)<5.35,(side,max(deltas))
        if side==0:
            offsets=[q.y-p.wall_y(q.x) for q in face if begin+.04<q.x<end-.04]
            assert all(abs(g-3.876)<.000075 for g in offsets)
        samples.append((len(straight),round(min(straight),4),round(max(straight),4),
                        round(max(deltas),4)))
    endpoint=tuple((old(p.B+.09)[i]-old(p.B-.09)[i])/.18 for i in (0,1))
    p0=min(.002,p.B-xs[-2])
    q=tuple((b-a)/p0 for a,b in zip(p.bounds(p.B-p0,old),p.bounds(p.B,old)))
    assert max(abs(a-b) for a,b in zip(endpoint,q))<.00025,(q,endpoint)
    for i in range(151):
        x=p.mix(134.26,p.B-.018,(i+.5)/151.)
        lo,hi=p.bounds(x,old)
        q0,q1=old(x)
        assert lo<q0+.00002 and hi>q1-.004,(x,lo,hi,q0,q1)
    for side,name,dx in ((0,p.CURB_S,.025),(1,p.CURB_N,.025)):
        line=p.world(s.objects[name])
        assert len(line)%3==0
        for v in line[1::3]:
            y=p.bounds(v.x,old)[side]+(-dx if side==0 else dx)
            assert abs(v.y-y)<.00009,(name,v,y)
    paint=p.world(s.objects[p.PAINT]);centre=[(a+b)*.5 for a,b in zip(paint[::2],paint[1::2])]
    dh=[degrees(atan((b.y-a.y)/(b.x-a.x))) for a,b in zip(centre,centre[1:])]
    assert max(abs(x-degrees(atan(p.WALL_SLOPE))) for x in dh)<.035
    result=dict(south=samples[0],north=samples[1],old_cover=151,yellow_directions=len(dh))
    print("QZ PLAN GEOMETRY",result,flush=True)
    return result


def verify_qiuzhen_west_mouth(s):
    c=s.collection.children.get(p.COL)
    assert c and {o.name for o in c.objects}==p.NAMES
    old,z=p.old_profile(s)
    verify_continuous_alignment(s,old)
    q=combined(s,lo=(126.70,260.55,-.125),hi=(164.42,277.70,1.86))
    q0=combined(s,lo=(126.70,260.55,-.125),hi=(164.42,277.70,.146),exclude=set(p.BALLS))
    primary={p.PAVING,p.OLD,p.OLD_MAIN,p.PAINT,p.SOUTH,p.NORTH,p.OLD_WALK}
    slab=s.objects[p.PAVING]
    a=bmesh.new()
    try:
        a.from_mesh(slab.data)
        assert all(e.is_manifold for e in a.edges) and a.calc_volume(signed=True)>13.
    finally:a.free()
    n=N=L=G=F=C=W=0
    for o in c.objects:
        v=p.world(o)
        assert 132.78<min(w.x for w in v)<=max(w.x for w in v)<163.41
        assert 261.52<min(w.y for w in v)<=max(w.y for w in v)<275.14
        assert -.035<min(w.z for w in v)<=max(w.z for w in v)<.644
        if o.name not in p.BALLS:assert max(w.z for w in v)<.135
    for i in range(104):
        x=p.mix(p.A+.08,p.B-.025,(i+.5)/104.)
        lo,hi=p.bounds(x,old)
        before=old(x)
        if 137.55<x<150.18:
            assert 8.35<hi-lo<9.10
            assert 4.98<before[1]-before[0]<5.025
        for L0 in (.013,.065,.136,.238,.361,.5,.639,.762,.864,.935,.987):
            y=p.mix(lo,hi,L0)
            a,b,name=hit(q0,x,y,.126)
            assert a and .049<a.z<.092 and b.z>.94 and name in primary,(x,y,a,b,name)
            n+=1
    for xc in (p.A,134.50,160.65,p.B):
        for y in (267.21,267.66,268.26,269.16,269.97,270.54):
            out=[]
            for i in range(17):
                x=xc-.18+.0225*i
                g,k,name=hit(q0,x,y,.131)
                assert g and .049<g.z<.073 and k.z>.955 and name in primary,(x,y,g,k,name)
                out.append(g.z);L+=1
            assert max(abs(a-b)for a,b in zip(out,out[1:]))<.008
    for i,(x,y,r) in enumerate(p.BALL_LAYOUT):
        g,k,name=hit(q,x,y,.75)
        assert g and .615<=g.z<=.639 and name==p.BALLS[i],(i,g,name)
        b,_,name=hit(q,x,y,.33)
        assert b and p.h(x,z)<b.z<.11 and name==p.BALLS[i],(i,b,name)
        F+=2
    for ey in (266.61,268.73,270.87):
        for d in (-.39,-.19,0.,.19,.39):
            for level in (.161,.298,.52,.76,1.05,1.57,1.81):
                a,*rest=q[0].ray_cast(Vector((131.8,ey+d,level)),Vector((1,0,0)),13.79)
                assert a is None,(ey,d,level,a,rest)
                G+=1
    for side,nm,aa,zz in ((-1,p.SOUTH,137.7,158.3),(1,p.NORTH,135.7,158.3)):
        for i in range(36):
            x=p.mix(aa,zz,(i+.5)/36.)
            lo,hi=p.shoulder(side,x,old)
            for t in (.41,.63,.86):
                y=p.mix(lo,hi,t)
                g,_,name=hit(q,x,y,.289)
                assert g and .051<g.z<.136 and name in (nm,p.CURB_N,p.CURB_S),(side,x,y,g,name)
                N+=1
    # At the open ground behind the north/south foot and beyond new limits.
    for x,y in ((141.2,260.95),(145.94,260.77),(146.35,260.81),(151.2,260.98),
                (154.06,276.40),(155.7,278.51),(161.5,276.4),(163.8,269.8),(164.1,270.1)):
        o,b,name=hit(q,x,y,1.1)
        assert o and name not in p.NAMES,(x,y,name)
        C+=1
    for x in (127.12,128.63,130.0,131.58,132.28):
        for y in (261.6,264.7,266.35,269.55,270.93,272.21,275.25):
            g,b,name=hit(q,x,y,.179)
            assert g and name not in p.NAMES and .045<g.z<.117,(x,y,g,name)
            W+=1
    stats={'surf':n,'seam':L,'walks':N,'three_bollard_gaps':G,'stone_geometry':F,
           'outside_building_or_old_service':C,'main_road_controls':W,'editable_meshes':len(c.objects)}
    print("QZ WEST REOPEN",stats,flush=True)
    return stats

def dataset(s,excluded=()):
    mesh_hash={};d={}
    for o in s.objects:
        if o.name in excluded:continue
        m=None
        if o.type=='MESH':
            a=o.data.as_pointer()
            if a not in mesh_hash:mesh_hash[a]=digest(o.data)
            m=mesh_hash[a]
        modifiers=tuple((x.name,x.type,x.show_viewport,x.show_render)for x in o.modifiers)
        d[o.name]=(o.type,m,tuple(j for v in o.matrix_world for j in v),
                   o.hide_viewport,o.hide_render,modifiers,
                   o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)))
    other=tuple(sorted((other.name,len(other.objects))for other in bpy.data.scenes if other!=s))
    return d,other

if __name__=='__main__':
    s=bpy.context.scene
    verify_qiuzhen_west_mouth(s)
    args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
    if args:
        after=dataset(s,p.NAMES)
        bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()))
        s=bpy.context.scene
        orig=dataset(s)
        assert orig[0]==after[0],[k for k,v in orig[0].items() if v!=after[0].get(k)][:35]
        assert orig[1]==after[1] and len(orig[1])>=21
        stairs=s.collection.children.get("23m · 学19楼 · 南门两侧下行 B 层的室外梯井")
        if stairs is None:
            stairs=bpy.data.collections.get("23m · 学19楼 · 南门两侧下行 B 层的室外梯井")
        assert stairs and len(stairs.objects)==70
        print("QZ WEST PRESERVED",len(orig[0]),"original objects;",len(orig[1]),"indoor scenes; all 70 staircase objects unchanged",flush=True)
