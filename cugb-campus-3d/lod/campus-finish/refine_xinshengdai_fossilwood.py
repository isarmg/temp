"""CUGB 2012 donated silicified wood: original 3-segment outdoor specimen, not a living tree."""
import bpy,bmesh,math,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import polygon_solid,mat
from refine_xinshengdai_paths import FLOOR as OLD
COL='新生代广场 · 校庆硅化木实景展品'
PREFIX='新生代 · 硅化木化石 · '
GROUND='新生代广场'
SOURCE='校方41261和原图14081234ce0g；校方098/63820817 r 与099/63820818 f；Esri 41468、49999同位长条；名义拟配非测绘'
Y=249.55
# X bounds from two independent georeferenced aerial versions; western short section,
# centre section, large eastern root end. Three visible major fault planes only.
PARTS=((-3.62,-2.92,.35,.37,.29,.31),(-2.84,-1.41,.38,.40,.32,.36),(-1.32,.66,.43,.53,.36,.47))
def signature(o):
    h=hashlib.sha256()
    for r in o.matrix_world:h.update(struct.pack('4d',*r))
    for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
    for p in o.data.polygons:h.update(struct.pack('I',len(p.vertices)));h.update(struct.pack('I'*len(p.vertices),*p.vertices))
    return h.hexdigest()
def bv(o):return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def zhit(b,x,y):
    return b.ray_cast(Vector((x,y,2.)),Vector((0,0,-1)),2.2)[0]
def material():
    m=mat('硅化木 · 黄褐与灰褐纵向化石纹理',(.43,.28,.15));n=m.node_tree.nodes;l=m.node_tree.links
    g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1.7,25.,20.)
    l.new(g.outputs['Position'],v.inputs[0]);t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=3.;t.inputs['Detail'].default_value=3.;t.inputs['Roughness'].default_value=.72
    l.new(v.outputs[0],t.inputs['Vector']);cr=n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position=.21;cr.color_ramp.elements[0].color=(.105,.073,.055,1)
    cr.color_ramp.elements[1].position=.79;cr.color_ramp.elements[1].color=(.72,.52,.29,1)
    e=cr.color_ramp.elements.new(.43);e.color=(.31,.17,.08,1)
    e=cr.color_ramp.elements.new(.59);e.color=(.53,.36,.21,1)
    l.new(t.outputs['Fac'],cr.inputs[0]);p=n['Principled BSDF'];l.new(cr.outputs[0],p.inputs['Base Color'])
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.017;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return m
def stone_end():
    m=mat('硅化木 · 深灰断口与暗棕矿化面',(.24,.20,.16));n=m.node_tree.nodes;l=m.node_tree.links
    g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=15.;t.inputs['Detail'].default_value=3.;l.new(g.outputs['Position'],t.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.085,.09,.088,1);r.color_ramp.elements[1].color=(.43,.35,.29,1);l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],n['Principled BSDF'].inputs['Base Color']);return m
def logpiece(c,k,a,b,ry0,ry1,rz0,rz1,z0,m,end):
    n=32;nr=9;vv=[];ff=[];midx=[]
    # Smooth large natural profile variation; fracture planes are inclined and
    # irregular at the ends. Longitudinal coherent grooves avoid artificial tile fragments.
    for j in range(nr):
        t=j/(nr-1);ry=(1-t)*ry0+t*ry1;rz=(1-t)*rz0+t*rz1
        flare=1+.045*math.sin(t*math.tau+.9*k)
        ring=[]
        for i in range(n):
            q=i*math.tau/n
            wave=1+.075*math.sin(3*q+.6*k+.35*t)+.046*math.sin(7*q+1.7*k+.65*t)+.038*math.sin(12*q-.3*k+.7*t)
            yy=Y+.055*math.sin(.8*k+t*.9)+ry*flare*wave*math.cos(q)
            zz=rz*flare*wave*math.sin(q)
            xx=a+(b-a)*t
            # Adjacent ends have the same nominal longitudinal gap, with rough
            # fine alignment only inside each rock's bounds.
            end_factor=abs(2*t-1)**4
            xx+=end_factor*(.018*math.sin(5*q+.4*k)+.012*math.cos(3*q+k))
            ring.append((xx,yy,zz))
        low=min(z for x,y,z in ring)
        vv.extend((x,y,z-low+z0) for x,y,z in ring)
    for j in range(nr-1):
        for i in range(n):
            k0=j*n+i;k1=j*n+(i+1)%n
            ff.append((k0,k1,k1+n,k0+n));midx.append(0)
    for edge in (0,nr-1):
        ids=list(range(edge*n,(edge+1)*n));p=[vv[i] for i in ids]
        ctr=tuple(sum(v[i] for v in p)/n for i in range(3));ci=len(vv);vv.append(ctr)
        for i in range(n):ff.append((ids[i],ids[(i+1)%n],ci));midx.append(1)
    name=PREFIX+('西端短段','中央中段','东端宽根段')[k]
    me=bpy.data.meshes.new(name);me.from_pydata(vv,[],ff);me.update();me.materials.append(m);me.materials.append(end)
    for p,i in zip(me.polygons,midx):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def apply(scene):
    assert COL not in bpy.data.collections
    grass=scene.objects[GROUND];old=scene.objects[OLD];c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['实景依据']=SOURCE;c['旧草坪签名']=signature(grass);c['旧步道签名']=signature(old)
    g=bv(grass);base=[zhit(g,(a+b)/2,Y) for a,b,*_ in PARTS];assert all(p is not None for p in base)
    m=material();end=stone_end()
    for i,(a,b,ry0,ry1,rz0,rz1) in enumerate(PARTS):
        logpiece(c,i,a,b,ry0,ry1,rz0,rz1,base[i].z+(.025 if i<2 else .001),m,end)
    # The official close photo shows a narrow stone bed under the central-west part;
    # model it as one low continuous support, not fragments or extra ground clutter.
    z=base[1].z
    polygon_solid(c,PREFIX+'低灰石托座',[(-3.56,Y-.17),(-1.62,Y-.17),(-1.62,Y+.17),(-3.56,Y+.17)],lambda x,y:z+.026,z-.035,mat('硅化木 · 灰色低托座',(.33,.33,.30)))
    for o in c.objects:o['依据']=SOURCE
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=bpy.data.collections[COL];assert len(c.objects)==4
    assert signature(scene.objects[GROUND])==c['旧草坪签名'] and signature(scene.objects[OLD])==c['旧步道签名']
    grass=bv(scene.objects[GROUND]);old=bv(scene.objects[OLD]);support=bv(c.objects[PREFIX+'低灰石托座']);tree=bv(scene.objects['自然分枝树干'])
    d=bpy.context.evaluated_depsgraph_get();n=0
    names=[PREFIX+s for s in ('西端短段','中央中段','东端宽根段')]
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    prev=None
    for i,(a,b,*_) in enumerate(PARTS):
        o=c.objects[names[i]];lb=bv(o);xs=[v.co.x for v in o.data.vertices]
        if prev is not None:assert min(xs)-prev>.015
        prev=max(xs)
        for j in range(7):
            xx=a+(b-a)*(.10+.8*j/6)
            for yy in (Y-.15,Y,Y+.15):
                loghit=zhit(lb,xx,yy);base=zhit(grass,xx,yy)
                assert loghit and base and .35<loghit.z-base.z<1.20,(xx,yy,loghit)
                assert zhit(old,xx,yy) is None
                assert tree.ray_cast(Vector((xx,yy,1.7)),Vector((0,0,-1)),1.7)[0] is None
                h,p,_,_,q,_=scene.ray_cast(d,Vector((xx,yy,1.7)),Vector((0,0,-1)),distance=1.8)
                assert h and q.name==o.name,(xx,yy,q.name if h else None)
                n+=1
        # Verify real bottom contact for each rock, not floating above turf.
        for j in (2,4,6):
            row=list(o.data.vertices)[j*32:(j+1)*32]
            # Original mesh vertex ordering is preserved by recalculating normals.
            p=min((v.co for v in row),key=lambda q:q.z)
            h=zhit(support if i<2 else grass,p.x,p.y)
            assert h and abs(p.z-h.z)<.003,(i,j,p,h)
            n+=1
        # Check all actual vertices for intact bounds, path and natural trunk.
        for v in o.data.vertices:
            x,y,z=v.co
            h=zhit(grass,x,y);assert h and h.z-.001<=z<h.z+1.25
            assert zhit(old,x,y) is None
            assert tree.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.7)[0] is None
    # True open cracks and independent rock bodies rather than a single fake decal.
    for (a,b,*_),(x,y,*__) in zip(PARTS,PARTS[1:]):
        q=(b+x)/2
        assert all(zhit(bv(c.objects[s]),q,Y) is None for s in names);n+=1
    for x,y in ((-4.1,Y),(1.1,Y),(-2,Y-1.0),(-2,Y+1.0)):
        assert all(zhit(bv(c.objects[s]),x,y) is None for s in names);n+=1
    return {'editable_meshes':4,'physical_probes':n,'fossil_segments':3,'model_length_m':round(PARTS[-1][1]-PARTS[0][0],2)}
