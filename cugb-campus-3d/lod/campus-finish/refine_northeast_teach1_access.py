"""Evidence-bounded west-side curb/walk at the southwest approach to 教1楼.

Local surveyed appearance, not a gate or traffic-rule reconstruction.
071/f shows the asphalt edge, yellow stripe, stone riser and paved side in
one view; 072/l locates the approach on the other side of the same junction.
"""
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "residential · w627111141"
PLINTH = "西端 · 立面灰石接地勒脚"
DRIP = "立面脚窄灰石散水带"
COL = "教1西侧 · 通向东北门的内侧道路接驳"
ROAD = "教1西侧 · 沥青向缘石连续接边"
CURB = "教1西侧 · 西向石路缘"
WALK = "教1西侧 · 浅灰慢行侧铺面"
PAINT = "教1西侧 · 近缘短黄线"
Y0, Y1, CORE0, CORE1 = 275.75, 288.25, 277.65, 284.70
Z0 = .052
SOURCE = "校方学院路校园全景 071/6664847 f、r；072/6664846 l；非施工测量"

def weight(y):
    def ease(x):
        x = max(0.0, min(1.0, x))
        return x*x*(3.0-2.0*x)
    return ease((y-Y0)/(CORE0-Y0))*ease((Y1-y)/(Y1-CORE1))

def base_faces(ob):
    xyz = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return [[xyz[i] for i in p.vertices] for p in ob.data.polygons]

def bounds(faces,y):
    xx = [a.x + (b.x-a.x)*(y-a.y)/(b.y-a.y)
          for p in faces for a,b in zip(p,p[1:]+p[:1]) if a.y<=y<b.y or b.y<=y<a.y]
    if not xx:
        raise ValueError(f"Original northeast approach has no cross-section at y={y:.3f}")
    return min(xx),max(xx)

def offsets(y,faces):
    west,east = bounds(faces,y)
    w = weight(y)
    foot = east + .21 + .115*w
    back = foot + .12 + .040*w
    # The source shows the paved forecourt running to the building, not an
    # isolated strip with a grass gap. Tie to the existing southwest drip edge
    # and west plinth, following the real building's slight obliquity.
    def ease(v):
        v=max(0.,min(1.,v))
        return v*v*(3.-2.*v)
    seat=355.745
    plinth=355.432-.03256*max(0.,y-281.525)
    kseat=ease((y-281.49)/.26)
    whole=(1.-kseat)*seat+kseat*plinth
    outer = (back+2.48) if y<=276.75 else whole
    if 276.75 < y < 280.80:
        f=(y-276.75)/(280.80-276.75)
        f=f*f*(3.-2.*f)
        outer=(back+2.48)*(1.-f) + outer*f
    return (west,east,foot,back,outer,w)

def bvh(o):
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    return BVHTree.FromPolygons(p,[tuple(f.vertices) for f in o.data.polygons])

def cast(tree,x,y):
    p,_,_,_ = tree.ray_cast(Vector((x,y,2)),Vector((0,0,-1)),3)
    return p

def ground_probe(scene,obj,faces):
    if obj.type!="MESH" or not obj.data.materials or obj.modifiers:
        raise ValueError("Unrecognized original northeast road")
    if max(abs(p.z-Z0) for f in faces for p in f)>.001:
        raise ValueError("Original northeast road elevation changed")
    expected = ((276.0,341.517,346.524),(281.0,341.281,346.287),(287.0,340.997,346.003))
    for y,l,r in expected:
        ll,rr = bounds(faces,y)
        if max(abs(ll-l),abs(rr-r))>.04:
            raise ValueError((y,ll,rr,"Road position outside calibrated corridor"))
    terrain = scene.objects.get("OSM 校园地表")
    if terrain is None or terrain.type!="MESH":
        raise ValueError("Existing grade not found")
    for n,l,h in ((DRIP,355.63,355.65),(PLINTH,354.53,354.58)):
        r=scene.objects.get(n)
        if r is None or r.type!="MESH":
            raise ValueError(f"Teach-1 grade anchor missing: {n}")
        rx=min((r.matrix_world@v.co).x for v in r.data.vertices)
        if not l<=rx<=h:
            raise ValueError((n,rx,"Teach-1 wall/plinth alignment changed"))
    g = bvh(terrain)
    for i in range(42):
        y=Y0+(Y1-Y0)*(i+.5)/42
        _,e,foot,_,outer,_ = offsets(y,faces)
        for x in (e-.12,(e+foot)*.5,foot,outer):
            p = cast(g,x,y)
            if p is None or not -.120<=p.z<=.044:
                raise ValueError((round(x,3),round(y,3),None if p is None else p.z,"Approach grade does not support the join"))

def material(name,col,rough=.87,paved=False):
    ma=bpy.data.materials.get(name)
    if ma is not None:
        return ma
    ma = bpy.data.materials.new(name)
    ma.diffuse_color = (*col,1)
    ma.use_nodes = True
    nt=ma.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Base Color'].default_value=(*col,1)
    if paved:
        pos=nt.nodes.new('ShaderNodeNewGeometry')
        grid=nt.nodes.new('ShaderNodeTexBrick')
        grid.inputs['Scale'].default_value=1.0
        grid.inputs['Brick Width'].default_value=.48
        grid.inputs['Row Height'].default_value=.31
        grid.inputs['Mortar Size'].default_value=.009
        grid.inputs['Mortar Smooth'].default_value=.003
        grid.inputs['Color1'].default_value=(*col,1)
        grid.inputs['Color2'].default_value=(*(c*.85 for c in col),1)
        grid.inputs['Mortar'].default_value=(.19,.185,.172,1)
        nt.links.new(pos.outputs['Position'],grid.inputs['Vector'])
        nt.links.new(grid.outputs['Color'],bs.inputs['Base Color'])
    return ma

def line(a,b,m=.16):
    count = ceil((b-a)/m)
    return tuple(a+(b-a)*i/count for i in range(count+1))

def mesh(coll,name,rows,ma,loop=False):
    n=len(rows[0])
    coords=[p for row in rows for p in row]
    polys=[]
    for i in range(len(rows)-1):
        for j in range(n if loop else n-1):
            q=(j+1)%n
            polys.append((i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j))
    if loop:
        polys.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+i for i in range(n))])
    m=bpy.data.meshes.new(name)
    m.from_pydata(coords,[],polys)
    if m.validate(verbose=False):
        raise ValueError(f"Invalid mesh: {name}")
    m.materials.append(ma)
    m.update()
    o=bpy.data.objects.new(name,m)
    o["来源"]=SOURCE
    coll.objects.link(o)
    return o

def apply_northeast_teach1_access(scene):
    if bpy.data.collections.get(COL):
        raise ValueError("Northeast approach patch already exists")
    o=scene.objects.get(BASE)
    if o is None: raise ValueError("Campus approach object not found")
    ref=base_faces(o)
    ground_probe(scene,o,ref)
    coll=bpy.data.collections.new(COL)
    scene.collection.children.link(coll)
    coll["已核范围"]="教1西短面前，东北门方向南口；不延伸至实际门洞、科研楼东侧全段或成府路"
    coll["尺寸等级"]="旧GIS线位上局部可编辑拟合；不可作测绘、车道断面或交通规则"
    g=bvh(scene.objects["OSM 校园地表"])
    edge,curb,walk,paint=[],[],[],[]
    for y in line(Y0,Y1):
        _,e,foot,back,outer,w=offsets(y,ref)
        bottom=min(cast(g,foot,y).z,cast(g,outer,y).z)-.015
        top=Z0+.001+.122*w
        outer_grade=cast(g,outer,y).z
        # Join the forecourt right down to surrounding grade at the ends;
        # the visual extent follows documented ground instead of a floating pad.
        out_z=outer_grade+(top-.001*w-outer_grade)*(.025+.975*w)
        edge.append([(e-.025,y,Z0+.0002),(foot+.008,y,Z0+.0002)])
        curb.append([(foot,y,bottom),(back+.008,y,bottom),(back+.008,y,top),(foot+.025,y,top),(foot,y,top-.018*w)])
        walk.append([(back,y,top-.002),(outer,y,out_z),
                     (outer,y,bottom),(back,y,bottom)])
    for y in line(277.12,285.08):
        _,e,f,_,_,w=offsets(y,ref)
        paint.append([(f-.213,y,Z0+.0032),(f-.091,y,Z0+.0032)])
    mesh(coll,ROAD,edge,o.data.materials[0])
    mesh(coll,CURB,[list(reversed(r)) for r in curb],material("东北门内 · 暖灰花岗缘石",(.395,.391,.365)),loop=True)
    mesh(coll,WALK,walk,material("东北门内 · 浅灰石铺块",(.455,.451,.427),paved=True),loop=True)
    mesh(coll,PAINT,paint,material("东北门内 · 黄色道路边线",(.79,.485,.054)))
    return coll
