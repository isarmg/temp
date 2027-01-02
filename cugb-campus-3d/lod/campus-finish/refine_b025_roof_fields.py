"""B025 L elbow: three photo-visible outlined roof fields, not equipment or measured heights."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_testing_roof_visible import root_for,position,Z,COL as PIPE_COL
COL="B025 · 三处实见屋面分区"
MARK="B025独立屋面分区"
SOURCE="Esri 12718、49999 原生z19 x431583/431584 y198506/198507；现行影像和12718同源，仅两独立日期证据。"
# Conservative interior rectangles in current/12718 pixel convention. 49999
# is registered by relative roof corners, not by interpreting shifted shadows.
FIELDS=(("东翼内侧长区",231,255,329,392),
        ("南翼中东部横区",166,224,411,432),
        ("内折角独立方区",231,270,405,432))
TOP=Z+.031;BOTTOM=Z-.003;EDGE=.18

def bounds(field):
    _,x0,x1,y0,y1=field
    p=position(x0,y1);q=position(x1,y0)
    return p.x,q.x,p.y,q.y

def material(name,color):
    m=bpy.data.materials.get(name)
    if not m:
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
        m.use_nodes=True;node=m.node_tree.nodes["Principled BSDF"];node.inputs["Base Color"].default_value=m.diffuse_color;node.inputs["Roughness"].default_value=.88
    return m

def tree(o,dg):
    e=o.evaluated_get(dg)
    return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])

def footprint(field):
    x0,x1,y0,y1=bounds(field)
    for i in range(7):
        for j in range(7):
            yield x0+.012+(x1-x0-.024)*i/6,y0+.012+(y1-y0-.024)*j/6

def support(t,x,y):
    q,*_=t.ray_cast(Vector((x,y,Z+1)),Vector((0,0,-1)),2.)
    assert q is not None and abs(q.z-Z)<.0003,(x,y,q)
    return q

def scene_ray(scene,dg,x,y):
    ok,q,n,i,o,m=scene.ray_cast(dg,Vector((x,y,Z+1)),Vector((0,0,-1)),distance=2.)
    if ok and o.name=="B025 · 屋顶编号":
        # Existing optional archival text exactly identified, not architecture.
        assert o.type=="FONT" and o.data.body=="B025" and o.parent is None
        low=min((o.matrix_world@Vector(v)).z for v in o.bound_box)
        assert abs(low-20.55)<.001 and low>TOP+.5
        ok,q,n,i,o,m=scene.ray_cast(dg,Vector((x,y,low-.003)),Vector((0,0,-1)),distance=2.)
    return ok,q,n,i,o,m

def mesh(field):
    x0,x1,y0,y1=bounds(field)
    outer=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    inner=((x0+EDGE,y0+EDGE),(x1-EDGE,y0+EDGE),(x1-EDGE,y1-EDGE),(x0+EDGE,y1-EDGE))
    vv=[(x,y,z)for z,loop in ((BOTTOM,outer),(TOP,outer),(TOP,inner))for x,y in loop]
    ff=[(3,2,1,0)]
    for i in range(4):
        j=(i+1)%4
        ff.append((i,j,j+4,i+4));ff.append((i+4,j+4,j+8,i+8))
    ff.append((8,9,10,11))
    return vv,ff

def name(field):return "测试楼屋面 · "+field[0]

def apply(scene,layers):
    assert not bpy.data.collections.get(COL)
    root=root_for(scene);assert bpy.data.collections.get(PIPE_COL)
    dg=bpy.context.evaluated_depsgraph_get();rt=tree(root,dg)
    for field in FIELDS:
        for x,y in footprint(field):
            support(rt,x,y)
            ok,q,_,_,o,_=scene_ray(scene,dg,x,y)
            assert ok and o==root and abs(q.z-Z)<.0003,(field[0],x,y,o.name if o else "")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["证据"]=SOURCE;c["范围"]="两期稳定可辨屋面分区边界；仅3.1cm表现层和名义18cm描边，不认定实测凸高、屋面房间或设备。"
    mats=(material("测试楼屋面 · 实见浅灰分区边",(.43,.44,.42)),
          material("测试楼屋面 · 实见暗灰分区面",(.23,.25,.24)))
    for field in FIELDS:
        vv,ff=mesh(field);n=name(field)
        me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update()
        for m in mats:me.materials.append(m)
        me.polygons[-1].material_index=1
        o=bpy.data.objects.new(n,me);c.objects.link(o);o[MARK]=True;o["关联楼体"]="B025";o["证据"]=SOURCE
    bpy.context.view_layer.update()
    return check(scene,layers)

def check(scene,layers):
    root=root_for(scene);c=bpy.data.collections[COL]
    assert {o.name for o in c.objects}=={name(f)for f in FIELDS}
    dg=bpy.context.evaluated_depsgraph_get();rt=tree(root,dg)
    probes=border=negative=overlap=0;area=0.;ts=[]
    for field in FIELDS:
        o=c.objects[name(field)];assert o.get(MARK) and o.visible_get() and not o.hide_render and not o.hide_viewport
        v,f=mesh(field)
        assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f)
        assert all((o.matrix_world@p.co-Vector(q)).length<.00012 for p,q in zip(o.data.vertices,v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        x0,x1,y0,y1=bounds(field);area+=(x1-x0)*(y1-y0)
        bt=tree(o,dg);ts.append(bt)
        for x,y in footprint(field):
            support(rt,x,y)
            ok,q,_,i,ob,_=scene_ray(scene,dg,x,y)
            assert ok and ob==o and abs(q.z-TOP)<.0002,(field[0],x,y,ob.name if ob else "")
            assert o.data.polygons[i].material_index==int(x0+EDGE<x<x1-EDGE and y0+EDGE<y<y1-EDGE)
            probes+=1
        for x,y in ((x0+.07,(y0+y1)/2),(x1-.07,(y0+y1)/2),((x0+x1)/2,y0+.07),((x0+x1)/2,y1-.07)):
            p,_,i,_=bt.ray_cast(Vector((x,y,Z+1)),Vector((0,0,-1)),2.)
            assert p and o.data.polygons[i].material_index==0;border+=1
        for x,y in ((x0-.08,(y0+y1)/2),(x1+.08,(y0+y1)/2),((x0+x1)/2,y0-.08),((x0+x1)/2,y1+.08)):
            q,*_=bt.ray_cast(Vector((x,y,Z+1)),Vector((0,0,-1)),2.)
            assert q is None;negative+=1
        # Every genuine neighboring physical mesh, including 21 native pipe
        # forms, is nonintersecting. Original roof has only intended 3mm contact.
        assert bt.overlap(rt)
        for old in scene.objects:
            if old in c.objects[:] or old==root or old.type!="MESH" or old.hide_render or old.hide_viewport or not old.visible_get():continue
            bb=[old.matrix_world@Vector(p)for p in old.bound_box]
            if max(p.x for p in bb)<x0 or min(p.x for p in bb)>x1 or max(p.y for p in bb)<y0 or min(p.y for p in bb)>y1 or max(p.z for p in bb)<BOTTOM or min(p.z for p in bb)>TOP:continue
            assert not bt.overlap(tree(old,dg)),(o.name,old.name)
            overlap+=1
    for i,t in enumerate(ts):
        for u in ts[i+1:]:assert not t.overlap(u)
    pipe_checks=0
    for pipe in bpy.data.collections[PIPE_COL].objects:
        pt=tree(pipe,dg)
        for t in ts:
            assert not t.overlap(pt),(pipe.name,"roof field overlap")
            pipe_checks+=1
    assert pipe_checks==63
    return {"new_closed_meshes":3,"nominal_surface_area_m2":round(area,3),"actual_surface_and_support_probes":probes,"edge_material_probes":border,"negative_extent_probes":negative,"overlap_candidates_checked":overlap,"pairwise_no_overlap":3,"original_pipe_forms":len(bpy.data.collections[PIPE_COL].objects),"actual_pipe_no_overlap_probes":pipe_checks}
