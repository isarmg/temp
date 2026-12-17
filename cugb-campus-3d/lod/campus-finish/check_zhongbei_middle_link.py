"""Reopen QC for the middle Zhongbei roadway and its narrowly changed ties."""
from pathlib import Path
from array import array
from math import isclose
import sys,hashlib
import bmesh,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_zhongbei_middle_link as p

NAMES={p.ROAD,*p.CURBS,*p.EDGES,p.RAIL,p.RAILBASE,p.RAILBLUE,*p.PAINT,p.BUMP,p.BUMPY}

def mesh_digest(m,vertices=True):
    h=hashlib.sha256()
    sets=[(m.edges,'vertices','i',2),(m.loops,'vertex_index','i',1),
          (m.polygons,'loop_total','i',1),(m.polygons,'material_index','i',1)]
    if vertices:sets.append((m.vertices,'co','f',3))
    for t,attr,dt,size in sets:
        a=array(dt,[0])*(size*len(t));t.foreach_get(attr,a)
        h.update(len(t).to_bytes(8,'little'));h.update(a)
    h.update(repr(tuple(r.name if r else None for r in m.materials)).encode())
    return h.hexdigest()

def snapshot(scene,omit=()):
    lookup={};ost={};seams={}
    for o in scene.objects:
        if o.name in omit:continue
        x=''
        if o.type=='MESH':
            key=(o.data.as_pointer(),o.name not in p.MUTABLE)
            if key not in lookup:lookup[key]=mesh_digest(o.data,key[1])
            x=lookup[key]
            if o.name in p.MUTABLE:seams[o.name]=[tuple(v)for v in p.world(o)]
        ost[o.name]=(o.type,x,tuple(j for row in o.matrix_world for j in row),o.hide_render,o.hide_viewport,
                     tuple(sorted(c.name for c in o.users_collection)),o.parent.name if o.parent else None,
                     tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers))
    room_state=sorted((s.name,len(s.objects))for s in bpy.data.scenes if s!=scene)
    return ost,seams,room_state

def exposed_tree(v,faces):
    return BVHTree.FromPolygons(v,faces,all_triangles=False)
def combined(s,lo,hi,maxz=1.70,only=None,exclude=()):
    v=[];f=[];labels=[]
    for o in s.objects:
        if o.hide_render or not o.visible_get() or o.type!='MESH' or o.name in exclude or only and o.name not in only:continue
        b=[o.matrix_world@Vector(q)for q in o.bound_box]
        if any(max(q[i] for q in b)<lo[i] or min(q[i] for q in b)>hi[i]for i in range(3)):continue
        pts=p.world(o);used={}
        for face in o.data.polygons:
            poly=[pts[i]for i in face.vertices]
            if min(q.z for q in poly)>maxz:continue
            if any(max(q[i]for q in poly)<lo[i] or min(q[i]for q in poly)>hi[i]for i in range(2)):continue
            row=[]
            for i in face.vertices:
                if i not in used:used[i]=len(v);v.append(pts[i])
                row.append(used[i])
            f.append(row);labels.append(o.name)
    return exposed_tree(v,f),labels

def ray(t,x,y,z=1.35):
    b,n=t;a,normal,k,_=b.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),z+.18)
    return a,normal,n[k] if k is not None else None

def check_zhongbei_middle_link(s):
    c=bpy.data.collections.get(p.COL)
    assert c is not None and set(o.name for o in c.objects)==NAMES
    bounds,z=p.verify_input(s)
    cx=lambda y:p.middle(bounds,y);top=lambda y:p.shell_top(y,z.z)
    body=s.objects[p.ROAD]
    q=p.world(body)
    foot=(exposed_tree(q,[tuple(f.vertices) for f in body.data.polygons]),[p.ROAD]*len(body.data.polygons))
    bm=bmesh.new()
    try:
        bm.from_mesh(body.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>35.
    finally:bm.free()
    # Pavement under the verified low-rail feet is a separate question
    # from the clear usable lane. Do not mistake a foot's downward-facing
    # mounting face for the pavement; actual full-scene rays below still
    # cast across the complete usable lane with all fixtures present.
    shoes={p.RAILBASE,p.BUMP,p.BUMPY,*p.S_GUIDE,*("北向接驳 · 西侧短护栏 · "+n for n in p.S_GUIDE)}
    terrain=combined(s,(115.,226.9,-.16),(143.1,278.22,.30),.26,exclude=shoes)
    x=(p.S0,p.N1)
    s_ground=[]
    sample_zone=[]
    deg=bpy.context.evaluated_depsgraph_get()
    for i in range(245):
        y=x[0]+(x[1]-x[0])*(i+.5)/245
        pos=cx(y); left,right=p.width(-1,y),p.width(1,y)
        a,b=pos-left,pos+right
        assert b-a>8.27,(y,a,b)
        for j in (.021,.085,.16,.30,.50,.70,.84,.915,.979):
            xx=p.mix(a,b,j)
            loc,n,_=ray(foot,xx,y)
            assert loc and abs(loc.z-top(y))<.001 and n.z>.995,(xx,y,loc,n)
            surf,sn,nm=ray(terrain,xx,y,.083)
            assert surf and abs(surf.z-top(y))<.019 and sn.z>.91,(xx,y,surf,nm)
            s_ground.append(loc.z)
        for xx in (a-.021,b+.021):
            assert ray(foot,xx,y)[0] is None,(xx,y)
        # Full evaluated scene casts also see foliage and instanced objects.
        if i%5==0:
            for j in (.062,.18,.36,.50,.64,.82,.938):
                xx=p.mix(a,b,j)
                has,loc,n,_,ob,_=s.ray_cast(deg,(xx,y,1.72),(0,0,-1),distance=1.87)
                assert has and loc.z<.125 and n.z>.74,(xx,y,loc,ob.name if ob else None)
                sample_zone.append(loc.z)
    joined=[]
    for y0 in (p.S0,p.N1):
        for f in (-.845,-.48,0.,.5,.846):
            zvals=[]
            for i in range(19):
                y=y0-.18+i*.02
                w=p.width(-1 if f<0 else 1,y)
                pt,n,name=ray(terrain,cx(y)+f*w,y,.084)
                assert pt and .05<pt.z<.073,(f,y,pt,name)
                zvals.append(pt.z)
            assert max(abs(a-b)for a,b in zip(zvals,zvals[1:]))<.006,(y0,f,zvals)
            joined+=zvals
    branch=0
    guard=combined(s,(114.,257.9,-.13),(144.1,274.,1.64),1.64)
    add_paving=add_stones=()
    if s.collection.children.get("求真路西口 · 中北路至学19前"):
        from refine_qiuzhen_west_mouth import proved_middle_interface
        add_paving,add_stones=proved_middle_interface(s)
    # The archival photograph proves four small stone spheres, not an
    # unobstructed east motor throat. Verify their exact bounded meshes and
    # keep the old approach-height and absence-of-other-obstacles checks.
    # The new companion QA independently tests all three open foot gaps.
    support_guard=(combined(s,(114.,257.9,-.13),(144.1,274.,1.64),1.64,exclude=set(add_stones))
                   if add_stones else guard)
    stone_rays=0
    for side,ys,nm in ((-1,(261.02,261.55,262.09,262.61,263.14), "residential · w868296017"),
                       ( 1,(267.94,268.51,269.09,269.6,270.16), "residential · w437731462")):
        for y in ys:
            x0=cx(y)
            for k in (.67,1.47,2.62,3.8,4.67,5.16,6.5,8.0):
                g,_,name=ray(terrain,x0+side*k,y,.088)
                allows=(p.ROAD,nm,p.BASE,*add_paving) if side>0 else (p.ROAD,nm,p.BASE)
                assert g and .047<g.z<.072 and name in allows,(side,k,y,g,name)
                branch+=1
            for h in (.09,.16,.29,.52,.81,1.16):
                origin=Vector((x0+side*1.12,y,h));direction=Vector((side,0,0))
                hit,_,i,_=guard[0].ray_cast(origin,direction,6.93)
                if hit is not None:
                    assert side>0 and guard[1][i] in add_stones,(side,h,y,hit,guard[1][i])
                    assert support_guard[0].ray_cast(origin,direction,6.93)[0] is None,(side,h,y,hit)
                    stone_rays+=1
                branch+=1
    local=combined(s,(123.,232.,.03),(137.,266.4,.60),.60,NAMES|set(p.MUTABLE))
    for side in (-1,1):
        for y in (233.12,239.27,247.19,255.4):
            ex=cx(y)+side*(p.width(side,y)-.19)
            hit,_,tag=ray(local,ex,y,.61)
            assert hit and .449<hit.z<.54 and tag==p.RAIL,(side,y,tag,hit)
    bump_hits=0
    bump_base=combined(s,(124.0,p.BM_Y-.28,.04),(134.1,p.BM_Y+.28,.14),.14,{p.BUMP,p.BUMPY,p.ROAD})
    for i in range(-12,13):
        pt,_,nm=ray(bump_base,cx(p.BM_Y)+.325*i,p.BM_Y,.14)
        assert pt and .095<pt.z<.11 and nm in (p.BUMP,p.BUMPY),(i,pt,nm)
        bump_hits+=1
    print("ZHONGBEI MIDDLE REOPEN",dict(surface=len(s_ground),clearance=len(sample_zone),joins=len(joined),
          side_openings=branch,confirmed_stone_rays=stone_rays,bump_blocks=bump_hits,objects=len(c.objects),length_y=round(p.N1-p.S0,2)),flush=True)
    return c

def compare(before,after):
    a,go,ins=before;b,gn,inf=after
    assert a==b,sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))[:30]
    assert ins==inf
    changed={}; moved=0
    axis=p.crossfn(bpy.context.scene.objects[p.BASE])
    for n,old in go.items():
        new=gn[n]
        assert len(old)==len(new)
        for v,w in zip(old,new):
            if v==w:continue
            assert abs(v[1]-w[1])<.00003 and abs(v[2]-w[2])<.00004,(n,v,w)
            y=v[1]
            d=w[0]-v[0]
            if n in p.N_WALKS:
                lower,upper=p.N0-.0002,p.N1-.00001
                side=1 if v[0]>p.middle(axis,y) else -1
                expected=side*(p.width(side,y)-p.old_gate_half(side,y))
            else:
                lower,upper=p.S0,p.S1+.0002
                side=-1 if "西" in n else 1
                new_h,old_h=p.width(side,y),p.old_south_half(y)
                if n in p.S_PAINT.values():new_h,old_h=min(4.25,new_h-.24),min(4.25,old_h-.24)
                expected=side*(new_h-old_h)*p.smooth((y-p.S0)/.53)
            assert lower<=y<=upper and abs(d-expected)<.000055,(n,v,w,d,expected)
            changed[n]=changed.get(n,0)+1;moved+=1
    assert len(changed)>=9 and moved>210
    print("PRIOR OBJECTS PRESERVED",len(a)-len(changed),"join objects",len(changed),"local vertex shifts",moved,
          "indoor scenes",len(ins),"counts",changed,flush=True)

if __name__=="__main__":
    sc=bpy.context.scene
    check_zhongbei_middle_link(sc)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args:
        updated=snapshot(sc,NAMES)
        bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()))
        old=snapshot(bpy.context.scene)
        compare(old,updated)
