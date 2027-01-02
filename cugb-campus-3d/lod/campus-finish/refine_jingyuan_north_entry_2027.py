"""Real Jingyuan north approach: measured source boundaries, dual-station evidence."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from jingyuan_bamboo_walk import NAMES
from refine_diagonal_grove import FLOOR
from refine_dongxu_sward import signed_clearance
from refine_east_basket_east_seats_2027 import sig
COL='晶园 · 实景北口踏板与连续草岸 2027'
GRASS='晶园北口 · 原边界外的实见草岸'
TILES='晶园北口 · 双列接续灰踏板'
ROAD='东门斜路 · 连续车步共享灰面'
OLD=NAMES['tiles'];TURF=NAMES['turf']
Z=.057;W=1.12

def road_edge(scene,y):
    o=scene.objects[ROAD];v=[o.matrix_world@w.co for w in o.data.vertices];xs=[]
    for e in o.data.edges:
        a,b=[v[i] for i in e.vertices]
        if abs(a.y-b.y)>1e-6 and min(a.y,b.y)<=y<=max(a.y,b.y):
            xs.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    assert len(xs)>0 and 396<min(xs)<417,(y,xs)
    return min(xs)
def east_old(y):return 413.524+(396.783-413.524)*(y-91.467)/(102.246-91.467)
def plan(scene):
    a,b=94.80,111.0
    right=[(road_edge(scene,y)-.018,y) for y in [a,*[95+i*.5 for i in range(32)],b] if a<=y<=b]
    # Remove redundant last station.
    right=list(dict.fromkeys(right));return [(east_old(a),a),*right,(396.15,b),(394.1,109.0),(393.40,107.5),(393.40,102.20),(396.783,102.20),(396.783,102.246)]
def centers(scene):
    return [(394.,103.),(394.28,105.35),(395.58,107.80),(397.15,109.0),(399.28,109.75),(road_edge(scene,110.)-.025,110.)]
def path_rows(scene):
    ps=list(map(Vector,centers(scene)));out=[]
    for i,(a,b) in enumerate(zip(ps,ps[1:])):
        A=ps[max(0,i-1)];B=ps[min(len(ps)-1,i+2)];L=(b-a).length
        m=(b-A).normalized()*L;n=(B-a).normalized()*L;count=max(1,round(L/.54))
        for j in range(count):
            t=j/count;t2=t*t;t3=t2*t;out.append(a*(2*t3-3*t2+1)+b*(-2*t3+3*t2)+m*(t3-2*t2+t)+n*(t3-t2))
    out.append(ps[-1]);rows=[]
    for i,p in enumerate(out):
        t=(out[min(i+1,len(out)-1)]-out[max(i-1,0)]).normalized();n=Vector((-t.y,t.x))
        if i==0:n=Vector((-1,0))  # old dual-row tangent
        rows.append((p,n))
    return rows

def ray(scene,dg,p,z=.20):
    ok,q,_,_,o,_=scene.ray_cast(dg,Vector((*p,z)),Vector((0,0,-1)),distance=z+.10);return (o,q.z) if ok else (None,None)
def mesh(c,name,v,f,m):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();assert not me.validate()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);return o
def prism(v,f,poly,bottom,top):
    a=len(v);n=len(poly);v.extend([(*p,z) for z in (bottom,top) for p in poly]);f.append(tuple(a+i for i in reversed(range(n))));f.append(tuple(a+n+i for i in range(n)))
    for i in range(n):
        j=(i+1)%n;f.append((a+i,a+j,a+j+n,a+i+n))
def turf_samples(poly):
    for ix in range(392,415):
        for iy in range(94,112):
            x,y=ix+.35,iy+.35
            if signed_clearance(x,y,poly)>.16:yield (x,y)
def tile_polys(scene):
    rows=path_rows(scene);result=[]
    for i,((a,n),(b,m)) in enumerate(zip(rows,rows[1:])):
        for sign in (-1,1):
            L,R=(sign*.28-.265,sign*.28+.265)
            P=[a+n*L,a+n*R,b+m*R,b+m*L]
            # slight physical joints along run; native old end has 13mm clearance
            p0,p1,p2,p3=P
            P=[p0.lerp(p3,.025),p1.lerp(p2,.025),p2.lerp(p1,.025),p3.lerp(p0,.025)]
            if i==len(rows)-2:
                # Final tile edge exactly matches the old diagonal's true mesh boundary.
                P[2].x=road_edge(scene,P[2].y)-.006;P[3].x=road_edge(scene,P[3].y)-.006
            result.append(P)
    return result
def build(scene,layers):
    assert not bpy.data.collections.get(COL);base=scene.objects[FLOOR];old=scene.objects[OLD];road=scene.objects[ROAD];turf=scene.objects[TURF];poly=plan(scene);dg=bpy.context.evaluated_depsgraph_get()
    allowed=('OSM 校园地表',FLOOR,OLD,TURF)
    for p in turf_samples(poly):
        h,z=ray(scene,dg,p);assert h and h.name in allowed and -.025<z<.063,(p,h.name if h else None,z)
    ps=tile_polys(scene)
    for p in ps:
        q=sum(p,Vector((0,0)))/4
        h,z=ray(scene,dg,q);assert h and h.name in allowed and -.025<z<.063,(tuple(q),h.name if h else None,z)
    # Only new turf, independent original objects; no original turf mesh edits.
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原签名']=str(tuple(sig(o) for o in (base,old,road,turf)))
    c['范围']='020/b、021/f、022/r及34007/49999实见北端双列路；沿真实旧斜路西边接缝；仅实见草岸，无新围栏、树、牌或未知路径。'
    v=[];f=[];prism(v,f,poly,-.026,.0235);grass=mesh(c,GRASS,v,f,base.data.materials[0])
    v=[];f=[]
    for p in ps:prism(v,f,[tuple(q) for q in p],.003,Z)
    tiles=mesh(c,TILES,v,f,old.data.materials[0]);tiles['石板数']=len(ps)
    bpy.context.view_layer.update();return c
def check(scene,layers):
    c=bpy.data.collections[COL];grass=c.objects[GRASS];tiles=c.objects[TILES];base=scene.objects[FLOOR];old=scene.objects[OLD];road=scene.objects[ROAD];turf=scene.objects[TURF]
    assert c['原签名']==str(tuple(sig(o) for o in (base,old,road,turf)));dg=bpy.context.evaluated_depsgraph_get();v=0
    for o in (grass,tiles):
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;v+=vol;bm.free()
    n=0;g=0
    for p in turf_samples(plan(scene)):
        h,z=ray(scene,dg,p);assert h in (grass,tiles,old,base,turf) and .020<z<.063,(p,h.name if h else None,z);g+=1
    ps=tile_polys(scene);assert len(ps)==tiles['石板数']
    for p in ps:
        q=sum(p,Vector((0,0)))/4
        for k in (q,q.lerp(p[0],.65),q.lerp(p[2],.65)):
            h,z=ray(scene,dg,k);assert h==tiles and abs(z-Z)<.0003,(tuple(k),h.name if h else None,z);n+=1
    # Each column abuts existing east road at the final native mesh edge, no cap sticking into roadway.
    seam=0
    for p in ps[-2:]:
        q=p[2].lerp(p[3],.5);h,z=ray(scene,dg,(q.x-.020,q.y));assert h==tiles,(tuple(q),h.name if h else None)
        h,z=ray(scene,dg,(q.x+.025,q.y));assert h==road,(tuple(q),h.name if h else None);seam+=2
    # Real old end remains on both sides.
    for x in (393.72,394.28):
        h,z=ray(scene,dg,(x,102.95));assert h==old,(x,h.name if h else None)
        h,z=ray(scene,dg,(x,103.06));assert h==tiles,(x,h.name if h else None);seam+=2
    for y in (95.5,98.,101.,104.,107.,110.5):
        h,z=ray(scene,dg,(road_edge(scene,y)+.15,y));assert h==road,(y,h.name if h else None)
    ar=abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(plan(scene),plan(scene)[1:]+plan(scene)[:1])))/2
    length=sum((a[0]-b[0]).length for a,b in zip(path_rows(scene),path_rows(scene)[1:]))
    return {'new_closed_meshes':2,'new_grass_area_m2':round(ar,2),'new_path_length_m':round(length,2),'double_row_stones':len(ps),'tile_rays':n,'grass_rays':g,'seam_rays':seam,'road_outside_rays':6,'volume_m3':round(v,3)}
apply_jingyuan_north_entry_2027=build
check_jingyuan_north_entry_2027=check
