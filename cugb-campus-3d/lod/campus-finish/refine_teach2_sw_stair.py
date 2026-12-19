"""Localized external steel stair and recessed south-west wing apertures on B009."""
import bmesh
import bpy
from mathutils import Vector
from build_east_gate import Batches, noise_mat
from check_teach2_north import bvh
from refine_teaching_east import Edge

SCOPE = "B009 · 西短翼南侧金属梯"
MARK = "教2西南侧梯 · 实证构件"
WALL = "教2 · 砖红端楼浅格窗 · "
REVEALS = (
    ("首层低窗", 6.90, 8.55, 1.72, 3.08),
    ("地面窄门", 10.02, 10.97, .10, 2.27),
    ("架高侧门", 11.65, 12.74, 1.22, 3.26),
)
LAND = (11.52, 13.04)
Z_GRADE, RISE, GOING = .10, .16, .25


def edge(data):
    row, = (r for r in data["buildings"] if r["archive_code"] == "B009")
    assert row["key"] == "w171762556"
    ring = row["polygon"][0]
    e = Edge(ring[10], ring[9], -1)
    assert 13.8 < e.l < 13.9 and e.ny < -.99
    return e


def replace_low_template(root, e):
    """Cut the one low i9 overlay; preserve both ends' unrelated mesh islands."""
    origin = Vector(e.p(0, 0, 0))
    axis, normal = Vector((e.x,e.y,0)), Vector((e.nx,e.ny,0))
    remove = {
        "炭灰石基":1, "石勒脚分层线":2, "深灰竖分框":9, "横窗梃":9,
        "深窗洞":3, "玻璃门窗":3, "浅石窗台":3,
    }
    for kind in (*remove, "红砖主体面"):
        obj, = (o for o in root.children_recursive if o.name == WALL+kind)
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            pending = set(bm.verts)
            islands = []
            while pending:
                seed = pending.pop()
                island = [seed]
                for vert in island:
                    for line in vert.link_edges:
                        other = line.other_vert(vert)
                        if other in pending:
                            pending.remove(other)
                            island.append(other)
                pts = [obj.matrix_world @ v.co - origin for v in island]
                if (all(-.012 < p.dot(axis) < e.l+.012 and -.012 < p.dot(normal) < .48 for p in pts)
                    and min(p.z for p in pts) < 3.31):
                    islands.append(island)
            if kind == "红砖主体面":
                assert len(islands) == 1 and len(islands[0]) == 8
                inv = obj.matrix_world.inverted()
                for vert in islands[0]:
                    p = obj.matrix_world @ vert.co
                    if p.z < .01:
                        p.z = 3.32
                        vert.co = inv @ p
            else:
                assert len(islands) == remove[kind], (kind,len(islands))
                bmesh.ops.delete(bm,geom=[v for island in islands for v in island],context="VERTS")
            bm.normal_update()
            bm.to_mesh(obj.data)
            obj.data.update()
        finally:
            bm.free()


def apply_teach2_sw_stair(scene, parent, data):
    root, = (o for o in scene.objects if o.get("档案编号") == "B009")
    assert root["地图ID"] == "w171762556" and SCOPE not in bpy.data.collections
    e = edge(data)
    bpy.context.view_layer.update()
    replace_low_template(root,e)
    grp = bpy.data.collections.new(SCOPE)
    parent.children.link(grp)
    grp["参照"] = "2022竣工报道 071903241z2s；2023植树 03183803pyzd；03183821uysd 定位南院"
    grp["范围"] = "只做 B009 i9 西短翼南外墙首层及外侧钢梯；洞口和阶数为视觉估模，不作测绘或室内通行。"
    g = Batches(grp)
    colors = {"brick":("954d3f","b56d58"),"stone":("444945","666c67"),"joint":("353934","424841"),
              "metal":("596062","747b7c"),"tread":("414747","535c5c"),"frame":("303b3d","4d5759"),
              "glass":("29434a","4a6265"),"dark":("292e2e","414441"),"paving":("898982","aaa69b")}
    m = {k:noise_mat("教2西南 · "+k,*c,.31 if k in ("metal","glass") else .78,9,145,.001)
         for k,c in colors.items()}
    def box(tag,k,x,d,z,w,dep,h):
        e.box(g,"教2西南 · "+tag,m[k],x,d,z,w,dep,h)
    def span(tag,k,x0,x1,z0,z1,d,dep):
        if x1-x0 > .004 and z1-z0 > .004:
            box(tag,k,(x0+x1)/2,d,(z0+z1)/2,x1-x0,dep,z1-z0)
    def tube(tag,a,b,r=.019):
        e.tube(g,"教2西南 · "+tag,m["metal"],a,b,r,r,8)

    # Only cut the cosmetic low register. The original whole-building structural
    # face remains as the back of these closed exterior windows/doors.
    cuts = sorted({0.,1.36,3.32,*(z for _,_,_,lo,hi in REVEALS for z in (lo,hi))})
    for low,high in zip(cuts,cuts[1:]):
        stone = high<=1.36
        spans = [(a,b) for _,a,b,zl,zh in REVEALS if zl<=low and zh>=high]
        left = 0.
        for a,b in spans+[(e.l,e.l)]:
            span("灰石勒脚" if stone else "暖红低墙","stone" if stone else "brick",
                 left,a,low,high,.117 if stone else .087,.158 if stone else .155)
            left = b
    for name,a,b,lo,hi in REVEALS:
        span(name+" · 暗底","dark",a,b,lo,hi,.016,.020)
        span(name+" · 深色玻璃","glass",a+.042,b-.042,lo+.042,hi-.042,.043,.027)
        for x in (a+.029,(a+b)/2,b-.029) if name=="首层低窗" else (a+.029,b-.029):
            box(name+" · 向内凹的竖框","frame",x,.078,(lo+hi)/2,.058,.105,hi-lo)
        for z in (lo+.029,hi-.029):
            box(name+" · 向内凹的横框","frame",(a+b)/2,.079,z,b-a,.106,.058)
        if name == "首层低窗":
            box(name+" · 窗底收边","stone",(a+b)/2,.099,lo-.035,b-a+.075,.19,.070)
    for z in (.491,.971):
        first=0.
        for _name,a,b,lo,hi in REVEALS:
            if lo < z < hi:
                span("石勒脚横缝","joint",first,a,z-.006,z+.006,.198,.018)
                first=b
        span("石勒脚横缝","joint",first,e.l,z-.006,z+.006,.198,.018)
    xl,xh=LAND
    last=xh+6*GOING
    box("接地铺装垫","paving",12.62,.802,.0375,5.40,1.504,.125)
    box("钢平台","metal",(xl+xh)/2,.70,1.18,xh-xl,1.14,.08)
    for i in range(6):
        z=1.22-(i+1)*RISE
        box("独立钢踏面"+str(i+1),"tread",xh+(i+.5)*GOING,.70,z-.025,GOING,1.05,.05)
    for y in (.22,1.18):
        tube("斜梁",(xh,y,1.14),(last,y,Z_GRADE),.057)
    for x,y in ((xl+.12,.27),(xl+.12,1.13),(xh-.14,1.13)):
        box("落地立柱","metal",x,y,.651,.078,.078,1.142)
        box("立柱座板","metal",x,y,.113,.15,.15,.026)
    for x in (xl+.03,xl+.26,xl+.49,xl+.72,xl+.95,xl+1.18,xh):
        tube("平台栏杆立件",(x,1.252,1.22),(x,1.252,2.12))
    tube("平台上扶手",(xl+.03,1.252,2.12),(xh,1.252,2.12),.029)
    tube("平台底横条",(xl+.03,1.252,1.33),(xh,1.252,1.33),.017)
    for i in range(1,7):
        x=xh+i*GOING; z=1.22-i*RISE
        tube("斜段栏杆立件",(x,1.252,z),(x,1.252,z+.90))
    tube("斜段上扶手",(xh,1.252,2.12),(last,1.252,2.12-6*RISE),.029)
    tube("斜段下横条",(xh,1.252,1.33),(last,1.252,1.33-6*RISE),.017)
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    for ob in g.flush():
        tr=ob.matrix_world.copy()
        ob.parent=root
        ob.matrix_parent_inverse=inv
        ob.matrix_world=tr
        ob[MARK]=True
    return grp


def check_teach2_sw_stair(scene, data):
    root, = (o for o in scene.objects if o.get("档案编号") == "B009")
    grp=bpy.data.collections[SCOPE]
    assert all(o.type=="MESH" and o.parent==root and o.get(MARK) for o in grp.objects)
    e=edge(data); by=Vector((e.nx,e.ny,0))
    vis=bvh([root]+[o for o in root.children_recursive if o.type=="MESH" and not o.hide_render and not o.hide_viewport])
    model=bvh(grp.objects)
    for name,x0,x1,z0,z1 in REVEALS:
        u=x0+.181
        for delta,label in ((0,name+" · 深色玻璃"),(-.25,"暖红低墙"),(x1-u+.17,"暖红低墙")):
            point,ob=vis(e.p(u+delta,.38,(z0+z1)/2+.23),-by)
            assert ob and label in ob.name,(name,delta,ob)
            if delta==0:
                assert .045 < (point-Vector(e.p(u,0,0))).dot(by) < .064
    for i in range(6):
        p,o=model(e.p(LAND[1]+(i+.5)*GOING,.71,1.5),(0,0,-1))
        assert o and "独立钢踏面"+str(i+1) in o.name and abs(p.z-(1.22-(i+1)*RISE))<.002,(i,p,o)
    p,o=model(e.p(sum(LAND)/2,.68,1.5),(0,0,-1))
    assert o and "钢平台" in o.name and abs(p.z-1.22)<.002
    for x,z,tag in ((12.,2.12,"平台上扶手"),(13.54,1.80,"斜段上扶手"),(14.51,1.18,"斜段上扶手")):
        _,o=model(e.p(x,1.55,z),-by)
        assert o and tag in o.name,(x,z,o)
    for x,y in ((11.64,.27),(11.64,1.13),(12.90,1.13)):
        p,o=model(e.p(x+.055,y,.31),(0,0,-1))
        assert o and "立柱座板" in o.name and abs(p.z-.126)<.003,(o,p)
        p,o=model(e.p(x+.101,y,.109),(0,0,-1))
        assert o and "接地铺装垫" in o.name and abs(p.z-Z_GRADE)<.002,(o,p)
    for x,z in ((1,4.6),(13,8),(16,1.12)):
        assert not model(e.p(x,2,z),-by)[1],(x,z)
    return {"editable_meshes":len(grp.objects),"glazed_reveals":3,"treads":6,"geometry_probes":28}
