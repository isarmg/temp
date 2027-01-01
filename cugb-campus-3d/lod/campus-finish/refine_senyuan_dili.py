"""Senyuan southwest: dedicated 2012 '砥砺' upright mottled peony stone."""
import bpy,bmesh,math,hashlib,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat
COL='森园 · 2012“砥砺”牡丹石纪念景观'
BASE='森园砥砺 · 灰石题座'
ROCK='森园砥砺 · 深灰白花牡丹石'
TITLE='森园砥砺 · 原可辨金色两字'
GROUND='小花园 · 原边界草皮'
SOURCE='校方41230及原图12111307ht39；校方011/63820730 r与012/63820731 r；012/b森园牌；园西南角实景近似拟配，非测绘'
X,Y=303.62,175.40
HEDGE="分段绿篱（非逐株定位）"
YAW=-math.pi/4
CU,SU=math.cos(YAW),math.sin(YAW)
WIDTH,DEPTH,H=1.68,1.30,.62
def world(x,y,z):return Vector((X+CU*x-SU*y,Y+SU*x+CU*y,z))
def local(p):
    dx=p.x-X;dy=p.y-Y;return (CU*dx+SU*dy,-SU*dx+CU*dy,p.z)
def signature(o):
    h=hashlib.sha256()
    for r in o.matrix_world:h.update(struct.pack('4d',*r))
    for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
    return h.hexdigest()
def hedge_geometry(scene):
    """Real evaluated GN instance meshes, not the original 434-point emitter."""
    ob=scene.objects[HEDGE];dep=bpy.context.evaluated_depsgraph_get();vs=[];fs=[];matrices=[]
    for inst in dep.object_instances:
        if not inst.is_instance or inst.parent is None or inst.parent.original!=ob:continue
        pos=inst.matrix_world.translation
        if abs(pos.x-X)>6 or abs(pos.y-Y)>6:continue
        m=inst.object.data;k=len(vs)
        assert len(m.vertices)>8 and len(m.polygons)>8
        vs.extend(inst.matrix_world@v.co for v in m.vertices)
        fs.extend(tuple(k+j for j in p.vertices) for p in m.polygons)
        matrices.append(tuple(round(v,8) for r in inst.matrix_world for v in r))
    assert len(matrices)>=4 and len(vs)>100
    h=hashlib.sha256(str(sorted(matrices)).encode()).hexdigest()
    return BVHTree.FromPolygons(vs,fs),h,vs

def bv(o):return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def zhit(b,x,y,z=4.):
    return b.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),z+.1)[0]
def mesh(c,name,vs,fs,ms,indices=None):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    for m in ms:me.materials.append(m)
    if indices:
        for p,i in zip(me.polygons,indices):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def rockmat():
    m=mat('森园砥砺 · 深灰隐晶质与浅白聚斑',(.13,.15,.15));n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Roughness'].default_value=.88
    g=n.new('ShaderNodeNewGeometry');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=8.;noise.inputs['Detail'].default_value=4.;l.new(g.outputs['Position'],noise.inputs['Vector'])
    # Distorted Voronoi pale spots approximate plagioclase clusters, no photo texture.
    swirl=n.new('ShaderNodeVectorMath');swirl.operation='SCALE';swirl.inputs['Scale'].default_value=.045;l.new(noise.outputs['Color'],swirl.inputs[0])
    add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(g.outputs['Position'],add.inputs[0]);l.new(swirl.outputs[0],add.inputs[1])
    v=n.new('ShaderNodeTexVoronoi');v.feature='F1';v.inputs['Scale'].default_value=29.;l.new(add.outputs[0],v.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.12;r.color_ramp.elements[0].color=(.58,.58,.54,1);r.color_ramp.elements[1].position=.33;r.color_ramp.elements[1].color=(.06,.075,.075,1)
    l.new(v.outputs['Distance'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.23;b.inputs['Distance'].default_value=.014;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return m
def basemat():
    m=mat('森园砥砺 · 灰白天然石题座',(.39,.40,.385));n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
    g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=6.;t.inputs['Detail'].default_value=3.;l.new(g.outputs['Position'],t.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.19,.20,.19,1);r.color_ramp.elements[1].color=(.52,.51,.49,1)
    l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);return m
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE
    ground=scene.objects[GROUND];natural=scene.objects['自然分枝树干']
    c['原草皮']=signature(ground);c['完整自然树干']=signature(natural)
    c['原绿篱点源']=signature(scene.objects[HEDGE]);c['原绿篱实例']=hedge_geometry(scene)[1]
    g=zhit(bv(ground),X,Y);assert g and abs(g.z-.024)<1e-5
    z=g.z
    # One native stone plinth with small softened corners. Face is estimated to
    # face toward the two southwest-sector photographic views.
    rr=.84;dd=.65;e=.028
    poly=[(-rr+e,-dd),(rr-e,-dd),(rr,-dd+e),(rr,dd-e),(rr-e,dd),(-rr+e,dd),(-rr,dd-e),(-rr,-dd+e)]
    vs=[world(x,y,h) for h in (z-.012,z+H) for x,y in poly]
    fs=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    base=mesh(c,BASE,vs,fs,[basemat()])
    # Upright black-grey peony stone. The outline swells on the lower-middle
    # east side, tapers into a slightly off-centre irregular single pointed peak.
    levels=((0.,-.02,.61,.43),(.27,.03,.69,.46),(.69,.09,.77,.53),(1.08,.11,.84,.48),(1.52,-.02,.65,.44),(1.90,-.18,.48,.34),(2.18,-.26,.32,.25),(2.40,-.28,.16,.13))
    n=16;v=[];f=[]
    for j,(h,x,rx,ry) in enumerate(levels):
        for i in range(n):
            a=math.tau*i/n;factor=1+.09*math.sin(3*a+.6*j)+.055*math.cos(5*a-.8*j)
            dz=.026*math.sin(5*a+j) if j else 0.
            v.append(world(x+factor*rx*math.cos(a),.04*math.sin(j*.8)+factor*ry*math.sin(a),z+H+h+dz-(.004 if j==0 else 0)))
    f.append(tuple(range(n-1,-1,-1)))
    for j in range(len(levels)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    t=len(v);v.append(world(-.34,.04,z+H+2.49))
    for i in range(n):f.append(((len(levels)-1)*n+i,(len(levels)-1)*n+(i+1)%n,t))
    rock=mesh(c,ROCK,v,f,[rockmat()])
    # Exact two large legible characters only; not a copy of unknown smaller
    # dedication lettering. Renamed open-source subset packed inside the blend.
    font=bpy.data.fonts.load(str(Path(__file__).with_name('SenyuanDiliTitle.otf')),check_existing=True)
    font.pack();cu=bpy.data.curves.new(TITLE,'FONT');cu.body='砥砺';cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.245;cu.space_character=1.65;cu.extrude=.0025
    label=bpy.data.objects.new(TITLE,cu);c.objects.link(label);label.location=world(0,-DEPTH/2-.004,z+.265);label.rotation_euler=(math.pi/2,0,YAW)
    gold=mat('森园砥砺 · 金色可辨题字',(.58,.42,.13));gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.48;cu.materials.append(gold)
    for o in c.objects:o['依据']=SOURCE
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={BASE,ROCK,TITLE}
    ground=scene.objects[GROUND];natural=scene.objects['自然分枝树干']
    assert signature(ground)==c['原草皮'] and signature(natural)==c['完整自然树干']
    b,r,txt=(c.objects[n] for n in (BASE,ROCK,TITLE));assert txt.type=='FONT' and txt.data.body=='砥砺' and txt.data.font.packed_file
    for o in (b,r):
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>.5;bm.free()
    gb,bb,rb,tb=map(bv,(ground,b,r,natural))
    hb,hs,hvs=hedge_geometry(scene)
    assert signature(scene.objects[HEDGE])==c['原绿篱点源'] and hs==c['原绿篱实例']
    assert not hb.overlap(bb) and not hb.overlap(rb), 'evaluated hedge intersects stone'
    # Every sampled point of the expanded plinth envelope stays free of GN foliage.
    for u in range(19):
        for v in range(15):
            P=world(-.9+.1*u,-.7+.1*v,0)
            assert zhit(hb,P.x,P.y) is None, (u,v,'hedge footprint clearance')
    d=bpy.context.evaluated_depsgraph_get();n=0
    z=zhit(gb,X,Y).z
    # Original world terrain support, rocky body not floating, and entire low
    # projected envelope clear of merged-tree geom and other fixed structures.
    for i in range(15):
        x=-.77+i*.11
        for j in range(11):
            y=-.57+j*.11;P=world(x,y,z)
            h=zhit(bb,P.x,P.y);g=zhit(gb,P.x,P.y)
            assert h and g and abs(h.z-(z+H))<1e-5
            rr=zhit(rb,P.x,P.y);cap=rr.z if rr else h.z
            assert tb.ray_cast(Vector((P.x,P.y,cap+.015)),Vector((0,0,-1)),cap-z+.02)[0] is None
            yes,p,_,_,o,_=scene.ray_cast(d,Vector((P.x,P.y,cap+.008)),Vector((0,0,-1)),distance=.03)
            assert yes and o.name==(ROCK if rr else BASE),(x,y,o.name if yes else None)
            n+=1
    for v in r.data.vertices[:16]:
        p=v.co;h=zhit(bb,p.x,p.y);assert h and 0<h.z-p.z<.008;n+=1
    for v in b.data.vertices[:8]:
        p=v.co;h=zhit(gb,p.x,p.y);assert h and .009<h.z-p.z<.015;n+=1
    for o in scene.objects:
        if o.name.startswith('树干') and 299<o.location.x<308 and 170<o.location.y<180:
            u,v,_=local(o.location);assert abs(u)>.95 or abs(v)>.75
    # No title is laid on the ground or hidden by stone; verify real evaluated
    # glyph bounds and front-face separation without implying exact calligraphy.
    eg=txt.evaluated_get(d);m=eg.to_mesh();assert len(m.vertices)>20
    try:
        pts=[local(txt.matrix_world@p.co) for p in m.vertices]
        xs,ys,zs=zip(*pts)
        assert -.72<min(xs)<max(xs)<.72 and -.665<min(ys)<=max(ys)<-.65
        assert z+.09<min(zs)<max(zs)<z+.47
    finally:eg.to_mesh_clear()
    return {'editable_objects':3,'physical_probes':n,'model_height_m':round(H+2.49,2),'visible_title':'砥砺','hedge_clearance_probes':285}
