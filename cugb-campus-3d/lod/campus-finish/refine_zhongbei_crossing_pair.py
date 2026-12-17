"""Restore the opposite Zhongbei crossing's stripes and both half-width chevrons."""
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

Z2="中北路斑马线 · 2"
Z3="中北路斑马线 · 3"
COLOR="全景可见蓝黄白小格收边"
FLAG="082地面校核"
SOURCE="校方 6664836/f,b 及相邻立方体面；原像测节距见 34007 z19/198502/431579"
PITCH=1.06
N=11
BAR=.5
PATTERN=5

def world(o):
    return [o.matrix_world@p.co for p in o.data.vertices]

def extent(o):
    p=world(o)
    y0,y1=min(v.y for v in p),max(v.y for v in p)
    west=[v.x for v in p if abs(v.y-y0)<.0001]
    east=[v.x for v in p if abs(v.y-y1)<.0001]
    return y0,y1,(min(west)+max(west))/2,(min(east)+max(east))/2

def _surface(s,replaced):
    points=[];faces=[];names=[]
    for o in s.objects:
        if o.type!="MESH" or o.hide_render or not o.visible_get() or o in replaced or o.name.startswith(("中心漆","中心线两侧","断口清楚")):continue
        bs=[o.matrix_world@Vector(v) for v in o.bound_box]
        if any(max(v[i] for v in bs)<a or min(v[i] for v in bs)>b for i,a,b in [(0,123.,138.),(1,191.6,208.),(2,-.09,.23)]):continue
        p=world(o);remap={}
        for f in o.data.polygons:
            vs=[p[j] for j in f.vertices]
            if any(max(v[i] for v in vs)<a or min(v[i] for v in vs)>b for i,a,b in [(0,123.,138.),(1,191.6,208.),(2,-.09,.23)]):continue
            idx=[]
            for j in f.vertices:
                if j not in remap:
                    remap[j]=len(points);points.append(p[j])
                idx.append(remap[j])
            faces.append(idx);names.append(o.name)
    tree=BVHTree.FromPolygons(points,faces)
    def z(x,y):
        p,n,i,d=tree.ray_cast(Vector((x,y,.19)),Vector((0,0,-1)),.24)
        if p is None or not(-.045<p.z<.084) or n.z<.80:
            raise ValueError(("Paint path not flush",round(x,3),round(y,3),p, names[i] if i is not None else None))
        return p.z+.0045
    return z

def _append(v,f,p):
    i=len(v);v.extend(p)
    s=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))
    face=tuple(range(i,i+len(p)))
    f.append(face if s>0 else face[::-1])

CUTS=("东侧 · 日常步道","东侧 · 馆前接入铺面")
APRON="校史馆 · 南侧过街平铺接驳"

def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)

def _approach(s,bottom,top,c0,c1):
    # Grade only the crosswalk's east pavement lip. The outer paved aisle
    # from x=137.82 onward is a fixed control at the museum wall.
    control=[]
    for name in CUTS:
        o=s.objects[name]
        old=o.data
        a=old.copy()
        bm=bmesh.new()
        bm.from_mesh(a)
        mat=o.matrix_world;inv=mat.inverted()
        # Straight XY breaklines subdivide old coarse tiles; otherwise one
        # moved edge would distort facade-side slabs well outside the ramp.
        xs=(133.175,136.62,136.90,137.18,137.48,137.82)
        ys=(190.20,190.45,190.70,190.95,191.20,191.47,195.54,195.80,196.06,196.32,196.58,196.82)
        assert mat.to_3x3().determinant()>0
        for axis,cuts in ((0,xs),(1,ys)):
            n=[0.,0.,0.];n[axis]=1.
            for e in cuts:
                loc=[0.,0.,0.];loc[axis]=e
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                    plane_co=inv@Vector(loc),plane_no=mat.to_3x3().transposed()@Vector(n),dist=.00001)
        change=0
        for v in bm.verts:
            p=mat@v.co
            x,y,z=p
            if not(133.175-.005<x<137.82 and 190.20<y<196.82) or z<=.0608:continue
            t=(1-smooth((x-136.62)/(137.82-136.62)))*smooth((y-190.20)/(191.47-190.20))*(1-smooth((y-195.54)/(196.82-195.54)))
            if t>0.:
                p.z=z-(z-.0608)*t
                v.co=inv@p
                change+=1
        if change<15:bm.free(); raise ValueError(("Missing ramp breaklines",name,change))
        bm.normal_update()
        bm.to_mesh(a);bm.free();a.update()
        assert not a.validate(verbose=False)
        control.append((o,old,a))
    # Span plus skirt above adjusted pavement; painted ground is sampled
    # again after the repair, not assumed to follow this design plane.
    a=bpy.data.meshes.new(APRON)
    lo,hi=bottom-.098,top+.70
    base_yz=.0620
    def z_at(y):
        return base_yz-(base_yz-.06095)*(1-smooth((y-lo)/.165))-(base_yz-.06095)*smooth((y-(hi-.12))/.12)
    xy=[]
    for i in range(27):
        y=lo+(hi-lo)*i/26
        c=c0+(c1-c0)*(y-bottom)/(top-bottom)
        xy.extend([(c-5.72,y,z_at(y)),(c+5.92,y,z_at(y))])
    a.from_pydata(xy,[],[(i,i+1,i+3,i+2) for i in range(0,len(xy)-2,2)])
    a.materials.append(s.objects["中北路 · 路面细骨料"].data.materials[0])
    a.update()
    o=bpy.data.objects.new(APRON,a)
    group=s.objects[CUTS[0]].users_collection[0]
    group.objects.link(o)
    for target,old,changed in control:target.data=changed
    o[FLAG]=SOURCE
    bpy.context.view_layer.update()
    return o,control

LEFT=("西侧 · 日常步道","西侧 · 林下步道","西侧 · 收边砖","西侧 · 深色伸缩缝","西侧 · 倒角分块缘石","西侧 · 倒角分块缘石.001","西侧 · 倒角分块缘石.002")
APRLEFT="校史馆 · 北侧过街西半落坡"

def _north_trim(s,y0,cx):
    controls=[]
    for name in LEFT:
        o=s.objects[name]; old=o.data
        a=old.copy()
        bm=bmesh.new();bm.from_mesh(a)
        mat=o.matrix_world;inv=mat.inverted()
        xs=(123.32,123.60,123.88,124.17,124.51,127.83)
        ys=(y0-1.39,y0-1.16,y0-.94,y0-.76,y0-.52,y0-.26,y0)
        for axis,cuts in ((0,xs),(1,ys)):
            n=[0.,0.,0.];n[axis]=1.
            for e in cuts:
                loc=[0.,0.,0.];loc[axis]=e
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                    plane_co=inv@Vector(loc),plane_no=mat.to_3x3().transposed()@Vector(n),dist=.00001)
        count=0
        for v in bm.verts:
            p=mat@v.co
            x,y,z=p
            if not(123.32<x<127.83 and y0-1.39<y<y0) or z<=.0608:continue
            t=smooth((x-123.32)/(124.51-123.32))*smooth((y-(y0-1.39))/.63)
            if t>0.:
                p.z=z-(z-.0608)*t
                v.co=inv@p;count+=1
        if not count:
            bm.free()
            bpy.data.meshes.remove(a)
            continue
        bm.normal_update();bm.to_mesh(a);bm.free();a.update()
        assert not a.validate(verbose=False)
        controls.append((o,old,a))
    if len(controls)<3:raise ValueError("Missing west landing interfaces")
    a=bpy.data.meshes.new(APRLEFT)
    v=[(x,y,.0620) for y in (y0-.759,y0-.011) for x in (cx-5.91,cx+.052)]
    a.from_pydata(v,[],[(0,1,3,2)])
    a.materials.append(s.objects["中北路 · 路面细骨料"].data.materials[0]);a.update()
    o=bpy.data.objects.new(APRLEFT,a)
    s.objects[LEFT[0]].users_collection[0].objects.link(o)
    for target,old,changed in controls:target.data=changed
    o[FLAG]=SOURCE
    bpy.context.view_layer.update()
    return o,controls

def _restore(repaired):
    o,ctrl=repaired
    for t,old,changed in ctrl:
        t.data=old
        if changed.users==0:bpy.data.meshes.remove(changed)
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.update()

def apply_zhongbei_crossing_pair(s):
    o=s.objects[Z2]
    if o.get(FLAG):return verify_zhongbei_crossing_pair(s)
    a,b,ca,cb=extent(o)
    n0,n1,na,nb=extent(s.objects[Z3])
    if abs(a-191.65)>.01 or abs(b-194.75)>.01 or len(o.data.polygons)!=7 or abs(n0-207.45)>.01:
        raise ValueError(("Legacy crossing stations changed",a,b,n0,n1))
    colors=[m for m in s.objects if m.name.startswith(COLOR)]
    if len(colors)!=3 or any(len(k.data.polygons)!=16 for k in colors):raise ValueError("Legacy trim mesh changed")
    repaired=[_approach(s,a,b,ca,cb)]
    try:
        repaired.append(_north_trim(s,n0,na))
        z=_surface(s,[o]+colors)
        new={}
        p=[];f=[]
        for k in range(N):
            x=(k-(N-1)/2)*PITCH
            i=len(p)
            for j in range(8):
                t=j/7;y=(1-t)*a+t*b;c=(1-t)*ca+t*cb+x
                for m in (c-BAR/2,c+BAR/2):
                    p.append((m,y,z(m,y)))
                if j:
                    h=i+2*j
                    f.append((h-2,h-1,h+1,h))
        new[o]=(p,f)
        col_y=s.objects["断口清楚的两道黄线"].data.materials[0]
        glyph={
            "yellow":[(0,0),(1,0),(.51,.43)],
            "blue":[(0,0),(.51,.43),(.51,1),(0,.57)],
            "white":[(1,0),(1,.57),(.51,1),(.51,.43)]
        }
        for owner in colors:
            mat=owner.data.materials[0]
            key="yellow" if mat==col_y else "blue" if mat.name.startswith("过街收边蓝") else "white"
            p=[];f=[]
            # 082/f looks south: its image-left is east, and the color follows the north bank.
            # 082/b looks north: its image-left is west, and the color follows the south bank.
            for y,x,sx,dy in ((b,cb,1,1),(n0,na,-1,-1)):
                for k in range(PATTERN):
                    pp=[]
                    for u,v in glyph[key]:
                        xx=x+sx*(.10+(PATTERN-k-u)*1.15);yy=y+dy*(.018+v*.72)
                        pp.append((xx,yy,z(xx,yy)+.0007))
                    _append(p,f,pp)
            new[owner]=(p,f)
    except Exception:
        for repair in reversed(repaired):_restore(repair)
        raise
    # The regraded ramp is retained only after all paint support samples pass.
    for obj,(p,f) in new.items():
        old=obj.data
        inv=obj.matrix_world.inverted()
        m=bpy.data.meshes.new(obj.name+" · 082两侧核对")
        m.from_pydata([inv@Vector(v) for v in p],[],f)
        m.materials.append(old.materials[0])
        if m.validate(verbose=False):raise ValueError(obj.name)
        m.update()
        obj.data=m
        obj[FLAG]=SOURCE
    bpy.context.view_layer.update()
    return verify_zhongbei_crossing_pair(s)

def verify_zhongbei_crossing_pair(s):
    o=s.objects[Z2];a,b,ca,cb=extent(o)
    assert o.get(FLAG)==SOURCE and len(o.data.polygons)==77
    v=world(o)
    for y in (a,b):
        xs=[p.x for p in v if abs(p.y-y)<.0001]
        assert len(xs)==22 and abs(max(xs)-min(xs)-11.1)<.0001
    assert abs(a-191.65)<.002 and abs(b-194.75)<.002
    apron=s.objects.get(APRON)
    assert apron and apron.get(FLAG)==SOURCE and s.objects[APRLEFT].get(FLAG)==SOURCE
    terrain=_surface(s,[o,s.objects[Z3]]+[m for m in s.objects if m.name.startswith(COLOR)])
    for y in (191.76,192.5,193.6,194.7,195.3):
        for x in (125.36,126.56,129.9,132.3,134.6,136.15):
            assert .057<terrain(x,y)<.075,(x,y)
    n0,n1,na,nb=extent(s.objects[Z3])
    cs=[m for m in s.objects if m.name.startswith(COLOR)]
    assert len(cs)==3
    for o in cs:
        assert o.get(FLAG)==SOURCE and len(o.data.polygons)==10
        vs=world(o)
        ca_count=na_count=0
        for f in o.data.polygons:
            for j in f.vertices:
                p=vs[j]
                if p.y<200.:
                    assert p.x>cb+.09 and b+.01<p.y<b+.75
                else:
                    assert p.x<na-.09 and n0-.75<p.y<n0-.01
            if f.center.y<200:ca_count+=1
            else:na_count+=1
        assert ca_count==na_count==5
    return {"south_zebra_m":11.1,"south_bar_count":11,"sets_each_inner_half":5,"trim_surfaces":30,
            "keep_base_length":3.1}

if __name__=="__main__":
    import sys
    args=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    print("ZHONGBEI-PAIR",verify_zhongbei_crossing_pair(s) if args[0]=="verify" else apply_zhongbei_crossing_pair(s),flush=True)
    if args[0]!="verify":
        if args[0]==bpy.data.filepath:raise ValueError("Do not overwrite input")
        bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
