"""Complete the frame removals above B012's existing real openings; no new massing."""
import bpy
from mathutils import Vector
from refine_dorm19_arcades import SIDES,TOP,attach,check_dorm19_arcades,root_of,_surface

SCOPE="23c · 学19楼 · 架空口过梁收边"
PATCH_GROUP="B012 · 整跨清理孤立窗框"
OLD_PATCH_GROUP="B012 · 架空跨原假窗"
WALLS={"西":(8,(169.362,280.705),(168.959,300.055),1),
       "东":(6,(206.849,281.572),(206.445,300.833),-1)}
STRIP="B012 · 架空 {} · 连续浅色檐线"

def batch_key(o):
    return o.name.rsplit(".",1)[0] if o.name.rsplit(".",1)[-1].isdigit() else o.name

def blocks(o):
    adjacent=[[] for _ in o.data.vertices]
    for e in o.data.edges:
        a,b=e.vertices;adjacent[a].append(b);adjacent[b].append(a)
    coords=[o.matrix_world@v.co for v in o.data.vertices]
    pending=set(range(len(coords)))
    while pending:
        v=pending.pop(); ids=[v];queue=[v]
        while queue:
            for t in adjacent[queue.pop()]:
                if t in pending:pending.remove(t);ids.append(t);queue.append(t)
        yield ids,tuple((min(axis),max(axis)) for axis in zip(*(coords[i] for i in ids)))

def is_masked(o,ids,group_name):
    if not (g:=o.vertex_groups.get(group_name)):return False
    return any(w.group==g.index and w.weight>.5 for w in o.data.vertices[ids[0]].groups)

def orphan_blocks(side):
    collection=bpy.data.collections[f"B012 · 南庭外观板块 {WALLS[side][0]}"]
    glass={}
    for ob in collection.objects:
        n=batch_key(ob)
        if ob.type!='MESH' or not n.endswith(" · 玻璃"):continue
        for ids,(_,y,z) in blocks(ob):
            if is_masked(ob,ids,OLD_PATCH_GROUP):
                glass.setdefault(n.rsplit(" · ",1)[0],[]).append((y,z))
    for ob in collection.objects:
        n=batch_key(ob)
        if ob.type!='MESH' or not n.endswith((" · 竖框"," · 横框")):continue
        spans=glass.get(n.rsplit(" · ",1)[0],())
        for ids,(_,y,z) in blocks(ob):
            if is_masked(ob,ids,OLD_PATCH_GROUP):continue
            if any(m[0]-.078<=y[0]<=y[1]<=m[1]+.078 and h[0]-.110<=z[0]<=z[1]<=h[1]+.110
                   for m,h in spans):
                yield ob,ids,z

def profile(side):
    _,a,b,sign=WALLS[side]
    y0,y1=SIDES[side][2:4]
    return y0-.17,y1+.17,TOP[side]+(.33 if side=='西' else .22),a,b,sign

def make_strip(col,side,root,material):
    y0,y1,z,a,b,sign=profile(side)
    # Native wall front is ~0.09 m proud of archive, so the thin profile
    # keys into the old warm wall instead of hanging visibly in front.
    def at(y,d,h):
        x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
        return (x+d*sign,y,h)
    v=[at(y,d,h) for h in (z-.024,z+.024) for y,d in ((y0,.072),(y0,.113),(y1,.113),(y1,.072))]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    if sign<0:f=[tuple(reversed(q)) for q in f]
    mesh=bpy.data.meshes.new(STRIP.format(side));mesh.from_pydata(v,[],f);mesh.update()
    mesh.materials.append(material)
    ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob);attach(ob,root)
    return ob

def apply_dorm19_lintels(scene,parent,data=None):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("过梁收边已存在")
    scene.view_layers[0].update()
    root=root_of(scene)
    col=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(col)
    col["证据"]="076/6664842 l 与 f：方柱顶过梁暖橙，浅线连续。不修改建筑层数、开口、柱网。"
    col["估设"]="细线的尺寸仅视觉近似。遮罩按已移除的原玻璃所属完整窗框计算。"
    for side in SIDES:
        matches={}
        for ob,ids,_ in orphan_blocks(side):matches.setdefault(ob,[]).extend(ids)
        assert matches,side
        for ob,ids in matches.items():
            group=ob.vertex_groups.new(name=PATCH_GROUP);group.add(ids,1.0,"REPLACE")
            m=ob.modifiers.new(PATCH_GROUP,"MASK");m.vertex_group=group.name;m.invert_vertex_group=True
        col[f"{side}侧孤立窗框块数"]=sum(len(ids)//8 for ids in matches.values())
        make_strip(col,side,root,bpy.data.materials["学19 浅色水平带"])
    return col

def _return_input(scene,root,side):
    """Expected same tier, not the removed design placeholder's center."""
    if side=="东":
        from refine_dorm19_south_east_return import (SCOPE,TARGET,TAG,CUT,MASK,AXES,WIDTH,
                                                     LEVELS,LINTEL_FACE,LINTEL_DEPTH,frame)
        options=tuple(zip(AXES,WIDTH));low,high=LEVELS[1]
        newz=low+(high-low)*.65
        details=(TAG+"窗口实际浅进深内侧",TAG+"浅雾灰窗台",TAG+"同一暖赭墙的浅覆层")
        pane_names=(TAG+"窗格明暗玻璃",TAG+"窗格明暗玻璃 · 淡帘")
        expected_depth=-.128
        xoff=lambda width:-.019*width
    else:
        from refine_dorm19_south_west_return import (SCOPE,TARGET,TAG,CUT,MASK,BAYS,
                                                     ROWS,LINTEL_FACE,LINTEL_DEPTH,frame)
        options=BAYS;low,high=ROWS[1]
        newz=low+(high-low)*.53
        details=(TAG+"红褐浅窗龛独立侧返",TAG+"浅灰窗台薄缘",TAG+"保留赭色墙的局部实景覆层")
        pane_names=(TAG+"窗叶内置青灰玻璃",TAG+"偏浅帘色面")
        expected_depth=-.110
        xoff=lambda width:-.02*width
    scope=bpy.data.collections.get(SCOPE)
    if scope is None or not any(o.name in scene.objects for o in scope.objects):
        return None
    f=frame(root)
    old,=[o for o in bpy.data.collections[TARGET].objects if o.name.startswith("红砖整面")]
    assert old.modifiers[CUT].show_viewport and old.modifiers[CUT].show_render
    assert root.modifiers[CUT].show_viewport and root.modifiers[CUT].show_render
    from check_dorm19_south_entry import trace
    facing=scope.objects[LINTEL_FACE]
    detail=[scope.objects[name] for name in details]
    for ob in scope.objects:
        if "竖梃" in ob.name or "纵梃" in ob.name or "横档" in ob.name or "上亮" in ob.name:
            detail.append(ob)
    opt=trace(scene,[root,old,*detail,*(scope.objects[name] for name in pane_names)])
    return f,options,newz,pane_names,expected_depth,xoff,MASK,facing,LINTEL_DEPTH,opt,old


def _verify_front(scene,root,side,target,rules,shape):
    f,_,_,_,_,_,_,face,d,_,old=rules
    y0,y1,z,a,b,sign=shape
    dep=scene.view_layers[0].depsgraph
    positive=_surface(face,dep)
    orig=_surface(target,dep)
    from check_dorm19_south_entry import trace
    scope,=face.users_collection
    full=trace(scene,[root,old,target,*scope.objects])
    apparent=0;known_overlap=0
    for i in range(21):
        y=y0+.06+(y1-y0-.12)*i/20
        x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
        w0=Vector((x,y,z))
        u=f.local(w0)[0]
        toward=Vector((sign,0,0))
        p,_,_,_=positive.ray_cast(w0+.352*toward,-toward,.25)
        assert p is not None and abs(f.local(p)[1]-d)<.00011,(side,y,p)
        ib,_,_,_=positive.ray_cast(f.p(u,.093,z),f.n,.036)
        io,_,_,_=orig.ray_cast(f.p(u,.0925,z),f.n,.029)
        assert ib is not None and io is not None and f.local(ib)[1]<f.local(io)[1]-.006
        n,q=full(f.p(u,.638,z),f.p(u,.048,z))
        if n!=face.name:
            # Several verified air conditioners or exposed thin pipes may
            # optically cross the band. An opaque new solid wall may not.
            assert any(t in n for t in ("有据的凸出空调外机","实见的旧室外机","旧外机细风网","撑回砖面的外机座","外机风口","风口浅灰稀栅","暗灰圆风口外圈","奶白细竖管","上接奶白","白色明管","支托")),(side,u,n)
            offsets=(-.39,-.27,-.14,.14,.27,.39)
            assert any(full(f.p(u+h,.638,z),f.p(u+h,.048,z))[0]==face.name for h in offsets),(side,u,n)
            known_overlap+=1
        else:
            assert abs(f.local(q)[1]-d)<.00011
            apparent+=1
    return apparent,known_overlap


def _verify_replacement(scene,side,ob,ids,rules,world_box,seen):
    f,opts,z,panes,pane_depth,xoff,old_mask,_,_,visible,_=rules
    m=ob.modifiers.get(old_mask)
    g=ob.vertex_groups.get(old_mask)
    assert m and g and m.type=="MASK" and m.invert_vertex_group and m.vertex_group==g.name
    assert m.show_render and m.show_viewport
    assert all(any(q.group==g.index and q.weight>.5 for q in ob.data.vertices[i].groups) for i in ids),(side,ob.name,ids)
    lo,hi=world_box
    matches=[(u,w) for u,w in opts if min(hi,u+w*.5)-max(lo,u-w*.5)>.27]
    expected=2
    assert len(matches)==expected,(side,ob.name,world_box,matches)
    for u,w in matches:
        assert u not in seen,(side,ob.name,u)
        seen.add(u)
        for delta,dz in ((xoff(w),0),(-.321*w,-.09)):
            x=u+delta
            n,p=visible(f.p(x,.448,z+dz),f.p(x,-.239,z+dz))
            assert n in panes and abs(f.local(p)[1]-pane_depth)<.00012,(side,x,z+dz,n,p)
    return len(matches)


def check_dorm19_lintels(scene,data=None):
    view=scene.view_layers[0];view.update()
    deps=view.depsgraph
    control=check_dorm19_arcades(scene,data)
    col=bpy.data.collections[SCOPE]
    root=root_of(scene)
    passes=0; full_windows=0; matched_original=0; new_matches=0
    side_total={};first_visible={};blockers={}
    for side in SIDES:
        target=col.objects[STRIP.format(side)]
        bvh=_surface(target,deps)
        shape=profile(side)
        y0,y1,z,a,b,sign=shape
        modern=_return_input(scene,root,side)
        for i in range(21):
            y=y0+.06+(y1-y0-.12)*i/20
            x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
            assert bvh.ray_cast((x+.29*sign,y,z),(-sign,0,0),.24)[0] is not None,(side,y)
            passes+=1
        if modern:
            first_visible[side],blockers[side]=_verify_front(scene,root,side,target,modern,shape)
        q={}
        for ob,ids,_ in orphan_blocks(side):
            assert is_masked(ob,ids,PATCH_GROUP)
            q[ob]=q.get(ob,0)+len(ids)//8
        side_total[side]=sum(q.values())
        assert side_total[side]==col[f"{side}侧孤立窗框块数"]
        # The five old test boxes still exist after the masked replacement.
        # Each must stay visible if untouched, or be deliberately archived
        # and paired with an actual replacement tier above this same lintel.
        side_glass=bpy.data.collections[f"B012 · 南庭外观板块 {WALLS[side][0]}"]
        seen=set()
        for ob in list(side_glass.objects):
            if not batch_key(ob).startswith("凹庭白框封窗 · 玻璃"):continue
            face_bvh=_surface(ob,deps)
            for ids,(x,y,z) in blocks(ob):
                if 6.8<z[0]<7.4 and y[1]>y0 and y[0]<y1:
                    mid=Vector(tuple((lo+hi)/2 for lo,hi in (x,y,z)))
                    if face_bvh is not None and face_bvh.ray_cast(mid+Vector((sign*.8,0,0)),(-sign,0,0),.9)[0] is not None:
                        full_windows+=1
                        continue
                    assert modern,(side,ob.name,tuple(mid))
                    f=modern[0]
                    us=[f.local(ob.matrix_world@ob.data.vertices[i].co)[0] for i in ids]
                    new_matches+=_verify_replacement(scene,side,ob,ids,modern,(min(us),max(us)),seen)
                    matched_original+=1
    assert passes==42 and full_windows+matched_original==5,(full_windows,matched_original)
    assert all(first_visible[k]+blockers[k]==21 for k in first_visible)
    return dict(root_portals=control["bidirectional_clear_rays"],continuous_line_passes=passes,
                orphan_frame_blocks_hidden=side_total,upper_glass_panes_retained=full_windows,
                old_upper_boxes_with_real_replacements=matched_original,replacement_actual_windows=new_matches,
                actual_front_strip_first_visible=first_visible,verified_front_trim_overlap=blockers)
