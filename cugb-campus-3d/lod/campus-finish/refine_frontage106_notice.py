"""North of B015: three-bay permanent blue-foot glass notice board."""
import bpy,bmesh
from mathutils import Vector
COL="学10北面106 · 固定三联宣传栏"
SRC="校方106/6664812 b及独立107/6664811 f；圆盖锚点与学10北外墙关系；视觉估值非测绘"
EAST=(-45.10,156.00)
AX=(-.995,-.100)
BAY=4.18
N=3
HEIGHT=3.42
def material(label,rgb,metal=0.,rough=.56):
    m=bpy.data.materials.new(COL+" · "+label)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=(*rgb,1);sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=rough
    return m
def box(parts,s0,s1,t0,t1,z0,z1):
    u=Vector(AX).normalized();v=Vector((-u.y,u.x))
    pts=[(EAST[0]+u.x*s+v.x*t,EAST[1]+u.y*s+v.y*t,z) for z in (z0,z1) for s,t in ((s0,t0),(s1,t0),(s1,t1),(s0,t1))]
    verts,faces=parts;i=len(verts);verts.extend(pts);faces.extend(tuple(i+k for k in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def emit(c,label,parts,mat):
    mesh=bpy.data.meshes.new(COL+" · "+label);mesh.from_pydata(parts[0],[],parts[1]);mesh.update()
    o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);mesh.materials.append(mat);o["依据"]=SRC
    return o
def apply(scene):
    if scene.collection.children.get(COL):raise ValueError('Notice board already exists')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC
    c['范围']='仅学10北面与106道路交界处、真实可见三联板；不复刻告示文字、广告、车辆、安防设施。'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    u=Vector(AX).normalized();grounds=[]
    for k in range(N+1):
        x,y=EAST[0]+u.x*k*BAY,EAST[1]+u.y*k*BAY
        hit,loc,normal,idx,o,mtx=scene.ray_cast(dg,(x,y,.70),(0,0,-1),distance=1.3)
        if not hit or normal.z<.65:raise ValueError(('Notice foundation not confirmed',k,x,y))
        grounds.append(loc.z)
    z=max(grounds);groups={k:([],[]) for k in ('立柱银灰段','立柱蓝色脚套','三格金属框','浅灰米色上板','青蓝上板','浅淡展示底板','淡灰反光面')}
    for k,bottom in enumerate(grounds):
        s=k*BAY
        box(groups['立柱蓝色脚套'],s-.077,s+.077,-.075,.075,bottom-.008,z+.72)
        box(groups['立柱银灰段'],s-.068,s+.068,-.068,.068,z+.72,z+HEIGHT)
    for k in range(N):
        a=k*BAY+.071;b=(k+1)*BAY-.071
        for lo,hi in ((z+.65,z+.705),(z+2.33,z+2.395),(z+HEIGHT-.065,z+HEIGHT)):
            box(groups['三格金属框'],a,b,-.092,.092,lo,hi)
        for x in (a,b-.058):
            box(groups['三格金属框'],x,x+.058,-.092,.092,z+.705,z+HEIGHT-.065)
        key='青蓝上板' if k==2 else '浅灰米色上板'
        box(groups[key],a+.058,b-.058,-.060,.060,z+2.395,z+HEIGHT-.065)
        box(groups['浅淡展示底板'],a+.058,b-.058,-.012,.012,z+.705,z+2.33)
        for lo,hi in ((-.078,-.073),(.073,.078)):
            box(groups['淡灰反光面'],a+.058,b-.058,lo,hi,z+.705,z+2.33)
    palette=(
      ('立柱银灰段',(.46,.48,.46),.55,.38),('立柱蓝色脚套',(.055,.265,.395),.22,.52),
      ('三格金属框',(.58,.59,.55),.60,.35),('浅灰米色上板',(.67,.65,.56),.08,.65),
      ('青蓝上板',(.13,.38,.47),.08,.68),('浅淡展示底板',(.67,.69,.62),.02,.74),
      ('淡灰反光面',(.63,.66,.61),.12,.19))
    for name,colour,metal,rough in palette:
        emit(c,name,groups[name],material(name,colour,metal,rough))
    c['名义尺寸']='三格；单跨4.18m，总长度约12.54m；相对最高地面高3.42m；均为视觉估计'
    c['支柱脚底地面高程']=grounds
    return c
def check(scene):
    c=scene.collection.children.get(COL)
    assert c is not None and len(c.objects)==7
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges),o.name
            assert bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    return {'editable_meshes':len(c.objects),'bays':N,'support_posts':N+1,'nominal_length_m':N*BAY,'heights_at_support':list(c['支柱脚底地面高程'])}
