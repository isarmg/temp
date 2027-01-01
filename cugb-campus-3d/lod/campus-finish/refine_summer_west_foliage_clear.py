"""Remove only proven artificial foliage/roof conflicts on repaired west span.
2026 CUGB repair photo shows clean red tiles; archive entire previous meshes.
"""
import ast,hashlib,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import refine_pergola105 as old
import refine_summer_west_roof as roof
from refine_b036_glass_core2026 import signature,matrix_signature
MARK='西端红瓦真实藤枝避让复核'
ARCH='瓦面避让前原网格'
PRIOR='瓦面避让前网格SHA256'
KEPT='瓦面避让后未涉网格SHA256'
MATRIX='瓦面避让前世界矩阵'
STATS='瓦面避让实际筛除记录'
ROOT_AUDIT='瓦面避让未涉网格审计'
SRC=('校方2026-09-04后勤屋面修缮及2026-09-08原照314520，红瓦/檐线干净不穿枝；'
     '保留根藤、东段、开敞西段和非冲突垂缘，尺寸/位置沿现有拟合。')
SRC_URL='https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314520.jpg'
SRC_SHA='38872c0c37a24686fab3e116095d05fc9c6a34aa25f5f14258efecab73433d1d'
PARTS=(old.BRANCH,old.TWIG,old.LEAF)
UP=Vector((0,0,1));TOL=.005
def data_sig(m):
    h=hashlib.sha256()
    for v in m.vertices:h.update(struct.pack('<3f',*v.co))
    for f in m.polygons:
        h.update(struct.pack('<II',len(f.vertices),f.material_index))
        h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
    for mat in m.materials:h.update(mat.name.encode())
    return h.hexdigest()
def components(m):
    p=list(range(len(m.vertices)))
    def find(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for e in m.edges:
        a,b=map(find,e.vertices)
        if a!=b:p[b]=a
    out={}
    for i in range(len(p)):out.setdefault(find(i),[]).append(i)
    return list(out.values())
def bare_clamped_eave(vs,g):
    # The old procedural clamp at x=-41.388m generated two perfectly
    # parallel rows of bare near-vertical stem tubes beside the west eave.
    # The actual 2026 photo roof/eave is clean. Real image-ray audit from
    # the fourth-batch model hit 1259 pixels of this exact artificial row
    # (x=-41.394..-41.381), outside the roof plan by ~0.17m. Restrict to
    # its narrow geometric signature; preserve normal hanging/twisted vines.
    lo=[min(vs[i][k]for i in g)for k in range(3)]
    hi=[max(vs[i][k]for i in g)for k in range(3)]
    return (roof.A-.20<lo[0] and hi[0]<roof.A-.13 and
            roof.Y0<=lo[1] and hi[1]<=roof.Y1 and
            hi[2]>roof.EAVE+.015 and hi[2]-lo[2]>.70 and
            hi[0]-lo[0]<.025 and hi[1]-lo[1]<.025)
def select(m,world,rb):
    vs=[world@v.co for v in m.vertices]
    fs=[tuple(f.vertices)for f in m.polygons]
    vb=BVHTree.FromPolygons(vs,fs,all_triangles=False)
    overlaps=rb.overlap(vb)
    fbad={q for _,q in overlaps}
    ovverts={i for j in fbad for i in fs[j]}
    protruding=set();nprobe=0;peak=0.
    for i,v in enumerate(vs):
        if not (roof.A<=v.x<=roof.B and roof.Y0<=v.y<=roof.Y1):continue
        h,*_=rb.ray_cast(Vector((v.x,v.y,5.5)),-UP,2.2)
        if h is None:continue
        nprobe+=1
        dz=v.z-h.z
        if dz>TOL:protruding.add(i);peak=max(peak,dz)
    bad=protruding|ovverts;remove=set();count=0;clamped=0
    for g in components(m):
        physical=any(i in bad for i in g)
        spike=old.TWIG in m.name and bare_clamped_eave(vs,g)
        if physical or spike:
            remove.update(g);count+=1
            if spike and not physical:clamped+=1
    keep=[i for i in range(len(vs)) if i not in remove]
    return keep,{'removed_components':count,'removed_vertices':len(remove),
                 'pretrim_roof_overlap_pairs':len(overlaps),'pretrim_protruding_vertices':len(protruding),
                 'in_plan_vertex_rays':nprobe,'eave_clamped_bare_components':clamped,'max_protrusion_m':round(peak,6)}
def extract(m,keep):
    vs=[tuple(m.vertices[i].co)for i in keep];mapping={j:i for i,j in enumerate(keep)}
    fs=[];mi=[];smooth=[]
    for f in m.polygons:
        flags=[j in mapping for j in f.vertices]
        assert all(flags) or not any(flags),f.index
        if all(flags):
            fs.append(tuple(mapping[j]for j in f.vertices));mi.append(f.material_index);smooth.append(bool(f.use_smooth))
    return vs,fs,mi,smooth
def shade_sig(m):
    return hashlib.sha256(bytes(int(f.use_smooth)for f in m.polygons)).hexdigest()
def as_expected(m,expected):
    vs,fs,mi,sm=expected
    assert len(m.vertices)==len(vs) and len(m.polygons)==len(fs)
    assert all(tuple(v.co)==p for v,p in zip(m.vertices,vs))
    assert all(tuple(f.vertices)==q and f.material_index==i and bool(f.use_smooth)==s for f,q,i,s in zip(m.polygons,fs,mi,sm))
def targets(root):
    veg=root.children[old.VEG]
    return sorted([o for o in veg.objects if any(o.name.startswith(old.name('西段',p))for p in PARTS)],key=lambda o:o.name)
def rest(root):
    keep={o.name for o in targets(root)}
    g=bpy.data.collections[roof.COL]
    return sorted([o for o in (*root.children[old.VEG].objects,*root.children[old.STR].objects,*g.objects) if o.name not in keep],key=lambda o:o.name)
def audit(o):return (signature(o),matrix_signature(o),shade_sig(o.data),o.hide_render,o.hide_viewport)
def roof_bvh(s):
    return BVHTree.FromObject(s.objects[roof.P+roof.COVER],bpy.context.evaluated_depsgraph_get())
def apply(s):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    root=bpy.data.collections[old.ROOT];assert root.get(roof.MARK)==roof.SRC and MARK not in root
    objs=targets(root);assert len(objs)==6
    root[ROOT_AUDIT]=repr({o.name:audit(o)for o in rest(root)})
    rb=roof_bvh(s);record={}
    for o in objs:
        m=o.data;assert ARCH not in o
        keep,stats=select(m,o.matrix_world,rb)
        assert len(keep)>0 and stats['removed_components']>0,(o.name,stats)
        expected=extract(m,keep)
        m.use_fake_user=True;o[ARCH]=m.name;o[PRIOR]=data_sig(m);o[MATRIX]=repr(matrix_signature(o))
        o[STATS]=repr(stats)
        new=bpy.data.meshes.new(m.name+' · 已核瓦面避让')
        for mat in m.materials:new.materials.append(mat)
        vs,fs,mi,sm=expected;new.from_pydata(vs,[],fs);new.update()
        new.polygons.foreach_set('material_index',mi)
        new.polygons.foreach_set('use_smooth',sm)
        o.data=new;o[KEPT]=data_sig(new);o['瓦面避让依据']=SRC
        as_expected(new,expected)
        record[o.name]=stats
    root[MARK]=SRC;root['瓦面避让6对象记录']=repr(record);root['瓦面避让原照URL']=SRC_URL;root['瓦面避让原照SHA256']=SRC_SHA
    bpy.context.view_layer.update();return root
def check(s):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    root=bpy.data.collections[old.ROOT];assert root[MARK]==SRC and root['瓦面避让原照SHA256']==SRC_SHA
    root_audit=ast.literal_eval(root[ROOT_AUDIT]);assert {o.name:audit(o)for o in rest(root)}==root_audit
    rb=roof_bvh(s);all_records=ast.literal_eval(root['瓦面避让6对象记录'])
    totals=dict(removed_components=0,removed_vertices=0,pretrim_roof_overlap_pairs=0,pretrim_protruding_vertices=0,actual_retained_vertex_rays=0,eave_clamped_bare_components=0)
    peak=-1.;retained=0
    for o in targets(root):
        original=bpy.data.meshes[o[ARCH]];assert original.use_fake_user
        assert data_sig(original)==o[PRIOR] and matrix_signature(o)==ast.literal_eval(o[MATRIX])
        assert data_sig(o.data)==o[KEPT] and not o.hide_render and not o.hide_viewport
        keep,stats=select(original,o.matrix_world,rb)
        assert stats==ast.literal_eval(o[STATS])==all_records[o.name],(o.name,stats)
        expected=extract(original,keep);as_expected(o.data,expected)
        assert [m.name for m in original.materials]==[m.name for m in o.data.materials]
        retained+=len(keep)
        if old.TWIG in o.name:
            active_v=[o.matrix_world@v.co for v in o.data.vertices]
            assert not any(bare_clamped_eave(active_v,g)for g in components(o.data))
        bm=bmesh.new();bm.from_mesh(o.data)
        # Leaves are original flat folded meshes, not closed solids: preserve
        # their exact topology; never fabricate caps or detached fragments.
        if old.LEAF not in o.name:assert all(e.is_manifold for e in bm.edges),o.name
        bm.free()
        for k in totals:
            if k in stats:totals[k]+=stats[k]
        bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
        assert not rb.overlap(bv),(o.name,'real roof triangle overlap')
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            if not(roof.A<=p.x<=roof.B and roof.Y0<=p.y<=roof.Y1):continue
            q,*_=rb.ray_cast(Vector((p.x,p.y,5.5)),-UP,2.2)
            if q is None:continue
            dz=p.z-q.z;assert dz<=TOL+1e-4,(o.name,p,dz);peak=max(peak,dz)
            totals['actual_retained_vertex_rays']+=1
    # No change to the rooted woody vine: it may contact the roof from
    # beneath; its old mesh and full original world matrix were audited.
    vine=s.objects[old.name('西段',old.VINE)]
    root_pairs=len(rb.overlap(BVHTree.FromObject(vine,bpy.context.evaluated_depsgraph_get())))
    root_peak=0.
    for v in vine.data.vertices:
        p=vine.matrix_world@v.co
        if roof.A<=p.x<=roof.B and roof.Y0<=p.y<=roof.Y1:
            q,*_=rb.ray_cast(Vector((p.x,p.y,5.5)),-UP,2.2)
            if q is not None:root_peak=max(root_peak,p.z-q.z)
    assert root_peak<.025,(root_peak,'retained root should not visibly pierce')
    assert totals['eave_clamped_bare_components']>0
    return {'edited_meshes':len(targets(root)),'archived_meshes':len(targets(root)),
            'preserved_exact_meshes':len(root_audit),'retained_exact_vertices':retained,
            'new_nonroot_roof_overlap_pairs':0,'max_new_protrusion_m':round(max(0,peak),6),
            'retained_root_roof_contact_pairs':root_pairs,'retained_root_top_protrusion_m':round(root_peak,6),**totals}
