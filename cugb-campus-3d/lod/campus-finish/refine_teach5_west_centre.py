"""B006 west central wall: only separately visible upper windows in December 2026 photo.
Preserve the original solid depth/outline; leave obscured lower wall and two end wings unchanged.
"""
import math
import bpy
from mathutils import Vector
from refine_teaching_5 import frame,MAP_ID,CENTRE,REAR,FIRST,PITCH,H
COL="B006 · 教5楼 | 西中央可辨上窗"
MARK="B006西中央上窗实证"
OLD="B006 · 低细节后墙示意"
MASK="西中央 · 原深实体可逆遮罩"
LEGACY="B006 · 教五楼 · w171762249 · 示意门窗"
LEGACY_MASK="西中央 · 通用窗片局部遮罩"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202612/071723283eyc.jpg"
X0,X1=-CENTRE,CENTRE
D0,D1=-16.745,-.435
Z0,Z1=0.,18.80
W=1.39
# Camera looks east across playing field. Estimated center-line projection
# from the north and south end tips, confirmed upper openings only. Gaps
# are deliberate (twigs, people, floodlight masts), not missing array elements.
ROWS=((FIRST+2*PITCH,(4.4,-23.15)),
      (FIRST+3*PITCH,(10.8,4.4,-6.0,-9.5,-12.5,-16.25,-23.15)))
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def coords(p,origin,u,v):
    p=p-origin
    return (p.dot(u),p.dot(v),p.z)

def reference(scene,data):
    root,=[o for o in scene.objects if o.get("档案编号")=="B006"]
    assert root.get("地图ID")==MAP_ID
    old=scene.objects[OLD];assert old.parent==root and len(old.data.vertices)==8
    origin,u,v=frame(data)
    values=[coords(old.matrix_world@p.co,origin,u,v) for p in old.data.vertices]
    bounds=tuple(q for ax in zip(*values) for q in (min(ax),max(ax)))
    assert all(abs(a-b)<.001 for a,b in zip(bounds,(X0,X1,D0,D1,Z0,Z1))),bounds
    return root,old,origin,u,v

def legacy_plan(scene,origin,u,v):
    ob=scene.objects[LEGACY];assert ob.hide_render
    faces=[]
    for p in ob.data.polygons:
        assert len(p.vertices)==4
        vtx=[coords(ob.matrix_world@ob.data.vertices[j].co,origin,u,v) for j in p.vertices]
        xs,ds,zs=zip(*vtx)
        if min(xs)>=X0-.001 and max(xs)<=X1+.001 and REAR-.052<=min(ds)<=max(ds)<=REAR-.026:
            faces.append(frozenset(p.vertices))
    assert faces and len(set().union(*faces))==4*len(faces)
    return ob,faces

def apply_teach5_west_centre(scene,data):
    root,old,origin,u,v=reference(scene,data)
    ob,old_faces=legacy_plan(scene,origin,u,v)
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col["实景"]=PHOTO+"；2026-12-07校方雪景原片上部裁切。"
    col["范围"]="只补七处清晰顶排、二处清晰次顶排；轴位沿该图北南端投影估配。原50m中央深实体轮廓保留，遮挡部分不外推，两个端翼不变。"
    col["不确定性"]="树枝、人物和灯杆遮挡。非测绘；不补遮挡下部、设备、屋顶字或所有窗。"
    mats={
        "stone":old.active_material,"red":bpy.data.materials["教5楼 · 红棕窗裙"],
        "stripe":bpy.data.materials["教5楼 · 石材收口"],"dark":bpy.data.materials["教5楼 · 室内与下口"],
        "frame":bpy.data.materials["教5楼 · 灰铝窗框"],"glass0":bpy.data.materials["教5楼 · 青灰窗 01"],
        "glass1":bpy.data.materials["教5楼 · 青灰窗 03"]}
    inv=root.matrix_world.inverted()
    def box(name,key,a,b,c,d,z0,z1):
        assert b>a and d>c and z1>z0,(name,a,b,c,d,z0,z1)
        pts=[inv@(origin+u*x+v*y+Vector((0,0,z))) for z in (z0,z1) for x,y in ((a,c),(b,c),(b,d),(a,d))]
        n="教5西中央 · "+name
        mesh=bpy.data.meshes.new(n);ob=bpy.data.objects.new(n,mesh);col.objects.link(ob)
        # u north, v east: transform handedness is reversed, so reverse all faces.
        faces=[tuple(reversed(f)) for f in FACES] if u.cross(v).z<0 else FACES
        mesh.from_pydata(pts,[],faces);mesh.update();mesh.materials.append(mats[key]);ob.parent=root
        ob[MARK]=True
        return ob
    # Rebuild solid identical in exterior extents except precisely recessed
    # shallow openings. Deep interior volume is maintained as a single solid.
    shell=D0+.46
    box("保留原深体量","stone",X0,X1,shell,D1,Z0,Z1)
    cuts=sorted({Z0,Z1}|{p for z,_ in ROWS for p in (z,z+H)})
    for lo,hi in zip(cuts,cuts[1:]):
        axes=next((x for z,x in ROWS if z<(lo+hi)/2<z+H),())
        if not axes:
            box("遮挡区原实墙","stone",X0,X1,D0,shell,lo,hi);continue
        cur=X0
        for x in sorted(axes):
            a,b=x-W/2,x+W/2
            assert a>cur
            box("窗间实体浅石墙","stone",cur,a,D0,shell,lo,hi);cur=b
        box("窗间实体浅石墙","stone",cur,X1,D0,shell,lo,hi)
    glass=0
    for row,(z,axes) in enumerate(ROWS):
        for j,x in enumerate(axes):
            a,b=x-W/2,x+W/2;tag=f"第{row+1}排证实轴{j+1} · "
            box(tag+"窗后暗衬","dark",a,b,D0+.35,D0+.44,z,z+H)
            box(tag+"浅石窗台","stripe",a-.025,b+.025,D0-.058,D0+.265,z-.064,z)
            box(tag+"左侧石返","stone",a,a+.055,D0,D0+.28,z,z+H)
            box(tag+"右侧石返","stone",b-.055,b,D0,D0+.28,z,z+H)
            box(tag+"上侧石返","stone",a+.055,b-.055,D0,D0+.28,z+H-.052,z+H)
            ia,ib=a+.055,b-.055;fw=.060;nf,nb=D0+.11,D0+.174
            for i,xx in enumerate((ia+fw/2,x,ib-fw/2)):
                box(tag+f"竖框{i+1}","frame",xx-fw/2,xx+fw/2,nf,nb,z,z+H-.052)
            for i,(zl,zh) in enumerate(((z,z+.055),(z+H*.75-.025,z+H*.75+.025),(z+H-.111,z+H-.052))):
                for p,q in ((ia+fw,x-fw/2),(x+fw/2,ib-fw)):
                    box(tag+f"横框{i+1}","frame",p,q,nf,nb,zl,zh)
            for key,(p,q) in zip(("glass0","glass1"),((ia+fw,x-fw/2),(x+fw/2,ib-fw))):
                for zl,zh in ((z+.055,z+H*.75-.025),(z+H*.75+.025,z+H-.111)):
                    box(tag+"凹入青灰窗玻璃",key,p,q,D0+.178,D0+.203,zl,zh);glass+=1
            box(tag+"红棕窗裙","red",a-.025,b+.025,D0-.038,D0,z-1.30,z-.08)
    for item,lab,indices in ((old,MASK,list(range(len(old.data.vertices)))),(ob,LEGACY_MASK,sorted(set().union(*old_faces)))):
        g=item.vertex_groups.new(name=lab);g.add(indices,1.,"REPLACE")
        mod=item.modifiers.new(lab,"MASK");mod.vertex_group=g.name;mod.invert_vertex_group=True;mod.use_smooth=False
    col["可辨窗数"]=sum(len(axes) for _,axes in ROWS)
    col["旧中央模板窗遮罩数"]=len(old_faces)
    bpy.context.view_layer.update()
    return col

def check_teach5_west_centre(scene,data):
    root,old,origin,u,v=reference(scene,data)
    legacy,old_faces=legacy_plan(scene,origin,u,v)
    c=bpy.data.collections.get(COL);assert c and c["可辨窗数"]==9
    assert all(o.parent==root and o.get(MARK) and o.type=="MESH" for o in c.objects)
    assert old.modifiers.get(MASK) and legacy.modifiers.get(LEGACY_MASK)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    assert len(old.evaluated_get(dg).data.vertices)==0
    from collections import Counter
    affected=set().union(*old_faces)
    mg=legacy.vertex_groups[LEGACY_MASK]
    assert {p.index for p in legacy.data.vertices if any(g.group==mg.index and g.weight==1. for g in p.groups)}==affected
    for tag in ("西南端翼 · 通用窗片局部遮罩","西北端翼 · 通用窗片局部遮罩"):
        if legacy.modifiers.get(tag):
            gp=legacy.vertex_groups[tag]
            other={p.index for p in legacy.data.vertices if any(g.group==gp.index and g.weight==1. for g in p.groups)}
            assert not affected & other
            affected |= other
    def faces(mesh,omit=frozenset()):
        return Counter(tuple(sorted(tuple(round(n,5) for n in mesh.vertices[j].co) for j in p.vertices))
          for p in mesh.polygons if not (set(p.vertices)&omit))
    assert faces(legacy.evaluated_get(dg).data)==faces(legacy.data,affected)
    def ray(x,z,expected,dep):
        p=origin+u*x+v*(D0-.25)+Vector((0,0,z))
        h,q,n,_,ob,_=scene.ray_cast(dg,p,v,distance=.68)
        assert h and ob.name.startswith("教5西中央 · "+expected),(x,z,ob.name if h else None)
        assert abs(coords(q,origin,u,v)[1]-D0-dep)<.002
    probes=0
    for row,(z,axes) in enumerate(ROWS):
        for j,x in enumerate(axes):
            for a in (-.25,.25):
                for b in (.6,H*.87):
                    ray(x+a,z+b,f"第{row+1}排证实轴{j+1} · 凹入青灰窗玻璃",.178);probes+=1
    for x in (-20.,-2.,15.):
        for z in (5.5,8.5):
            ray(x,z,"遮挡区原实墙",0.)
    return {"native_meshes":len(c.objects),"photo_visible_windows":9,"actual_recess_probe_rays":probes,
            "unseen_lower_solid_probes":6,"old_central_placeholder_faces":len(old_faces)}
