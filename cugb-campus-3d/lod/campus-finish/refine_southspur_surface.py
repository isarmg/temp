"""Only stable gray corridor segments. Preserve exact stair and end transitions."""
import bpy,bmesh,math
from collections import Counter
from mathutils import Vector
from refine_b022_surface import material,local_bvh
from refine_b022_court import rectclip
import refine_southspur104 as old
COL="学14西侧104 · 连续灰石面校正"
FLOOR=old.P+"连续灰石稳定段"
RETAIN=old.P+"原阶脚及南端灰石原样展示"
TARGETS=(old.BASE,*old.GRAY)
SOURCE="校方098/l，104四面、独立114；Esri三期航影。只改两段名义恒高灰石内部假分片，不平移原阶脚、路缘、暖砖、格栅、盖或其他设施。"
BOUNDS=((166.,194.),(203.02762,235.5))
def stable(lo,hi):
    return any(lo>=a-2e-5 and hi<=b+2e-5 for a,b in BOUNDS)
def regions(s):
    regs=[]
    for kind,p in old.regions(s):
        if kind!="gray":continue
        x0,x1=min(x for x,y in p),max(x for x,y in p);y0,y1=min(y for x,y in p),max(y for x,y in p)
        if not stable(y0,y1):continue
        xx=sorted({x0,x1,*[x for hole in old.HOLES for x in hole[:2] if x0<x<x1]})
        yy=sorted({y0,y1,*[y for hole in old.HOLES for y in hole[2:] if y0<y<y1]})
        for l,r in zip(xx,xx[1:]):
            for b,t in zip(yy,yy[1:]):
                q=old.clean(rectclip(p,l,r,b,t))
                if not q:continue
                if any(hole[0]<(l+r)/2<hole[1]and hole[2]<(b+t)/2<hole[3] for hole in old.HOLES):continue
                regs.append((q if old.area(q)>0 else q[::-1],False))
    return regs
def pieces(o):
    # connected independent old stone/region solids, original vertex and face order
    n=len(o.data.vertices);root=list(range(n))
    def find(v):
        while root[v]!=v:root[v]=root[root[v]];v=root[v]
        return v
    for e in o.data.edges:
        a,b=map(find,e.vertices)
        if a!=b:root[b]=a
    vgroups={};fgroups={}
    for v in o.data.vertices:
        vgroups.setdefault(find(v.index),[]).append(v.index)
    for f in o.data.polygons:
        r=find(f.vertices[0]);fgroups.setdefault(r,[]).append(f.index)
    for k,ids in vgroups.items():
        vs=[o.matrix_world@o.data.vertices[i].co for i in ids]
        yield ids,fgroups[k],vs,stable(min(v.y for v in vs),max(v.y for v in vs))
def retain_records(s):
    vertices=[];faces=[];mats=[];smooth=[];count=0
    for k,n in enumerate(TARGETS):
        o=s.objects[n]
        for ids,fs,vs,ok in pieces(o):
            if ok:continue
            start=len(vertices);lookup={i:start+j for j,i in enumerate(ids)}
            vertices.extend(tuple(v)for v in vs)
            for f in fs:
                poly=o.data.polygons[f];faces.append(tuple(lookup[i]for i in poly.vertices));mats.append(k);smooth.append(poly.use_smooth)
            count+=1
    return vertices,faces,mats,smooth,count
def split_regions(regs):
    # Explicit snapped endpoints avoid precision exclusion on very short edges.
    pts=sorted({(round(x,8),round(y,8))for p,_ in regs for x,y in p})
    result=[]
    for p,dark in regs:
        p=[(round(x,8),round(y,8))for x,y in p]
        out=[]
        for a,b in zip(p,p[1:]+p[:1]):
            dx,dy=b[0]-a[0],b[1]-a[1];ds=dx*dx+dy*dy
            if ds<1e-15:continue
            inner=[]
            for x,y in pts:
                t=((x-a[0])*dx+(y-a[1])*dy)/ds
                if 1e-6<t<1-1e-6 and abs((x-a[0])*dy-(y-a[1])*dx)/math.sqrt(ds)<5e-8:inner.append((t,(x,y)))
            out.extend([a]+[v for _,v in sorted(inner)])
        assert len(set(out))==len(out) and abs(old.area(out)-old.area(p))<3e-6
        result.append((out,dark))
    return result
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    c["恢复原展示"]="隐藏本集合，取消原四件渲染及视口隐藏；原复杂灰石高差、位置和全部材料保留。"
    regs=split_regions(regions(s));verts=[];keys={};top=[]
    def vi(q):
        if q not in keys:keys[q]=len(verts);verts.append((q[0],q[1],.063))
        return keys[q]
    for p,_ in regs:
        f=tuple(vi(q)for q in p);assert len(set(f))==len(f);top.append(f)
    N=len(verts);ec=Counter(tuple(sorted((a,b)))for f in top for a,b in zip(f,f[1:]+f[:1]));assert max(ec.values())<=2
    verts.extend((x,y,-.025)for x,y,z in verts[:]);faces=list(top)+[tuple(i+N for i in reversed(f))for f in top]
    for (a,b),num in ec.items():
        if num==1:faces.append((a,b,b+N,a+N))
    me=bpy.data.meshes.new(FLOOR);me.from_pydata(verts,[],faces);me.update();me.materials.append(material(old.P+"原三灰石板与正常分缝"))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(FLOOR,me);c.objects.link(o);o["依据"]=SOURCE
    v,f,m,sm,count=retain_records(s)
    rm=bpy.data.meshes.new(RETAIN);rm.from_pydata(v,[],f);rm.update()
    for n in TARGETS:rm.materials.append(s.objects[n].data.materials[0])
    for p,k,ss in zip(rm.polygons,m,sm):p.material_index=k;p.use_smooth=ss
    r=bpy.data.objects.new(RETAIN,rm);c.objects.link(r);r["依据"]=SOURCE;r["原样保留件数"]=count
    for n in TARGETS:
        z=s.objects[n];assert not z.hide_render and not z.hide_viewport;z.hide_render=True;z.hide_viewport=True
    bpy.context.view_layer.update();return c
def active(s):
    return (FLOOR,RETAIN)if COL in bpy.data.collections else TARGETS
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={FLOOR,RETAIN}
    o=s.objects[FLOOR];r=s.objects[RETAIN]
    assert all(s.objects[n].hide_render and s.objects[n].hide_viewport for n in TARGETS)
    # Exact geometry/material check for all retained non-planar pieces:
    v,f,m,sm,n=retain_records(s)
    assert len(v)==len(r.data.vertices) and len(f)==len(r.data.polygons)
    assert all(tuple(q.co)==tuple(a)for q,a in zip(r.data.vertices,v))
    assert all(tuple(p.vertices)==a and p.material_index==b and p.use_smooth==ss for p,a,b,ss in zip(r.data.polygons,f,m,sm))
    assert [m.name for m in r.data.materials]==[s.objects[n].data.materials[0].name for n in TARGETS]
    for ob in(o,r):
        bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges);bm.free()
    bv=local_bvh(o);rv=local_bvh(r);av=[local_bvh(s.objects[k])for k in TARGETS]
    def ray(b,x,y):
        p,_,i,_=b.ray_cast(Vector((x,y,.32)),Vector((0,0,-1)),.42);return p,i
    def inside(x,y):return any(a+1e-5<y<b-1e-5 for a,b in BOUNDS)
    def oldhit(x,y):
        pts=[ray(b,x,y)for b in av];return max((p.z for p,i in pts if p is not None),default=None)
    def newhit(x,y):
        pts=[ray(b,x,y)for b in (bv,rv)];return max((p.z for p,i in pts if p is not None),default=None)
    boundary=surfacecount=oldcenters=retcenters=0;maxerr=0.
    top=[f for f in o.data.polygons if f.normal.z>.95]
    assert abs(sum(f.area*f.normal.z for f in top)-sum(abs(old.area(p))for p,_ in regions(s)))<.008
    # Actual full old/new gray footprint on both sides of every old base edge.
    for p in s.objects[old.BASE].data.polygons:
        if p.normal.z<.95:continue
        vs=[s.objects[old.BASE].matrix_world@s.objects[old.BASE].data.vertices[i].co for i in p.vertices]
        for a,b in zip(vs,vs[1:]+vs[:1]):
            dx,dy=b.x-a.x,b.y-a.y;L=math.hypot(dx,dy)
            if L<.013:continue
            for t in(.21,.5,.79):
                x,y=a.x+dx*t,a.y+dy*t
                for sign in(-1,1):
                    xx=x-sign*dy/L*.004;yy=y+sign*dx/L*.004
                    aa,bb=oldhit(xx,yy),newhit(xx,yy)
                    assert (aa is None)==(bb is None),(xx,yy,aa,bb)
                    if aa is not None:
                        # Only the former 3.2 mm real grout trench becomes
                        # material at constant top. Outside stable strips exact.
                        assert abs(aa-bb)<(.00325 if inside(xx,yy) else 2e-5),(xx,yy,aa,bb)
                    boundary+=1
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
    nodes=o.data.materials[0].node_tree.nodes
    rank=next(q for q in nodes if q.label=="原板色序号")
    grout=next(q for q in nodes if q.label=="原3mm错缝 · 平面表达")
    ramp=next(q for q in nodes if q.label=="原三灰石色")
    assert all(max(abs(a-b)for a,b in zip(e.color,s.objects[n].data.materials[0].diffuse_color))<1e-6 for e,n in zip(ramp.color_ramp.elements,old.GRAY))
    # All old stable and retained stone centers: actual original geometry.
    for k,name in enumerate(old.GRAY):
        ob=s.objects[name]
        for ids,fs,vs,ok in pieces(ob):
            # Use highest plane per component, not normals of degenerate cuts.
            zs=max(v.z for v in vs)
            q=[v for v in vs if v.z>=zs-2e-6]
            if ok:
                assert all(abs(v.z-.063)<2e-6 for v in q)
            # For irregular retained original slopes use old exact top polygon
            # centroid from full projected polygon and actual archived BVH.
            x=sum(v.x for v in vs)/len(vs);y=sum(v.y for v in vs)/len(vs)
            z=oldhit(x,y);w=newhit(x,y);assert z is not None and w is not None,(name,x,y,z,w)
            if ok:
                err=abs(z-w);assert err<2e-5,(name,x,y,z,w);maxerr=max(err,maxerr);oldcenters+=1
                assert ray(bv,x,y)[0] is not None
                memo={};assert math_value(grout.outputs[0],x,y,memo)==0. and int(math_value(rank.outputs[0],x,y,memo))==k,(name,x,y)
            else:
                assert abs(z-w)<2e-5,(name,x,y,z,w);retcenters+=1
    # every interior in original stable source region; exact physical height.
    for p,_ in regions(s):
        lo,hi=min(x for x,y in p),max(x for x,y in p);b,t=min(y for x,y in p),max(y for x,y in p)
        for j in range(5):
            for i in range(5):
                x=lo+(hi-lo)*(i+.5)/5;y=b+(t-b)*(j+.5)/5
                if any((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])<1e-7 for u,v in zip(p,p[1:]+p[:1])):continue
                q,_=ray(bv,x,y);assert q is not None and abs(q.z-.063)<2e-6,(x,y,q)
                surfacecount+=1
    holes=0
    for l,u,b,t in old.HOLES:
        for i in range(7):
            for j in range(7):
                x=l+(u-l)*(i+.5)/7;y=b+(t-b)*(j+.5)/7
                assert newhit(x,y) is None,(x,y);holes+=1
    mat=o.data.materials[0];assert not next(q for q in mat.node_tree.nodes if q.type=="OUTPUT_MATERIAL").inputs["Displacement"].is_linked
    return {"old_archive_objects":4,"active_objects":2,"stable_faces":len(o.data.polygons),"exact_retained_components":n,"retained_faces_exact":len(f),"stable_surface_probes":surfacecount,"old_stable_centers_material_height":oldcenters,"old_retained_centers":retcenters,"old_new_boundary_rays":boundary,"original_hole_open_probes":holes,"max_old_stable_center_height_error_m":maxerr,"stable_bounds_y_m":[list(a)for a in BOUNDS],"no_displacement":True}
