"""B017 Academy Road east mid/lower wall, actual 2020 and 2023 street photos.
Separate reversible geometry; no claim of measured dimensions or hidden room layout.
"""
import bpy, math, bmesh
from mathutils import Vector
from refine_yifu import frame, WIDTH, END_D, FRONT
from facade_landmarks import Batches
COL='B017 · 学院路东墙实景 | 灰色窗区与北侧凹口'
PREFIX='B017 · 东墙推演 · '
MASK='东墙中下段实景替换（保留原网格）'
ROWS=tuple(4.9+3.63*i for i in range(7))
COLS=(6.9,9.0,11.2,13.6,15.9,18.0,20.4,23.2,25.6)
NARROW=tuple((x-.5*(.82 if j%3!=1 else 1.12),x+.5*(.82 if j%3!=1 else 1.12),z-1.17,z+1.17)
             for i,z in enumerate(ROWS[1:]) for j,x in enumerate(COLS))
BAL=tuple((28.05,31.05,z-1.25,z+1.25) for z in ROWS)
LOW=((1.45,10.95,.65,4.9),(12.65,23.20,.65,4.9))
MATS={'pale':'逸夫楼 · 干挂石灰岩1','grey':'逸夫楼 · 上带浅灰板1','glass':'逸夫楼 · 深窗玻璃 1','trim':'逸夫楼 · 钛灰窗套','steel':'逸夫楼 · 磨砂钢','dark':'逸夫楼 · 结构阴影'}
OLD=('石墙','侧窗玻璃','窗框','窗台','铝压边')
def masked_ids(o,c):
    assert len(o.data.vertices)%8==0
    return [i+j for i in range(0,len(o.data.vertices),8)
            if max((o.matrix_world @ o.data.vertices[i+j].co).z-c.z for j in range(8))<FRONT+.02
            for j in range(8)]
def root(scene):
    return next(o for o in scene.objects if o.get('档案编号')=='B017')
def apply_yifu_east_wall_2027(scene,data):
    assert COL not in bpy.data.collections
    c,u,v=frame(data); r=root(scene)
    col=bpy.data.collections.new(COL); r.users_collection[0].children.link(col)
    col['证据日期']='2020-03-11 / 2023-01-06 学院路独立实景；最新外观变化未核'
    col['精度']='仅可见东中下墙，窗轴/凹口比例视觉估配非实测；上部、其它面和室内不改'
    for n in OLD:
        o=scene.objects[PREFIX+n]; ids=masked_ids(o,c); assert ids
        vg=o.vertex_groups.new(name=MASK); vg.add(ids,1,'REPLACE')
        mod=o.modifiers.new(MASK,'MASK');mod.vertex_group=vg.name;mod.invert_vertex_group=True
        o.modifiers.move(len(o.modifiers)-1,0)
    b=Batches(col)
    phi=math.atan2(v.y,v.x) # local +t north = -v, rotation orientation box symmetric
    def box(name,key,a,d,z0,z1,n0,n1):
        assert d>a and z1>z0 and n1>n0
        p=c+u*(WIDTH+(n0+n1)/2)+v*(END_D-(a+d)/2)+Vector((0,0,(z0+z1)/2))
        b.box('逸夫东实景 · '+name,bpy.data.materials[MATS[key]],*p,d-a,n1-n0,z1-z0,phi)
    def stone(name,key,a,d,z0,z1,holes,n0,n1):
        cuts=sorted({z0,z1}|{z for _,_,p,q in holes for z in (p,q)})
        for lo,hi in zip(cuts,cuts[1:]):
            x=a
            for h,k in sorted([(h,k)for h,k,p,q in holes if p<(lo+hi)/2<q]+[(d,d)]):
                assert h>=x-1e-5
                if h>x+1e-5:box(name,key,x,h,lo,hi,n0,n1)
                x=k
    # Pale end margins, grey recessed panel and top pale lintel visible in both dates.
    stone('浅色边墙','pale',0,5.15,0,FRONT,[(a,5.15,p,q)for a,d,p,q in LOW if a<5.15],-.50,.035)
    stone('灰色窗区','grey',5.15,31.30,0,FRONT,[(max(a,5.15),d,p,q)for a,d,p,q in LOW]+list(NARROW)+list(BAL),-.48,-.105)
    box('北端无窗浅石墙','pale',31.30,END_D,0,FRONT,-.50,.035)
    # Recessed glazing, true reveals; no guessed interior layout.
    for a,d,p,q in NARROW+LOW:
        box('退入玻璃','glass',a,d,p,q,-.43,-.38)
        for x in (a,d-.055):box('窗竖框','trim',x,x+.055,p,q,-.385,-.31)
        box('窗上压框','trim',a,d,q-.065,q,-.385,-.31)
        box('窗台实体','trim',a,d,p,p+.045,-.39,-.10)
        if d-a>2:
            for j in range(1,5):
                x=a+(d-a)*j/5;box('首层竖梃','trim',x-.035,x+.035,p,q,-.385,-.30)
    # Openings read as dark recessed north-side bays with railings, not guessed balconies indoors.
    for a,d,p,q in BAL:
        box('凹口深色背衬','dark',a,d,p,q,-.455,-.410)
        box('凹口踏面','grey',a,d,p,p+.13,-.41,-.08)
        box('凹口栏横杆','steel',a+.08,d-.08,p+.88,p+.94,-.14,-.08)
        for j in range(8):
            x=a+.12+(d-a-.24)*j/7
            box('凹口栏竖杆','steel',x-.025,x+.025,p+.13,p+.88,-.14,-.09)
    objs=b.flush()
    for o in objs:
        o.data.transform(r.matrix_world.inverted());o.parent=r;o['东墙实景估配']=True
    bpy.context.view_layer.update()
    return check_yifu_east_wall_2027(scene,data)
def check_yifu_east_wall_2027(scene,data):
    c,u,v=frame(data);dep=bpy.context.evaluated_depsgraph_get(); objs=list(bpy.data.collections[COL].objects); assert len(objs)>=9
    for o in objs:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0,o.name
        bm.free()
    for n in OLD:
        o=scene.objects[PREFIX+n];vg=o.vertex_groups[MASK];ids=masked_ids(o,c)
        actual=[x.index for x in o.data.vertices if any(w.group==vg.index and w.weight>.99 for w in x.groups)]
        assert actual==ids and o.modifiers[MASK].invert_vertex_group and o.modifiers[MASK].show_viewport
    def hit(t,z,kind):
        origin=c+u*(WIDTH+1)+v*(END_D-t)+Vector((0,0,z))
        ok,p,_,_,o,_=scene.ray_cast(dep,origin,-u,distance=3)
        assert ok and o.name.startswith('逸夫东实景 · '+kind),(t,z,kind,o.name if o else None,tuple(p))
    for a,d,p,q in NARROW+LOW: hit((a+d)/2+.10,(p+q)/2,'退入玻璃')
    for a,d,p,q in BAL:hit((a+d)/2,(p+q)/2+.34,'凹口深色背衬')
    for x in (2.1,33.1,35.7,37.6):
        for z in (6.4,10.0,17.5,24.1,28.1):hit(x,z,'浅色边墙' if x<5 else '北端无窗浅石墙')
    return dict(new_objects=len(objs),narrow=len(NARROW),ground=len(LOW),recesses=len(BAL),ray_tests=len(NARROW)+len(LOW)+len(BAL)+20)
