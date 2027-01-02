"""B015 north-east first bay is visibly blank brick, with blue-white 10 plaque."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_south_plaque113 import GLYPHS as OLD_GLYPHS
from refine_dorm10_east113 import check as old_east
GROUP="B015 · 学10东北首跨114 · 实墙楼牌"
TAG="学10东北首跨114"
MASK="学10东北114真实空砖首跨 · 局部遮罩"
ROOT="B015 · 学10楼 · w244249226"
OLD="B015 · 宿舍公开外立面"
P1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_f.jpg"
P2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg"
A=Vector((33.333,146.77,0));B=Vector((2.676,145.897,0));U=(B-A).normalized();Z=Vector((0,0,1));N=U.cross(Z)
S=1.82;H=.44;W=1.48;CZ=5.52
GLYPHS={"学":OLD_GLYPHS["学"],"楼":OLD_GLYPHS["楼"],"1":[[(.22,.75),(.50,.94),(.50,.05)]],"0":[[(.20,.13),(.12,.30),(.12,.73),(.20,.91),(.72,.91),(.83,.73),(.83,.30),(.73,.13),(.20,.13)]]}
def pt(s,d,z):return A+U*s+N*d+Z*z
def root_for(scene):
    r=scene.objects[ROOT];assert r.get("档案编号")=="B015" and r.get("地图ID")=="w244249226"
    v=[r.matrix_world@p.co for p in r.data.vertices]
    assert all(min((Vector((p.x,p.y,0))-q).length for p in v)<.003 for q in (A,B))
    return r
def components(o):
    adj=[set()for _ in o.data.vertices]
    for e in o.data.edges:
        a,b=e.vertices;adj[a].add(b);adj[b].add(a)
    rem=set(range(len(adj)))
    while rem:
        a=rem.pop();stack=[a];out=[a]
        while stack:
            q=stack.pop()
            for j in adj[q]&rem:rem.remove(j);stack.append(j);out.append(j)
        yield out
def selections(scene):
    r=root_for(scene);c=bpy.data.collections[OLD];out={}
    assert len(c.all_objects)==45
    for o in c.all_objects:
        if not o.name.startswith(("红砖框格内灰窗","北面窗侧可见外机")):continue
        pts=[o.matrix_world@v.co-A for v in o.data.vertices];sel=set();n=0
        for comp in components(o):
            p=[pts[i]for i in comp];s=[q.dot(U)for q in p];d=[q.dot(N)for q in p];z=[q.z for q in p]
            # Whole disconnected boxes on this one known north-facing bay only;
            # no partial extraction, no other floor/long wall or unrelated AC.
            if min(s)>.90 and max(s)<3.67 and min(d)>.12 and max(d)<.65 and min(z)>1.30 and max(z)<14.45:
                sel.update(comp);n+=1
        if sel:
            faces={p.index for p in o.data.polygons if all(v in sel for v in p.vertices)}
            assert len(faces)>0 and all(not any(v in sel for v in p.vertices)or p.index in faces for p in o.data.polygons)
            out[o.name]=(sel,faces,n)
    assert len(out)==12,(list(out))
    return out
def bvh_from(o,evaluated=False):
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if evaluated else o
    me=ob.data
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons],all_triangles=False)
def material(k,rgb):
    m=bpy.data.materials.get("学10东北楼牌114 · "+k)
    if m:return m
    m=bpy.data.materials.new("学10东北楼牌114 · "+k);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.66
    return m
class Mesh:
    def __init__(self):self.v=[];self.f=[]
    def prism(self,ring,d0,d1):
        n=len(ring);k=len(self.v);self.v.extend(pt(s,d,z)for d in(d0,d1)for s,z in ring)
        self.f.extend(tuple(i+k for i in q)for q in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))])
    def roundrect(self,s0,s1,z0,z1,r,d0,d1):
        q=[]
        for x,y,ang in ((s1-r,z1-r,0),(s0+r,z1-r,90),(s0+r,z0+r,180),(s1-r,z0+r,270)):
            q.extend((x+r*math.cos(math.radians(ang+90*i/6)),y+r*math.sin(math.radians(ang+90*i/6)))for i in range(7))
        self.prism(q,d0,d1)
    def stroke(self,p0,p1,w,d0,d1):
        a,b=Vector(p0),Vector(p1);u=(b-a).normalized();q=Vector((-u.y,u.x))*w*.5
        self.prism((a-q,b-q,b+q,a+q),d0,d1)
    def glyph(self,ch,s,z,w,h,t,d0,d1):
        for path in GLYPHS[ch]:
            for a,b in zip(path,path[1:]):self.stroke((s+w*a[0],z+h*a[1]),(s+w*b[0],z+h*b[1]),t,d0,d1)
    def ring(self,s,z,r0,r1,d0,d1):
        n=24;k=len(self.v);self.v.extend(pt(s+r*math.cos(i*math.tau/n),d,z+r*math.sin(i*math.tau/n))for d in(d0,d1)for r in(r0,r1)for i in range(n))
        for i in range(n):
            j=(i+1)%n;self.f.extend(tuple(k+x for x in q)for q in((i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),(i,i+2*n,j+2*n,j),(i+n,j+n,j+3*n,i+3*n)))
    def install(self,c,label,i,m):
        n=f"学10东北首跨114 · {label}";me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o[TAG]=i;o["依据"]=P1+" ; "+P2;return o
def plaque():
    a,b=S-W/2,S+W/2;e,g=CZ-H/2,CZ+H/2
    base=Mesh();blue=Mesh();white=Mesh();digit=Mesh()
    base.roundrect(a,b,e,g,.04,.101,.145)
    blue.roundrect(a+.015,b-.36,e+.025,g-.025,.04,.145,.162)
    for ch,s,w in (("学",a+.075,.205),("1",a+.286,.13),("0",a+.422,.14),("楼",a+.576,.205)):
        white.glyph(ch,s,CZ-.020,w,.188,.018,.162,.170)
    white.ring(b-.50,CZ+.055,.059,.083,.162,.170)
    digit.glyph("1",b-.328,CZ-.167,.10,.334,.029,.145,.158)
    digit.glyph("0",b-.203,CZ-.167,.175,.334,.029,.145,.158)
    return base,blue,white,digit
def install_masks(scene):
    for name,(sel,faces,n) in selections(scene).items():
        o=scene.objects[name];assert not o.vertex_groups.get(MASK) and not o.modifiers.get(MASK)
        vg=o.vertex_groups.new(name=MASK);vg.add(sorted(sel),1.0,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True;m.show_viewport=True;m.show_render=True
def apply(scene):
    root_for(scene);old_east(scene);assert not bpy.data.collections.get(GROUP)
    install_masks(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["来源"]=P1+" ; "+P2
    c["限制"]="114/f实际东翼北向首跨四层空暖砖，掩掉旧估配杂窗/外机仅本跨；旧网格可恢复，保留原梁柱，近角蓝白学10楼牌读得大10和简化圆环，模糊小字省略。"
    ma=(material("米白",(.80,.83,.78)),material("深蓝",(.06,.17,.34)),material("米白",(.80,.83,.78)),material("蓝黑",(.04,.067,.10)))
    for i,(p,label,m)in enumerate(zip(plaque(),("浅色牌板","蓝底","学10楼及圆环","大号10"),ma),1):p.install(c,label,i,m)
    bpy.context.view_layer.update();return check(scene)
def _check_legacy(scene):
    root_for(scene);c=scene.collection.children[GROUP];assert len(c.objects)==4
    masks=selections(scene);pieces=faces=ray=remain=0
    dg=bpy.context.evaluated_depsgraph_get()
    for name,(sel,fp,n) in masks.items():
        o=scene.objects[name];vg=o.vertex_groups[MASK];mod=o.modifiers[MASK]
        assert mod.type=="MASK" and mod.invert_vertex_group and mod.show_render and mod.show_viewport and mod.vertex_group==vg.name
        actual={v.index for v in o.data.vertices if any(g.group==vg.index and g.weight>.5 for g in v.groups)}
        assert actual==sel
        ev=o.evaluated_get(dg).data
        # Verify the actual evaluated mesh is exactly the original except the
        # explicitly selected disconnected original components.
        # These affected legacy objects otherwise have no modifiers.
        assert len(o.modifiers)==1 or (len(o.modifiers)==2 and o.modifiers.get("学10东北114四层 · 可恢复原估配遮罩") is not None and not o.modifiers["学10东北114四层 · 可恢复原估配遮罩"].show_viewport and not o.modifiers["学10东北114四层 · 可恢复原估配遮罩"].show_render)
        assert len(ev.vertices)==len(o.data.vertices)-len(sel) and len(ev.polygons)==len(o.data.polygons)-len(fp)
        # Coordinate-based exact surviving face topology/material, ignoring only
        # index renumbering produced by Blender's reversible MASK evaluation.
        def fs(mesh,p):return (tuple(sorted(tuple(round(x,6)for x in mesh.vertices[v].co)for v in p.vertices)),p.material_index)
        old=sorted(fs(o.data,p)for p in o.data.polygons if p.index not in fp)
        new=sorted(fs(ev,p)for p in ev.polygons)
        assert new==old,name
        pieces+=n;faces+=len(fp);remain+=len(new)
    # Original warm brick surface is still the visible face on the first bay;
    # verify the nearest actual evaluated original shell, not a new cover.
    wall=scene.objects["北面暖砖墙薄壳"];wt=bvh_from(wall)
    old_trees=[bvh_from(scene.objects[n],True)for n in masks]
    for s in (1.0,2.0,3.0):
        for z in (1.80,4.9,7.8,10.7,13.6):
            p=pt(s,1,z);q=wt.ray_cast(p,-N,1.2)[0]
            assert q is not None and abs((q-A).dot(N)-.102)<.003
            assert all(t.ray_cast(p,-N,1.2)[0] is None for t in old_trees)
            ray+=1
    # Adjacent bay old glazing remains actually visible and untouched.
    gt=bvh_from(scene.objects["红砖框格内灰窗 · 玻璃"],True)
    for s in (4.70,5.35,6.0):
        for z in (2.08,4.97,7.86,10.75,13.64):
            q=gt.ray_cast(pt(s,1,z),-N,1.2)[0];assert q is not None and abs((q-A).dot(N)-.201)<.003
            ray+=1
    obs=sorted(c.objects,key=lambda o:o[TAG]);trees=[]
    for o,p in zip(obs,plaque()):
        assert not o.hide_render and len(o.data.vertices)==len(p.v) and all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        trees.append(bvh_from(o))
    bt=trees[0];support=letters=0
    for s in (S-.55,S,S+.55):
        for z in (CZ-.13,CZ,CZ+.13):
            q=bt.ray_cast(pt(s,.9,z),-N,1.2)[0];w=wt.ray_cast(pt(s,.9,z),-N,1.2)[0]
            assert q is not None and w is not None and abs((q-A).dot(N)-.145)<.003 and abs((w-A).dot(N)-.102)<.003
            support+=1
    for o,t in zip(obs[2:],trees[2:]):
        for f in o.data.polygons:
            if f.normal.dot(N)>.99:
                q=o.matrix_world@f.center;assert t.ray_cast(q+N*.4,-N,.5)[0] is not None;letters+=1
    # Real plaque cannot hit other original geometry after the exact local
    # old mask. The deliberate 1mm backing contact with old brick is exempt.
    collision=0
    bounds=[obs[0].matrix_world@Vector(p)for p in obs[0].bound_box];lo=[min(v[k]for v in bounds)for k in range(3)];hi=[max(v[k]for v in bounds)for k in range(3)]
    for o in scene.objects:
        if o.type!="MESH" or o.get(TAG) or o==wall or o.hide_render:continue
        v=[o.matrix_world@Vector(p)for p in o.bound_box]
        if any(max(p[k]for p in v)<lo[k]-.0005 or min(p[k]for p in v)>hi[k]+.0005 for k in range(3)):continue
        hits=bt.overlap(bvh_from(o,True));assert not hits,(o.name,len(hits));collision+=1
    return {"new_meshes":4,"masked_original_objects":len(masks),"masked_disconnected_components":pieces,"masked_original_faces":faces,"unchanged_evaluated_faces":remain,"blank_and_adjacent_window_rays":ray,"plaque_wall_support_rays":support,"legible_glyph_rays":letters,"near_collision_checks":collision,"old_east_group":old_east(scene)["objects"],"old_source_meshes_retained":True}


def check(scene):
    # A later, separately verified four-level correction overlays this same old
    # north-east facade. Validate historical first-bay state without changing
    # permanent geometry, then restore the active correction.
    name="学10东北114四层 · 可恢复原估配遮罩"
    mods=[(m,m.show_viewport,m.show_render) for o in scene.objects for m in o.modifiers if m.name==name and (m.show_viewport or m.show_render)]
    if not mods:return _check_legacy(scene)
    c=bpy.data.collections.get("B015 · 学10东北北墙114 · 四层重新配准")
    new=[(o,o.hide_viewport,o.hide_render) for o in c.objects] if c else []
    try:
        for m,v,r in mods:m.show_viewport=False;m.show_render=False
        for o,v,r in new:o.hide_viewport=True;o.hide_render=True
        bpy.context.view_layer.update()
        return _check_legacy(scene)
    finally:
        for m,v,r in mods:m.show_viewport=v;m.show_render=r
        for o,v,r in new:o.hide_viewport=v;o.hide_render=r
        bpy.context.view_layer.update()
