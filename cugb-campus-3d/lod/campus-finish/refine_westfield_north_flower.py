"""Evidence-bounded raised flower bed and garden strip north of west sports entrance."""
import math,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_yaolan_sw_display import Parts
from build_east_gate import Batches

COL="摇篮路口东南 · 西运动场北入口绿带花床"
P="西场北口086 · "
SRC="校方085/6664833 b、086/6664832 b与10100538/69066646 r；只取可见共同短段，非测绘。"
# The garden edge lies on the eastern road side. This short boundary is
# a conservative fit in the mutually visible section, not the whole park.
EDGE=tuple(Vector((x,y,0))for x,y in ((142.10,90.8),(142.48,93.1),(143.02,96.5),(143.61,99.3),(144.32,101.8)))
BACK=tuple(Vector((x,y,0))for x,y in ((155.6,101.8),(155.6,90.8)))
GZ=.12;CZ=.145;WZ=.053;B0=-.026;BED_TOP=.50;SOIL_TOP=.45
BED_C=Vector((151.75,95.8,0))
U=Vector((.42,.907,0)).normalized()
N=Vector((U.y,-U.x,0))
L=8.15;W=2.7;TH=.18
GRASS=P+"连续草地"
CURB=P+"连续灰石缘"
WALK=P+"短灰砖步道"
PICKET=P+"独立尖顶竖木"
RAIL=P+"两层连续横木"
WALL=P+"闭合抬高花床石壁"
SOIL=P+"内凹种植土面"
STEM=P+"代表性真实枝茎"
LEAF=tuple(P+"折叶色组"+str(i)for i in range(3))
BLOOM=tuple(P+"花瓣色组"+str(i)for i in range(3))
NAMES=(GRASS,CURB,WALK,PICKET,RAIL,WALL,SOIL,STEM,*LEAF,*BLOOM)
SOLIDS=(GRASS,CURB,WALK,PICKET,RAIL,WALL,SOIL,STEM)

def emit(c,g,n,m):
    me=bpy.data.meshes.new(n);me.from_pydata(g.v,[],g.f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,n
    bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(bpy.data.materials[m]);o["依据"]=SRC
    return o
def left(v):return Vector((-v.y,v.x,0))
def normal_at(i):
    if i==0:return left((EDGE[1]-EDGE[0]).normalized())
    if i==len(EDGE)-1:return left((EDGE[-1]-EDGE[-2]).normalized())
    a=left((EDGE[i]-EDGE[i-1]).normalized());b=left((EDGE[i+1]-EDGE[i]).normalized());s=(a+b).normalized()
    return s/s.dot(a)
def path(d):return [v+normal_at(i)*d for i,v in enumerate(EDGE)]
def ribbon(g,a,b,z0,z1):g.slab(path(a)+list(reversed(path(b))),z0,z1)
def samples():
    seg=[(b-a).length for a,b in zip(EDGE,EDGE[1:])];total=sum(seg);num=int(total/.165)+1
    for i in range(num):
        t=.08+(total-.16)*i/(num-1)
        for j,l in enumerate(seg):
            if t<=l:
                u=(EDGE[j+1]-EDGE[j]).normalized()
                yield EDGE[j]+u*t-left(u)*.095,u
                break
            t-=l
def bedpoint(u,v):return BED_C+u*U+v*N
def rect(l,w):return [bedpoint(a*l/2,b*w/2)for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def bedring(g):
    a=rect(L,W);b=rect(L-2*TH,W-2*TH)
    # Outer and inner continuous wall faces; actual open planter cavity.
    v=[(p.x,p.y,z)for z in (GZ-.008,BED_TOP)for arr in(a,b)for p in arr]
    f=[]
    for k in range(4):
        j=(k+1)%4
        f.extend(((k,j,j+8,k+8),(k+4,k+12,j+12,j+4),(k,k+4,j+4,j),(k+8,j+8,j+12,k+12)))
    g.add(v,f)
def leaf(g,key,m,p,theta,length,width,tilt):
    p=Vector(p);d=Vector((math.cos(theta),math.sin(theta),tilt)).normalized()*length
    v=Vector((-math.sin(theta),math.cos(theta),0))*width
    vs=[p-d*.55,p-d*.18+v*.65,p+d*.12+v,p+d*.38+v*.51,p+d*.72,
        p+d*.38-v*.51,p+d*.12-v,p-d*.18-v*.65,p+d*.08+Vector((0,0,width*.19))]
    g.surf(key,m,vs,[(i,(i+1)%8,8)for i in range(8)])
def flower(g,key,m,p,theta,radius):
    for layer,n in ((0,7),(1,5),(2,4)):
        rr=radius*(1-layer*.245);phase=theta+layer*.61
        for i in range(n):
            a=phase+math.tau*i/n;d=Vector((math.cos(a),math.sin(a),0));v=Vector((-math.sin(a),math.cos(a),0))
            za=.006+layer*.006;rise=.012+layer*.007
            q=[p+d*(rr*.13)+Vector((0,0,za)),p+d*(rr*.48)-v*(rr*.36)+Vector((0,0,za+.002)),
              p+d*(rr*.91)-v*(rr*.40)+Vector((0,0,za+rise*.78)),p+d*rr+Vector((0,0,za+rise)),
              p+d*(rr*.91)+v*(rr*.40)+Vector((0,0,za+rise*.78)),
              p+d*(rr*.48)+v*(rr*.36)+Vector((0,0,za+.002)),p+d*(rr*.60)+Vector((0,0,za+rise*.38))]
            g.surf(key,m,q,[(i,(i+1)%6,6)for i in range(6)])
def plants(c):
    # The photographs establish seasonal red, pink and pale masses above a
    # planted bed. These procedural masses ARE NOT asserted individual plants.
    rng=random.Random(8664832);g=Batches(c)
    stem=bpy.data.materials["096转角 · 月季可编辑枝茎"]
    lm=[bpy.data.materials["096转角 · 真实折叶复叶 "+str(i)]for i in range(3)]
    fm=[bpy.data.materials["096转角 · 分层曲面花瓣 "+str(i)]for i in range(3)]
    sites=0
    for i in range(11):
        for j in range(3):
            p=bedpoint(-3.3+.66*i+rng.uniform(-.045,.045),-.73+.73*j+rng.uniform(-.035,.035))
            root=Vector((p.x,p.y,SOIL_TOP-.006));sites+=1
            h=rng.uniform(.47,.69);color=(0,0,1,0,2,1)[(i+2*j)%6]
            # Three vertically overlapping foliage strata; every little leaf
            # is an editable folded mesh, not a billboard or an opaque blob.
            for layer,nb in ((0,15),(1,14),(2,10)):
                for k in range(nb):
                    a=k*math.tau/nb+layer*.47+rng.uniform(-.16,.16)
                    r=rng.uniform(.29,.37) if layer<2 else rng.uniform(.15,.29)
                    hv=h*(.54+.21*layer)*rng.uniform(.88,1.07)
                    tip=root+Vector((math.cos(a)*r,math.sin(a)*r,hv))
                    joint=root.lerp(tip,.42)
                    g.tube(STEM,stem,root,joint,.006,.0038,6);g.tube(STEM,stem,joint,tip,.0038,.0024,5)
                    for ss in range(4):
                        t=(ss+1.65)/5.0
                        q=root.lerp(tip,t)
                        for sign in (-1,1):
                            b=a+sign*.91+ss*.53+rng.uniform(-.3,.3)
                            q2=q+Vector((math.cos(b)*.038,math.sin(b)*.038,.009))
                            g.tube(STEM,stem,q,q2,.0021,.0011,5)
                            shade=(i+j+k+ss+layer)%3
                            leaf(g,LEAF[shade],lm[shade],q2,b,rng.uniform(.120,.175),rng.uniform(.040,.057),rng.uniform(-.25,.44))
                    if layer==2 and rng.random()<.68:
                        q=tip+Vector((0,0,rng.uniform(.02,.061)))
                        g.tube(STEM,stem,tip,q,.0024,.0013,5)
                        flower(g,BLOOM[color],fm[color],q,a,rng.uniform(.047,.076))
    for o in g.flush():
        o["依据"]=SRC
        if o.name==STEM:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    return sites
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="仅西运动场北口以北、路东可证短绿带和抬高花床。不开新门、不加临时岗亭/伞、车辆、路灯、广告、未知树位或整条围网。"
    g=Parts();g.slab([*EDGE,*BACK],B0,GZ);emit(c,g,GRASS,"学10西路107 · 连续草地")
    g=Parts();ribbon(g,0,.14,B0,CZ);emit(c,g,CURB,"学10西路107 · 连续低灰石缘")
    g=Parts();ribbon(g,.14,1.6,B0,WZ);emit(c,g,WALK,"摇篮路口 · 宣传栏 · 灰青铺面")
    g=Parts()
    for p,u in samples():
        n=left(u);w=.058;dep=.04;ring=[(-w/2,GZ-.008),(w/2,GZ-.008),(w/2,.385),(0,.426),(-w/2,.385)]
        vs=[p+u*x+n*y+Vector((0,0,z))for y in(-dep/2,dep/2)for x,z in ring]
        m=len(ring);g.add(vs,[tuple(range(m)),tuple(reversed(range(m,2*m)))]+[(i,(i+1)%m,(i+1)%m+m,i+m)for i in range(m)])
    emit(c,g,PICKET,"学10西路107 · 透空木栅竖条 · 暖旧木")
    g=Parts()
    for lo,hi in ((.19,.222),(.292,.326)):ribbon(g,-.128,-.087,lo,hi)
    emit(c,g,RAIL,"学10西路107 · 透空木栅竖条 · 暖旧木")
    g=Parts();bedring(g);emit(c,g,WALL,"夏广南阶105 · 暖灰石连续临街挡墙")
    g=Parts();g.slab(rect(L-2*TH,W-2*TH),GZ-.009,SOIL_TOP);emit(c,g,SOIL,"096转角 · 花岛局部种植基土")
    assert plants(c)==33
    bpy.context.view_layer.update()
    return check(s)
def check(s):
    c=bpy.data.collections[COL];assert set(o.name for o in c.objects)==set(NAMES);assert c["依据"]==SRC
    for o in c.objects:
        assert o.type=="MESH" and not o.hide_render and not o.library and o["依据"]==SRC
        assert all(140.3<=v.co.x<=155.65 and 90.45<=v.co.y<=102.25 for v in o.data.vertices),o.name
        if o.name in SOLIDS:
            bm=bmesh.new();bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
            bm.free()
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    bv={n:BVHTree.FromObject(s.objects[n],d)for n in NAMES}
    count=0
    def own(n,p,vec,dist):
        nonlocal count
        q,_,_,_=bv[n].ray_cast(p,vec,dist);assert q is not None,(n,tuple(p));count+=1;return q
    for a,b in zip(EDGE,EDGE[1:]):
        u=(b-a).normalized();n=left(u);p=(a+b)/2
        for key,v,z in ((GRASS,-.40,GZ),(CURB,.07,CZ),(WALK,.90,WZ)):
            q=own(key,p+n*v+Vector((0,0,1)),Vector((0,0,-1)),1.2);assert abs(q.z-z)<.002
    ps=list(samples());gaps=0
    for p,u in ps:
        assert abs(own(PICKET,p+Vector((0,0,.65)),Vector((0,0,-1)),.6).z-.426)<.001
        for z in(.206,.309):own(RAIL,p+left(u)*.15+Vector((0,0,z)),-left(u),.32)
    for (a,ua),(b,ub)in zip(ps,ps[1:]):
        p=(a+b)/2;n=left((ua+ub).normalized())
        q,_,_,_=bv[PICKET].ray_cast(p+n*.15+Vector((0,0,.37)),-n,.3)
        assert q is None,tuple(p);gaps+=1
    # True stone ring and recessed soil, not a filled solid raised platform.
    for u in (-3.5,-2.5,-1.5,0,1.5,2.5,3.5):
        for side in(-1,1):
            p=bedpoint(u,side*(W/2-.09))
            q=own(WALL,p+Vector((0,0,1.3)),Vector((0,0,-1)),1.3)
            assert abs(q.z-BED_TOP)<.002
        p=bedpoint(u,0)
        q,_,_,_=bv[WALL].ray_cast(p+Vector((0,0,1.3)),Vector((0,0,-1)),1.4)
        assert q is None
        q=own(SOIL,p+Vector((0,0,1.3)),Vector((0,0,-1)),1.3)
        assert abs(q.z-SOIL_TOP)<.002
    for side in(-1,1):
        for v in(-.8,0,.8):
            p=bedpoint(side*(L/2-.09),v)
            q=own(WALL,p+Vector((0,0,1.3)),Vector((0,0,-1)),1.2);assert abs(q.z-BED_TOP)<.002
    # Old road, junction, grandstand, and unverified garden margin retained.
    for x,y in((130.8,96),(132,91),(136,110),(146,108),(157,96),(151,88),(145,87),(165,74)):
        a,q,_,_,o,_=s.ray_cast(d,Vector((x,y,1.5)),Vector((0,0,-1)),distance=1.7)
        assert a and o.name not in NAMES,(x,y,o.name if a else None);count+=1
    view_rays=0
    for eye in ((130.4,118.8,1.60),(121.,130.1,1.60),(132.2,93.6,1.65)):
        eye=Vector(eye)
        for u in (-2.6,0.,2.6):
            q=bedpoint(u,-W/2)+Vector((0,0,.36));delta=q-eye
            a,t,_,_,o,_=s.ray_cast(d,eye,delta.normalized(),distance=delta.length+.04)
            assert a and o.name==WALL,(tuple(eye),u,o.name if a else None)
            view_rays+=1
    # Projected leaf canopy coverage uses actual folded mesh intersections,
    # not a painted bed or a material alpha estimate. Sample three inset
    # grids so the visible soil perimeter is deliberately not forced shut.
    covers=[]
    for lim in (.10,.22,.32):
        hits=0
        for i in range(40):
            for j in range(12):
                p=bedpoint(-L/2+TH+lim+i*(L-2*TH-2*lim)/39,-W/2+TH+lim+j*(W-2*TH-2*lim)/11)
                p.z=2.
                hits+=any(bv[key].ray_cast(p,Vector((0,0,-1)),1.48)[0] is not None for key in LEAF)
        covers.append(hits)
    assert covers[0]>=370 and covers[1]>=410 and covers[2]>=425 and covers[0]<480,covers
    pairs=0;excluded={"OSM 校园地表","S2B_50TMK_20260923_0_L2A"}
    for new in c.objects:
        pts=[new.matrix_world@Vector(v)for v in new.bound_box]
        lo=[min(p[i]for p in pts)for i in range(3)];hi=[max(p[i]for p in pts)for i in range(3)]
        for old in s.objects:
            if old.type!="MESH" or old.name in NAMES or old.name in excluded or old.hide_render:continue
            bb=[old.matrix_world@Vector(v)for v in old.bound_box]
            if any(max(p[i]for p in bb)<lo[i]or min(p[i]for p in bb)>hi[i]for i in range(3)):continue
            eo=old.evaluated_get(d)
            if not eo.data.polygons:continue
            other=BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons])
            assert not bv[new.name].overlap(other),(new.name,old.name)
            pairs+=1
    return dict(editable_meshes=len(NAMES),closed_mesh_groups=len(SOLIDS),wood_pickets=len(ps),real_open_gap_probes=gaps,physical_probes=count,two_station_and_entry_view_rays=view_rays,old_nearby_bvh_pairs=pairs,representative_plant_mass_sites=33,foliage_actual_ray_hits_per_480=covers,unknown_kiosk_and_vehicles_omitted=True,material_reuse=True)

if __name__=="__main__":
    sc=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]!="verify":
        print(apply(sc));bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
    else:print(check(sc))
