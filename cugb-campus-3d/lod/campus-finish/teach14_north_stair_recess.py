"""B105 north facade: real reversible shallow stair pockets, narrow windows, ground window."""
import bpy,bmesh,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches
COL="B105 · 北端实见楼梯凹口"
UPPER="B105 · 教14楼 · 上层"
BASE="B105 · 底层 · 玄灰石墙"
SEAMS="B105 · 外墙 · 分板"
PREFIX="B105北梯 · "
LEGACY="B105 · 北端 · 梯窗"
CUT=PREFIX+"上部切型"
LOWCUT=PREFIX+"底层切型"
MOD="B105北梯 · 局部可逆凹口"
MASK="B105北梯 · 遮盖原示意两轴"
BACK=PREFIX+"浅米灰凹壁"
LINER=PREFIX+"内侧石边与平台"
RAILS=PREFIX+"横栏与边柱"
GLASS=PREFIX+"窄长玻璃"
FRAME=PREFIX+"窄窗浅框"
LOWGLASS=PREFIX+"低部双格玻璃"
LOWFRAME=PREFIX+"低部浅框"
AC=PREFIX+"门外设备箱"
FAN=PREFIX+"两处圆面"
SOURCE="校方075/f和076/r独立机位，076/u补见上部；六层开敞楼梯立面及相邻窄玻璃、近地白框窗。不推内部楼梯。"
ROWS=tuple(6.25+j*3.44 for j in range(6))
WIDE=1.53; NARROW=-1.41
WA,WB=WIDE-.95,WIDE+.95
NA,NB=NARROW-.37,NARROW+.37
GF_A,GF_B=WIDE-.80,WIDE+.80
def frame(data):
    rec=next(b for b in data["buildings"] if b["archive_code"]=="B105")
    by=sorted(rec["polygon"][0],key=lambda p:p[1]);sw,se=sorted(by[:2]);nw,ne=sorted(by[2:]);z=rec["base"]+.04
    corners=tuple(Vector((*v,z))for v in(sw,se,nw,ne))
    u=(corners[3]-corners[2]).normalized();n=Vector((-u.y,u.x,0))
    return corners,n
def p(frame,t,d,z):
    (sw,se,nw,ne),_=frame;s=.5+t/21.5;q=1.+d/60.
    return sw.lerp(se,s).lerp(nw.lerp(ne,s),q)+Vector((0,0,z))
def bounds_box(g,f,name,m,t0,t1,d0,d1,z0,z1):
    v=[p(f,t,d,z)for z in(z0,z1)for t,d in((t0,d0),(t1,d0),(t1,d1),(t0,d1))]
    faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    g.surf(name,m,[tuple(q)for q in v],faces)
def mat(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    q=m.node_tree.nodes.get("Principled BSDF");q.inputs["Base Color"].default_value=(*rgb,1);q.inputs["Roughness"].default_value=.81
    return m
def scene_ray(s,f,t,z,d=.95,distance=2.0):
    return s.ray_cast(bpy.context.evaluated_depsgraph_get(),p(f,t,d,z),-f[1],distance=distance)
def probe(s,f,t,z,n,d=None,tol=.035):
    h,q,_,_,o,_=scene_ray(s,f,t,z)
    assert h and o and (o.name==n or o.name.startswith(n)),(t,z,n,o.name if o else None)
    if d is not None:assert abs((q-p(f,t,d,z)).dot(f[1]))<tol,(t,z,n,d,q)
    return q
def old_windows(s):return [o for o in s.objects if o.name.startswith(LEGACY)]
def cutmesh(g,f,name,material,boxes):
    for box in boxes:bounds_box(g,f,name,material,*box)
def add_modifier(o,c):
    m=o.modifiers.new(MOD,"BOOLEAN");m.object=c;m.operation="DIFFERENCE";m.solver="EXACT"
    return m
def mask_windows(s):
    old=old_windows(s);assert len(old)==11,(len(old),[o.name for o in old])
    for o in old:
        assert not o.modifiers.get(MASK)
        v=o.vertex_groups.new(name=MASK);v.add(list(range(len(o.data.vertices))),1.,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=v.name;m.invert_vertex_group=True
    return old
def box(g,f,name,m,t,d,z,w,b,h):
    bounds_box(g,f,name,m,t-w/2,t+w/2,d-b/2,d+b/2,z-h/2,z+h/2)
def apply(s,data):
    assert COL not in bpy.data.collections;f=frame(data)
    upper=s.objects[UPPER];base=s.objects[BASE];seams=s.objects[SEAMS]
    assert len(upper.data.vertices)==len(base.data.vertices)==8 and len(old_windows(s))==11
    # Actual old face just beside each false window and original window
    # positions are verified before manipulating any geometry.
    for z in ROWS:
        probe(s,f,WIDE,z,LEGACY)
        probe(s,f,NARROW,z,LEGACY)
        for t in (5.35,-5.35):probe(s,f,t,z,UPPER,0.)
    probe(s,f,WIDE,2.4,BASE,0.)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    mcut=upper.data.materials[0];g=Batches(c)
    cutmesh(g,f,CUT,mcut,[(WA,WB,-.87,.55,z-1.22,z+1.22)for z in ROWS]+[(NA,NB,-.20,.55,z-1.03,z+1.03)for z in ROWS])
    cutmesh(g,f,LOWCUT,mcut,[(GF_A,GF_B,-.17,.55,1.72,3.15)])
    for o in g.flush():o.hide_set(True);o.hide_render=True;o.display_type="WIRE";o["依据"]=SOURCE
    add_modifier(upper,c.objects[CUT]);add_modifier(seams,c.objects[CUT]);add_modifier(base,c.objects[LOWCUT]);mask_windows(s)
    g=Batches(c);cream=mat(PREFIX+"浅米灰内壁材",(.60,.54,.43));liner=mat(PREFIX+"米灰石边材",(.62,.60,.55))
    rail=mat(PREFIX+"暗暖银灰栏杆材",(.26,.28,.26));edge=bpy.data.materials["教学楼 · 浅色铝合金"]
    glass=bpy.data.materials["教学楼 · 分片玻璃 4"];stone=base.data.materials[0]
    for z in ROWS:
        lo,hi=z-1.22,z+1.22
        box(g,f,BACK,cream,WIDE,-.835,z,WB-WA-.045,.05,hi-lo-.03)
        # Thin linings: physical back, side edge, platform and soffit.
        for a in(WA+.025,WB-.025):box(g,f,LINER,liner,a,-.445,z,.05,.82,hi-lo)
        for h in(lo+.025,hi-.025):box(g,f,LINER,liner,WIDE,-.445,h,WB-WA,.82,.05)
        # Open metal rail at the front; no opaque door or fake texture.
        for h in(.17,.38,.59,.80):box(g,f,RAILS,rail,WIDE,-.04,lo+h,WB-WA-.10,.043,.044)
        for a in(WA+.08,WB-.08):box(g,f,RAILS,rail,a,-.04,lo+.45,.047,.047,.90)
        # Narrow adjacent glass, inside the genuine 0.20m recess.
        box(g,f,GLASS,glass,NARROW,-.164,z,NB-NA-.065,.040,1.98)
        for a in(NA+.027,NB-.027):box(g,f,FRAME,edge,a,-.12,z,.054,.081,2.04)
        for h in(z-1.005,z-.24,z+1.005):box(g,f,FRAME,edge,NARROW,-.12,h,NB-NA,.081,.048)
    # Visible north base double glazing. No new doorway or interior room.
    box(g,f,LOWGLASS,glass,WIDE,-.135,2.435,GF_B-GF_A-.080,.041,1.34)
    for a in(GF_A+.035,WIDE,GF_B-.035):box(g,f,LOWFRAME,edge,a,-.096,2.435,.067,.095,1.43)
    for h in(1.755,3.115):box(g,f,LOWFRAME,edge,WIDE,-.096,h,GF_B-GF_A,.095,.067)
    box(g,f,LOWFRAME,edge,WIDE,.035,1.700,GF_B-GF_A+.07,.25,.064)
    # Two circular face regions are visible on the exterior box below the window.
    box(g,f,AC,liner,WIDE,.235,.57,.79,.40,1.05)
    for h in(.32,.79):
        g.tube(FAN,rail,p(f,WIDE,.435,h),p(f,WIDE,.449,h),.205,.205,30)
    for o in g.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,data)
def volume_eval(s,o):
    d=bpy.context.evaluated_depsgraph_get();q=o.evaluated_get(d);me=q.to_mesh()
    bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges),o.name
    v=bm.calc_volume(signed=True);bm.free();q.to_mesh_clear();return v
def volume_eval_own(s,o):
    # A later independent wall recess may add a different boolean to the
    # same original body. Measure only this north stair module's change.
    toggled=[m for m in o.modifiers if m.type=="BOOLEAN" and m.name=="B105西南白门 · 可逆浅槽" and m.show_viewport]
    try:
        for m in toggled:m.show_viewport=False
        bpy.context.view_layer.update()
        return volume_eval(s,o)
    finally:
        for m in toggled:m.show_viewport=True
        bpy.context.view_layer.update()
def raw_volume(o):
    bm=bmesh.new();bm.from_mesh(o.data);v=bm.calc_volume(signed=True);bm.free();return v
def check(s,data):
    f=frame(data);c=bpy.data.collections[COL];count=0
    for n in(UPPER,BASE,SEAMS):
        m=s.objects[n].modifiers[MOD];assert m.type=="BOOLEAN" and m.show_render and m.show_viewport
        assert m.object.name==(LOWCUT if n==BASE else CUT)
    for o in old_windows(s):
        assert o.modifiers[MASK].type=="MASK" and not o.hide_render and not o.hide_viewport
        assert not o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
    for z in ROWS:
        lo=z-1.22
        # Real open gaps return from the physical deep back, never from
        # a false glass plane or the old façade.
        for t in(WIDE-.44,WIDE+.44):
            for h in(.27,.49,.70,1.29,1.82):probe(s,f,t,lo+h,BACK,-.81);count+=1
            for h in(.17,.38,.59,.80):probe(s,f,t,lo+h,RAILS,-.0185);count+=1
        for t in(NARROW-.14,NARROW+.14):
            for h in(z-.55,z+.43):probe(s,f,t,h,GLASS,-.144);count+=1
        probe(s,f,NARROW,z-.24,FRAME,-.0795);count+=1
        for t in(5.35,-5.35):probe(s,f,t,z,UPPER,0.);count+=1
    for t in(WIDE-.40,WIDE+.40):
        for z in(2.0,2.8):probe(s,f,t,z,LOWGLASS,-.1145);count+=1
    for h in(.32,.79):probe(s,f,WIDE,h,FAN,.449);count+=1
    for t in(5.,-5.):probe(s,f,t,2.4,BASE,0.);count+=1
    old=raw_volume(s.objects[UPPER]);new=volume_eval_own(s,s.objects[UPPER]);delta=old-new
    assert 22<delta<30,(old,new,delta)
    dbase=raw_volume(s.objects[BASE])-volume_eval_own(s,s.objects[BASE]);assert .25<dbase<.5,dbase
    return {"upper_open_pockets":6,"adjacent_narrow_recesses":6,"ground_window_recesses":1,"new_closed_meshes":len(c.objects),"legacy_windows_masked_raw_preserved":len(old_windows(s)),"physical_probes":count,"upper_removed_model_volume_m3":round(delta,4),"base_removed_model_volume_m3":round(dbase,4)}
