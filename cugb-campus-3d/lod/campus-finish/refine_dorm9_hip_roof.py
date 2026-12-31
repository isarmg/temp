"""B024: trace two dated image acquisitions of the long red hip roof, plus 3 persistent projections."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL='B024 · 学9楼红色四坡屋顶'
SRC='Esri Wayback 49999 / 12718, exact roof origin metadata: 2025-04-23 LG02 0.34m; 2026-01-11 WV02 0.50m; sample 0.30m.'
POLY=((50.608,144.977),(111.239,146.705),(111.681,131.362),(51.050,129.634))
A=Vector((*POLY[0],0)); Z=Vector((0,0,1))
U=(Vector((*POLY[1],0))-A).normalized(); V=U.cross(Z)
L=(Vector((*POLY[1],0))-A).length
W=(Vector((*POLY[3],0))-A).dot(V)
E=.35; RISE=2.60; HIP=7.70
# Three persistent pale/red upright shapes in same relative coordinates on north pitch.
# Their function is unknown; nominal locations, dimensions, and heights are not surveyed.
PROJECTIONS=((10.1,4.7,1.75,1.75,.52),(29.9,4.9,1.40,1.65,.51),(52.7,4.6,1.75,1.80,.55))

def point(s,d,z):return A+U*s+V*d+Z*z

def original(scene):
    root,=[o for o in scene.objects if (o.get('档案编号'),o.get('地图ID'))==('B024','w312370921')]
    p=[root.matrix_world@v.co for v in root.data.vertices]
    assert abs(max(v.z for v in p)-13.12)<.002
    for x,y in POLY:assert min((Vector((v.x,v.y))-Vector((x,y))).length for v in p)<.01
    return root,max(v.z for v in p)

def surface(s,d,eave):
    if not (-E<=s<=L+E and -E<=d<=W+E):return None
    return eave+RISE*min(1.,(s+E)/HIP,(L+E-s)/HIP,(d+E)/(W/2+E),(W+E-d)/(W/2+E))

def mat(name,rgb,rough=.86):
    material=bpy.data.materials.get(name)
    if material:return material
    material=bpy.data.materials.new(name);material.diffuse_color=(*rgb,1);material.use_nodes=True
    p=material.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
    return material

def install(c,root,name,v,f,materials,indices=None):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    for m in materials:me.materials.append(m)
    if indices is not None:
        for p,i in zip(me.polygons,indices):p.material_index=i
    o=bpy.data.objects.new(name,me);c.objects.link(o)
    o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
    o['档案关联']='B024/w312370921';o['来源']=SRC
    return o

def apply(scene):
    root,top=original(scene)
    if bpy.data.collections.get(COL):raise ValueError('B024 roof patch already present')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['来源']=SRC;c['建模限制']='两期正射影像定位，单座四坡红顶和北坡三件长期存在的凸起；凸起用途未核；尺寸、坡高与出檐为估设，不是测绘；墙体和旧檐线不动。'
    eave=top+.06;bottom=top-.08
    c['名义檐高 m']=eave
    roof=mat('学9 · 低饱和旧红色屋面',(.43,.095,.074))
    edge=mat('学9 · 深赭屋檐边',(.19,.062,.051))
    pale=mat('学9 · 屋面凸起浅砖红',(.55,.27,.22))
    ring=((-E,-E),(L+E,-E),(L+E,W+E),(-E,W+E))
    vs=[point(s,d,z) for z in (bottom,eave) for s,d in ring]
    vs += [point(-E+HIP,W/2,eave+RISE),point(L+E-HIP,W/2,eave+RISE)]
    fs=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,9,5),(5,9,6),(6,9,8,7),(7,8,4)]
    install(c,root,'B024 · 连续红色四坡屋面',vs,fs,[roof,edge],[1]*5+[0]*4)
    # Closed projections, not floating and not an assertion of chimney or ventilation type.
    # Sloping lower face intersects the true north pitch by 0.07m.
    for i,(s,d,w,h,rise) in enumerate(PROJECTIONS,1):
        q=((s-w/2,d-h/2),(s+w/2,d-h/2),(s+w/2,d+h/2),(s-w/2,d+h/2))
        zlo=[surface(x,y,eave)-.07 for x,y in q];zhi=max(zlo)+.07+rise
        v=[point(x,y,z) for (x,y),z in zip(q,zlo)]+[point(x,y,zhi) for x,y in q]
        f=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,5,6,7)]
        install(c,root,f'B024 · 北坡可辨低凸起 {i}',v,f,[pale])
    bpy.context.view_layer.update()
    return c

def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)

def check(scene):
    root,top=original(scene);c=scene.collection.children[COL]
    assert len(c.objects)==4
    for o in c.objects:
        assert o.type=='MESH' and o.parent==root and not o.modifiers
        bm=bmesh.new();bm.from_mesh(o.data)
        try: assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    roof=c.objects['B024 · 连续红色四坡屋面'];t=bvh(roof);eave=top+.06
    count=0
    for i in range(1,32):
        for j in range(1,16):
            s=-E+(L+2*E)*i/32;d=-E+(W+2*E)*j/16
            loc,*_=t.ray_cast(point(s,d,eave+6),-Z,9.)
            assert loc is not None and abs(loc.z-surface(s,d,eave))<.006,(s,d,loc)
            count+=1
    for s,d in ((-E-.2,W/2),(L+E+.2,W/2),(L/2,-E-.2),(L/2,W+E+.2)):
        assert t.ray_cast(point(s,d,eave+6),-Z,9.)[0] is None
    pcount=0
    for i,(s,d,w,h,rise) in enumerate(PROJECTIONS,1):
        o=c.objects[f'B024 · 北坡可辨低凸起 {i}'];tb=bvh(o)
        roofmax=max(surface(x,y,eave) for x in (s-w/2,s+w/2) for y in (d-h/2,d+h/2))
        for x in (s-w*.45,s,s+w*.45):
            for y in (d-h*.45,d,d+h*.45):
                lo,*_=tb.ray_cast(point(x,y,eave-1),Z,8.)
                hi,*_=tb.ray_cast(point(x,y,eave+6),-Z,9.)
                assert lo is not None and hi is not None
                assert abs(lo.z-(surface(x,y,eave)-.07))<.006
                assert abs(hi.z-roofmax-rise)<.006
                pcount+=1
        assert tb.ray_cast(point(s+w/2+.10,d,eave+6),-Z,9.)[0] is None
    return {'new_meshes':4,'continuous_hip_roof':1,'persistent_projections':3,'roof_surface_probes':count,'roof_outside_probes':4,'projection_contact_probes':pcount,'original_eave_shell_top_m':top,'nominal_hip_ridge_m':eave+RISE,'footprint_length_m':L,'footprint_width_m':W}
