"""B012 east exterior i4: photo-supported upper projecting balcony bands only."""
from __future__ import annotations
import bpy
from refine_priority_dorms import attach_meshes, dependencies, pane
from refine_dorm19_arcades import root_of, geometry_signature, _surface
from refine_dorm19_street import frames, mats
from refine_dorm19_east import VG as EAST_VG, MASK as EAST_MASK, east_windows

SCOPE="23f · 学19楼 · 东外墙中高层凸窗"
PREFIX="学19外东 · "
VG="B012 · 外东中高部示意窗遮罩"
MOD="B012 · 外东实景上段后停显旧窗"
START=15.80
HEIGHT=44.75
ROWS=tuple(16.25+i*3.05 for i in range(9))
EVIDENCE=(
    "https://cdn1.kybimg.com/docs/jpg/01/1213cd796f9c1dd2.jpg",
    "https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html",
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg",
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_b.jpg",
    "https://www.cugb.edu.cn/xyfg2/39118.jhtml"
)

def layout(data):
    fs=frames(data);f=fs[4]
    assert f.n.x>.999 and 44.95<f.w<45.05, (f.n,f.w)
    # Visible narrow repeated bays, with broadened north/corner glazing.
    # Counts, in particular the distant partially occluded first bays, remain
    # photograph-fit estimates rather than a measured window inventory.
    left=.78
    p=(f.w-left-4.95)/12
    bays=[(left+(i+.5)*p,p*.755) for i in range(12)]
    bays.append((f.w-2.47,3.89))
    return f,fs,bays,p

def geometry(f,bays,p,g,m):
    def box(label,material,u,d,z,w,dep,h):
        f.box(g,PREFIX+label,m[material],u,d,z,w,dep,h)
    # Stay clear of both raw corners; street-facing i3 and south i5 are independently modeled.
    box("暖赭上墙","wall",f.w/2,.058,(START+HEIGHT)/2,f.w-.06,.119,HEIGHT-START)
    for j,(u,w) in enumerate(bays):
        for k,z in enumerate(ROWS):
            proj=.77 if j<12 else .86
            box("柜式深灰凸窗背","bar",u,.245,z+1.29,w+.055,.46,2.58)
            box("深灰承板","bar",u,proj*.52,z+.086,w+.13,proj+.09,.171)
            box("雾灰凸窗裙","bar",u,proj*.65,z+.437,w+.075,proj*.53,.69)
            box("凸窗上压边","bar",u,proj*.52,z+2.60,w+.11,proj+.09,.115)
            pane(f,g,m,PREFIX+"蓝灰独立封窗",u,proj,z+1.682,w-.12,1.58,
                 "glass2" if (j+2*k)%7==2 else "glass",4 if j==12 else 3)
            for side in (-1,1):
                box("深灰凸窗回边","bar",u+side*(w*.5-.025),proj*.60,z+1.64,
                    .092,proj*.53,1.60)
        if j<12:
            # The bright fine ribs alternate with wider red-brick piers in the photograph.
            rib=u+p*.50
            if j%2==0:
                box("浅灰竖向细肋","slab",rib,.171,(START+44.58)/2,.125,.296,44.58-START)
            else:
                box("暖砖竖墩","wall",rib,.142,(START+44.68)/2,.276,.253,44.68-START)
    box("顶部深窄横边","bar",f.w/2,.151,44.58,f.w-.17,.291,.105)

def upper_faces(old,f,fs):
    coords=[old.matrix_world@v.co for v in old.data.vertices]
    def metric(pt,front):
        t=max(0.,min(front.w,(pt-front.a).dot(front.v)))
        q=front.p(t,0.,pt.z)
        return (pt.x-q.x)**2+(pt.y-q.y)**2
    selected={}
    for poly in old.data.polygons:
        vs=[coords[i] for i in poly.vertices]
        if min(v.z for v in vs)<START:continue
        c=sum(vs[1:],vs[0].copy())/len(vs)
        if min(range(len(fs)),key=lambda j:metric(c,fs[j]))!=4:continue
        if not all(abs((v-f.a).dot(f.n))<.185 for v in vs):continue
        t=(c-f.a).dot(f.v)
        if not .03<t<f.w-.03:continue
        selected[poly.index]=set(poly.vertices)
    assert selected and len(set().union(*selected.values()))==sum(map(len,selected.values()))
    return selected

def group_ids(old,name):
    g=old.vertex_groups.get(name)
    if g is None:return set()
    return {v.index for v in old.data.vertices if any(k.group==g.index for k in v.groups)}

def covered_faces(old,fs,faces):
    # The original, broader east-wall modifier owns the old source-window
    # vertices when present. Reuse that exact group, never add its vertices
    # to a competing MASK where the original strict readback would fail.
    m=old.modifiers.get(EAST_MASK)
    if m is None:
        assert not old.vertex_groups.get(EAST_VG)
        return set()
    assert m.type=="MASK" and m.vertex_group==EAST_VG and m.show_viewport and m.show_render
    assert m.invert_vertex_group and not m.use_smooth
    prior=group_ids(old,EAST_VG)
    exact=east_windows(old,fs)
    assert len(exact)==120 and prior=={i for q in exact.values() for i in q}
    assert all(not (ids&prior) or ids<=prior for ids in faces.values()),"partial original face coverage"
    return {k for k,ids in faces.items() if ids<=prior}

def mask_east(root,f,fs):
    old=next(o for o in root.children if "示意门窗" in o.name and o.type=="MESH")
    assert not old.vertex_groups.get(VG) and not old.modifiers.get(MOD)
    faces=upper_faces(old,f,fs)
    reused=covered_faces(old,fs,faces)
    remaining={i for k,ids in faces.items() if k not in reused for i in ids}
    selected={i for ids in faces.values() for i in ids}
    other={g.index for g in old.vertex_groups if g.name!=EAST_VG}
    assert not any(g.group in other for i in selected for g in old.data.vertices[i].groups)
    assert not remaining&group_ids(old,EAST_VG)
    if remaining:
        vg=old.vertex_groups.new(name=VG);vg.add(sorted(remaining),1.0,"REPLACE")
        mod=old.modifiers.new(MOD,"MASK");mod.vertex_group=vg.name;mod.invert_vertex_group=True
        mod.use_smooth=False
    return len(faces),len(reused)

def apply_dorm19_east_upper(scene,parent,data):
    assert not bpy.data.collections.get(SCOPE)
    scene.view_layers[0].update()
    f,fs,bays,p=layout(data);r=root_of(scene)
    collection,Batches,_,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["证据链接"]="\n".join(EVIDENCE)
    col["范围"]="东外长墙 i4，Z≥15.80m。仅暖砖、深灰凸窗与封阳台。既有东架空、低位、北墙、南庭与屋顶不动。"
    col["尺寸说明"]="上部9条窗带及约12窄跨与一宽端跨为旧图观察估设。并非现场量测、逐户门窗记录或现状竣工核验。"
    col["原体量签名"]=geometry_signature(r)
    count,reused=mask_east(r,f,fs)
    col["停显之旧上窗面"]=count
    col["复用原东墙遮罩面"]=reused
    col["独立新增遮罩面"]=count-reused
    g=Batches(col);m=mats()
    geometry(f,bays,p,g,m);attach_meshes(g,r)
    return col

def check_dorm19_east_upper(scene,data):
    view=scene.view_layers[0];view.update()
    dg=view.depsgraph;r=root_of(scene);col=bpy.data.collections[SCOPE]
    f,fs,bays,p=layout(data)
    assert geometry_signature(r)==col["原体量签名"] and len(r.data.vertices)==24
    assert abs(r["高度 m"]-44.75)<1.e-5
    assert all(o.type=="MESH" and o.parent==r for o in col.objects)
    old=next(o for o in r.children if "示意门窗" in o.name and o.type=="MESH")
    faces=upper_faces(old,f,fs)
    reused=covered_faces(old,fs,faces)
    remaining={i for k,ids in faces.items() if k not in reused for i in ids}
    assert len(faces)==col["停显之旧上窗面"] and len(reused)==col["复用原东墙遮罩面"]
    assert len(faces)-len(reused)==col["独立新增遮罩面"]
    assert group_ids(old,VG)==remaining and not remaining&group_ids(old,EAST_VG)
    if remaining:
        m=old.modifiers[MOD]
        assert m.type=="MASK" and m.vertex_group==VG and m.show_viewport and m.show_render
        assert m.invert_vertex_group and not m.use_smooth
    else:
        assert not old.modifiers.get(MOD) and not old.vertex_groups.get(VG)
    bvhs={o.name:_surface(o,dg) for o in col.objects}
    def hit(u,z):
        a,b=f.p(u,1.5,z),f.p(u,-.035,z)
        out=[]
        for n,t in bvhs.items():
            if t:
                q=t.ray_cast(a,(b-a).normalized(),(b-a).length)
                if q[0] is not None:out.append((q[3],n))
        return min(out)[1] if out else None
    for j,(u,w) in enumerate(bays):
        for k in (0,4,8):
            assert (hit(u+w*.10,ROWS[k]+1.65) or "").startswith(PREFIX+"蓝灰独立封窗 · 玻璃"),(j,k)
    # New upper modules must never reach the former arcade or lower wall.
    for u in (.70,10.,22.,f.w-1.):
        for z in (1.,4.55,8.,14.5):
            assert hit(u,z) is None,(u,z)
    return {"editable_mesh_groups":len(col.objects),"balcony_glass_probes":39,
            "no_new_lower_wall_probes":16,"raw_footprint_points":12,
            "old_upper_quads_masked":col["停显之旧上窗面"],
            "old_upper_quads_reused_from_east":len(reused),
            "old_upper_quads_new_mask":len(faces)-len(reused)}
