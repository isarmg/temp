"""B021 north courtyard: locally replace the 5 m asphalt template with observed grey paving.

This is a conservative, model-anchor-based partial hardscape reconstruction,
not a survey of the parking court or a measured carriageway width. The adjacent
road geometry and all buildings, stairs, plants and other objects stay intact.
"""
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ROAD = "residential · w544569993"
GROUP = "学17楼北侧 · 灰石铺面"
PAVING = "学17楼北侧 · 连续灰石砖"
A, B = 48.5, 99.0
CUT_Y = 323.0
BED = -.025


def clip(poly, axis, edge, above):
    result = []
    if not poly: return result
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da = a[axis]-edge; db=b[axis]-edge
        ia=(da>=0) if above else (da<=0)
        ib=(db>=0) if above else (db<=0)
        if ia: result.append(a)
        if ia != ib:
            t=da/(da-db)
            result.append(tuple(a[i]+t*(b[i]-a[i]) for i in range(len(a))))
    clean=[]
    for p in result:
        if not clean or max(abs(x-y) for x,y in zip(p,clean[-1]))>1e-7:clean.append(p)
    if len(clean)>1 and max(abs(x-y) for x,y in zip(clean[0],clean[-1]))<1e-7:clean.pop()
    return clean

def y_at(poly,x):
    v=sorted(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
          for a,b in zip(poly,poly[1:]+poly[:1]) if (a[0]-x)*(b[0]-x)<0)
    v=[y for y in v if y>CUT_Y]
    assert len(v)==2 and 4.98<v[1]-v[0]<5.02,(x,v)
    return v

def bounds(data):
    poly=[tuple(v) for v in next(x for x in data['road_surfaces'] if x['key']=='w544569993')['polygon'][0]]
    sa,na=y_at(poly,A);sb,nb=y_at(poly,B)
    # The two photos see both ends of B021's northern long wall. Full wall-length
    # grey apron, conservative edge allowance for planted islands near the ends.
    # A short model-only return to 5m old corridor beyond each wall end.
    south=[(A,sa),(53.0,321.4),(56.6,321.4),(56.6,319.47),(62.9,319.47),
           (62.9,320.55),(89.5,320.75),(94.0,321.7),(B,sb)]
    north=[(A,na),(53.0,330.85),(94.0,331.45),(B,nb)]
    return south+north[::-1]

def apron_y(poly,x):
    v=sorted(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
          for a,b in zip(poly,poly[1:]+poly[:1]) if (a[0]-x)*(b[0]-x)<0)
    assert len(v)==2,(x,v)
    return v

def material():
    m=bpy.data.materials.new("学17北院 · 浅灰矩形石砖错缝铺装")
    m.diffuse_color=(.48,.49,.48,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.87
    geo=n.new('ShaderNodeNewGeometry')
    brick=n.new('ShaderNodeTexBrick');brick.offset=.5;brick.offset_frequency=2
    brick.inputs['Color1'].default_value=(.43,.44,.435,1)
    brick.inputs['Color2'].default_value=(.51,.52,.51,1)
    brick.inputs['Mortar'].default_value=(.255,.26,.25,1)
    brick.inputs['Scale'].default_value=1.
    brick.inputs['Brick Width'].default_value=.60
    brick.inputs['Row Height'].default_value=.35
    brick.inputs['Mortar Size'].default_value=.005
    brick.inputs['Mortar Smooth'].default_value=.004
    l.new(geo.outputs['Position'],brick.inputs['Vector'])
    l.new(brick.outputs['Color'],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.invert=True
    bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.004
    l.new(brick.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    m['说明']='090/f、091/l互看见灰矩形板错缝；砖的0.60×0.35m为图像效果估配，非现场量测。'
    return m

def cut_old(o):
    assert len(o.data.vertices)==97 and len(o.data.polygons)==95
    inv=o.matrix_world.inverted(); source=o.data
    vs=[];fs=[];mi=[]; by={}
    def idx(q):
        k=tuple(round(a,7) for a in q)
        if k not in by:by[k]=len(vs);vs.append(tuple(inv@Vector(q)))
        return by[k]
    def emit(p,slot):
        for j in range(1,len(p)-1):
            v=(p[0],p[j],p[j+1])
            if (Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0])).length < 1e-8:continue
            f=tuple(idx(q) for q in v)
            if len(set(f))==3:fs.append(f);mi.append(slot)
    for f in source.polygons:
        p=[tuple(o.matrix_world@source.vertices[i].co) for i in f.vertices]
        # Complement of the editable apron region: X<A; X>B; A<=X<=B, Y<CUT_Y.
        if max(q[1] for q in p)<=CUT_Y or max(q[0] for q in p)<=A or min(q[0] for q in p)>=B:
            emit(p,f.material_index)
        else:
            emit(clip(p,0,A,False),f.material_index)
            emit(clip(p,0,B,True),f.material_index)
            emit(clip(clip(clip(p,0,A,True),0,B,False),1,CUT_Y,False),f.material_index)
    me=bpy.data.meshes.new("w544569993 · 仅切除学17北院局部旧沥青")
    me.from_pydata(vs,[],fs);me.update()
    for m in source.materials:me.materials.append(m)
    for f,s in zip(me.polygons,mi):f.material_index=s
    o.data=me
    o['局部旧面已切除']='仅X48.5–99、Y>323；其它原道路几何、材质、标高保留。'
    if source.users==0:bpy.data.meshes.remove(source)

def build(scene,data):
    assert bpy.data.collections.get(GROUP) is None and scene.objects.get(PAVING) is None
    old=scene.objects[ROAD]
    zz={round((old.matrix_world@v.co).z,7) for v in old.data.vertices}
    assert len(zz)==1 and abs(next(iter(zz))-.0522)<1e-6
    z=next(iter(zz))
    poly=bounds(data)
    cut_old(old)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c['依据']='B021北立面；090/63820809/f、091/63820810/l，两独立站反向；北院地面铺装。'
    c['限制']='X48.5–99局部；主体名义10.3–11.5 m是按旧道轴及校界/楼位置留白的模型估配；不是实际车行净宽，不复刻临时停车。'
    nv=len(poly)
    pts=[Vector((x,y,z)) for x,y in poly]
    verts=[(x,y,h) for h in (BED,z) for x,y in poly]
    faces=[]
    for tri in tessellate_polygon([pts]):
        ids=tuple((v if isinstance(v,int) else pts.index(v)) for v in tri)
        aa,bb,cc=(pts[j] for j in ids)
        if (bb-aa).cross(cc-aa).z <0: ids=ids[::-1]
        faces.append(tuple(j+nv for j in ids));faces.append(ids[::-1])
    faces.extend((i,(i+1)%nv,(i+1)%nv+nv,i+nv) for i in range(nv))
    me=bpy.data.meshes.new(PAVING);me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(PAVING,me);c.objects.link(o);me.materials.append(material())
    o['局部宽度口径']='按既有模型几何估配主体10.3–11.5m连续铺面（两端回接，北门阶前另锚）；非实地道路测宽。'
    o['南北边']='楼侧留白、北门阶前接至y319.47、北界留白以及两端接旧道路，不是可辨真实缘石。未画永久车位线、车辆、货架、围墙或未知草地形状。'
    bpy.context.view_layer.update()
    return check(scene,data)

def to_bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])

def check(scene,data):
    o=scene.objects[PAVING];old=scene.objects[ROAD]
    poly=bounds(data);z=.0522
    assert len(o.data.vertices)==2*len(poly)
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free()
    p=to_bvh(o);r=to_bvh(old)
    dg=bpy.context.evaluated_depsgraph_get()
    def at(b,x,y):return b.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.6)[0]
    interior=seams=exterior=0
    source=[tuple(v) for v in next(x for x in data['road_surfaces'] if x['key']=='w544569993')['polygon'][0]]
    for i in range(1,50):
        x=A+i+.11;ys,yn=apron_y(poly,x)
        for fraction in (.03,.14,.25,.37,.50,.63,.75,.86,.97):
            y=ys+(yn-ys)*fraction;q=at(p,x,y)
            assert q is not None and abs(q.z-z)<1e-5,(x,y,q)
            assert at(r,x,y) is None,(x,y,'uncut asphalt')
            h,q2,_,_,top,_=scene.ray_cast(dg,Vector((x,y,.3)),Vector((0,0,-1)),distance=.6)
            assert h and top==o and abs(q2.z-z)<1.e-5,(x,y,top.name if top else None)
            interior+=1
        for y in (ys-.15,yn+.15):
            assert at(p,x,y) is None
            exterior+=1
    for x,sg in ((A,-1),(B,1)):
        for fraction in (.05,.25,.5,.75,.95):
            ao,bo=y_at(source,x+sg*.03);ai,bi=y_at(source,x-sg*.03)
            q=at(p,x-sg*.03,ai+(bi-ai)*fraction)
            rr=at(r,x+sg*.03,ao+(bo-ao)*fraction)
            assert q is not None and rr is not None and abs(q.z-rr.z)<1e-5,(x,fraction,q,rr)
            seams+=1
    for x in (57,59.9,62.5):
        # Direct north-door stair connection: new apron reaches the verified lowest stair front.
        assert at(p,x,319.49) is not None and at(p,x,319.44) is None
        seams+=1
    for x in (50,57,59.9,62.5,65,75,84,92,95,98):
        for y in (317.9,318.9,332.0,333.5):
            assert at(p,x,y) is None,(x,y)
            exterior+=1
    return {'apron_grid':interior,'untouched_seams':seams,'outside':exterior,'core_nominal_width_m':10.3}
