"""Four observed zebra banks at the Yaolan–Zhongbei junction, with flush landings."""
from math import ceil
import bpy
import bmesh
from pathlib import Path
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yaolan_junction import evaluated_ground_mesh

COL="摇篮路口 · 四向斑马线"
FLAG="摇篮路口 · 航影标线"
SOURCE="34007/41468 原瓦片 z19 rows198503–198504 col431579；Esri 当前影像；校方085/f,r,b,l"
BASE="中北路斑马线 · 1"
DECK="摇篮路口 · 过街落坡"
AXES="NESW"
DNAME={"N":"北","E":"东","S":"南","W":"西"}
# (transverse center, visible near/far ends) measured in the respective native frame.
# E primarily uses 41468 with the 11th short end corroborated in 34007 and pano 085/b.
# The model transfer moves the imaged intersection center to the mapped center, not
# every line to an independent assumed survey coordinate.
TRACE={
    'N': ((127.37, 127.54, 132.82), (128.44, 127.57, 132.75), (129.47, 127.6, 133.03), (130.54, 127.64, 132.99), (131.54, 127.64, 132.99), (132.57, 127.64, 133.06), (133.64, 127.64, 133.13), (134.67, 127.78, 133.06), (135.74, 127.85, 133.1), (136.82, 127.85, 133.17), (137.84, 127.92, 133.27), (138.92, 127.99, 133.38), (139.99, 127.99, 132.29), (141.12, 128.13, 129.98)),
    'S': ((126.78, 113.76, 115.68), (127.8, 111.8, 115.93), (128.95, 110.75, 115.82), (129.98, 110.71, 115.93), (131.03, 110.75, 115.72), (132.08, 110.85, 116.03), (133.13, 110.82, 116.07), (134.18, 110.71, 116.1), (135.25, 110.82, 116.1), (136.3, 110.82, 116.21), (137.38, 110.75, 116.17), (138.4, 112.29, 115.86), (139.4, 112.95, 116.24), (140.48, 112.22, 116.07), (141.55, 112.64, 116.31)),
    'W': ((116.37, 124.23, 126.68), (117.42, 121.43, 126.68), (118.47, 121.53, 126.61), (119.5, 121.39, 126.64), (120.57, 121.39, 126.5), (121.65, 121.32, 126.54), (122.7, 121.32, 126.57), (123.75, 121.32, 126.61), (124.82, 122.51, 126.71), (125.9, 122.55, 126.64), (126.95, 122.76, 126.57), (128.02, 123.88, 126.64), (129.17, 124.79, 126.75)),
    'E': ((117.59, 139.57, 142.26), (118.77, 139.53, 143.31), (119.74, 139.18, 143.31), (120.72, 139.08, 144.4), (121.77, 139.25, 144.47), (122.89, 139.39, 144.08), (123.92, 139.15, 144.26), (124.94, 139.29, 143.35), (125.99, 139.29, 143.42), (127.14, 139.22, 143.84), (128.37, 139.22, 140.62)),
}
SHIFT={"N":(-3.74,-2.39,-.030), "S":(-3.74,-2.39,-.018),
       "W":(-2.39,-3.74,.014),  "E":(-2.93,-.79,.017)}
WIDTH=.48
# Fixed tree wells/stems from the 6fd3 assembly. The terrain does not traverse them.
# Clearance includes the original planter rim, before clipping the white paint.
ROOTS=((126.74,129.,.57,.74),(134.69,129.47,.57,.75),(131.,114.16,.33,.34),
       (131.,125.06,.32,.32),(144.55,114.90,.53,.54),(144.85,125.44,.54,.54))
GUIDES=("慢行栏杆 · ","护栏脚 · ")
PATHS=("西侧 · ","东侧 · ","摇篮路 · 降坡压边","转角扇形收边","转角扇形地砖")
PATH_WORDS=("步道","道牙","缘石","伸缩缝","收边砖","铺面","侧收口","降坡","扇形","地砖")

def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)

def stations(a,b,step):
    n=max(1,ceil((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]

def xy(t,l,d):
    return (t,l) if d in "NS" else (l,t)

def transformed(d):
    ts,ls,slope=SHIFT[d]
    return [(t+ts,a+ls,b+ls,slope) for t,a,b in TRACE[d]]

def t_at(t,a,b,k,l):
    return t+k*(l-(a+b)*.5)

def inside_root(x,y,grow=0.):
    return any(abs(x-p)<wx+grow and abs(y-q)<wy+grow for p,q,wx,wy in ROOTS)

def side(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def hull(coords):
    pts=sorted(set(coords))
    h=[]
    for seq in (pts,pts[::-1]):
        s=[]
        for p in seq:
            while len(s)>=2 and side(s[-2],s[-1],p)<=1.e-10:s.pop()
            s.append(p)
        h.extend(s[:-1])
    return h

def edges(lp):
    return zip(lp,lp[1:]+lp[:1])

def hull_margin(lp,x,y):
    return min(side(a,b,(x,y))/((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
               for a,b in edges(lp))

def bounds(lp):
    xs=[x for x,y in lp];ys=[y for x,y in lp]
    return (min(xs),max(xs),min(ys),max(ys))

def footprint(d):
    ps=[]
    for t,a,b,k in transformed(d):
        for l in (a-.50,b+.50):
            u=t_at(t,a,b,k,l)
            for r in (-.50,.50):ps.append(xy(u+r,l,d))
    if d=="S":
        # Original old cross-junction paving must not leave a visible
        # shoulder/stone wedge between the stripes and its center. This
        # inner tie lies under the visually continuous junction seen in both
        # vintages; the short outward tie narrows onto the retained road.
        ps.extend(((123.25,114.16),(124.15,116.00),(137.08,116.00),(138.12,114.17),
                   (128.22,105.75),(133.73,105.75)))
    return hull(ps)

def clipping(poly,border):
    for a,b in edges(border):
        old=poly
        poly=[]
        if not old:return poly
        for u,v in edges(old):
            d=side(a,b,u);e=side(a,b,v)
            if d>=-1e-9:poly.append(u)
            if (d>=-1e-9)!=(e>=-1e-9):
                t=d/(d-e)
                poly.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
    clean=[]
    for q in poly:
        if not clean or max(abs(q[j]-clean[-1][j]) for j in (0,1))>1.e-7:clean.append(q)
    if len(clean)>1 and max(abs(clean[0][j]-clean[-1][j]) for j in (0,1))<1.e-7:clean.pop()
    return clean

def paint_mesh(c,name,verts,faces,mat,offset=None):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    if m.validate(verbose=False):raise ValueError(("Invalid mesh",name))
    m.materials.append(mat);m.update()
    if offset is not None:return m
    o=bpy.data.objects.new(name,m);c.objects.link(o)
    return o

def floorpart(c,d,lp,mat):
    x0,x1,y0,y1=bounds(lp);v=[];f=[]
    xs=sorted(set(stations(x0,x1,.39)+[x+u*w for x,y,w,l in ROOTS for u in (-1,1) if x0<x+u*w<x1]))
    ys=sorted(set(stations(y0,y1,.39)+[y+u*l for x,y,w,l in ROOTS for u in (-1,1) if y0<y+u*l<y1]))
    pmap={}
    for a,b in zip(xs,xs[1:]):
        for q,r in zip(ys,ys[1:]):
            if inside_root((a+b)/2,(q+r)/2):continue
            pp=clipping([(a,q),(b,q),(b,r),(a,r)],lp)
            if len(pp)<3 or sum(a[0]*b[1]-b[0]*a[1] for a,b in edges(pp))<1.e-7:continue
            idx=[]
            for x,y in pp:
                key=(round(x,6),round(y,6))
                if key not in pmap:pmap[key]=len(v);v.append((x,y,.06185+.00016*AXES.index(d)))
                idx.append(pmap[key])
            if len(set(idx))==len(idx):f.append(tuple(idx))
    o=paint_mesh(c,DECK+" · "+DNAME[d],v,f,mat)
    o[FLAG]=SOURCE
    solid=o.modifiers.new("落坡接地厚度","SOLIDIFY")
    solid.thickness=.090;solid.offset=-1.
    return o

def coords(o):
    return [o.matrix_world@p.co for p in o.data.vertices]

def overlap(pp,limits):
    return all(min(p[i] for p in pp)<=b and max(p[i] for p in pp)>=a for i,a,b in limits)

def grade(s,shapes):
    """Lower only the old pavement/prism portions interrupting the four new landings."""
    rs=[]
    bds={d:bounds(q) for d,q in shapes.items()}
    for o in s.objects:
        if o.type!="MESH" or not o.name.startswith(PATHS) or not any(k in o.name for k in PATH_WORDS):continue
        if o.hide_render or not o.visible_get():continue
        M=o.matrix_world;inv=M.inverted();p=coords(o)
        ds=[d for d,x in bds.items() if overlap(p,[(0,x[0]-1,x[1]+1),(1,x[2]-1,x[3]+1),(2,.058,.24)])]
        if not ds:continue
        # Local bisection by those ranges only, not the unchanged 85 m sidewalks.
        bm=bmesh.new();bm.from_mesh(o.data)
        for d in ds:
            x0,x1,y0,y1=bds[d]
            for k,a,b,lo,hi in ((0,x0,x1,y0,y1),(1,y0,y1,x0,x1)):
                n=[0.,0.,0.];n[k]=1.
                cuts=stations(a-.7,b+.7,.36)
                for cx,cy,rx,ry in ROOTS:
                    p,u=(cx,cy) if k==0 else (cy,cx)
                    r,other=(rx,ry) if k==0 else (ry,rx)
                    if u+other<lo-.8 or u-other>hi+.8:continue
                    cuts.extend(e for e in (p-r-.02,p-r+.02,p+r-.02,p+r+.02) if a-.7<e<b+.7)
                for e in sorted(set(cuts)):
                    q=[0.,0.,0.];q[k]=e
                    geom=set()
                    for pf in list(bm.faces):
                        if len(pf.verts)<3:continue
                        vs=[M@v.co for v in pf.verts]
                        if (min(t[k] for t in vs)+.00003<e<max(t[k] for t in vs)-.00003
                            and overlap(vs,[(1-k,lo-.8,hi+.8)])):
                            geom.add(pf);geom.update(pf.verts);geom.update(pf.edges)
                    if geom:bmesh.ops.bisect_plane(bm,geom=list(geom),plane_co=inv@Vector(q),
                        plane_no=M.to_3x3().transposed()@Vector(n),dist=.000025)
        count=0
        for v in bm.verts:
            p=M@v.co;x,y,z=p
            if z<=.0588 or inside_root(x,y):continue
            # A flat 0.14 m collar before the tie-out, so no sampled paint
            # is supported by the old 100-mm kerb. Protect fixed tree islands.
            k=max(hull_margin(shapes[d],x,y) for d in ds)
            if k<-.82:continue
            f=smooth((k+.82)/.66)
            if f>.0005:
                p.z=z-(z-.0588)*f;v.co=inv@p;count+=1
        if not count:
            bm.free();continue
        bm.normal_update();a=o.data.copy();bm.to_mesh(a);bm.free();a.update()
        if a.validate(verbose=False):raise ValueError(o.name)
        rs.append((o,o.data,a,count))
    if len(rs)<4:raise ValueError(("Not enough old landing interfaces",len(rs)))
    return rs

def islands(o):
    p=coords(o);u=[[] for _ in p]
    for e in o.data.edges:
        a,b=e.vertices;u[a].append(b);u[b].append(a)
    bag=set(range(len(p)))
    while bag:
        q=[bag.pop()]
        for i in q:
            for j in u[i]:
                if j in bag:bag.remove(j);q.append(j)
        yield q,[p[i] for i in q]

def trim_rails(s,ny):
    out=[]
    for o in s.objects:
        if o.type!="MESH" or not o.name.startswith(GUIDES):continue
        ids=[]
        for seq,pts in islands(o):
            lo=min(v.y for v in pts);hi=max(v.y for v in pts)
            if not 128.72<=lo<=131.65 or hi>132.4:continue
            x=sum(v.x for v in pts)/len(pts);y=sum(v.y for v in pts)/len(pts)
            if hull_margin(ny,x,y)>=-.20:ids.extend(seq)
        if not ids:continue
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS')
        a=o.data.copy();bm.to_mesh(a);bm.free();a.update()
        if a.validate(verbose=False):raise ValueError(o.name)
        out.append((o,o.data,a,len(ids)))
    return out

def bvh(s):
    ps=[];fs=[];obj=[];graph=bpy.context.evaluated_depsgraph_get()
    lim=[(0,116.8,145.9),(1,105.1,132.),(2,-.09,.24)]
    for o in s.objects:
        if o.type!="MESH" or o.name==BASE or not o.visible_get() or o.hide_render:continue
        if o.get(FLAG) and not o.name.startswith(DECK):continue
        bb=[o.matrix_world@Vector(t) for t in o.bound_box]
        if not overlap(bb,lim):continue
        data=evaluated_ground_mesh(o,graph)
        v=[o.matrix_world@p.co for p in data.vertices];mapping={}
        for f in data.polygons:
            rr=[v[i] for i in f.vertices]
            if not overlap(rr,lim):continue
            fl=[]
            for i in f.vertices:
                if i not in mapping:mapping[i]=len(ps);ps.append(v[i])
                fl.append(mapping[i])
            fs.append(fl);obj.append(o.name)
    return BVHTree.FromPolygons(ps,fs),obj

def sample(q,x,y):
    b,who=q
    p,n,i,t=b.ray_cast(Vector((x,y,.238)),Vector((0,0,-1)),.329)
    return (p.z,n.z,who[i]) if p is not None else (None,None,None)

def surface_z(q,x,y):
    z,n,o=sample(q,x,y)
    if z is None or not(.051<z<.075) or n<.78:
        raise ValueError(("Raised/missing support",round(x,3),round(y,3),z,o))
    return z+.004

def drawing(d,support):
    v=[];f=[];splits=0;bad=[]
    for t,a,b,k in transformed(d):
        per=[]
        ss=stations(a,b,.20)
        for aa,bb in zip(ss,ss[1:]):
            q=[]
            for l,ssn in ((aa,-1),(aa,1),(bb,1),(bb,-1)):
                q.append(xy(t_at(t,a,b,k,l)+ssn*WIDTH/2,l,d))
            mid=(sum(x for x,y in q)/4,sum(y for x,y in q)/4)
            if any(inside_root(x,y,.065) for x,y in q+[mid]):
                splits+=1
                continue
            try:
                surface_z(support,*mid)
                r=[(x,y,surface_z(support,x,y)) for x,y in q]
            except ValueError as error:
                bad.append(error.args[0])
                continue
            p=len(v)
            v.extend(r)
            per.append(p)
            loc=tuple(range(p,p+4))
            f.append(loc if side(q[0],q[1],q[2])>0 else loc[::-1])
        if len(per)<3 and not bad:raise ValueError(("Unsupported measured stripe",d,t,a,b))
    return v,f,splits,bad

def apply_yaolan_four_crossings(s):
    if s.collection.children.get(COL):return verify_yaolan_four_crossings(s)
    if "摇篮路口 · 连续实景路幅" not in s.objects:raise ValueError("Apply Yaolan junction landing before the crossings")
    marker=s.objects[BASE]
    v=coords(marker)
    if len(marker.data.polygons)!=7 or abs(min(p.y for p in v)-119.15)>.015:
        raise ValueError("Unexpected form of existing central placeholder")
    material=marker.data.materials[0]
    mat=s.objects["摇篮路口 · 连续实景路幅"].data.materials[0]
    shapes={d:footprint(d) for d in AXES}
    fixes=grade(s,shapes);segments=trim_rails(s,shapes["N"])
    em=marker.data
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["影像依据"]=SOURCE
    c["保留树位"]="坡口只局部切分，条带到原树池回缩，未把模板画进树干"
    c["中心误置"]="原在路口中心的旧七白条换成北侧真实横道；其他三条单独对象。"
    try:
        for o,old,a,n in fixes+segments:o.data=a
        for d in AXES:floorpart(c,d,shapes[d],mat)
        bpy.context.view_layer.update()
        q=bvh(s)
        vv={d:drawing(d,q) for d in AXES}
        bad=[(d,p) for d in AXES for p in vv[d][3]]
        if bad:
            from collections import Counter
            raise ValueError(("Unsafe/raised crossing support",len(bad),Counter((d,p[-1]) for d,p in bad),bad[:8],
                              {d:[b for bank,b in bad if d==bank][-4:] for d in AXES}))
        inv=marker.matrix_world.inverted()
        for d in AXES:
            p,f,skips,_=vv[d]
            if d=="N":
                o=marker
                o.data=paint_mesh(c,BASE+" · 北口",[inv@Vector(v) for v in p],f,material,offset=True)
            else:o=paint_mesh(c,"摇篮路口 · "+DNAME[d]+"侧斑马线",p,f,material)
            o[FLAG]=SOURCE
            o["实景读取条数"]=len(TRACE[d])
            o["树池让位单元"]=skips
        bpy.context.view_layer.update()
        return verify_yaolan_four_crossings(s)
    except Exception:
        marker.data=em
        for k in (FLAG,"实景读取条数","树池让位单元"):
            if k in marker:del marker[k]
        for o,old,a,n in fixes+segments:
            o.data=old
            if a.users==0:bpy.data.meshes.remove(a)
        for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
        bpy.context.view_layer.update()
        raise

def verify_yaolan_four_crossings(s):
    c=s.collection.children[COL]
    assert len(c.objects)==7
    q=bvh(s)
    report={}
    for d in AXES:
        o=s.objects[BASE if d=="N" else "摇篮路口 · "+DNAME[d]+"侧斑马线"]
        assert o.get(FLAG)==SOURCE and o.get("实景读取条数")==len(TRACE[d])
        p=coords(o)
        assert p and all(not inside_root(v.x,v.y) and .054<v.z<.080 for v in p)
        if d=="N":assert min(v.y for v in p)>124.6
        if d=="S":assert max(v.y for v in p)<114.3
        if d=="W":assert max(v.x for v in p)<123.1
        if d=="E":assert min(v.x for v in p)>137.8
        # Check mesh strips plus a cross-mark sample, entirely separate from the render.
        for f in o.data.polygons:
            rr=[p[i] for i in f.vertices]
            center=sum(rr,Vector())/len(rr)
            z=surface_z(q,center.x,center.y)
            assert abs(center.z-z)<.0045,(d,tuple(center),z)
        report[DNAME[d]]=(len(TRACE[d]),len(o.data.polygons))
    join=0
    for ya,a,b in ((114.26,124.1,137.7),(114.65,124.1,137.7),
                   (115.02,124.1,137.7),(115.50,124.1,137.7),(105.56,128.6,133.4),
                   (107.12,128.6,133.4),(108.65,128.60,133.4)):
        for x in stations(a,b,.17):
            if inside_root(x,ya,.04):continue
            z,n,hit=sample(q,x,ya)
            if not (hit in ("中北路","摇篮路口 · 连续实景路幅",DECK+" · 南")
                    and .050<z<.075 and n>.9):
                raise ValueError(("Southern asphalt seam not covered",round(x,2),ya,z,hit))
            join+=1
    return {"bars_quads":report,"landing_meshes":4,"southern_join_probes":join,
            "preserved_tree_notch_quads":sum((s.objects[BASE if d=="N" else "摇篮路口 · "+DNAME[d]+"侧斑马线"].get("树池让位单元",0)) for d in AXES)}

if __name__=="__main__":
    import sys
    a=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    if a[0]=="verify":print("YAOLAN FOUR REOPEN",verify_yaolan_four_crossings(s),flush=True)
    else:
        print("YAOLAN FOUR",apply_yaolan_four_crossings(s),flush=True)
        if a[0]==bpy.data.filepath:raise ValueError("Do not overwrite input")
        bpy.ops.wm.save_as_mainfile(filepath=a[0],compress=True)
