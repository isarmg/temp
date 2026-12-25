"""B022 only: remove artificial same-stone internal solid subdivisions.
Physical boundaries, holes, stripe regions, gradient and exact palette are retained.
Old five paving objects stay intact as invisible, recoverable source geometry.
"""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
import refine_b022_court as old
COL="B022东南广场 · 连续实景铺面校正"
FLOOR=old.PFX+"连续石铺面"
TARGETS=(old.BASE,*old.TILES)
SOURCE="校方094/l,f,b,r、096/b,l,f,r、097/l,f,b,r和Esri三期航影；实际同板同材边接的假分割。保留原照片估配地界、四处嵌带、实际孔边及正常砖缝，不建模临时潮湿破损。"
# Same old palette and same nominal metric grid, including exact per-tile
# color index (i*313+j*557)%3. No photos or displacement.
def material(name,dark=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    pal=((.61,.62,.60,1),(.55,.57,.56,1),(.58,.58,.55,1))
    grout_color=(.34,.34,.33,1);dark_color=(.27,.29,.29,1)
    m.diffuse_color=dark_color if dark else pal[0]
    nodes=m.node_tree.nodes;links=m.node_tree.links
    p=nodes.get("Principled BSDF");p.inputs["Roughness"].default_value=.86
    def put(a,i):
        if isinstance(a,(int,float)):i.default_value=a
        else:links.new(a,i)
    def op(name,a,b=None,label=None):
        n=nodes.new("ShaderNodeMath");n.operation=name;put(a,n.inputs[0])
        if b is not None:put(b,n.inputs[1])
        if label:n.label=label
        return n.outputs[0]
    co=nodes.new("ShaderNodeTexCoord");xy=nodes.new("ShaderNodeSeparateXYZ");links.new(co.outputs["Object"],xy.inputs[0]);x,y,z=xy.outputs
    yy=op("DIVIDE",y,.31);j=op("FLOOR",yy,label="原石板 j")
    phase=op("MULTIPLY",op("MODULO",j,2.),.31)
    xx=op("DIVIDE",op("SUBTRACT",x,phase),.62);i=op("FLOOR",xx,label="原石板 i")
    def seam(f,w):
        t=op("FRACT",f);dist=op("MULTIPLY",op("MINIMUM",t,op("SUBTRACT",1.,t)),w)
        return op("LESS_THAN",dist,.0015)
    grout=op("MAXIMUM",seam(xx,.62),seam(yy,.31),label="原3mm错缝 · 平面表达")
    rank=op("MODULO",op("ADD",op("MULTIPLY",i,313.),op("MULTIPLY",j,557.)),3.,label="原板色序号")
    ramp=nodes.new("ShaderNodeValToRGB");ramp.label="原三灰石色";ramp.color_ramp.interpolation="CONSTANT"
    r=ramp.color_ramp;r.elements[0].position=0.;r.elements[0].color=pal[0];r.elements[1].position=1.;r.elements[1].color=pal[2];r.elements.new(.5).color=pal[1]
    links.new(op("DIVIDE",rank,2.),ramp.inputs[0])
    mix=nodes.new("ShaderNodeMixRGB");mix.label="旧灰基分缝与原材料颜色";mix.blend_type="MIX";links.new(grout,mix.inputs[0])
    if dark:mix.inputs[1].default_value=dark_color
    else:links.new(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=grout_color
    # Dark old seam also uses the same gray base: retain the original
    # material assignment, no invented black stripes or raised inlay.
    links.new(mix.outputs[0],p.inputs["Base Color"])
    return m
def split_regions(regs):
    """Split each region edge at every adjoining vertex, so T junctions weld.
    Retain the original sloping outline, four actual holes and inlay regions.
    """
    allpts=sorted({(round(x,7),round(y,7))for p,dark in regs for x,y in p})
    out=[]
    for p,dark in regs:
        if old.area(p)<0:p=p[::-1]
        q=[]
        for a,b in zip(p,p[1:]+p[:1]):
            dx,dy=b[0]-a[0],b[1]-a[1];d=dx*dx+dy*dy;assert d>1e-14
            z=[]
            for x,y in allpts:
                t=((x-a[0])*dx+(y-a[1])*dy)/d
                if -1e-6<t<1-1e-6 and abs((x-a[0])*dy-(y-a[1])*dx)/math.sqrt(d)<4e-7:
                    z.append((t,(x,y)))
            z.sort()
            assert z,(a,b)
            for _,v in z:
                if not q or math.dist(q[-1],v)>1e-7:q.append(v)
        assert len(q)>=3 and abs(old.area(q)-old.area(p))<3e-5
        out.append((q,dark))
    return out
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["依据"]=SOURCE;c["恢复旧展示"]="隐藏本集合，取消原五对象的渲染/视口隐藏；旧实体件、材质、位置、实际孔与包络原样保留。"
    regs=split_regions(old.pieces())
    verts=[];keys={};top=[];ids=[]
    def vi(q):
        if q not in keys:
            keys[q]=len(verts);verts.append((q[0],q[1],old.surface(*q)))
        return keys[q]
    for p,dark in regs:
        f=tuple(vi(q)for q in p);assert len(set(f))==len(f);top.append(f);ids.append(int(dark))
    N=len(verts)
    ec=Counter(tuple(sorted((a,b)))for f in top for a,b in zip(f,f[1:]+f[:1]));assert max(ec.values())<=2
    # Single closed solid: bottom faces and side walls only at real
    # perimeter and holes, no faces between adjacent stones or subdivisions.
    verts.extend((x,y,-.024)for x,y,z in verts[:])
    faces=list(top)+[tuple(i+N for i in reversed(f))for f in top]
    mats=ids+[0]*len(top)
    for (a,b),count in ec.items():
        if count==1:faces.append((a,b,b+N,a+N));mats.append(0)
    me=bpy.data.meshes.new(FLOOR);me.from_pydata(verts,[],faces);me.update()
    me.materials.append(material("B022东南广场 · 原三灰石板与正常分缝"))
    me.materials.append(material("B022东南广场 · 原深灰同面嵌石",True))
    for p,k in zip(me.polygons,mats):p.material_index=k
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(FLOOR,me);c.objects.link(o);o["依据"]=SOURCE
    for n in TARGETS:
        z=s.objects[n];assert not z.hide_render and not z.hide_viewport
        z.hide_render=True;z.hide_viewport=True
    bpy.context.view_layer.update()
    return c
def local_bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices)for p in o.data.polygons])
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={FLOOR}
    o=s.objects[FLOOR];assert o.type=="MESH" and not o.hide_render and not o.hide_viewport
    assert all(s.objects[n].hide_render and s.objects[n].hide_viewport for n in TARGETS)
    assert sum(s.objects[n]["实体件数"]for n in old.TILES)==4333
    assert sum(len(s.objects[n].data.polygons)for n in TARGETS)==26528
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.free()
    top=[p for p in o.data.polygons if p.normal.z>.95]
    assert len(top)==len(old.pieces()),(len(top),len(old.pieces()))
    assert abs(sum(p.area*p.normal.z for p in top)-sum(abs(old.area(p))for p,d in old.pieces()))<.007
    assert abs(sum(p.area*p.normal.z for p in top if p.material_index==1)-sum(abs(old.area(p))for p,d in old.pieces()if d))<.002
    # All old projected base top region faces have exact outline and Z
    # replacement (source-estimated model coordinates, not survey).
    assert all(abs(v.co.z-old.surface(v.co.x,v.co.y))<2e-6 or abs(v.co.z+.024)<2e-6 for v in o.data.vertices)
    for m in o.data.materials:
        n=m.node_tree.nodes;output=next(q for q in n if q.type=="OUTPUT_MATERIAL");assert not output.inputs["Displacement"].is_linked
        assert not any(q.type=="TEX_IMAGE" for q in n)
        i=next(q for q in n if q.label=="原石板 i");j=next(q for q in n if q.label=="原石板 j")
        assert i.operation==j.operation=="FLOOR"
        rank=next(q for q in n if q.label=="原板色序号");assert rank.operation=="MODULO" and rank.inputs[1].default_value==3.
        ramp=next(q for q in n if q.label=="原三灰石色")
        assert all(max(abs(a-b)for a,b in zip(e.color,v))<1e-6 for e,v in zip(ramp.color_ramp.elements,((.61,.62,.60,1),(.55,.57,.56,1),(.58,.58,.55,1))))
        assert len([q for q in n if q.type=="MATH" and q.operation=="LESS_THAN"and abs(q.inputs[1].default_value-.0015)<1e-7])==2
    bv=local_bvh(o)
    def probe(x,y):
        p,_,i,_=bv.ray_cast(Vector((x,y,.22)),Vector((0,0,-1)),.25);return (p,i)
    count=0;darkcount=0;maxe=0.;holes=0;boundary=0;material_match=0
    # Sample every region interior without relying on nominal metadata.
    for p,dark in old.pieces():
        lo,hi=min(x for x,y in p),max(x for x,y in p);b,t=min(y for x,y in p),max(y for x,y in p)
        for j in range(5):
            for i in range(5):
                x=lo+(hi-lo)*(i+.5)/5;y=b+(t-b)*(j+.5)/5
                if any((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])<-1e-7 for u,v in zip(p,p[1:]+p[:1])):continue
                q,k=probe(x,y);assert q is not None,(x,y)
                e=abs(q.z-old.surface(x,y));assert e<2e-5
                assert o.data.polygons[k].material_index==int(dark),(x,y,k,dark)
                count+=1;darkcount+=int(dark);maxe=max(maxe,e)
    # Compare exact old archived base coverage on both sides of every
    # time-local edge sample and every new exterior side. This includes
    # the genuine narrow outer/cover/well cut shapes; it is not a blanket
    # small-component deletion. The old archive remains the independent
    # footprint baseline, rather than re-evaluating only source parameters.
    archive=s.objects[old.BASE];abv=local_bvh(archive)
    def archived_hit(x,y):
        q,_,_,_=abv.ray_cast(Vector((x,y,.22)),Vector((0,0,-1)),.25);return q is not None
    physical_boundary_samples=0
    def edge_samples(a,b):
        nonlocal physical_boundary_samples
        dx,dy=b.x-a.x,b.y-a.y;length=math.hypot(dx,dy)
        if length<.013:return
        for t in (.21,.5,.79):
            x,y=a.x+dx*t,a.y+dy*t
            for sign in (-1,1):
                xx=x-sign*dy/length*.004;yy=y+sign*dx/length*.004
                assert (probe(xx,yy)[0] is not None)==archived_hit(xx,yy),(xx,yy,"actual old/new footprint mismatch")
                physical_boundary_samples+=1
    for f in archive.data.polygons:
        if f.normal.z<.95:continue
        v=[archive.matrix_world@archive.data.vertices[i].co for i in f.vertices]
        for a,b in zip(v,v[1:]+v[:1]):edge_samples(a,b)
    te=Counter(tuple(sorted((a,b)))for f in top for a,b in zip(list(f.vertices),list(f.vertices)[1:]+list(f.vertices)[:1]))
    for (a,b),num in te.items():
        if num==1:edge_samples(o.matrix_world@o.data.vertices[a].co,o.matrix_world@o.data.vertices[b].co)
    # Evaluate the actual math socket graph for material color rank and grout
    # at original component centers. Do not rely only on descriptive labels.
    def math_value(socket,x,y,memo):
        if not socket.is_output:
            return math_value(socket.links[0].from_socket,x,y,memo)if socket.is_linked else float(socket.default_value)
        key=(socket.node.name,socket.identifier)
        if key in memo:return memo[key]
        n=socket.node
        if n.type=="SEPXYZ":
            assert n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=="TEX_COORD" and n.inputs[0].links[0].from_socket.name=="Object"
            a={"X":x,"Y":y,"Z":0.}[socket.name]
        else:
            assert n.type=="MATH"
            u=math_value(n.inputs[0],x,y,memo);v=math_value(n.inputs[1],x,y,memo)
            match n.operation:
                case "DIVIDE":a=u/v
                case "FLOOR":a=math.floor(u)
                case "MODULO":a=math.fmod(u,v)
                case "MULTIPLY":a=u*v
                case "SUBTRACT":a=u-v
                case "ADD":a=u+v
                case "MAXIMUM":a=max(u,v)
                case "MINIMUM":a=min(u,v)
                case "FRACT":a=u-math.floor(u)
                case "LESS_THAN":a=float(u<v)
                case _:raise AssertionError(n.operation)
        memo[key]=a;return a
    rank_nodes=[next(q for q in m.node_tree.nodes if q.label=="原板色序号")for m in o.data.materials]
    grout_nodes=[next(q for q in m.node_tree.nodes if q.label=="原3mm错缝 · 平面表达")for m in o.data.materials]
    # The actual top surface covers each original old top tile centroid.
    # All original light shade selections are unchanged by the material
    # mapping (old rank formula); dark inlay stays the exact old region.
    for k,n in enumerate(old.TILES):
        a=s.objects[n]
        for f in a.data.polygons:
            if f.normal.z<.9:continue
            v=[a.matrix_world@a.data.vertices[i].co for i in f.vertices]
            x,y=sum(q.x for q in v)/len(v),sum(q.y for q in v)/len(v)
            q,index=probe(x,y);assert q is not None,(n,x,y)
            assert abs(q.z-old.surface(x,y))<2e-5
            assert o.data.polygons[index].material_index==int(k==3),(n,x,y)
            mi=int(k==3)
            memo={}
            # At every old stone top centroid, the new actual material math
            # is that same shade and not a false grout strip; regions that
            # are dark always use the old metal-gray inlay color.
            assert math_value(grout_nodes[mi].outputs[0],x,y,memo)==0.,(n,x,y)
            if k!=3:assert int(math_value(rank_nodes[mi].outputs[0],x,y,memo))==k,(n,x,y)
            material_match+=1
    assert material_match==4333
    # Preserve real tree wells and round/square inspection holes.
    for l,r,b,t in old.HOLES:
        for j in range(7):
            for i in range(7):
                x=l+(r-l)*(i+.5)/7;y=b+(t-b)*(j+.5)/7
                assert probe(x,y)[0] is None,(x,y)
                holes+=1
        # Outward physical boundary and inwards clear hole, 10mm each side.
        for i in range(9):
            y=b+(t-b)*(i+.5)/9;x=l+(r-l)*(i+.5)/9
            for a,c,d,e in ((l-.01,y,l+.01,y),(r+.01,y,r-.01,y),(x,b-.01,x,b+.01),(x,t+.01,x,t-.01)):
                assert probe(a,c)[0] and probe(d,e)[0] is None,(a,c,d,e);boundary+=2
    # Compare actual outer-boundary and all interior face edge cover:
    # every old base outer vertex remains on the same continuous surface,
    # allowing exactly shared boundaries on float precision.
    for x,y in ((36.7,229.9),(45.2,231.),(39.,272.2),(9.9,240.),(46.8,250.),(28.,260.)):
        assert probe(x,y)[0] is None;boundary+=1
    return {"archived_meshes":5,"archived_stone_pieces":4333,"archived_paving_faces":26528,"active_meshes":1,
            "active_faces":len(o.data.polygons),"top_regions":len(top),"physical_surface_probes":count,
            "actual_dark_material_probes":darkcount,"original_tile_centers_material_height_exact":material_match,
            "original_hole_open_probes":holes,"hole_edge_and_outside_probes":boundary,"actual_old_new_footprint_edge_samples":physical_boundary_samples,
            "max_nominal_height_error_m":maxe,"no_displacement":True,"exact_old_3mm_grout_pattern":True}
