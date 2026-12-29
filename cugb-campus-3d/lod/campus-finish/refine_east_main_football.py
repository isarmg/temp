"""Photographed main eastern football field. Keep original mapped polygon and its visible source.
New native turf stripes, measured-from-image marking geometry and two static white goal forms.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_courts import source_perimeter, area
COL="东操场主场 · 横向草带与足球实景划线"
BASE="东操场"
OLD=BASE+" · 运动划线示意"
C=(339.05,-9.34);A=.028
W,L=63.3,105.6
Z=.15
TURF_Z=Z+.002
LINE_Z=Z+.006
N=14
GW=7.1
GOAL_H=2.38
def pos(x,y,z=Z):
    ca,sa=math.cos(A),math.sin(A)
    return Vector((C[0]+ca*x-sa*y,C[1]+sa*x+ca*y,z))
def local(p):
    ca,sa=math.cos(A),math.sin(A);x=p[0]-C[0];y=p[1]-C[1]
    return (ca*x+sa*y,-sa*x+ca*y)

def inside(x,y,r):
    b=False
    for (a,c),(d,e) in zip(r,r[1:]+r[:1]):
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a:b=not b
    return b

def controls(data):
    q,=[x for x in data["area_surfaces"] if x["key"]=="w992619538"]
    assert q["sport"]=="soccer" and q["name"]==BASE
    r=q["polygon"][0];n=0
    for s in (-1,1):
        for x in (-W/2,0,W/2):
            p=pos(x,s*L/2)
            assert inside(p.x,p.y,r);n+=1
        for x in (-GW/2,0,GW/2):
            p=pos(x,s*(L/2+1.70))
            assert inside(p.x,p.y,r);n+=1
    return n

def clip(poly,cut,above):
    def ok(p):return p[1]>=cut-1e-8 if above else p[1]<=cut+1e-8
    ans=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if ok(a):ans.append(a)
        if ok(a)!=ok(b):
            q=(cut-a[1])/(b[1]-a[1]);ans.append((a[0]+q*(b[0]-a[0]),cut))
    out=[]
    for q in ans:
        if not out or math.dist(q,out[-1])>1e-7:out.append(q)
    if len(out)>1 and math.dist(out[0],out[-1])<1e-7:out.pop()
    return out

def strips(outline):
    p=[local(q) for q in outline]
    ymin=min(q[1] for q in p);ymax=max(q[1] for q in p)
    bands=[]
    for j in range(N):
        lo=ymin+(ymax-ymin)*j/N;hi=ymin+(ymax-ymin)*(j+1)/N
        ring=clip(clip(p,lo,True),hi,False)
        assert len(ring)>2 and abs(area(ring))>.01
        bands.append(ring if area(ring)>0 else ring[::-1])
    assert abs(sum(area(q) for q in bands)-area(outline))<.03
    return bands

def mat(name,rgb,rough=.82,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    return m

def apply_east_main_football(scene,parent,data):
    assert controls(data)==12 and not bpy.data.collections.get(COL)
    src=scene.objects[BASE]
    outline=source_perimeter(src);bands=strips(outline)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["来源"]="Esri Wayback 41468 / 12718，19级198505–198507/431582–431583；校方体育场航视18091715umdw.png，2026雪景071723283eyc与2025东操场报道旁证。"
    c["范围"]="原东操场w992619538完整地块保留；横向绿带明暗条数与白线、球门等按影像拟合，非场地测绘、赛事验收。无新增围网，不动旧路及其他运动区。"
    greens=[mat("东场主草 · "+n,rgb) for n,rgb in (("深横带",(.113,.220,.093)),("浅横带",(.154,.281,.116)))]
    white=mat("东场主场 · 旧米白场线",(.74,.78,.67),.78)
    frame=mat("东场主场 · 银白球门",(.78,.80,.78),.42,.24)
    netmat=mat("东场主场 · 低反灰白网",(.69,.71,.68),.82)
    def mesh(name,v,f,m):
        o=bpy.data.objects.new("东场主场 · "+name,bpy.data.meshes.new(name));c.objects.link(o)
        o.data.from_pydata(v,[],f);o.data.update();o.data.materials.append(m)
        return o
    v=[];f=[]
    for p in bands:
        off=len(v);v.extend(tuple(pos(x,y,TURF_Z)) for x,y in p);f.append(tuple(range(off,len(v))))
    turf=mesh("十四横向绿带（原地块精确分区）",v,f,greens[0]);turf.data.materials.append(greens[1])
    for j,p in enumerate(turf.data.polygons):p.material_index=j%2
    # Original source remains visible beneath overlay, no hiding or editing
    # its geometry. Correct only the old generic marking overlay.
    old=scene.objects.get(OLD)
    if old:old.hide_render=old.hide_viewport=True
    def marking(name,pts,w=.115):
        v=[];f=[]
        for a,b in zip(pts,pts[1:]):
            a,b=Vector(a),Vector(b);t=b-a;n=Vector((-t.y,t.x)).normalized()*w/2
            off=len(v);v.extend(tuple(pos(q.x,q.y,LINE_Z)) for q in (a-n,b-n,b+n,a+n));f.append(tuple(range(off,off+4)))
        return mesh(name,v,f,white)
    def disk(name,x,y,r):
        return mesh(name,[tuple(pos(x+r*math.cos(i*math.tau/32),y+r*math.sin(i*math.tau/32),LINE_Z+.0005)) for i in range(32)],[tuple(range(32))],white)
    x,y=W/2,L/2
    marking("连续四界",[(-x,-y),(x,-y),(x,y),(-x,y),(-x,-y)])
    marking("完整中线",[(-x,0),(x,0)])
    marking("近实景圆形中圈",[(9.*math.cos(i*math.tau/144),9.*math.sin(i*math.tau/144)) for i in range(145)])
    disk("中点",0,0,.12)
    def tube(v,f,a,b,r,n=12):
        a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)))
        if u.length<1e-6:u=axis.cross(Vector((0,1,0)))
        u.normalize();w=axis.cross(u);off=len(v)
        v.extend(tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w)) for p in (a,b) for i in range(n))
        f.extend([tuple(off+i for i in range(n-1,-1,-1)),tuple(off+i for i in range(n,2*n))])
        f.extend((off+i,off+(i+1)%n,off+(i+1)%n+n,off+i+n) for i in range(n))
    for side in (-1,1):
        name="北" if side==1 else "南";end=side*y
        d=16.2
        marking(name+"端大禁区",[(-20.1,end),(-20.1,side*(y-d)),(20.1,side*(y-d)),(20.1,end)])
        marking(name+"端小禁区",[(-8.95,end),(-8.95,side*(y-5.3)),(8.95,side*(y-5.3)),(8.95,end)])
        r=9.;cut=d-11.;ax=math.sqrt(r*r-cut*cut)
        pts=[]
        for i in range(81):
            xx=-ax+2*ax*i/80
            pts.append((xx,side*(y-11-math.sqrt(max(0,r*r-xx*xx)))))
        marking(name+"端完整弧",pts)
        disk(name+"端可辨标点",0,side*(y-11),.10)
        yb=side*(y+1.62);z0=TURF_Z+.02;zh=Z+GOAL_H
        vv=[];ff=[]
        for s in (-1,1):
            u=s*GW/2
            tube(vv,ff,pos(u,end,z0),pos(u,end,zh),.054)
            tube(vv,ff,pos(u,end,z0),pos(u,yb,z0),.046)
            tube(vv,ff,pos(u,end,zh),pos(u,yb,z0),.036)
        tube(vv,ff,pos(-GW/2,end,zh),pos(GW/2,end,zh),.054)
        tube(vv,ff,pos(-GW/2,yb,z0),pos(GW/2,yb,z0),.046)
        mesh(name+"端独立白色球门轮廓",vv,ff,frame)
        # Low-poly net appearance only, shape visible in school aerial photo.
        vv=[];ff=[]
        for j in range(25):
            u=-GW/2+GW*j/24
            tube(vv,ff,pos(u,end,zh),pos(u,yb,z0),.006,5)
        for j in range(1,9):
            t=j/9;d2=end+t*(yb-end);z2=zh*(1-t)+z0*t
            tube(vv,ff,pos(-GW/2,d2,z2),pos(GW/2,d2,z2),.006,5)
            for s in (-1,1):tube(vv,ff,pos(s*GW/2,end,z2),pos(s*GW/2,d2,z2),.006,5)
        mesh(name+"端低反静态网",vv,ff,netmat)
    return c

def check_east_main_football(scene,data):
    c=bpy.data.collections.get(COL);assert c and controls(data)==12
    src=scene.objects[BASE];assert not src.hide_render
    old=scene.objects.get(OLD)
    if old:assert old.hide_render and old.hide_viewport
    turf,=[o for o in c.objects if "十四横向绿带" in o.name]
    assert len(turf.data.polygons)==N
    outline=source_perimeter(src)
    assert abs(sum(q.area for q in turf.data.polygons)-area(outline))<.03
    assert len([o for o in c.objects if "球门轮廓" in o.name])==2
    assert len([o for o in c.objects if "完整弧" in o.name])==2
    assert len([o for o in c.objects if "静态网" in o.name])==2
    bvh=BVHTree.FromPolygons([p.co for p in turf.data.vertices],[tuple(f.vertices) for f in turf.data.polygons])
    probes=0
    for i in range(14):
        poly=turf.data.polygons[i];p=poly.center
        hit,_,j,_=bvh.ray_cast(Vector((p.x,p.y,TURF_Z+1)),Vector((0,0,-1)),2)
        assert hit is not None and abs(hit.z-TURF_Z)<.0001 and j==i and turf.data.polygons[j].material_index==i%2
        probes+=1
    for ob in c.objects:
        if ob==turf:continue
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co
            assert inside(q.x,q.y,outline),(ob.name,q)
    return {"turf_bands":14,"exact_original_coverage_m2":round(area(outline),2),
            "marked_rectangle_m2":round(W*L,2),"goal_frames":2,"penalty_arc_shapes":2,"stripe_probes":probes,"site_samples":12}
