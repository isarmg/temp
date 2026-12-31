"""Two independently dated images establish persistent B026/B028 rooftop forms."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SRC='Esri World Imagery Wayback 49999 / 12718; 30cm metadata on each building: 2025-04-23 LG02 0.34m and 2026-01-11 WV02 0.50m.'
Z=Vector((0,0,1))
SPECS={
 'B026':dict(id='w346765171',top=15.24,name='B026 · 学15楼西侧五个浅顶',a=(53.212,159.942),b=(109.993,161.732),poly=((52.214,191.295),(53.212,159.942),(109.993,161.732),(108.981,193.540),(94.225,193.072),(94.710,177.817),(71.123,177.070),(70.652,191.881)),
  blocks=[(f'B026 · 西侧浅色矩形顶物 {i}',9.15,3.15+3.35*(i-1),3.60,2.85,.48,'pale') for i in range(1,6)]),
 'B028':dict(id='w361378723',top=18.95,name='B028 · 学16楼北段浅色凸起和蓝灰长条',a=(114.745,105.754),b=(89.516,105.829),poly=((89.516,105.829),(89.581,84.528),(95.498,84.551),(95.857,43.014),(115.890,43.376),(114.745,105.754)),
  blocks=[('B028 · 北段西浅色方顶',13.2,9.2,3.20,3.75,1.25,'pale'),('B028 · 北段东浅色方顶',9.0,9.2,3.35,3.75,1.20,'pale')]),
}
# Each blue-grey strip is a physically closed cuboid. Between strips the gap remains real.
BLUE=[(2.30+i*1.95,13.2,1.78,10.9,.16) for i in range(4)]

def root_frame(scene,key):
    spec=SPECS[key]
    root,=[o for o in scene.objects if o.type=='MESH' and (o.get('档案编号'),o.get('地图ID'))==(key,spec['id'])]
    vs=[root.matrix_world@v.co for v in root.data.vertices]
    top=max(v.z for v in vs);base=min(v.z for v in vs)
    assert abs(top-spec['top'])<.003 and abs(base-.04)<.005
    for x,y in spec['poly']:
        assert min((Vector((v.x,v.y))-Vector((x,y))).length for v in vs)<.006
    a=Vector((*spec['a'],0));u=(Vector((*spec['b'],0))-a).normalized();v=Z.cross(u)
    return root,a,u,v,top

def p3(frame,s,d,z):
    _,a,u,v,_=frame
    return a+u*s+v*d+Z*z

def mat(name,rgb,rough=.86):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough
    return m

def build_box(frame,outverts,outfaces,s0,d0,s1,d1,z0,z1):
    off=len(outverts)
    outverts.extend(p3(frame,s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
    outfaces.extend(tuple(off+i for i in seq) for seq in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def install(c,root,name,vertices,faces,material,key):
    m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    m.materials.append(material)
    ob=bpy.data.objects.new(name,m);c.objects.link(ob);ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted()
    ob['档案关联']=key+'/'+SPECS[key]['id'];ob['来源']=SRC
    return ob

def apply(scene):
    pale=mat('学15-16 · 浅灰白屋面顶物',(.72,.71,.66))
    blue=mat('学16 · 蓝灰屋面长条',(.155,.235,.285),.48)
    for key,spec in SPECS.items():
        frame=root_frame(scene,key);root,_,_,_,top=frame
        assert bpy.data.collections.get(spec['name']) is None,'patch already present'
        c=bpy.data.collections.new(spec['name']);scene.collection.children.link(c)
        c['来源']=SRC;c['精度']='两个时相的持久可见顶物；实际位置按相对原屋面估配，凸起高度、尺寸为估设，不宣称设备功能、内部构造或测绘准确性。原建筑及其他几何保留。'
        for name,s,d,w,h,rise,_ in spec['blocks']:
            verts,faces=[],[];build_box(frame,verts,faces,s-w/2,d-h/2,s+w/2,d+h/2,top-.06,top+rise)
            install(c,root,name,verts,faces,pale,key)
        if key=='B028':
            verts,faces=[],[]
            for s,d,w,h,rise in BLUE:build_box(frame,verts,faces,s,d,s+w,d+h,top-.035,top+rise)
            install(c,root,'B028 · 东侧蓝灰四列长条屋面体',verts,faces,blue,key)
    bpy.context.view_layer.update()
    return check(scene)

def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)

def check(scene):
    bpy.context.view_layer.update()
    probes,meshcount,gaps=0,0,0
    for key,spec in SPECS.items():
        f=root_frame(scene,key);root,_,_,_,top=f;c=bpy.data.collections[spec['name']]
        assert len(c.objects)==len(spec['blocks'])+(key=='B028')
        roof=bvh(root)
        for o in c.objects:
            assert o.parent==root and o.type=='MESH' and not o.modifiers
            bm=bmesh.new();bm.from_mesh(o.data)
            try:
                assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
                assert len(bm.verts)==(32 if '四列' in o.name else 8)
            finally:bm.free()
            meshcount+=1
        lst=[(c.objects[n],s-w/2,d-h/2,s+w/2,d+h/2,hgt,.06) for n,s,d,w,h,hgt,_ in spec['blocks']]
        if key=='B028':
            ob=c.objects['B028 · 东侧蓝灰四列长条屋面体']
            lst.extend((ob,s,d,s+w,d+h,hgt,.035) for s,d,w,h,hgt in BLUE)
            t=bvh(ob)
            for b1,b2 in zip(BLUE,BLUE[1:]):
                for j in range(1,8):
                    s=(b1[0]+b1[2]+b2[0])/2;d=b1[1]+b1[3]*j/8
                    assert t.ray_cast(p3(f,s,d,top+3),-Z,4)[0] is None
                    assert roof.ray_cast(p3(f,s,d,top+3),-Z,4)[0] is not None
                    gaps+=1
        for ob,s0,d0,s1,d1,rise,contact in lst:
            t=bvh(ob)
            for i in range(5):
                for j in range(5):
                    s=s0+(s1-s0)*(i+.1)/4.2;d=d0+(d1-d0)*(j+.1)/4.2
                    ground=roof.ray_cast(p3(f,s,d,top+3),-Z,4)[0]
                    high=t.ray_cast(p3(f,s,d,top+3),-Z,4)[0]
                    low=t.ray_cast(p3(f,s,d,top-.15),Z,.3)[0]
                    assert ground is not None and abs(ground.z-top)<.002,(key,s,d,ground)
                    assert high is not None and abs(high.z-top-rise)<.002
                    assert low is not None and abs(low.z-top+contact)<.002
                    probes+=1
    assert meshcount==8
    result={'editable_meshes':meshcount,'support_top_bottom_triples':probes,'blue_strip_open_gaps':gaps}
    print('DORM15-16 ROOFTOPS',result)
    return result
