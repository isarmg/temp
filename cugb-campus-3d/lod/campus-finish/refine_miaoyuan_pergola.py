"""One observed pergola on CUGB's Miaoyuan polygon w437945145, not a measured design."""
from collections import defaultdict
import math
import random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCOPE = "07 · 淼园中西段 · 黑钢木格廊架"
GARDEN = "w437945145"
NEWS = "https://xyjs.cugb.edu.cn/c/2022-11-03/766573.shtml"
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
VIEW = ("淼园 · 折角木格廊架与石座", (384.3,239.9,1.66), (390.7,245.9,1.8), 27)
CENTER = (391.10,244.82)
ANGLE = math.radians(-26)
BOTTOM, PAVE = .012, .083
EDGE = [(-4.75,-2.30),(4.61,-2.30),(4.96,-1.86),(4.96,2.16),
        (3.75,2.46),(.83,2.58),(-1.35,2.65),(-4.57,2.43),(-4.92,1.96),(-4.92,-1.94)]
STATIONS = [(-4.20,-.11,3.23),(-1.37,.33,3.43),(1.47,-.24,3.23),(4.20,.38,3.15)]
ENDS = [(Vector((u,v-w*.5)),Vector((u,v+w*.5))) for u,v,w in STATIONS]

def world(p,z=0):
    x,y=p
    c,s=math.cos(ANGLE),math.sin(ANGLE)
    return Vector((CENTER[0]+c*x-s*y,CENTER[1]+s*x+c*y,z))

def inside(x,y):
    a=[(q[0]-x,q[1]-y) for q in EDGE]
    return all(p[0]*q[1]-p[1]*q[0]>=-1e-6 for p,q in zip(a,a[1:]+a[:1]))

def clip(subject, edge):
    q=subject
    for a,b in zip(edge,edge[1:]+edge[:1]):
        if not q:return []
        def distance(p):
            return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        result=[]
        s=q[-1]; ds=distance(s)
        for p in q:
            dp=distance(p)
            if (ds>=0)!=(dp>=0):
                t=ds/(ds-dp)
                result.append((s[0]+(p[0]-s[0])*t,s[1]+(p[1]-s[1])*t))
            if dp>=0: result.append(p)
            s,ds=p,dp
        q=result
    return q

def tint(rgb):
    return tuple((v/.04045*.0031308 if v<.04045 else ((v+.055)/1.055)**2.4) for v in rgb)

def mat(name, color, rough, metallic=0, strength=0, scale=10, xy=(1,1,1)):
    m=bpy.data.materials.new("淼园 · "+name)
    m.diffuse_color=(*tint(color),1)
    m.use_nodes=True
    n=m.node_tree.nodes
    p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metallic
    if strength:
        links=m.node_tree.links
        tc=n.new('ShaderNodeTexCoord')
        mapping=n.new('ShaderNodeVectorMath'); mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=xy
        noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=2.8
        bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=.025 if strength>.18 else .008
        ramp=n.new('ShaderNodeValToRGB')
        for entry,value in zip(ramp.color_ramp.elements,(.73,1.17)):
            entry.color=tuple(min(1,x*value) for x in m.diffuse_color[:3])+(1,)
        links.new(tc.outputs['Object'],mapping.inputs[0]);links.new(mapping.outputs[0],noise.inputs['Vector'])
        links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
        links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
    return m

class Batch:
    def __init__(self,col):
        self.col=col
        self.items={}
    def solid(self,name,outline,z0,z1,material):
        a=[world(v,z0) for v in outline]; b=[world(v,z1) for v in outline]
        n=len(a)
        v,f,ms,mi=self.items.setdefault(name,([],[],[],[]))
        o=len(v);v.extend(tuple(q) for q in a+b)
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        if material not in ms: ms.append(material)
        for face in faces:
            f.append(tuple(i+o for i in face)); mi.append(ms.index(material))
    def bar(self,name,a,b,w,z0,z1,m):
        a,b=Vector(a),Vector(b)
        d=(b-a).normalized()
        p=Vector((-d.y,d.x))*w*.5
        self.solid(name,[a-p,b-p,b+p,a+p],z0,z1,m)
    def flush(self):
        for key,(vs,fs,materials,ids) in self.items.items():
            mesh=bpy.data.meshes.new("淼园 · "+key)
            mesh.from_pydata(vs,[],fs);mesh.update()
            ob=bpy.data.objects.new(mesh.name,mesh);self.col.objects.link(ob)
            for m in materials:mesh.materials.append(m)
            for p,i in zip(mesh.polygons,ids):p.material_index=i
            if key not in ('接地浅灰铺装底座','错缝灰白石板'):
                bevel=ob.modifiers.new('可调边缘钝化','BEVEL');bevel.width=.007
                bevel.segments=2;bevel.limit_method='ANGLE'

def apply_miaoyuan_pergola(scene,parent,layers=None):
    if bpy.data.collections.get(SCOPE): raise ValueError("已有淼园廊架，不重复生成")
    col=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    col["底图归属"]=GARDEN
    col["公开照片"]=NEWS
    col["全景"]=PANO+" · 066 / 6664852 f、r"
    col["精度边界"]="单组折角廊；相对尺寸、主轴和近邻接地铺装为视觉估形，未测绘。不改变题石、原路、真树或补画其他平台与水系。"
    col["估位 XY"]=CENTER
    g=Batch(col)
    metal=mat("炭黑方钢",(0.24,.235,.230),.39,.34)
    gr=mat("石板缝浅灰底",(0.55,.54,.52),.79,0,.09,20)
    slabs=[mat("灰白细纹石 "+str(i),(v,v*.99,v*.95),.75,0,.24,26) for i,v in enumerate((.77,.79,.81,.83))]
    pl=mat("凳座灰白石面",(.68,.67,.64),.74,0,.16,23)
    wood=[mat("暖柚棕木格 "+str(i),c,.55,0,.13,11,(1.6,.07,2))
          for i,c in enumerate(((.55,.293,.15),(.60,.337,.18),(.65,.375,.205),(.61,.320,.166)))]
    g.solid("接地浅灰铺装底座",EDGE,BOTTOM,PAVE-.010,gr)
    rng=random.Random(437945145)
    for row in range(12):
        y=-2.9+row*.505
        for ix in range(15):
            x=-5.2+ix*.76+(.38 if row%2 else 0)
            poly=clip([(x,y),(x+.751,y),(x+.751,y+.496),(x,y+.496)],EDGE)
            if len(poly)>2: g.solid("错缝灰白石板",poly,PAVE-.01,PAVE,slabs[rng.randrange(len(slabs))])
    post_w=.155
    for a,b in ENDS:
        for p in (a,b):
            g.bar("方钢立柱",p-Vector((post_w*.5,0)),p+Vector((post_w*.5,0)),post_w,PAVE-.014,3.119,metal)
        g.bar("折角横向钢梁",a,b,.142,3.011,3.148,metal)
    for span,((a,b),(c,d)) in enumerate(zip(ENDS,ENDS[1:])):
        for p,q in ((a,c),(b,d)):
            n=(q-p).normalized()
            g.bar("折角纵向钢梁",p-n*.03,q+n*.03,.134,3.020,3.149,metal)
        for k in range(9):
            t=(k+.45)/9
            p=a.lerp(c,t);q=b.lerp(d,t)
            # A shallow fan in the inflected middle bay rather than parallel generic stripes.
            if span==1:
                q=b.lerp(d,(k+.52+.28*(t-.5))/9)
            n=(q-p).normalized()
            g.bar("暖木开缝屋顶格条",p-n*.22,q+n*.22,.111,3.142,3.307,wood[rng.randrange(len(wood))])
    for k,(a,b) in enumerate([(Vector((-3.62,1.12)),Vector((-1.56,1.45))),
                              (Vector((-1.56,1.45)),Vector((-.04,1.12))),
                              (Vector((2.45,1.18)),Vector((3.84,1.44))) ]):
        n=(b-a).normalized()
        across=Vector((-n.y,n.x))
        g.bar("石凳 · 灰石坐台",a+n*.022,b-n*.022,.43,PAVE-.012,.407,pl)
        for i in range(5):
            off=across*(-.19+i*.095)
            g.bar("石凳 · 暖木分片座板",a+off+n*.024,b+off-n*.024,.082,.400,.451,wood[(k+i)%len(wood)])
    g.flush()
    return col

def _bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [tuple(p.vertices) for p in o.data.polygons])

def check_miaoyuan_pergola(scene,layers=None):
    view=scene.view_layers[0]
    view.update()
    col=bpy.data.collections[SCOPE]
    items={o.name.removeprefix('淼园 · '):o for o in col.objects}
    # Editable, nondegenerate, no external imagery.
    assert len(items)==8 and all(o.type=='MESH' and len(o.data.polygons)>5 for o in items.values())
    assert all(p.area>1e-9 for o in items.values() for p in o.data.polygons)
    original=[o for o in scene.objects if o.type=='MESH' and any(k in o.name for k in ('树','主枝','阔叶')) and o not in col.objects[:]]
    perm={k:_bvh(o) for k,o in items.items()}
    nearby=[]
    for o in original:
        if o.hide_get(view_layer=view) or o.hide_render: continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        x,y,z=zip(*bb)
        if min(x)>CENTER[0]+6.1 or max(x)<CENTER[0]-6.1 or min(y)>CENTER[1]+5.4 or max(y)<CENTER[1]-5.4:
            continue
        nearby.append(o)
    hits=[]
    for o in nearby:
        tree=_bvh(o)
        for group,geo in perm.items():
            if tree.overlap(geo):
                hits.append((o.name,group))
    assert not hits,hits
    grass=scene.objects['花园 · 原边界草皮']
    lawn=_bvh(grass)
    ground_probes=0
    for i in range(21):
        for j in range(11):
            q=(-4.8+i*.48,-2.24+j*.47)
            if not inside(*q): continue
            hit=lawn.ray_cast(world(q,.15),(0,0,-1),.20)
            assert hit[0] is not None and BOTTOM<hit[0].z<PAVE,(q,hit)
            ground_probes+=1
    contact=[]
    for edge in ENDS:
        for point in edge:
            plate=perm['接地浅灰铺装底座'].ray_cast(world(point,.16),(0,0,-1),.15)
            assert plate[0] is not None and PAVE-.014<plate[0].z<PAVE,tuple(point)
            # A post centre may fall on a designed millimetre-scale grout line.
            for offset in ((-.05,-.05),(-.05,.05),(.05,-.05),(.05,.05)):
                q=point+Vector(offset)
                hit=perm['错缝灰白石板'].ray_cast(world(q,.16),(0,0,-1),.15)
                assert hit[0] is not None and hit[0].z>PAVE-.002,tuple(q)
            contact.append(tuple(point))
    floor_hull=[world(v) for v in EDGE]
    for o in scene.objects:
        if o.type!='MESH' or not any('道路、运动场' in c.name for c in o.users_collection):continue
        b=[o.matrix_world@Vector(v) for v in o.bound_box]
        x,y,z=zip(*b)
        if max(x)<min(p.x for p in floor_hull) or min(x)>max(p.x for p in floor_hull) or max(y)<min(p.y for p in floor_hull) or min(y)>max(p.y for p in floor_hull):
            continue
        road=_bvh(o)
        for i in range(24):
            for j in range(13):
                p=(-4.9+i*.42,-2.24+j*.39)
                if not inside(*p):continue
                assert road.ray_cast(world(p,.5),(0,0,-1),.60)[0] is None,(p,o.name)
    return dict(meshes=len(items),white_paving_probes=ground_probes,steel_ground_contacts=len(contact),
                wooden_battens=len(items['暖木开缝屋顶格条'].data.vertices)//8,nearby_vegetation_bvh_checks=len(nearby),visible_roof_height=3.307)
