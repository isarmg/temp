"""B019 visible east lower bays from official 073/b. Reversible shallow wall cuts."""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
from teach12_north_reveals import volume,coords
COL="B019 · 东面北端实见窗洞"
P="B019东窗 · "
WALL="B019 · 教12楼 · 东西正面"
MOD=P+"局部可逆凹口";MASK=P+"仅已见东窗隐藏"
CUT=P+"切型";FRAME=P+"窄窗框";GLASS=P+"内退玻璃";BACK=P+"洞底";MESH=P+"斜交防护网"
SOURCE="校方073/b近景直接观察东北转角、东墙近北四轴二层窗与最北一层网窗；072/r仅佐证东夹路朝向。其余不补。"
WIN=tuple((i,j,(i-2.5)*3.86,2.076+j*3.082,2.468 if not j else 2.544,1.81) for i,j in ((5,0),(5,1),(4,1),(3,1),(2,1)))
def face(data):
    a,_=coords(data);sw,se,nw,ne=a;t=(ne-se).normalized();return a,Vector((t.y,-t.x,0)),t
def p(f,t,d,z):
    (sw,se,nw,ne),_,_=f;u=1+d/34.8;q=.5+t/33
    return sw.lerp(se,u).lerp(nw.lerp(ne,u),q)+Vector((0,0,z))
def box(g,f,n,m,t,d,z,w,b,h):
    vs=[p(f,x,y,a)for a in(z-h/2,z+h/2)for x,y in((t-w/2,d-b/2),(t-w/2,d+b/2),(t+w/2,d+b/2),(t+w/2,d-b/2))]
    g.surf(n,m,[tuple(q)for q in vs],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def batches(s):
    return [o for o in s.objects if o.name.startswith("B019 · 东西立面 · ")]
def select(o,f):
    assert len(o.data.vertices)%8==0
    center=p(f,0,0,0);n=f[1];t=f[2];ids=[]
    for a in range(0,len(o.data.vertices),8):
        vs=[o.matrix_world@o.data.vertices[i].co for i in range(a,a+8)]
        c=sum(vs,Vector())/8;v=c-center
        if abs(v.dot(n))>.45: continue
        tt=v.dot(t);zz=v.z
        i=min(range(6),key=lambda i:abs(tt-(i-2.5)*3.86));j=min(range(7),key=lambda j:abs(zz-(2.076+j*3.082)))
        if any((i,j)==(k,l) for k,l,*_ in WIN):ids.extend(range(a,a+8))
    return ids
def ray(s,f,t,z,side=1):
    src=p(f,t,.65 if side==1 else -35.45,z);direction=-f[1]*side
    return s.ray_cast(bpy.context.evaluated_depsgraph_get(),src,direction,distance=1.5)
def probe(s,f,t,z,prefix,d=None,side=1):
    ok,q,_,_,o,_=ray(s,f,t,z,side)
    assert ok and o.name.startswith(prefix),(t,z,prefix,o.name if o else None)
    if d is not None:assert abs((q-p(f,t,d,z)).dot(f[1]))<.025,(t,z,d,q)
    return q
def diagonal(g,f,m,t,z,w,h):
    # Clip a diamond lattice to the visible window rectangle; each small
    # bar is a closed physical six-sided bar, not image/procedural decal.
    for sign in (-1,1):
        for k in range(-18,19):
            off=k*.155
            pts=[]
            for x in (-w/2,w/2):
                y=sign*x+off
                if -h/2-1e-7<=y<=h/2+1e-7:pts.append((x,y))
            for y in (-h/2,h/2):
                x=(y-off)/sign
                if -w/2+1e-7<x<w/2-1e-7:pts.append((x,y))
            if len(pts)!=2:continue
            (x1,y1),(x2,y2)=pts
            a=p(f,t+x1,.13,z+y1);b=p(f,t+x2,.13,z+y2)
            if (b-a).length>.025:g.tube(MESH,m,tuple(a),tuple(b),.009,.009,6)
def apply(s,data):
    assert COL not in bpy.data.collections
    f=face(data);wall=s.objects[WALL];old=batches(s)
    assert len(old)==13,len(old)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    tile=wall.data.materials[0];edge=bpy.data.materials["教学楼 · 浅色铝合金"];dark=bpy.data.materials["教学楼 · 缝隙和风口"]
    metal=next(m for m in s.objects["B019 · 东西立面 · 细栏"].data.materials)
    g=Batches(c)
    for i,j,t,z,w,h in WIN:box(g,f,CUT,tile,t,.19,z,w+.075,.70,h+.075)
    ob=g.flush()[0];ob.hide_set(True);ob.hide_render=True;ob.display_type="WIRE"
    m=wall.modifiers.new(MOD,"BOOLEAN");m.operation="DIFFERENCE";m.solver="EXACT";m.object=ob
    total=0
    for o in old:
        ids=select(o,f)
        if not ids:continue
        total+=len(ids);vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
    assert total==504,total;c["原东窗可逆遮罩顶点"]=total
    g=Batches(c)
    for i,j,t,z,w,h in WIN:
        box(g,f,BACK,dark,t,-.145,z,w+.075,.030,h+.075)
        glass=bpy.data.materials["教学楼 · 分片玻璃 "+str((i+j+3)%6)]
        box(g,f,GLASS,glass,t,-.125,z,w-.085,.040,h-.085)
        for q in (-1,1):
            box(g,f,FRAME,edge,t+q*(w-.045)/2,-.047,z,.068,.115,h)
            box(g,f,FRAME,edge,t,-.047,z+q*(h-.045)/2,w,.115,.068)
        box(g,f,FRAME,edge,t,-.055,z+h*.263,w,.096,.057)
        box(g,f,FRAME,edge,t,-.055,z,.067,.096,h)
        if not j:diagonal(g,f,metal,t,z,w-.13,h-.13)
    for o in g.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,data)
def check(s,data):
    f=face(data);c=bpy.data.collections[COL];wall=s.objects[WALL]
    assert wall.modifiers[MOD].object==c.objects[CUT]
    assert all(volume(o)>0 for o in c.objects)
    total=0;mesh=0;ctrl=0
    for i,j,t,z,w,h in WIN:
        seen=0
        for xx in(-.74,-.58,-.41,-.23,.23,.41,.58,.74):
            for dz in(-.42,-.23,-.08,.14,.29,.67):
                ok,q,_,_,o,_=ray(s,f,t+xx,z+dz)
                assert ok,(i,j,xx,dz)
                if o.name.startswith(GLASS):
                    probe(s,f,t+xx,z+dz,GLASS,-.105);seen+=1;total+=1
                elif o.name.startswith(MESH):mesh+=1
                else:assert o.name.startswith(FRAME)or any(a in o.name for a in("机位","空调","外机","绿篱","树干","转角","立管")),o.name
        assert seen>=10,(i,j,seen)
    for i in range(6):
        for j in range(7):
            if any((i,j)==(k,l)for k,l,*_ in WIN):continue
            t=(i-2.5)*3.86;z=2.076+j*3.082
            probe(s,f,t+.34,z+.25,"B019 · 东西立面 · 玻璃");ctrl+=1
    for i in range(6):
        for j in range(7):
            probe(s,f,(i-2.5)*3.86+.34,2.076+j*3.082+.25,"B019 · 东西立面 · 玻璃",side=-1);ctrl+=1
    cut=volume(wall)-volume(wall,True);assert cut>2
    return {"new_window_count":len(WIN),"window_rays":total,"lattice_rays":mesh,"old_east_and_west_rays":ctrl,"masked_original_vertices":int(c["原东窗可逆遮罩顶点"]),"wall_cut_m3":round(cut,5),"closed_meshes":len(c.objects)}
