"""B031 observed south brick wing upper windows, independent of north and canopy."""
import bpy,bmesh
from mathutils import Vector
from build_east_gate import Batches
from refine_health_center import geometry
from refine_east_signs import metal
from check_health_north import rays
COL="B031 · 南砖翼实见上层窗凹口"
P="校医院南窗实证 · "
BODY="校医院 · 原砖翼体量和屋面";SKIN="校医院南翼 · 暖砖外墙"
MOD=P+"浅凹可逆";MASK=P+"近东实见窗原罩面"
CUT=P+"墙皮与实体共用刀体";GLASS=P+"内退青玻璃";FRAME=P+"浅色细框";GRID=P+"可见交叉防护网";BACK=P+"浅槽内侧"
SOURCE="2021校医院官方172666近照与校方102/b独立全景：临幕墙东端向西上排4轴、次排3轴及后两窗金属交叉网。其他窗不推断。"
WIN=((7,2),(8,2),(9,2),(10,2),(8,1),(9,1),(10,1))
WIRES={(8,1),(9,1)}
PRE=("退进窗洞","普通铝窗玻璃","窗竖向铝杆","窗横向铝杆")
def face(full):
    _,_,f,_=geometry(full);return f
def windows(f):
    pitch=(f.w-4.95)/11
    return [(i,j,(i+.5)*pitch,(1.71,4.04,6.43)[j],pitch*.54,1.52)for i,j in WIN]
def old_parts(s):return [s.objects["校医院南翼 · "+a] for a in PRE]
def active(o,f):
    pitch=(f.w-4.95)/11;ids=[]
    for a in range(0,len(o.data.vertices),8):
        ps=[o.matrix_world@o.data.vertices[k].co for k in range(a,a+8)]
        q=sum(ps,Vector())/8
        u=(q-f.a).dot(f.v);i=min(range(11),key=lambda i:abs(u-(i+.5)*pitch))
        j=min(range(3),key=lambda j:abs(q.z-(1.71,4.04,6.43)[j]))
        if (i,j)in WIN:ids.extend(range(a,a+8))
    return ids
def grid(g,f,m,u,z,w,h):
    # Two diagonals, clipped to the individual window rectangle.
    for sign in (-1,1):
        for k in range(-20,21):
            off=k*.145;pairs=[]
            for x in(-w/2,w/2):
                y=sign*x+off
                if -h/2-1e-7<y<h/2+1e-7:pairs.append((x,y))
            for y in(-h/2,h/2):
                x=(y-off)/sign
                if -w/2+1e-7<x<w/2-1e-7:pairs.append((x,y))
            if len(pairs)!=2:continue
            (a,b),(c,d)=pairs
            q=f.p(u+a,.095,z+b);r=f.p(u+c,.095,z+d)
            if (q-r).length>.02:g.tube(GRID,m,q,r,.008,.008,6)
def apply(s,full):
    assert COL not in bpy.data.collections;f=face(full)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    body=s.objects[BODY];skin=s.objects[SKIN]
    tile=skin.data.materials[0];dark=s.objects["校医院南翼 · 退进窗洞"].data.materials[0];gmat=s.objects["校医院南翼 · 普通铝窗玻璃"].data.materials[0]
    pale=metal(P+"浅灰铝合金",(.48,.51,.47),.43,.39)
    wire=metal(P+"防护网灰金属",(.37,.42,.40),.57,.32)
    g=Batches(c)
    for i,j,u,z,w,h in windows(f):f.box(g,CUT,tile,u,.085,z,w+.075,.67,h+.106)
    cut=g.flush()[0];cut.hide_set(True);cut.hide_render=True;cut.display_type="WIRE"
    for o in(body,skin):
        m=o.modifiers.new(MOD,"BOOLEAN");m.operation="DIFFERENCE";m.solver="EXACT";m.object=cut
    total=0
    for o in old_parts(s):
        ids=active(o,f);assert ids
        vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True;total+=len(ids)
    assert total==448,total;c["遮罩原顶点"]=total
    g=Batches(c)
    for i,j,u,z,w,h in windows(f):
        f.box(g,BACK,dark,u,-.189,z,w+.075,.045,h+.106)
        f.box(g,GLASS,gmat,u,-.142,z,w-.07,.048,h-.07)
        for q in(-1,1):
            f.box(g,FRAME,pale,u+q*(w-.036)/2,-.044,z,.059,.115,h)
            f.box(g,FRAME,pale,u,-.044,z+q*(h-.04)/2,w,.115,.065)
        f.box(g,FRAME,pale,u,-.045,z,.060,.113,h)
        f.box(g,FRAME,pale,u,-.045,z+h*.265,w,.112,.061)
        if(i,j)in WIRES:grid(g,f,wire,u,z,w-.10,h-.08)
    for o in g.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,full)
def depth(f,q,u,z):return (q-f.p(u,0,z)).dot(f.n)
def check(s,full):
    f=face(full);c=bpy.data.collections[COL];body=s.objects[BODY];skin=s.objects[SKIN]
    assert all(o.modifiers[MOD].object==c.objects[CUT]for o in(body,skin))
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free()
    # Actual complete scene front ray and independent evaluated old core ray.
    core=rays(s,[body]);dg=bpy.context.evaluated_depsgraph_get();rg=0;wg=0;cg=0;ctrl=0
    def hit(u,z):return s.ray_cast(dg,f.p(u,.65,z),-f.n,distance=1.0)
    for i,j,u,z,w,h in windows(f):
        for shift in (-.36*w,.36*w):
            n,q=core(f.p(u+shift,.45,z+.14),f.p(u+shift,-.37,z+.14))
            assert n==BODY and abs(depth(f,q,u+shift,z+.14)+.25)<.018,(n,q);cg+=1
        live=0
        for dx in(-.36,-.25,-.16,.16,.25,.36):
            for dz in(-.3,-.12,.11,.24,.41):
                ok,q,_,_,o,_=hit(u+dx*w,z+dz*h);assert ok
                if o.name.startswith(GLASS):
                    assert abs(depth(f,q,u+dx*w,z+dz*h)+.118)<.004;rg+=1;live+=1
                elif o.name.startswith(GRID):wg+=1
                else:assert o.name.startswith(FRAME)or "外机" in o.name or "窗台" in o.name or "石带" in o.name,o.name
        assert live>=8,(i,j,live)
    pitch=(f.w-4.95)/11
    for i in range(11):
        for j in range(3):
            if (i,j)in WIN:continue
            u=(i+.5)*pitch;z=(1.71,4.04,6.43)[j]
            ok,q,_,_,o,_=hit(u+.21*pitch*.54,z+.18)
            assert ok and o.name.startswith("校医院南翼 · 普通铝窗玻璃"),(i,j,o.name if o else None);ctrl+=1
    return {"new_pockets":len(WIN),"confirmed_wire_windows":len(WIRES),"actual_glass_rays":rg,"grid_rays":wg,"actual_core_recess_rays":cg,"retained_window_rays":ctrl,"new_closed_meshes":len(c.objects),"masked_original_vertices":int(c["遮罩原顶点"])}

def authenticated_modifiers(s):
    """Exact six additions permitted to old canopy's prior-signature check only.
    Actual canopy and new window tests still run on the current scene.
    """
    from refine_teaching_1 import Front
    f=Front((-164.715,238.166),(-120.176,240.178))
    c=bpy.data.collections.get(COL)
    if not c:return {}
    cut=c.objects[CUT];assert cut.hide_render and cut.hide_get()and len(cut.data.vertices)==len(WIN)*8
    actual=[cut.matrix_world@q.co for q in cut.data.vertices]
    for k,(_,_,u,z,w,h)in enumerate(windows(f)):
        p=[((q-f.a).dot(f.v),(q-f.a).dot(f.n),q.z)for q in actual[k*8:k*8+8]]
        for i,(lo,hi)in enumerate(((u-(w+.075)/2,u+(w+.075)/2),(.085-.67/2,.085+.67/2),(z-(h+.106)/2,z+(h+.106)/2))):
            assert abs(min(q[i]for q in p)-lo)<.0004 and abs(max(q[i]for q in p)-hi)<.0004
    out={}
    for n in (BODY,SKIN):
        o=s.objects[n];m=o.modifiers[MOD]
        assert m.type=="BOOLEAN" and m.object==cut and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.show_render and m.show_viewport
        out[n]={MOD}
    count=0
    for o in old_parts(s):
        m=o.modifiers[MASK];assert m.type=="MASK"and m.vertex_group==MASK and m.invert_vertex_group and m.show_viewport and m.show_render
        group=o.vertex_groups[MASK];ids={v.index for v in o.data.vertices if any(g.group==group.index and g.weight>.99 for g in v.groups)}
        assert ids==set(active(o,f)),o.name;count+=len(ids);out[o.name]={MASK}
    assert count==448
    return out
