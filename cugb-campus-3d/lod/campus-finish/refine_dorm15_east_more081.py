"""B026 new clear 081/b: missing third glazing bay and lower upper-story row."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm15_east_visible import root_for,observed_old_quads,check as old_check,Boxes,_world,A,B,T,N,L,OLD,UPPER_ROWS,UPPER_SPANS
GROUP="B026 · 学15东墙081 · 加核封窗"
TAG="学15东窗081新视"
P1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820800/imgs/mobile_b.jpg"
P2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820801/imgs/mobile_r.jpg"
P3="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820802/imgs/mobile_r.jpg"
LOW_Z=4.75; THIRD=(7.50,11.14)
BANDS=tuple((z,THIRD) for z in UPPER_ROWS)+(tuple((LOW_Z,s)for s in (*UPPER_SPANS,THIRD)))
OLD_FACES={113,114,115,117,121}
MATS=("学15 · 沿窗深粉红裙","学15 · 蓝灰封窗","学15 · 稍浅封窗","学15 · 淡灰铝窗框")
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def parts():
    skin=Boxes();skirts=Boxes();main=Boxes();transom=Boxes();frames=Boxes()
    # Isolated original matte color, behind the new window volumes only.
    # No modifications to previous mask; no extension to the unknown middle.
    skin.box(.245,7.23,.043,.052,3.32,6.67)
    skin.box(7.39,11.18,.043,.052,3.32,14.5)
    for z,(lo,hi) in BANDS:
        skirts.box(lo-.04,hi+.04,.012,.155,z-1.04,z-.62)
        for i in range(3):
            a=lo+(hi-lo)*i/3;b=lo+(hi-lo)*(i+1)/3
            main.box(a+.034,b-.034,.057,.115,z-.58,z+.37)
            transom.box(a+.034,b-.034,.058,.117,z+.423,z+.83)
        for i in range(4):
            s=lo+(hi-lo)*i/3
            frames.box(s-.031,s+.031,.117,.176,z-.62,z+.86)
        for zz in (z-.62,z+.397,z+.86):
            frames.box(lo,hi,.117,.176,zz-.027,zz+.027)
    return skin,skirts,main,transom,frames
def current_old_quads(scene):
    root=root_for(scene);old,_=observed_old_quads(root,scene)
    coords=[old.matrix_world@v.co for v in old.data.vertices]
    ids=[]
    for f in old.data.polygons:
        p=sum((coords[i]for i in f.vertices),Vector())/len(f.vertices)
        s,d=(p-A).dot(T),(p-A).dot(N)
        if abs(d-.042)<.006 and ((0<s<7.3 and 5.5<p.z<6.0)or(7.39<s<11.18 and 5.4<p.z<14.0)):
            ids.append(f.index)
    assert set(ids)==OLD_FACES,(ids,OLD_FACES)
    return old
def apply(scene):
    root=root_for(scene);current_old_quads(scene);old_check(scene)
    assert bpy.data.collections.get(GROUP) is None
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["来源"]=" ; ".join((P1,P2,P3))
    c["限制"]="081新近无树遮机位核东北连续第三跨四排及原两跨缺失一排；仅这六组，外机不增，未见中南段不推测。估配非测绘。"
    for i,(p,label,m) in enumerate(zip(parts(),("原色薄墙","粉红窗裙","主封窗","上亮窗","浅灰竖横框"),(root.data.materials[0],*(bpy.data.materials[n] for n in MATS)))):
        # Boxes uses the original module's name by default: keep independent names
        # and metadata for clarity while retaining actual proven geometry method.
        o=p.install(c,label,m,root);o.name=f"学15东窗081 · {label}";o.data.name=o.name;o["part_id"]=label;o[TAG]=True;del o["dorm15_east_visible_20270101"];o["实景来源"]=" ; ".join((P1,P2,P3));o["工件"]=i
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    root=root_for(scene);old=current_old_quads(scene);c=scene.collection.children[GROUP];assert len(c.objects)==5
    obs=sorted(c.objects,key=lambda o:o["工件"]);trees=[];ray=mask=clear=0
    for i,(o,p) in enumerate(zip(obs,parts())):
        assert o.parent==root and o[TAG] and not o.hide_render and not o.hide_viewport
        assert len(o.data.vertices)==len(p.v) and all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        trees.append(bvh(o))
    skin,skirt,main,trans,frame=trees;rt=bvh(root)
    def depth(tree,s,z):
        p=tree.ray_cast(_world(s,.9,z),-N,1.2)[0]
        return None if p is None else (p-A).dot(N)
    for z,(lo,hi) in BANDS:
        for i in range(3):
            s=lo+(hi-lo)*(i+.5)/3
            assert abs(depth(main,s,z)-.115)<.003 and abs(depth(trans,s,z+.62)-.117)<.003
            assert abs(depth(skirt,s,z-.82)-.155)<.003 and abs(depth(rt,s,z))<.003
            ray+=4
        for i in range(4):
            s=lo+(hi-lo)*i/3
            assert abs(depth(frame,s,z)-.176)<.003;ray+=1
    assert obs[0].data.materials[0]==root.data.materials[0]
    for j in OLD_FACES:
        vs=[old.matrix_world@old.data.vertices[i].co for i in old.data.polygons[j].vertices]
        centre=sum(vs,Vector())/len(vs)
        for p in [centre]+[centre*.18+v*.82 for v in vs]:
            s=(p-A).dot(T)
            assert abs(depth(skin,s,p.z)-.052)<.003 and (p-A).dot(N)<.043
            mask+=1
    # Unchanged old visible rows and door must not be obscured by newly added surfaces.
    for s in (1.0,4.3,6.1):
        for z in (*UPPER_ROWS,1.85):
            assert all(depth(t,s,z) is None for t in trees);clear+=1
    for s in (15.3,18.5,22.,29.):
        for z in (1.25,4.75,8.,13.):
            assert all(depth(t,s,z) is None for t in trees);clear+=1
    # The old first upper skirt starts exactly at z=6.67. Its
    # lower edge closes the remaining 2cm of the old generic window top;
    # new wall skin ends coplanar at that seam, never penetrates.
    prior_group=scene.collection.children["B026 · 学15东墙082–084 · 可辨窗格与底层"]
    old_skirt,=[o for o in prior_group.objects if o.get("part_id")=="红窗裙及一下层基带"]
    ost=bvh(old_skirt);top_join=0
    for s in (1.00,2.0,3.00,5.00,6.0,7.0):
        assert abs(depth(skin,s,6.665)-.052)<.003 and abs(depth(ost,s,6.681)-.155)<.003
        top_join+=2
    neighbors=seams=0
    # Exact generic template is intentionally covered by the physical skin.
    # All other real neighboring meshes remain subject to collision checks.
    for o,t in zip(obs,trees):
        bounds=[o.matrix_world@Vector(p)for p in o.bound_box]
        lo=[min(v[k]for v in bounds)for k in range(3)];hi=[max(v[k]for v in bounds)for k in range(3)]
        for n in scene.objects:
            if n.type!="MESH" or n.get(TAG) or n==old or n.hide_render:continue
            v=[n.matrix_world@Vector(p)for p in n.bound_box]
            if any(max(p[k]for p in v)<lo[k]-.0005 or min(p[k]for p in v)>hi[k]+.0005 for k in range(3)):continue
            q=t.overlap(bvh(n))
            if q and o==obs[0] and n==old_skirt:
                for ia,ib in q:
                    va=[o.matrix_world@o.data.vertices[j].co for j in o.data.polygons[ia].vertices]
                    vb=[n.matrix_world@n.data.vertices[j].co for j in n.data.polygons[ib].vertices]
                    assert max(v.z for v in va)<=6.6701 and min(v.z for v in vb)>=6.6699,(ia,ib)
                seams+=len(q)
            else:assert not q,(o.name,n.name,len(q))
            neighbors+=1
    oldresult=old_check(scene)
    return {"new_meshes":5,"evidenced_new_window_bands":len(BANDS),"verified_new_third_bay_rows":4,"added_lowest_upper_row_bays":3,"window_frame_wall_rays":ray,"old_template_covered_rays":mask,"old_visible_and_unknown_clear_rays":clear,"neighbor_collision_checks":neighbors,"coplanar_existing_skirt_seam_pairs":seams,"old_top_edge_join_rays":top_join,"old_east_group":oldresult["objects"],"generic_mask_unchanged":True,"unconfirmed_ac_omitted":True}
