"""Evidence bounded B105 east wall southern lawn verge; never overlays old road."""
import bpy,bmesh,math,json
from mathutils import Vector
from build_east_gate import noise_mat
COL="B105 · 东长墙南段实景窄绿带"
P="教14东南绿带 · "
TURF=P+"连续草面与实土";CURB=P+"浅灰石缘"
ROAD="residential · w437731463";GROUND="OSM 校园地表"
Y0=209.55;Y1=236.85;IN=.026;GAP=.006;CW=.10;TOP=.102;CTOP=.138;BOT=-.020
SRC="校方003/b,l见教14南穿廊北侧圆缘草带；002/f和001/r独立站沿同东墙确认连续窄绿带。只修y<237，保留原路。"
def wall(y):return 204.474+(202.051-204.474)*(y-203.725)/(264.236-203.725)
def road_sections(s):
    o=s.objects[ROAD];v=[o.matrix_world@x.co for x in o.data.vertices];return [[v[i]for i in f.vertices]for f in o.data.polygons]
def edge(ps,y):
    x=[]
    for f in ps:
        for a,b in zip(f,f[1:]+f[:1]):
            if a.y<=y<b.y or b.y<=y<a.y:x.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    assert x;return min(x)
def shape(s):
    ps=road_sections(s);ys={Y0,Y1}
    ys.update(Y0+(Y1-Y0)*i/110 for i in range(111))
    ys.update(float(v.y)for f in ps for v in f if Y0<v.y<Y1)
    ys.update(Y0+.035*i for i in range(18))
    out=[]
    for y in sorted(ys):
        a=wall(y)+IN;rd=edge(ps,y);full=rd-GAP
        # Visible round start at passage. Exact curve radius is not claimed.
        t=min(1,(y-Y0)/.55);u=.42+.58*math.sqrt(max(0,1-(1-t)**2))
        b=a+(full-a)*u
        assert b-a>.12 and b<=rd-GAP+1e-6,(y,a,b,rd)
        w=min(CW,(b-a)*.43)
        out.append((y,a,b-w,b,rd))
    return out
def make(c,n,rows,m,k):
    v=[];f=[]
    for y,a,b,d,_ in rows:
        lo,hi,z=(a,b,TOP)if k==0 else(b,d,CTOP)
        v.extend(((lo,y,BOT),(hi,y,BOT),(hi,y,z),(lo,y,z)))
    for i in range(len(rows)-1):
        for j in range(4):f.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
    f.extend((tuple(reversed(range(4))),tuple((len(rows)-1)*4+j for j in range(4))))
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o["证据"]=SRC;return o
def ray(s,x,y):
    ok,q,_,_,ob,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,1.0)),Vector((0,0,-1)),distance=1.25)
    assert ok,(x,y);return ob.name,q.z
def mids(rows):
    for a,b in zip(rows,rows[1:]):
        if b[0]-a[0]>.00005:yield tuple((x+y)/2 for x,y in zip(a,b))
def preflight(s,rows):
    n=0
    for y,a,b,c,rd in mids(rows):
        for x in(a+.008,(a+b)*.5,b+.01,c-.008):
            name,z=ray(s,x,y);assert name==GROUND and abs(z+.020)<.002,(x,y,name,z);n+=1
        name,z=ray(s,rd+.035,y);assert name==ROAD and abs(z-.0517)<.002,(y,name,z);n+=1
    return n
def apply(s,data=None):
    assert COL not in bpy.data.collections
    rows=shape(s);pre=preflight(s,rows)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["证据"]=SRC;c["断面"]=json.dumps(rows);c["旧探针"]=pre
    a=noise_mat(P+"青绿低草","416827","6d9442",.87,21,170,.006)
    b=noise_mat(P+"冷灰石材","80817d","b3b1a8",.87,9,150,.002)
    make(c,TURF,rows,a,0);make(c,CURB,rows,b,1)
    bpy.context.view_layer.update();return check(s,data)
def check(s,data=None):
    c=bpy.data.collections[COL];rows=json.loads(c["断面"]);assert len(c.objects)==2
    fresh=shape(s);assert len(fresh)==len(rows)
    assert max(abs(a-b)for x,y in zip(rows,fresh)for a,b in zip(x,y))<.00005
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
    count=road=0
    for y,a,b,d,rd in mids(rows):
        for x,z,expect in(((a+b)/2,TOP,TURF),((b+d)/2,CTOP,CURB),(a+.008,TOP,TURF),(d-.008,CTOP,CURB)):
            n,q=ray(s,x,y);assert n==expect and abs(q-z)<.002,(x,y,n,q,expect);count+=1
        n,q=ray(s,rd+.035,y);assert n==ROAD and abs(q-.0517)<.002;road+=1
    # Adjacent through passage at 207.02 and its ground, never touched.
    for y in(207.0,208.0,208.9,237.0):
        x=wall(y)+.15;n,z=ray(s,x,y);assert n not in(TURF,CURB),(x,y,n)
    area=sum((y[0]-x[0])*((x[3]-x[1])+(y[3]-y[1]))/2 for x,y in zip(rows,rows[1:]))
    assert max(v.co.y for o in c.objects for v in o.data.vertices)<237
    return {"closed_meshes":2,"section_count":len(rows),"nominal_area_m2":round(area,4),"extent_m":round(Y1-Y0,2),"actual_new_face_probes":count,"old_road_rays":road,"old_preflight":int(c["旧探针"]),"width_min_max_m":[round(min(x[3]-x[1]for x in rows),4),round(max(x[3]-x[1]for x in rows),4)],"outside_controls":4}
