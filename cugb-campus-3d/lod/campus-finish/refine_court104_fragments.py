"""Repair only proven same-warm-brick internal splits, not real small brick joints."""
import bpy,bmesh,math
from collections import defaultdict,Counter
from mathutils import Vector
from refine_b022_surface import local_bvh
import refine_court104 as old
COL="学14凹庭104 · 同砖碎分片校正"
FLOOR=old.P+"实缝原砖与同砖合并展示"
TARGETS=old.BRICK
SRC="校方104/b,r与独立103/l、三期Esri航影。只修恒高暖砖同名义砖同材精确共享边假分片；保留真实小砖物理缝、坡、基层、树穴、座椅与外边。"
def area(p):
    # subtract local origin for robust narrow small pieces
    x0,y0=p[0];p=[(x-x0,y-y0)for x,y in p]
    return sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(p,p[1:]+p[:1]))*.5
def components(ob,k):
    n=len(ob.data.vertices);root=list(range(n))
    def find(v):
        while root[v]!=v:root[v]=root[root[v]];v=root[v]
        return v
    for e in ob.data.edges:
        a,b=map(find,e.vertices)
        if a!=b:root[b]=a
    vgroups={};fgroups={}
    for v in ob.data.vertices:vgroups.setdefault(find(v.index),[]).append(v.index)
    for f in ob.data.polygons:fgroups.setdefault(find(f.vertices[0]),[]).append(f.index)
    for r,ids in vgroups.items():
        vs=[tuple(ob.matrix_world@ob.data.vertices[i].co)for i in ids]
        lut={i:j for j,i in enumerate(ids)}
        fs=[tuple(lut[i]for i in ob.data.polygons[f].vertices)for f in fgroups[r]]
        smooth=[ob.data.polygons[f].use_smooth for f in fgroups[r]]
        top=max(v[2]for v in vs);bottom=min(v[2]for v in vs)
        zflat=abs(top-.145)<1e-6 and abs(bottom-(.145-.0031))<1e-6
        high=[v for v in vs if abs(v[2]-top)<1e-7]
        # require every vertex is exactly the same top or bottom layer and
        # a complete single original top polygon with matching counterpart.
        flat=zflat and all(v[2] in (top,bottom) for v in vs)
        tf=[f for f in fs if all(vs[i][2]==top for i in f)]
        bf=[f for f in fs if all(vs[i][2]==bottom for i in f)]
        flat=flat and len(tf)==len(bf)==1 and len(tf[0])==len(bf[0]) and len(vs)==2*len(tf[0])
        poly=None;small=False;key=None
        if flat:
            poly=[tuple(vs[i][:2])for i in tf[0]]
            if area(poly)<0:poly.reverse()
            flat=len(set(poly))==len(poly) and area(poly)>1e-8 and set(poly)=={tuple(vs[i][:2])for i in bf[0]}
            if flat:
                x=sum(v[0]for v in poly)/len(poly);y=sum(v[1]for v in poly)/len(poly)
                j=math.floor(y/.105);i=math.floor((x-(j%2)*.105)/.21);key=(k,i,j)
                small=min(max(v[a]for v in poly)-min(v[a]for v in poly)for a in(0,1))<.02
        yield dict(vs=vs,fs=fs,smooth=smooth,mat=k,flat=bool(flat),poly=poly,key=key,small=small,top=top,bottom=bottom)
def merged_boundary(cs):
    # Every canceled edge must be exact, opposite, and occurring twice.
    # External boundary vertices remain unchanged, including clipped real edges.
    e=Counter((a,b)for c in cs for a,b in zip(c["poly"],c["poly"][1:]+c["poly"][:1]))
    if max(e.values(),default=0)>1:return None
    remaining={(a,b)for a,b in e if (b,a)not in e}
    if len(remaining)<3:return None
    nxt={a:b for a,b in remaining};prev={b:a for a,b in remaining}
    if len(nxt)!=len(remaining)or len(prev)!=len(remaining)or set(nxt)!=set(prev):return None
    start=min(nxt);poly=[start];cur=nxt[start]
    while cur!=start:
        if cur in poly:return None
        poly.append(cur);cur=nxt[cur]
    if len(poly)!=len(remaining):return None
    if abs(area(poly)-sum(area(c["poly"])for c in cs))>1e-9:return None
    if area(poly)<=1e-8:return None
    return poly
def make(s):
    cs=[c for k,name in enumerate(TARGETS)for c in components(s.objects[name],k)]
    groups=defaultdict(list)
    for i,c in enumerate(cs):
        if c["flat"]:groups[(c["key"],c["top"],c["bottom"])].append(i)
    merged={};members=set();rejected=0
    for _,ids in groups.items():
        if len(ids)<2:continue
        edges=defaultdict(list)
        for i in ids:
            p=cs[i]["poly"]
            for a,b in zip(p,p[1:]+p[:1]):edges[tuple(sorted((a,b)))].append(i)
        adj=defaultdict(set)
        for ix in edges.values():
            if len(ix)==2 and ix[0]!=ix[1]:adj[ix[0]].add(ix[1]);adj[ix[1]].add(ix[0])
        todo=set(adj)
        while todo:
            seed=min(todo);stack=[seed];group=set()
            while stack:
                i=stack.pop()
                if i in group:continue
                group.add(i);stack.extend(adj[i]-group)
            todo-=group
            g=sorted(group)
            if not any(cs[i]["small"]for i in g):continue
            poly=merged_boundary([cs[i]for i in g])
            if poly is None:rejected+=1;continue
            merged[g[0]]=(g,poly);members.update(g[1:])
    vs=[];fs=[];mi=[];sm=[];kept=0
    for i,c in enumerate(cs):
        if i in members:continue
        off=len(vs)
        if i in merged:
            g,p=merged[i];n=len(p);v=[(x,y,c["bottom"])for x,y in p]+[(x,y,c["top"])for x,y in p]
            f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n)for j in range(n)]
            smooth=[False]*len(f)
        else:
            v,f,smooth=c["vs"],c["fs"],c["smooth"];kept+=1
        vs.extend(v);fs.extend(tuple(x+off for x in f0)for f0 in f);mi.extend([c["mat"]]*len(f));sm.extend(smooth)
    return vs,fs,mi,sm,cs,merged,kept,rejected
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC;c["恢复"]="隐藏本集合，恢复原三砖对象；原基层、台阶、树穴等不动。"
    v,f,m,sm,cs,merged,kept,rejected=make(s)
    me=bpy.data.meshes.new(FLOOR);me.from_pydata(v,[],f);me.update()
    for n in TARGETS:me.materials.append(s.objects[n].data.materials[0])
    for p,k,ss in zip(me.polygons,m,sm):p.material_index=k;p.use_smooth=ss
    o=bpy.data.objects.new(FLOOR,me);c.objects.link(o);o["依据"]=SRC
    for n in TARGETS:
        a=s.objects[n];assert not a.hide_render and not a.hide_viewport;a.hide_render=True;a.hide_viewport=True
    bpy.context.view_layer.update();return c
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={FLOOR}
    o=s.objects[FLOOR];assert not o.hide_render and not o.hide_viewport
    assert all(s.objects[n].hide_render and s.objects[n].hide_viewport for n in TARGETS)
    v,f,m,sm,cs,merged,kept,rejected=make(s)
    assert len(v)==len(o.data.vertices) and len(f)==len(o.data.polygons)
    assert all(tuple(p.co)==x for p,x in zip(o.data.vertices,v))
    assert all(tuple(p.vertices)==q and p.material_index==k and p.use_smooth==ss for p,q,k,ss in zip(o.data.polygons,f,m,sm))
    assert [x.name for x in o.data.materials]==[s.objects[n].data.materials[0].name for n in TARGETS]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
    bv=local_bvh(o);oldb=[local_bvh(s.objects[n])for n in TARGETS]
    def cast(b,x,y):
        p,_,i,_=b.ray_cast(Vector((x,y,.23)),Vector((0,0,-1)),.16);return p,i
    def oldhit(x,y):
        rr=[(p,i,k)for k,b in enumerate(oldb)for p,i in [cast(b,x,y)]if p is not None]
        return max(rr,key=lambda x:x[0].z)if rr else None
    def test(x,y):
        a=oldhit(x,y);p,i=cast(bv,x,y)
        assert (a is None)==(p is None),(x,y,a,p)
        if a is not None:
            assert abs(a[0].z-p.z)<2e-6 and a[2]==o.data.polygons[i].material_index,(x,y,a,p,i)
        return a is not None
    mergerays=edgerays=empty=0;small=0;oldcount=0
    for g,p in merged.values():
        oldcount+=len(g);small+=sum(cs[i]["small"]for i in g)
        for i in g:
            q=cs[i]["poly"];x=sum(a for a,b in q)/len(q);y=sum(b for a,b in q)/len(q)
            assert test(x,y);mergerays+=1
        # Actual old/new boundary on both sides; true physical 2.4mm gaps
        # checked at 0.5mm from actual union edge and at center of adjacent gap.
        for a,b in zip(p,p[1:]+p[:1]):
            dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
            if L<.002:continue
            for t in (.23,.5,.77):
                x,y=a[0]+t*dx,a[1]+t*dy
                for d in (-.0012,-.00045,.00045,.0012):
                    u,w=x-d*dy/L,y+d*dx/L
                    empty+=not test(u,w);edgerays+=1
    assert oldcount>0 and small>0 and empty>0
    return {"original_brick_components":len(cs),"merged_old_components":oldcount,"merged_groups":len(merged),"merged_small_same_brick_components":small,"other_components_exactly_retained":kept,"skipped_ambiguous_groups":rejected,"original_brick_meshes_hidden":3,"active_brick_meshes":1,"merged_original_center_rays":mergerays,"actual_old_new_edge_rays":edgerays,"true_open_gap_rays":empty,"old_brick_faces":sum(len(s.objects[n].data.polygons)for n in TARGETS),"active_brick_faces":len(o.data.polygons),"physical_real_grout_preserved":True,"unchanged_old_base_tree_seat":True}
