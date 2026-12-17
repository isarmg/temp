"""Validate the saved Dongri link, clear approaches, and pre-existing objects."""
from array import array
import hashlib,pathlib,sys
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import refine_yaolan_junction as j
import refine_yaolan_west_square_link as p

NAMES={p.ROAD,*p.WINGS.values(),*p.CURBS.values(),*p.WALK.values(),p.RAIL,p.BLUE,p.FEET,p.PAINT}
MOVABLE={*p.OLD_WEST_CURBS.values()}

def combined(s,lo=(51.,108.3,-.13),hi=(111.4,126.3,1.74),exclude=()):
    ve=[];fs=[];names=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in s.objects:
        if o.type!="MESH" or o.hide_render or not o.visible_get() or o.name in exclude:continue
        b=[o.matrix_world@Vector(q)for q in o.bound_box]
        if any(max(q[i]for q in b)<lo[i]or min(q[i]for q in b)>hi[i]for i in range(3)):continue
        # The full legacy curb carries two independently verified vertex masks.
        d=j.evaluated_ground_mesh(o,dg)
        v=[o.matrix_world@q.co for q in d.vertices];hit={}
        for f in d.polygons:
            q=[v[i]for i in f.vertices]
            if any(max(w[i]for w in q)<lo[i]or min(w[i]for w in q)>hi[i]for i in range(3)):continue
            row=[]
            for i in f.vertices:
                if i not in hit:hit[i]=len(ve);ve.append(v[i])
                row.append(hit[i])
            fs.append(row);names.append(o.name)
    return BVHTree.FromPolygons(ve,fs),names

def hit(t,x,y,z=.20):
    b,n=t
    q,k,i,_=b.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),z+.18)
    return q,k,n[i] if i is not None else None

def verify_yaolan_west_square_link(s,check_older=True):
    c=s.collection.children.get(p.COL)
    assert c and set(o.name for o in c.objects)==NAMES
    l,z=j.axis(s.objects[j.OLD])
    current_old=s.objects[j.WEST_STONES]
    west_extra=p.checked_legacy_mask(s,current_old)
    assert len(west_extra)==80
    paved={p.ROAD,j.ROAD,*p.WINGS.values()}
    if s.collection.children.get("摇篮路 · 体育馆北至学9西口"):
        # Only geometrically proved marking surfaces and the preceding road
        # edge are accepted at the old x54 seam; unknown raised objects fail.
        from refine_yaolan_gym_corridor import proved_seam
        paved.update(proved_seam(s))
    for name in (p.ROAD,*p.WINGS.values()):
        bm=bmesh.new()
        try:
            bm.from_mesh(s.objects[name].data)
            assert all(x.is_manifold for x in bm.edges) and bm.calc_volume(signed=True)>.03,name
        finally:bm.free()
    q=combined(s,hi=(111.4,127.,.25),exclude={p.RAIL,p.BLUE,p.FEET})
    nq=npath=nbranch=nj=nrail=0
    # A full north–south connection into the preserved paved B028 spur.
    qt=combined(s,lo=(85.44,109.8,-.13),hi=(90.67,120.,1.25))
    for x in (86.17,86.69,87.26,87.77,88.34,88.89):
        for y in (111.75,112.32,112.90,113.50,114.04,114.55,115.03,115.54,116.25,117.35):
            h,n,tag=hit(qt,x,y,.114)
            assert h and .046<h.z<.072 and n.z>.78 and tag in (j.OLD,p.ROAD,p.PAINT,p.CURBS[-1],
                    "residential · w1478721486"),(x,y,h,tag)
            nbranch+=1
        for zz in (.082,.157,.264,.48,.71,1.12):
            q0,*_=qt[0].ray_cast(Vector((x,117.65,zz)),Vector((0,-1,0)),5.91)
            assert q0 is None,(x,zz,q0)
            nbranch+=1
    deg=bpy.context.evaluated_depsgraph_get()
    for i in range(198):
        x=p.A+(p.B-p.A)*(i+.5)/198.
        a=p.edge(l,-1,x);b=p.edge(l,1,x)
        if 64.<x<110.6:assert 7.39<b-a<7.64,(x,a,b)
        for t in (.021,.083,.155,.265,.401,.5,.599,.735,.845,.917,.979):
            y=p.mix(a,b,t)
            h,k,n=hit(q,x,y,.123)
            assert h and .051<h.z<.072 and k.z>.92 and n in (*paved,p.PAINT,j.OLD),(x,t,y,h,n)
            nq+=1
        if i%7==0:
            yc=p.center(l,x)
            a2=max(a+.155,yc-2.925)
            b2=min(b-.155,yc+2.98)
            for t in (0.,.12,.28,.49,.71,.88,1.):
                y=p.mix(a2,b2,t)
                has,loc,nm,_,ob,_=s.ray_cast(deg,(x,y,1.67),(0,0,-1),distance=1.85)
                assert has and .049<loc.z<.108 and nm.z>.89 and ob.name in (*paved,p.PAINT,j.OLD),(x,y,loc,nm,ob)
                npath+=1
    for xo in (p.A,p.C,p.B):
        for ratio in (-.91,-.52,0.,.57,.91):
            zs=[]
            for i in range(19):
                x=xo-.18+i*.02
                y=p.center(l,x)+ratio*p.shoulder(-1 if ratio<0 else 1,x)
                h,n,nm=hit(q,x,y,.115)
                assert h and .049<h.z<.070 and n.z>.92 and nm in (*paved,p.PAINT,j.OLD),(x,y,h,nm)
                zs.append(h.z)
            assert max(abs(b-a)for a,b in zip(zs,zs[1:]))<.006,(xo,ratio,zs)
            nj+=len(zs)
    probe_rail=combined(s,lo=(60.1,113.9,.14),hi=(110.4,124.4,.62))
    for side,xx in ((-1,(64.1,71.3,80.13,96.25,103.58)),(1,(63.8,75.25,85.46,95.3,105.65))):
        for x in xx:
            y=p.center(l,x)+side*p.rail_offset(side,x)
            h,n,qm=hit(probe_rail,x,y,.58)
            assert h and .47<h.z<.54 and qm==p.RAIL,(x,y,h,qm)
            nrail+=1
    if check_older:
        print("PRIOR YAOLAN JUNCTION REGRESSION",j.verify_yaolan_junction(s),flush=True)
    out=dict(paved_probes=nq,full_scene=npath,seam=nj,southern_opening=nbranch,rail=nrail,new_objects=len(c.objects),
             length_m=p.B-p.A)
    print("DONGRI WEST SAVED REOPEN",out,flush=True)
    return out

def digest(m,keep=True):
    h=hashlib.sha256()
    parts=[(m.edges,'vertices','i',2),(m.loops,'vertex_index','i',1),
           (m.polygons,'loop_total','i',1),(m.polygons,'material_index','i',1)]
    if keep:parts.append((m.vertices,'co','f',3))
    for t,k,d,n in parts:
        a=array(d,[0])*(len(t)*n);t.foreach_get(k,a)
        h.update(len(t).to_bytes(8,'little'));h.update(a)
    h.update(repr(tuple(k.name if k else None for k in m.materials)).encode())
    return h.digest()
def snapshot(s,omit=()):
    memo={};objects={};edit={}
    for o in s.objects:
        n=o.name
        if n in omit:continue
        info=""
        if o.type=='MESH':
            key=o.data.as_pointer(),n not in MOVABLE
            if key not in memo:memo[key]=digest(o.data,key[1])
            info=memo[key]
            if n in MOVABLE:edit[n]=tuple(tuple(v) for v in j.world(o))
        mods=tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers
                   if not (n==j.WEST_STONES and m.name==p.MASK))
        objects[n]=(info,o.type,tuple(v for row in o.matrix_world for v in row),o.hide_render,o.hide_viewport,
                   mods,o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)))
    return objects,edit,tuple(sorted((s0.name,len(s0.objects))for s0 in bpy.data.scenes if s0!=s))
def verify_preserved(before,after,base_scene):
    old,oldc,oldsc=before
    new,newc,newsc=after
    assert old==new,sorted(k for k in set(old)|set(new)if old.get(k)!=new.get(k))[:22]
    assert oldsc==newsc
    l,z=j.axis(base_scene.objects[j.OLD]);total=0
    for side,n in p.OLD_WEST_CURBS.items():
        assert len(oldc[n])==len(newc[n])
        for a,b in zip(oldc[n],newc[n]):
            if a==b:continue
            x=a[0]
            assert p.C-.001<=x<p.B and abs(a[0]-b[0])<.000022 and abs(a[2]-b[2])<.000023,(n,a,b)
            dy=p.edge(l,side,x)-j.band(l,x)[side>0]
            assert abs(b[1]-a[1]-dy)<.000065,(n,a,b,dy)
            total+=1
    assert total>100
    print("DONGRI PRESERVED  ORIGINAL OBJECTS",len(old)-len(MOVABLE)-1,"RAW CURB UNCHANGED, TWO LOCAL SEAM MESHES",
          total,"INDOOR",len(oldsc),flush=True)

if __name__=="__main__":
    s=bpy.context.scene
    verify_yaolan_west_square_link(s)
    args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
    if args:
        b=snapshot(s,NAMES)
        bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(args[0]).resolve()))
        o=bpy.context.scene
        verify_preserved(snapshot(o),b,o)
