"""Photo-checked limewash and pebble beds in two existing Yaolan-road pits."""
import math, random
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from yaolan_map_sign import PITS, ZP
from refine_east_signs import metal
from leiyuan_sign import slab

GROUP="摇篮路 · 导览牌两处树池细化"
STEM="高大杨树 · 微弯树干"
BASE=.0255
FILL=.061
# Model roots from real existing mesh; these dimensions are not survey.
ROOTS=((381.75,133.24,.270),(396.25,133.56,.215))
RIM=.085
REF="2023 校方全景 041/f、018/r、040/l；原树根及铺面保留，非测绘。"
WASH_LABEL="041/040 两处树根实景涂白"

def wash(scene):
    stem=scene.objects[STEM]
    mat=stem.data.materials[0]
    assert mat.name=="金石坪 · 摇篮路树干涂白"
    nt=mat.node_tree; ns=nt.nodes; links=nt.links
    mix=next(n for n in ns if n.label.startswith("056至已见图书馆对面"))
    old=mix.inputs[0].links[0].from_socket
    xyz=ns.get("Separate XYZ")
    top=ns.get("Math.002").outputs[0]  # inherited irregular ~1 m wash edge
    def op(mode,a,b,label=""):
        n=ns.new("ShaderNodeMath");n.operation=mode;n.label=label
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:links.new(v,n.inputs[i])
        return n.outputs[0]
    local=None
    for cx,cy,_ in ROOTS:
        x=op("LESS_THAN",op("ABSOLUTE",op("SUBTRACT",xyz.outputs["X"],cx),0),.62)
        y=op("LESS_THAN",op("ABSOLUTE",op("SUBTRACT",xyz.outputs["Y"],cy),0),.62)
        t=op("MULTIPLY",x,y)
        local=t if local is None else op("MAXIMUM",local,t)
    mask=op("MAXIMUM",old,op("MULTIPLY",local,top),WASH_LABEL)
    links.new(mask,mix.inputs[0])
    mat["摇篮路斜路口两树涂白"]=REF

def mesh_ring(col,name,outer,inner,z0,z1,mat):
    n=len(outer); assert n==len(inner)
    vs=[(x,y,z) for z in (z0,z1) for ring in (outer,inner) for x,y in ring]
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend(((i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),
                   (2*n+i,2*n+j,3*n+j,3*n+i),(i,n+i,n+j,j)))
    return slab(col,name,vs,fs,mat)

def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]

def round_bed(col,key,bounds,root,soil,stones):
    a,b,c,d=bounds;cx,cy,rr=root
    # Interior edges set back from the existing grey-paver aperture.
    a+=RIM;b-=RIM;c+=RIM;d-=RIM
    # Ray to rectangle at corner angles plus regular angles, so straight
    # boundaries are exact and rounded trunk clearance is not a fake root.
    ang=sorted(set([math.atan2(y-cy,x-cx)%(2*math.pi) for x,y in rect(a,b,c,d)]+
                   [2*math.pi*i/32 for i in range(32)]))
    out=[];inside=[]
    for z in ang:
        ux,uy=math.cos(z),math.sin(z)
        tx=((b-cx)/ux if ux>0 else (a-cx)/ux) if abs(ux)>1e-9 else float('inf')
        ty=((d-cy)/uy if uy>0 else (c-cy)/uy) if abs(uy)>1e-9 else float('inf')
        t=min(tx,ty);out.append((cx+t*ux,cy+t*uy));inside.append((cx+rr*ux,cy+rr*uy))
    bed=mesh_ring(col,f"摇篮路树池 {key} · 卵石垫层",out,inside,BASE,FILL,soil)
    # Use deterministic varied rounded stones rather than photo textures.
    # Lower embedded tips meet the continuous substrate. Each island is one solid.
    rng=random.Random(8204+key); vs=[];faces=[];mids=[];accepted=[]
    base=bmesh.new(); bmesh.ops.create_icosphere(base,subdivisions=2,radius=1)
    base.verts.ensure_lookup_table();base.verts.index_update()
    unit=[v.co.copy() for v in base.verts]; polys=[tuple(v.index for v in f.verts) for f in base.faces];base.free()
    for attempt in range(4200):
        x=rng.uniform(a,b);y=rng.uniform(c,d)
        rx=rng.uniform(.019,.035) if attempt<2600 else rng.uniform(.012,.023)
        ry=rng.uniform(.015,.032) if attempt<2600 else rng.uniform(.012,.021)
        phi=rng.uniform(0,math.pi)
        # Reserve an upper bound for irregular surface perturbation.
        r=max(rx,ry)*1.12
        if min(x-a,b-x,y-c,d-y)<r+.002 or math.hypot(x-cx,y-cy)<rr+r+.004:continue
        if any(math.hypot(x-X,y-Y)<r+R-.003 for X,Y,R in accepted):continue
        accepted.append((x,y,r))
        h=rng.uniform(.025,.049) if attempt<2600 else rng.uniform(.017,.030)
        z0=FILL-.005
        k=len(vs);co,si=math.cos(phi),math.sin(phi)
        points=[v*rng.uniform(.88,1.12) for v in unit]
        bottom=min(v.z for v in points);height=max(v.z for v in points)-bottom
        for v in points:
            xx=v.x*rx;yy=v.y*ry
            vs.append((x+xx*co-yy*si,y+xx*si+yy*co,z0+(v.z-bottom)/height*h))
        faces.extend(tuple(k+p for p in f) for f in polys)
        mids.extend([rng.randrange(len(stones))]*len(polys))
    m=bpy.data.meshes.new(f"树池 {key} · 独立圆卵石网格");m.from_pydata(vs,[],faces);m.update()
    ob=bpy.data.objects.new(f"摇篮路树池 {key} · 真实卵石",m);col.objects.link(ob)
    for mat in stones:m.materials.append(mat)
    for f,idx in zip(m.polygons,mids):f.material_index=idx;f.use_smooth=True
    ob["卵石数"]=len(accepted);ob["形态"]=REF
    assert len(accepted)>75,(key,len(accepted))
    return bed,ob

def build(scene):
    assert not bpy.data.collections.get(GROUP)
    wash(scene)
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col);col["依据"]=REF
    rim=metal("摇篮路树池 · 浅灰石框",(.55,.55,.49),0,.83)
    soil=metal("摇篮路树池 · 灰褐色细砾基层",(.23,.20,.16),0,.94)
    stones=[metal(f"摇篮路树池 · 水磨卵石{j+1}",v,0,.82) for j,v in enumerate(
        ((.46,.42,.33),(.34,.32,.27),(.59,.54,.42),(.30,.30,.29),(.52,.48,.39),(.42,.37,.30)))]
    for key,(bound,root) in enumerate(zip(PITS,ROOTS),1):
        a,b,c,d=bound
        frame=mesh_ring(col,f"摇篮路树池 {key} · 连续浅石框",rect(a+.001,b-.001,c+.001,d-.001),
             rect(a+RIM,b-RIM,c+RIM,d-RIM),BASE,ZP,rim)
        frame["依据"]=REF
        round_bed(col,key,bound,root,soil,stones)
    bpy.context.view_layer.update()
    return check(scene)

def world_bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])

def check(scene):
    col=scene.collection.children[GROUP];assert len(col.objects)==6
    stem=scene.objects[STEM]; mat=stem.data.materials[0]
    assert mat.get("摇篮路斜路口两树涂白")==REF
    nt=mat.node_tree
    mix=next(n for n in nt.nodes if n.label.startswith("056至已见图书馆对面"))
    assert mix.inputs[0].links[0].from_node.label==WASH_LABEL
    assert nt.nodes.get("Math.006") and nt.nodes.get("Math.002")
    trunk=world_bvh(stem)
    counts=[];probe=0; dg=bpy.context.evaluated_depsgraph_get()
    for key,(a,b,c,d) in enumerate(PITS,1):
        frame=col.objects[f"摇篮路树池 {key} · 连续浅石框"]
        bed=col.objects[f"摇篮路树池 {key} · 卵石垫层"]
        peb=col.objects[f"摇篮路树池 {key} · 真实卵石"]
        for o in (frame,bed,peb):
            bm=bmesh.new();bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges),o.name
            assert bm.calc_volume(signed=True)>0,o.name
            bm.free()
            assert not trunk.overlap(world_bvh(o)),o.name
            for v in o.data.vertices:
                x,y,z=o.matrix_world@v.co
                assert a-1e-4<=x<=b+1e-4 and c-1e-4<=y<=d+1e-4 and BASE-1e-4<=z<=ZP+1e-4,(o.name,x,y,z)
        # Reference pavers and rim top align without obstructing the roadway.
        for x,y in ((a+.041,(c+d)/2),(b-.041,(c+d)/2),((a+b)/2,c+.041),((a+b)/2,d-.041)):
            hit,p,n,i,o,m=scene.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.4)
            assert hit and o==frame and abs(p.z-ZP)<1e-4,(x,y,o.name if hit else None);probe+=1
        # Actual connected components and contact with the substrate.
        bm=bmesh.new();bm.from_mesh(peb.data);todo=set(bm.verts);n=0
        while todo:
            queue=[todo.pop()]
            for v in queue:
                for e in v.link_edges:
                    u=e.other_vert(v)
                    if u in todo:todo.remove(u);queue.append(u)
            assert min(v.co.z for v in queue)<FILL and max(v.co.z for v in queue)>FILL
            n+=1
        bm.free();assert n==peb["卵石数"] and n>75
        counts.append(n)
    return dict(pits=2,objects=6,pebbles=counts,rim_probes=probe,old_trunk_vertices=len(stem.data.vertices))
