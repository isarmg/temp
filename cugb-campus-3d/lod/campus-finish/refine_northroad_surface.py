"""North Road 098: same-board fragments only, keep genuine edges, holes, slope and color."""
import bpy,bmesh,math
from collections import Counter
from mathutils import Vector
from refine_b022_surface import material,split_regions,local_bvh
import refine_northroad_link as old
from refine_b022_court import rectclip
COL="北马路098 · 连续实景铺面校正"
FLOOR=old.P+"连续石铺面"
TARGETS=(old.BASE,*old.TILES)
SOURCE="校方098/6664820四面、独立099/6664819与100/6664818，Esri三期航影；仅同板同材内部碎片假实体去除，原地界、坡度、双嵌石、检修盖实孔、西端0.21m保护带俱保留；图像估配非测绘。"
def height_func(s):
    dat=old.old.sections(s.objects[old.old.OLD])
    def h(x):
        if x<=-21.:return old.old.at(dat,x)[2]
        if x<=old.SPLIT:return .05376-.00030*(x+21.)/(old.SPLIT+21.)
        return .05346+.00954*max(0,min(1,(x-old.SPLIT)/1.15))
    return h
def regions(s):
    regs=[]
    for p in old.pieces(s):
        p=old.clean(p)
        if not p:continue
        x0,x1=min(x for x,y in p),max(x for x,y in p);y0,y1=min(y for x,y in p),max(y for x,y in p)
        xx=sorted({x0,x1,*[x for v in old.COVERS for x in v[:2] if x0<x<x1],*[x for x in (-21.,old.SPLIT,old.SPLIT+1.15) if x0<x<x1]})
        yy=sorted({y0,y1,*[y for v in old.STRIPES+old.COVERS for y in v[2:4] if y0<y<y1]})
        for l,r in zip(xx,xx[1:]):
            for b,t in zip(yy,yy[1:]):
                q=old.clean(rectclip(p,l,r,b,t))
                if not q:continue
                x,y=(l+r)/2,(b+t)/2
                if any(v[0]<x<v[1] and v[2]<y<v[3]for v in old.COVERS):continue
                for poly,dark in old.inlays(q,y):
                    regs.append((poly if old.area(poly)>0 else poly[::-1],dark))
    return regs
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["依据"]=SOURCE;c["恢复旧展示"]="隐藏本集合，取消原五对象的渲染/视口隐藏；旧实体件、材质、位置、实际孔与包络原样保留。"
    regs=split_regions(regions(s))
    h=height_func(s)
    verts=[];keys={};top=[];ids=[]
    def vi(q):
        if q not in keys:
            keys[q]=len(verts);verts.append((q[0],q[1],h(q[0])))
        return keys[q]
    for p,dark in regs:
        f=tuple(vi(q)for q in p);assert len(set(f))==len(f);top.append(f);ids.append(int(dark))
    N=len(verts)
    ec=Counter(tuple(sorted((a,b)))for f in top for a,b in zip(f,f[1:]+f[:1]));assert max(ec.values())<=2
    # Single closed solid: bottom faces and side walls only at real
    # perimeter and holes, no faces between adjacent stones or subdivisions.
    verts.extend((x,y,-.025)for x,y,z in verts[:])
    faces=list(top)+[tuple(i+N for i in reversed(f))for f in top]
    mats=ids+[0]*len(top)
    for (a,b),count in ec.items():
        if count==1:faces.append((a,b,b+N,a+N));mats.append(0)
    me=bpy.data.meshes.new(FLOOR);me.from_pydata(verts,[],faces);me.update()
    me.materials.append(material(old.P+"原三灰石板与正常分缝"))
    me.materials.append(material(old.P+"原深灰同面嵌石",True))
    for p,k in zip(me.polygons,mats):p.material_index=k
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(FLOOR,me);c.objects.link(o);o["依据"]=SOURCE
    for n in TARGETS:
        z=s.objects[n];assert not z.hide_render and not z.hide_viewport
        z.hide_render=True;z.hide_viewport=True
    bpy.context.view_layer.update()
    return c
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={FLOOR}
    o=s.objects[FLOOR];assert o.type=="MESH" and not o.hide_render and not o.hide_viewport
    assert all(s.objects[n].hide_render and s.objects[n].hide_viewport for n in TARGETS)
    assert sum(s.objects[n]["实体件数"]for n in old.TILES)==2757
    assert sum(len(s.objects[n].data.polygons)for n in TARGETS)==17202
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.free()
    h=height_func(s)
    top=[p for p in o.data.polygons if p.normal.z>.95]
    assert len(top)==len(regions(s)),(len(top),len(regions(s)))
    assert abs(sum(p.area*p.normal.z for p in top)-sum(abs(old.area(p))for p,d in regions(s)))<.007
    assert abs(sum(p.area*p.normal.z for p in top if p.material_index==1)-sum(abs(old.area(p))for p,d in regions(s)if d))<.002
    # All old projected base top region faces have exact outline and Z
    # replacement (source-estimated model coordinates, not survey).
    assert all(abs(v.co.z-h(v.co.x))<2e-6 or abs(v.co.z+.025)<2e-6 for v in o.data.vertices)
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
    for p,dark in regions(s):
        lo,hi=min(x for x,y in p),max(x for x,y in p);b,t=min(y for x,y in p),max(y for x,y in p)
        for j in range(5):
            for i in range(5):
                x=lo+(hi-lo)*(i+.5)/5;y=b+(t-b)*(j+.5)/5
                if any((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])<1e-7 for u,v in zip(p,p[1:]+p[:1])):continue
                q,k=probe(x,y);assert q is not None,(x,y)
                e=abs(q.z-h(x));assert e<2e-5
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
            assert abs(q.z-h(x))<2e-5
            assert abs(q.z-sum(vv.z for vv in v)/len(v))<2e-5,(n,x,y,q.z)
            assert o.data.polygons[index].material_index==int(k==3),(n,x,y)
            mi=int(k==3)
            memo={}
            # At every old stone top centroid, the new actual material math
            # is that same shade and not a false grout strip; regions that
            # are dark always use the old metal-gray inlay color.
            assert math_value(grout_nodes[mi].outputs[0],x,y,memo)==0.,(n,x,y)
            if k!=3:assert int(math_value(rank_nodes[mi].outputs[0],x,y,memo))==k,(n,x,y)
            material_match+=1
    assert material_match==2757
    # Preserve real tree wells and round/square inspection holes.
    for l,r,b,t in old.COVERS:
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
    for x,y in ((-30.,230.),(-10.,229.),(0.,246.),(13.,240.),(-20.9,238.),(26.,250.)):
        assert probe(x,y)[0] is None;boundary+=1
    return {"archived_meshes":5,"archived_stone_pieces":2757,"archived_paving_faces":17202,"active_meshes":1,
            "active_faces":len(o.data.polygons),"top_regions":len(top),"physical_surface_probes":count,
            "actual_dark_material_probes":darkcount,"original_tile_centers_material_height_exact":material_match,
            "original_hole_open_probes":holes,"hole_edge_and_outside_probes":boundary,"actual_old_new_footprint_edge_samples":physical_boundary_samples,
            "max_nominal_height_error_m":maxe,"no_displacement":True,"exact_old_3mm_grout_pattern":True}
