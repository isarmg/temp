"""Three evidence-backed hip-roof sections above B015's original stepped shell.
Two dated aerial records and 2026 public courtyard photo; reference fit, not survey.
"""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B015 · 学10楼三段四坡屋顶'
SRC='Esri Wayback 49999 (2025-04-23 LG02 0.34m) / 12718 (2026-01-11 WV02 0.50m), 30cm imagery sample. https://www.cugb.edu.cn/u/cms/www/202605/13161042jn2e.jpg'
POLY=((-63.99,145.525),(-64.235,154.007),(2.391,155.911),(2.676,145.897),(33.333,146.77),(33.645,135.823),(1.698,134.916),(1.563,139.801),(-58.333,138.102),(-58.102,130.153),(-93.388,129.149),(-93.836,144.68))
A=Vector((*POLY[1],0));Z=Vector((0,0,1));U=(Vector((*POLY[2],0))-A).normalized();V=U.cross(Z)
# Local along-ridge span, cross-ridge span, left/right hip runs, ridge rise.
# Three overlapping rectangles whose union matches existing stepped plan.
SECTIONS=(('中段',-.12,66.78,-.12,16.21,8.0,8.0,2.45),
          ('西翼',-29.98,5.57,8.36,24.14,7.65,7.65,1.73),
          ('东翼',65.23,97.45,9.90,21.10,5.40,5.40,1.37))

def point(s,d,z):return A+U*s+V*d+Z*z

def original(scene):
    r,=[o for o in scene.objects if (o.get('档案编号'),o.get('地图ID'))==('B015','w244249226')]
    vs=[r.matrix_world@v.co for v in r.data.vertices]
    for p in POLY:assert min((Vector((v.x,v.y))-Vector(p)).length for v in vs)<.06,(r.name,p)
    top=max(v.z for v in vs);assert abs(top-15.2)<.15,(r.name,top)
    return r,top

def mat(name,rgb):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.88
    return m

def hip_surface(s,d,spec,eave):
    _,x0,x1,y0,y1,hl,hr,rise=spec
    if not (x0<=s<=x1 and y0<=d<=y1):return None
    return eave+rise*min(1.,(s-x0)/hl,(x1-s)/hr,(d-y0)/((y1-y0)/2),(y1-d)/((y1-y0)/2))

def make_hip(c,sp,eave,bottom,roof,edge):
    name,x0,x1,y0,y1,hl,hr,rise=sp;yc=(y0+y1)*.5
    # bottom 0..3; eave 4..7; ridge 8,9; triangulated sloping panels
    ring=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    v=[point(x,y,z) for z in (bottom,eave) for x,y in ring]+[point(x0+hl,yc,eave+rise),point(x1-hr,yc,eave+rise)]
    faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),
           (4,8,9),(4,9,5),(5,9,6),(6,9,8),(6,8,7),(7,8,4)]
    me=bpy.data.meshes.new('B015 四坡 '+name);me.from_pydata(v,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    me.materials.append(roof);me.materials.append(edge)
    for p in me.polygons:p.material_index=1 if p.index<5 else 0
    o=bpy.data.objects.new(me.name,me);c.objects.link(o);return o

def apply(scene):
    r,top=original(scene);eave=top+.06;bottom=top-.09
    if bpy.data.collections.get(COL):raise ValueError('Duplicate B015 hip roof patch')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['来源']=SRC;c['估设']='三段原平面闭合相交屋顶、现有外墙顶作檐参考，坡高为照片观感估配，不测绘。保持原实体和所有立面；不猜屋顶设备。';c['檐名义 m']=eave
    roof=mat('B015 旧红瓦 · 中灰暖红',(.285,.119,.085));edge=mat('B015 四坡屋檐深灰边',(.115,.086,.071))
    pieces=[make_hip(c,sp,eave,bottom,roof,edge) for sp in SECTIONS];main=pieces[0]
    # Exact solid union, no legacy selection/object changes. Original roof/wall mesh stays intact.
    before=list(bpy.context.selected_objects);active=bpy.context.view_layer.objects.active
    try:
        bpy.context.view_layer.objects.active=main
        for piece in pieces[1:]:
            mod=main.modifiers.new('Join hip wing','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=piece
            bpy.context.view_layer.update();bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(piece,do_unlink=True)
    finally:
        bpy.context.view_layer.objects.active=active
    main.name='B015 · 三段相接四坡红瓦';main['档案关联']='B015/w244249226';main['来源']=SRC
    bpy.context.view_layer.update();return c

def check(scene):
    root,top=original(scene);c=bpy.data.collections[COL];assert len(c.objects)==1
    o,=c.objects;assert not o.modifiers and o.type=='MESH'
    bm=bmesh.new();bm.from_mesh(o.data)
    try:
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        # verify resulting one connected solid component
        seen=set();stack=[next(iter(bm.verts))]
        while stack:
            v=stack.pop()
            if v in seen:continue
            seen.add(v);stack.extend(e.other_vert(v) for e in v.link_edges)
        assert len(seen)==len(bm.verts)
    finally:bm.free()
    eave=top+.06;bvh=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
    # Actual top hits across 3 sections, on hips, ridges, overlaps; no exterior spill beyond .13m.
    count=0
    for sp in SECTIONS:
        _,x0,x1,y0,y1,hl,hr,rise=sp
        for i in range(1,16):
            s=x0+(x1-x0)*i/16
            for j in range(1,10):
                d=y0+(y1-y0)*j/10
                expect=max(v for f in SECTIONS if (v:=hip_surface(s,d,f,eave)) is not None)
                loc,*_=bvh.ray_cast(point(s,d,eave+5),-Z,10.)
                assert loc is not None and abs(loc.z-expect)<.006,(s,d,loc,expect)
                count+=1
    for s,d in ((-30.4,15),(-18,6),(10,19),(80,8),(98,15),(70,24)):
        loc,*_=bvh.ray_cast(point(s,d,eave+5),-Z,10.);assert loc is None,(s,d,loc)
    assert abs(max(v.co.z for v in o.data.vertices)-(eave+2.45))<.006
    return {'roof_meshes':1,'visible_hip_sections':3,'surface_probes':count,'outside_probes':6,'original_shell_top_m':top,'nominal_eave_m':eave,'main_ridge_m':eave+2.45,'roof_polygons':len(o.data.polygons)}
